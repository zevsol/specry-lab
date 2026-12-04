import subprocess
import sys
import unittest
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path

SPIKE_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_ROOT))

import render_site

SCRIPT_PATH = SPIKE_ROOT / "site" / "assets" / "js" / "brand-interactions.js"
JAVASCRIPT_TEST_PATH = SPIKE_ROOT / "tests" / "brand-interactions.test.cjs"


class InteractionParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.tags = Counter()
        self.details = []
        self.forms = []
        self.scripts = []
        self.buttons = []
        self.outputs = []
        self.rows = []
        self.group_filters = []
        self.group_options = []
        self.noscript_parts = []
        self._in_noscript = False

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        self.tags[tag] += 1
        if tag == "details" and "data-token-group" in attributes:
            self.details.append(attributes)
        elif tag == "form" and "data-token-controls" in attributes:
            self.forms.append(attributes)
        elif tag == "script":
            self.scripts.append(attributes)
        elif tag == "button":
            self.buttons.append(attributes)
        elif tag == "output" and "data-token-status" in attributes:
            self.outputs.append(attributes)
        elif tag == "tr" and "data-token-row" in attributes:
            self.rows.append(attributes)
        elif tag == "select" and "data-token-group-filter" in attributes:
            self.group_filters.append(attributes)
        elif tag == "option":
            self.group_options.append(attributes)
        elif tag == "noscript":
            self._in_noscript = True

    def handle_endtag(self, tag):
        if tag == "noscript":
            self._in_noscript = False

    def handle_data(self, data):
        if self._in_noscript:
            self.noscript_parts.append(data)


class BrandBaselineInteractionTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.html = render_site.PAGE_PATH.read_text(encoding="utf-8")
        cls.parser = InteractionParser()
        cls.parser.feed(cls.html)

    def test_native_groups_are_open_and_navigable_without_javascript(self):
        self.assertEqual(
            [attributes["data-label"] for attributes in self.parser.details],
            [label for label, _ in render_site.TOKEN_GROUPS],
        )
        self.assertEqual(self.parser.tags["summary"], len(render_site.TOKEN_GROUPS))
        for label, key in render_site.TOKEN_GROUPS:
            self.assertIn(f'<a href="#tokens-{key}">{label}</a>', self.html)
            self.assertIn(f'<summary><h3 id="tokens-{key}">{label}</h3></summary>', self.html)
        for attributes in self.parser.details:
            self.assertIn("open", attributes)
            self.assertTrue(attributes.get("aria-labelledby"))

        fallback = "".join(self.parser.noscript_parts)
        self.assertIn("无 JavaScript", fallback)
        self.assertIn("全部 token 默认展开", fallback)
        self.assertIn("核心内容不需要脚本", fallback)

    def test_enhancement_controls_are_optional_and_expose_visible_state(self):
        self.assertEqual(len(self.parser.forms), 1)
        self.assertIn("hidden", self.parser.forms[0])
        self.assertTrue(self.parser.forms[0].get("aria-label"))
        self.assertEqual(len(self.parser.buttons), 4)
        self.assertTrue(
            all(button.get("type") == "button" for button in self.parser.buttons)
        )
        self.assertEqual(len(self.parser.outputs), 1)
        self.assertEqual(self.parser.outputs[0].get("role"), "status")
        self.assertEqual(self.parser.outputs[0].get("aria-live"), "polite")

        site_css = (render_site.SITE_ROOT / "assets" / "css" / "site.css").read_text(
            encoding="utf-8"
        )
        self.assertIn(".token-controls[hidden]", site_css)
        self.assertIn(".token-group summary::after", site_css)
        self.assertIn(".token-group[open] summary::after", site_css)
        self.assertIn("summary:focus-visible", site_css)
        self.assertIn("button:focus-visible", site_css)

    def test_local_index_fields_and_group_options_cover_every_token(self):
        group_keys = [key for _, key in render_site.TOKEN_GROUPS]
        self.assertEqual(len(self.parser.rows), 20)
        self.assertEqual(
            {row.get("data-group-key") for row in self.parser.rows},
            set(group_keys),
        )
        for row in self.parser.rows:
            self.assertTrue(row.get("data-search"))

        self.assertEqual(len(self.parser.group_filters), 1)
        self.assertEqual(self.parser.group_filters[0].get("id"), "token-group-filter")
        self.assertIn(
            '<label for="token-group-filter">Token 分组</label>',
            self.html,
        )
        self.assertEqual(
            [option.get("value") for option in self.parser.group_options],
            ["", *group_keys],
        )

    def test_script_is_local_deferred_and_dependency_free(self):
        self.assertEqual(len(self.parser.scripts), 1)
        script = self.parser.scripts[0]
        self.assertEqual(script.get("src"), "assets/js/brand-interactions.js")
        self.assertIn("defer", script)
        self.assertFalse(script["src"].startswith("/"))
        self.assertTrue(SCRIPT_PATH.is_file())

        javascript = SCRIPT_PATH.read_text(encoding="utf-8")
        for forbidden in ("fetch(", "XMLHttpRequest", "import(", "eval("):
            self.assertNotIn(forbidden, javascript)

    def test_javascript_unit_suite(self):
        completed = subprocess.run(
            ["node", "--test", str(JAVASCRIPT_TEST_PATH)],
            cwd=SPIKE_ROOT,
            capture_output=True,
            text=True,
            timeout=30,
            check=False,
        )
        self.assertEqual(
            completed.returncode,
            0,
            msg=f"STDOUT:\n{completed.stdout}\nSTDERR:\n{completed.stderr}",
        )
        self.assertIn("pass 14", completed.stdout)
        self.assertIn("fail 0", completed.stdout)


if __name__ == "__main__":
    unittest.main()
