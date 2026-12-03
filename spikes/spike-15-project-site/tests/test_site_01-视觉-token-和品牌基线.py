import unittest
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

PAGE_PATH = Path(__file__).resolve().parents[1] / "site" / "index.html"


class PageParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.title_count = 0
        self.title_parts = []
        self.links = []
        self.resources = []
        self._in_title = False
        self._current_link = None

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        if tag == "title":
            self.title_count += 1
            self._in_title = True
        elif tag == "a":
            self._current_link = (attributes, [])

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


if __name__ == "__main__":
    unittest.main()
