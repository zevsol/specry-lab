import re
import unittest
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

SPIKE_ROOT = Path(__file__).resolve().parents[1]
PAGE_PATH = SPIKE_ROOT / "site" / "index.html"
RENDERER_PATH = SPIKE_ROOT / "render_site.py"
SCRIPT_PATH = PAGE_PATH.parent / "assets" / "js" / "brand-interactions.js"
STYLESHEET_PATHS = (
    PAGE_PATH.parent / "assets" / "css" / "tokens.css",
    PAGE_PATH.parent / "assets" / "css" / "site.css",
)
URL_ATTRIBUTES = ("href", "src", "action", "formaction", "poster", "data")
EVAL_PATTERN = re.compile(r"\beval\b", re.IGNORECASE)
CSS_URL_PATTERN = re.compile(
    r"""url\(\s*(['"]?)(.*?)\1\s*\)""",
    re.IGNORECASE | re.DOTALL,
)


def is_remote_reference(reference):
    parsed = urlsplit(reference.strip())
    return bool(parsed.scheme or parsed.netloc)


def is_absolute_site_root_reference(reference):
    parsed = urlsplit(reference.strip())
    return not (parsed.scheme or parsed.netloc) and parsed.path.startswith("/")


def css_url_references(source):
    return [match.group(2).strip() for match in CSS_URL_PATTERN.finditer(source)]


class PageParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.title_count = 0
        self.title_parts = []
        self.links = []
        self.resources = []
        self.references = []
        self.scripts = []
        self._in_title = False
        self._current_link = None

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        if tag == "title":
            self.title_count += 1
            self._in_title = True
        elif tag == "a":
            self._current_link = (attributes, [])

        for attribute in URL_ATTRIBUTES:
            value = attributes.get(attribute)
            if value:
                self.references.append(
                    {"tag": tag, "attribute": attribute, "value": value}
                )
        if tag == "script":
            self.scripts.append(attributes)

        if tag == "link" and "stylesheet" in attributes.get("rel", "").split():
            self.resources.append(attributes.get("href", ""))
        elif tag == "script" and attributes.get("src"):
            self.resources.append(attributes["src"])

    def handle_data(self, data):
        if self._in_title:
            self.title_parts.append(data)
        if self._current_link is not None:
            self._current_link[1].append(data)

    def handle_endtag(self, tag):
        if tag == "title":
            self._in_title = False
        elif tag == "a" and self._current_link is not None:
            attributes, text_parts = self._current_link
            self.links.append(
                {
                    "href": attributes.get("href", ""),
                    "classes": attributes.get("class", "").split(),
                    "text": "".join(text_parts).strip(),
                }
            )
            self._current_link = None


class BrandBaselineStaticTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.parser = PageParser()
        cls.parser.feed(PAGE_PATH.read_text(encoding="utf-8"))
        cls.parser.close()
        cls.renderer_parser = PageParser()
        cls.renderer_parser.feed(RENDERER_PATH.read_text(encoding="utf-8"))
        cls.renderer_parser.close()

    def assert_local_file(self, reference):
        parsed = urlsplit(reference)
        self.assertTrue(parsed.path, reference)
        self.assertFalse(parsed.scheme or parsed.netloc, reference)
        self.assertFalse(parsed.path.startswith("/"), reference)
        target = (PAGE_PATH.parent / unquote(parsed.path)).resolve()
        self.assertTrue(target.is_file(), reference)

    def test_page_title_is_present(self):
        self.assertEqual(self.parser.title_count, 1)
        self.assertEqual(
            "".join(self.parser.title_parts).strip(),
            "视觉 token 和品牌基线 · Specry Spike 15",
        )

    def test_source_links_resolve_to_local_files(self):
        source_links = [
            link for link in self.parser.links if "source-link" in link["classes"]
        ]
        self.assertTrue(source_links)
        self.assertTrue(
            {
                "../../../openspec/changes/spike-15-project-site/proposal.md",
                "../../../openspec/changes/spike-15-project-site/design.md",
                "../../../openspec/changes/spike-15-project-site/specs/project-site/spec.md",
                "../../../docs/research/spike-15-project-site/topics/01-视觉-token-和品牌基线.md",
            }.issubset({link["href"] for link in source_links})
        )
        for link in source_links:
            self.assertTrue(link["text"])
            self.assert_local_file(link["href"])

    def test_referenced_local_resources_exist(self):
        data_links = [
            link["href"]
            for link in self.parser.links
            if urlsplit(link["href"]).path.endswith(".json")
        ]
        references = self.parser.resources + data_links
        self.assertTrue(
            {
                "assets/css/tokens.css",
                "assets/css/site.css",
                "assets/js/brand-interactions.js",
                "assets/data/01-视觉-token-和品牌基线.json",
            }.issubset(references)
        )
        for reference in references:
            self.assert_local_file(reference)

    def test_no_eval_in_executable_sources(self):
        for path in (PAGE_PATH, SCRIPT_PATH, RENDERER_PATH):
            with self.subTest(path=path.name):
                self.assertNotRegex(path.read_text(encoding="utf-8"), EVAL_PATTERN)

    def test_script_sources_are_local_in_page_and_generator(self):
        parsers = (("page", self.parser), ("generator", self.renderer_parser))
        for label, parser in parsers:
            self.assertTrue(parser.scripts, label)
            for script in parser.scripts:
                source = script.get("src")
                if not source:
                    continue
                with self.subTest(source_type=label, source=source):
                    self.assertFalse(is_remote_reference(source), source)
                    self.assert_local_file(source)

    def test_html_and_generator_do_not_use_absolute_site_root_paths(self):
        parsers = (("page", self.parser), ("generator", self.renderer_parser))
        for label, parser in parsers:
            self.assertTrue(parser.references, label)
            violations = [
                reference
                for reference in parser.references
                if is_absolute_site_root_reference(reference["value"])
            ]
            self.assertEqual(violations, [], label)

    def test_css_and_generator_do_not_use_absolute_site_root_urls(self):
        for path in (*STYLESHEET_PATHS, RENDERER_PATH):
            with self.subTest(path=path.name):
                violations = [
                    reference
                    for reference in css_url_references(path.read_text(encoding="utf-8"))
                    if is_absolute_site_root_reference(reference)
                ]
                self.assertEqual(violations, [])

    def test_synthetic_violations_are_detected_without_network_access(self):
        self.assertIsNotNone(EVAL_PATTERN.search("window.eval('1 + 1')"))
        self.assertIsNone(EVAL_PATTERN.search("evaluate(value)"))

        parser = PageParser()
        parser.feed(
            '<script src="https://example.invalid/remote.js"></script>'
            '<script src="//example.invalid/protocol-relative.js"></script>'
            '<a href="/specry/index.html">root</a>'
            '<a href="../index.html">relative</a>'
        )
        parser.close()
        remote_sources = [
            script["src"]
            for script in parser.scripts
            if script.get("src") and is_remote_reference(script["src"])
        ]
        self.assertEqual(
            remote_sources,
            [
                "https://example.invalid/remote.js",
                "//example.invalid/protocol-relative.js",
            ],
        )
        root_references = [
            reference["value"]
            for reference in parser.references
            if is_absolute_site_root_reference(reference["value"])
        ]
        self.assertEqual(root_references, ["/specry/index.html"])

        css_references = css_url_references(
            "a { background: url('/assets/a.png'); }"
            "b { background: url(../assets/b.png); }"
        )
        self.assertEqual(
            [
                reference
                for reference in css_references
                if is_absolute_site_root_reference(reference)
            ],
            ["/assets/a.png"],
        )


if __name__ == "__main__":
    unittest.main()
