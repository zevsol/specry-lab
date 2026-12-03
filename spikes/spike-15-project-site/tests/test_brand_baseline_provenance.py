import json
import sys
import unittest
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

SPIKE_ROOT = Path(__file__).resolve().parents[1]
REPOSITORY_ROOT = SPIKE_ROOT.parents[1]
sys.path.insert(0, str(SPIKE_ROOT))

import render_site


class FactParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.statuses = []
        self.status_text = []
        self.repository_links = []
        self._in_status = False

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        classes = attributes.get("class", "").split()
        if tag == "span" and "status-label" in classes:
            self.statuses.append(attributes)
            self._in_status = True
        if tag == "a" and "repository-link" in classes:
            self.repository_links.append(attributes)

    def handle_data(self, data):
        if self._in_status:
            self.status_text.append(data)

    def handle_endtag(self, tag):
        if tag == "span" and self._in_status:
            self._in_status = False


class BrandBaselineProvenanceTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(render_site.DATA_PATH.read_text(encoding="utf-8"))

    def test_every_fact_has_a_status_and_repository_sources(self):
        facts = self.data["facts"]
        self.assertTrue(facts)
        self.assertEqual(len({fact["id"] for fact in facts}), len(facts))

        unsourced = []
        for fact in facts:
            with self.subTest(fact=fact["id"]):
                self.assertTrue(fact.get("statement"))
                self.assertIn(fact.get("status"), render_site.FACT_STATUS_LABELS)
                sources = fact.get("source")
                if not isinstance(sources, list) or not sources:
                    unsourced.append(fact["id"])
                    continue
                for source in sources:
                    path = source.get("path", "")
                    parsed = urlsplit(path)
                    self.assertTrue(path)
                    self.assertTrue(source.get("lines"))
                    self.assertFalse(parsed.scheme or parsed.netloc)
                    self.assertFalse(parsed.path.startswith("/"))
                    target = (REPOSITORY_ROOT / unquote(parsed.path)).resolve()
                    self.assertTrue(target.is_relative_to(REPOSITORY_ROOT))
                    self.assertTrue(target.is_file(), path)
        self.assertEqual(unsourced, [])

    def test_each_fact_renders_a_visible_status_and_working_repository_links(self):
        for fact in self.data["facts"]:
            with self.subTest(fact=fact["id"]):
                parser = FactParser()
                parser.feed(render_site.render_facts([fact]))
                parser.close()

                self.assertEqual(len(parser.statuses), 1)
                self.assertEqual(
                    parser.statuses[0].get("data-status"), fact["status"]
                )
                self.assertIn(
                    render_site.FACT_STATUS_LABELS[fact["status"]],
                    "".join(parser.status_text),
                )
                self.assertEqual(
                    len(parser.repository_links), len(fact["source"])
                )
                for link, source in zip(
                    parser.repository_links, fact["source"], strict=True
                ):
                    href = link.get("href", "")
                    parsed = urlsplit(href)
                    self.assertFalse(parsed.scheme or parsed.netloc)
                    self.assertFalse(parsed.path.startswith("/"))
                    target = (render_site.PAGE_PATH.parent / unquote(parsed.path)).resolve()
                    expected = (REPOSITORY_ROOT / source["path"]).resolve()
                    self.assertEqual(target, expected)
                    self.assertTrue(target.is_file(), href)


if __name__ == "__main__":
    unittest.main()
