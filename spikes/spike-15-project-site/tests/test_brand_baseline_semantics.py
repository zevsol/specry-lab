import copy
import json
import sys
import unittest
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

SPIKE_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_ROOT))

import render_site


class SiteHTMLParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.tags = Counter()
        self.ids = set()
        self.links = []
        self.navs = []
        self.stylesheets = []
        self.title_parts = []
        self.heading_parts = []
        self._in_title = False
        self._in_heading = False
        self._link = None

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        self.tags[tag] += 1
        if "id" in attributes:
            self.ids.add(attributes["id"])
        if tag == "title":
            self._in_title = True
        elif tag == "h1":
            self._in_heading = True
        elif tag == "a":
            self._link = {"attributes": attributes, "text": []}
        elif tag == "nav":
            self.navs.append(attributes)
        elif tag == "link" and attributes.get("rel") == "stylesheet":
            self.stylesheets.append(attributes.get("href", ""))

    def handle_data(self, data):
        if self._in_title:
            self.title_parts.append(data)
        if self._in_heading:
            self.heading_parts.append(data)
        if self._link is not None:
            self._link["text"].append(data)

    def handle_endtag(self, tag):
        if tag == "title":
            self._in_title = False
        elif tag == "h1":
            self._in_heading = False
        elif tag == "a" and self._link is not None:
            self.links.append(
                {
                    "attributes": self._link["attributes"],
                    "text": "".join(self._link["text"]).strip(),
                }
            )
            self._link = None


class BrandBaselineSemanticsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(render_site.DATA_PATH.read_text(encoding="utf-8"))
        cls.html = render_site.PAGE_PATH.read_text(encoding="utf-8")
        cls.parser = SiteHTMLParser()
        cls.parser.feed(cls.html)

    def test_unique_title_heading_and_main_landmark(self):
        self.assertEqual(self.parser.tags["title"], 1)
        self.assertEqual(self.parser.tags["h1"], 1)
        self.assertEqual(self.parser.tags["main"], 1)
        self.assertTrue("".join(self.parser.title_parts).strip())
        self.assertEqual("".join(self.parser.heading_parts).strip(), self.data["topic"]["title"])
        self.assertIn("main-content", self.parser.ids)

    def test_shared_navigation_and_current_page_are_present(self):
        self.assertEqual(len(self.parser.navs), 1)
        self.assertEqual(self.parser.navs[0].get("aria-label"), "主导航")
        current_links = [
            link
            for link in self.parser.links
            if link["attributes"].get("aria-current") == "page"
        ]
        self.assertEqual(len(current_links), 1)
        self.assertEqual(current_links[0]["attributes"].get("href"), "index.html")
        self.assertIn(render_site.render_navigation(), self.html)

    def test_source_links_have_visible_text_and_resolve_locally(self):
        source_links = [
            link
            for link in self.parser.links
            if "source-link" in link["attributes"].get("class", "").split()
        ]
        self.assertTrue(source_links)
        for link in source_links:
            attributes = link["attributes"]
            self.assertTrue(link["text"])
            self.assertNotIn("hidden", attributes)
            self.assertNotEqual(attributes.get("aria-hidden"), "true")
            href = attributes.get("href", "")
            parsed = urlsplit(href)
            self.assertFalse(parsed.scheme or parsed.netloc)
            self.assertFalse(parsed.path.startswith("/"))
            target = (render_site.PAGE_PATH.parent / unquote(parsed.path)).resolve()
            self.assertTrue(target.is_file(), href)

    def test_shared_tokens_and_stylesheets_exist(self):
        self.assertEqual(
            self.parser.stylesheets,
            ["assets/css/tokens.css", "assets/css/site.css"],
        )
        for href in self.parser.stylesheets:
            self.assertFalse(href.startswith("/"))
            self.assertTrue((render_site.SITE_ROOT / href).is_file(), href)

        tokens_css = render_site.TOKENS_PATH.read_text(encoding="utf-8")
        for token in self.data["visual_tokens"]["color"]:
            self.assertIn(f'--color-{token["name"]}: {token["value"]};', tokens_css)
        site_css = (render_site.SITE_ROOT / "assets" / "css" / "site.css").read_text(
            encoding="utf-8"
        )
        self.assertIn("var(--color-surface-page)", site_css)
        self.assertIn("var(--font-family-body)", site_css)
        self.assertIn("var(--content-max-width)", site_css)

    def test_observations_limits_and_assumptions_are_separate(self):
        self.assertIn("observations", self.parser.ids)
        self.assertIn("limitations", self.parser.ids)
        self.assertIn("assumptions", self.parser.ids)
        self.assertLess(self.html.index('id="observations"'), self.html.index('id="limitations"'))
        self.assertLess(self.html.index('id="limitations"'), self.html.index('id="assumptions"'))

    def test_generation_is_repeatable(self):
        self.assertEqual(self.html, render_site.render_page(self.data))
        self.assertEqual(
            render_site.TOKENS_PATH.read_text(encoding="utf-8"),
            render_site.render_tokens_css(self.data),
        )

    def test_synthetic_content_cannot_add_html_elements(self):
        changed_data = copy.deepcopy(self.data)
        changed_data["facts"][0]["statement"] = '<img src="synthetic.png" alt="synthetic">'
        rendered = render_site.render_page(changed_data)
        self.assertNotIn('<img src="synthetic.png"', rendered)
        self.assertIn("&lt;img src=&quot;synthetic.png&quot; alt=&quot;synthetic&quot;&gt;", rendered)


if __name__ == "__main__":
    unittest.main()
