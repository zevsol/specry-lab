import copy
import json
import sys
import unittest
from html.parser import HTMLParser
from pathlib import Path

SPIKE_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_ROOT))

import render_site


class StateParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.states = []
        self.messages = []
        self.retries = []
        self.recoveries = []
        self.filters = []
        self.clear_buttons = []
        self.controls = []
        self.groups = []
        self.noscript_parts = []
        self._in_noscript = False

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        if "data-token-state" in attributes:
            self.states.append(attributes)
        if "data-token-state-message" in attributes:
            self.messages.append(attributes)
        if "data-token-retry" in attributes:
            self.retries.append(attributes)
        if "data-empty-recovery" in attributes:
            self.recoveries.append(attributes)
        if "data-token-filter" in attributes:
            self.filters.append(attributes)
        if "data-clear-filter" in attributes:
            self.clear_buttons.append(attributes)
        if "data-token-controls" in attributes:
            self.controls.append(attributes)
        if "data-token-group" in attributes:
            self.groups.append(attributes)
        if tag == "noscript":
            self._in_noscript = True

    def handle_endtag(self, tag):
        if tag == "noscript":
            self._in_noscript = False

    def handle_data(self, data):
        if self._in_noscript:
            self.noscript_parts.append(data)


class BrandBaselineStateTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(render_site.DATA_PATH.read_text(encoding="utf-8"))

    def parse(self, html):
        parser = StateParser()
        parser.feed(html)
        return parser

    def test_enhancement_state_and_recovery_controls_have_safe_defaults(self):
        parser = self.parse(render_site.render_page(self.data))

        self.assertEqual(len(parser.states), 1)
        self.assertEqual(parser.states[0].get("data-state"), "ready")
        self.assertIn("hidden", parser.states[0])
        self.assertEqual(len(parser.messages), 1)
        self.assertEqual(parser.messages[0].get("role"), "status")
        self.assertEqual(parser.messages[0].get("aria-live"), "polite")
        self.assertEqual(len(parser.retries), 1)
        self.assertIn("hidden", parser.retries[0])
        self.assertEqual(len(parser.recoveries), 1)
        self.assertIn("hidden", parser.recoveries[0])
        self.assertEqual(len(parser.filters), 1)
        self.assertEqual(parser.filters[0].get("type"), "search")
        self.assertEqual(len(parser.clear_buttons), 1)
        self.assertIn("disabled", parser.clear_buttons[0])

    def test_empty_data_is_static_readable_and_has_a_recovery_link(self):
        empty_data = copy.deepcopy(self.data)
        for _, key in render_site.TOKEN_GROUPS:
            empty_data["visual_tokens"][key] = []

        html = render_site.render_page(empty_data)
        parser = self.parse(html)

        self.assertEqual(len(parser.states), 1)
        self.assertEqual(parser.states[0].get("data-state"), "empty")
        self.assertNotIn("hidden", parser.states[0])
        self.assertIn("暂无可显示的视觉 token", html)
        self.assertIn("本地内容数据", html)
        self.assertEqual(len(parser.recoveries), 1)
        self.assertNotIn("hidden", parser.recoveries[0])
        self.assertEqual(parser.recoveries[0].get("href"), "#brand-title")
        self.assertIn("hidden", parser.retries[0])
        self.assertIn("hidden", parser.controls[0])
        self.assertEqual(parser.groups, [])

    def test_no_javascript_note_explains_all_dynamic_states(self):
        parser = self.parse(render_site.render_page(self.data))
        fallback = "".join(parser.noscript_parts)

        self.assertIn("无 JavaScript", fallback)
        self.assertIn("空数据", fallback)
        self.assertIn("无匹配", fallback)
        self.assertIn("运行错误", fallback)
        self.assertIn("重试", fallback)
        self.assertIn("本地内容数据", fallback)
        self.assertIn("核心内容不需要脚本", fallback)


if __name__ == "__main__":
    unittest.main()
