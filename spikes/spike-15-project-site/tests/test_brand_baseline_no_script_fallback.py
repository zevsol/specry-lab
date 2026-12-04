import copy
import json
import sys
import unittest
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

SPIKE_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_ROOT))

import render_site


class NoScriptPageParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.text_parts = []
        self.ids = []
        self.groups = []
        self.controls = []
        self.states = []
        self.fallback_links = []
        self.fallback_text_parts = []
        self._in_noscript = False
        self._current_fallback_link = None

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        if attributes.get("id"):
            self.ids.append(attributes["id"])
        if "data-token-group" in attributes:
            self.groups.append(attributes)
        if "data-token-controls" in attributes:
            self.controls.append(attributes)
        if "data-token-state" in attributes:
            self.states.append(attributes)
        if tag == "noscript":
            self._in_noscript = True
        elif tag == "a" and self._in_noscript:
            self._current_fallback_link = {
                "href": attributes.get("href", ""),
                "text_parts": [],
            }
            self.fallback_links.append(self._current_fallback_link)

    def handle_endtag(self, tag):
        if tag == "a":
            self._current_fallback_link = None
        elif tag == "noscript":
            self._in_noscript = False

    def handle_data(self, data):
        self.text_parts.append(data)
        if self._in_noscript:
            self.fallback_text_parts.append(data)
        if self._current_fallback_link is not None:
            self._current_fallback_link["text_parts"].append(data)

    @property
    def text(self):
        return "".join(self.text_parts)

    @property
    def fallback_text(self):
        return "".join(self.fallback_text_parts)


class BrandBaselineNoScriptFallbackTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(render_site.DATA_PATH.read_text(encoding="utf-8"))

    def parse(self, html):
        parser = NoScriptPageParser()
        parser.feed(html)
        parser.close()
        return parser

    def test_committed_page_contains_core_content_before_script_execution(self):
        parser = self.parse(render_site.PAGE_PATH.read_text(encoding="utf-8"))

        for fact in self.data["facts"]:
            self.assertIn(fact["statement"], parser.text)
        for _, key in render_site.TOKEN_GROUPS:
            for token in self.data["visual_tokens"][key]:
                for field in ("name", "value", "role"):
                    self.assertIn(token[field], parser.text)
        for principle in self.data["brand_baseline"]["principles"]:
            self.assertIn(principle, parser.text)
        for source_path in render_site.collect_sources(self.data):
            self.assertIn(source_path, parser.text)

        self.assertTrue(parser.groups)
        for group in parser.groups:
            self.assertIn("open", group)
            self.assertNotIn("hidden", group)
        self.assertEqual(len(parser.controls), 1)
        self.assertIn("hidden", parser.controls[0])

    def test_noscript_fallback_has_working_native_content_links(self):
        parser = self.parse(render_site.render_page(self.data))
        links = parser.fallback_links
        hrefs = {link["href"] for link in links}

        self.assertTrue(
            {
                "#facts-title",
                "#brand-title",
                "#sources",
                "assets/data/01-视觉-token-和品牌基线.json",
            }.issubset(hrefs)
        )
        for link in links:
            with self.subTest(href=link["href"]):
                self.assertTrue("".join(link["text_parts"]).strip())
                parsed = urlsplit(link["href"])
                self.assertFalse(parsed.scheme or parsed.netloc)
                if parsed.fragment and not parsed.path:
                    self.assertIn(unquote(parsed.fragment), parser.ids)
                else:
                    self.assertTrue((render_site.SITE_ROOT / parsed.path).is_file())
        self.assertIn("核心内容不需要脚本", parser.fallback_text)

    def test_empty_data_fallback_does_not_claim_token_groups_exist(self):
        empty_data = copy.deepcopy(self.data)
        for _, key in render_site.TOKEN_GROUPS:
            empty_data["visual_tokens"][key] = []

        parser = self.parse(render_site.render_page(empty_data))

        self.assertEqual(parser.groups, [])
        self.assertEqual(len(parser.states), 1)
        self.assertEqual(parser.states[0].get("data-state"), "empty")
        self.assertNotIn("hidden", parser.states[0])
        self.assertIn("暂无可显示的视觉 token", parser.text)
        self.assertIn("当前没有可显示的 token", parser.fallback_text)
        self.assertIn("核心内容不需要脚本", parser.fallback_text)
        self.assertNotIn("全部 token 默认展开", parser.fallback_text)
        for principle in empty_data["brand_baseline"]["principles"]:
            self.assertIn(principle, parser.text)
        self.assertIn(
            "assets/data/01-视觉-token-和品牌基线.json",
            {link["href"] for link in parser.fallback_links},
        )


if __name__ == "__main__":
    unittest.main()
