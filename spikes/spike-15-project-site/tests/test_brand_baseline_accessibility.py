import json
import re
import sys
import unittest
from html.parser import HTMLParser
from pathlib import Path

SPIKE_ROOT = Path(__file__).resolve().parents[1]
REPOSITORY_ROOT = SPIKE_ROOT.parents[1]
sys.path.insert(0, str(SPIKE_ROOT))

import render_site

RESEARCH_PATH = (
    REPOSITORY_ROOT
    / "docs"
    / "research"
    / "spike-15-project-site"
    / "findings"
    / "01-视觉-token-和品牌基线-accessibility.md"
)
BROWSER_TEST_PATH = SPIKE_ROOT / "tests" / "browser_accessibility.test.cjs"


class AccessibilityParser(HTMLParser):
    VOID_ELEMENTS = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "param", "source", "track", "wbr"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.nodes = []
        self.stack = []
        self.ids = []

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        node = {"tag": tag, "attributes": attributes, "text": [], "children": []}
        self.nodes.append(node)
        if "id" in attributes:
            self.ids.append(attributes["id"])
        if self.stack:
            self.stack[-1]["children"].append(node)
        if tag not in self.VOID_ELEMENTS:
            self.stack.append(node)

    def handle_endtag(self, tag):
        for index in range(len(self.stack) - 1, -1, -1):
            if self.stack[index]["tag"] == tag:
                del self.stack[index:]
                break

    def handle_data(self, data):
        for node in self.stack:
            node["text"].append(data)


def node_text(node):
    return " ".join("".join(node["text"]).split())


def descendants(node):
    for child in node["children"]:
        yield child
        yield from descendants(child)


def relative_luminance(color):
    if not re.fullmatch(r"#[0-9A-Fa-f]{6}", color):
        raise ValueError(f"expected a six-digit hex color: {color!r}")
    channels = [int(color[index:index + 2], 16) / 255 for index in (1, 3, 5)]
    linear = [
        channel / 12.92
        if channel <= 0.04045
        else ((channel + 0.055) / 1.055) ** 2.4
        for channel in channels
    ]
    return sum(channel * weight for channel, weight in zip(linear, (0.2126, 0.7152, 0.0722)))


def contrast_ratio(foreground, background):
    lighter, darker = sorted(
        (relative_luminance(foreground), relative_luminance(background)),
        reverse=True,
    )
    return (lighter + 0.05) / (darker + 0.05)


class BrandBaselineAccessibilityTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(render_site.DATA_PATH.read_text(encoding="utf-8"))
        cls.html = render_site.PAGE_PATH.read_text(encoding="utf-8")
        cls.css = (render_site.SITE_ROOT / "assets" / "css" / "site.css").read_text(encoding="utf-8")
        cls.parser = AccessibilityParser()
        cls.parser.feed(cls.html)

    def nodes(self, tag):
        return [node for node in self.parser.nodes if node["tag"] == tag]

    def one(self, tag, predicate=lambda node: True):
        matches = [node for node in self.nodes(tag) if predicate(node)]
        self.assertEqual(len(matches), 1, (tag, len(matches)))
        return matches[0]

    def test_skip_link_and_main_focus_target_precede_repeated_navigation(self):
        skip = self.one("a", lambda node: "skip-link" in node["attributes"].get("class", "").split())
        main = self.one("main")
        header = self.one("header")
        self.assertEqual(skip["attributes"].get("href"), "#main-content")
        self.assertEqual(node_text(skip), "跳到主要内容")
        self.assertEqual(main["attributes"].get("id"), "main-content")
        self.assertEqual(main["attributes"].get("tabindex"), "-1")
        self.assertLess(self.parser.nodes.index(skip), self.parser.nodes.index(header))
        self.assertLess(self.parser.nodes.index(header), self.parser.nodes.index(main))
        self.assertIn(".skip-link:focus", self.css)
        self.assertIn("#main-content:focus-visible", self.css)

    def test_interactive_elements_have_static_accessible_name_sources(self):
        for node in [*self.nodes("a"), *self.nodes("button")]:
            with self.subTest(tag=node["tag"], attributes=node["attributes"]):
                self.assertTrue(node_text(node) or node["attributes"].get("aria-label", "").strip())

        labels = {node["attributes"].get("for"): node for node in self.nodes("label")}
        for control in [*self.nodes("input"), *self.nodes("select")]:
            with self.subTest(control=control["attributes"]):
                label = labels.get(control["attributes"].get("id"))
                self.assertIsNotNone(label)
                self.assertTrue(node_text(label))

        self.assertTrue(self.one("nav")["attributes"].get("aria-label"))
        self.assertTrue(self.one("form")["attributes"].get("aria-label"))
        for summary in self.nodes("summary"):
            self.assertTrue(node_text(summary))

    def test_landmarks_headings_sections_and_tables_have_semantic_structure(self):
        self.assertEqual(self.one("html")["attributes"].get("lang"), "zh-CN")
        self.assertEqual(len(self.nodes("h1")), 1)
        self.assertEqual(len(self.nodes("main")), 1)
        self.assertEqual(len(self.nodes("header")), 1)
        self.assertEqual(len(self.nodes("footer")), 1)
        self.assertEqual(len(self.parser.ids), len(set(self.parser.ids)))

        headings = [node for node in self.parser.nodes if re.fullmatch(r"h[1-6]", node["tag"])]
        previous_level = 1
        for heading in headings:
            level = int(heading["tag"][1])
            self.assertLessEqual(level, previous_level + 1, node_text(heading))
            self.assertTrue(node_text(heading))
            previous_level = level

        ids = set(self.parser.ids)
        for section in self.nodes("section"):
            label_id = section["attributes"].get("aria-labelledby")
            self.assertIn(label_id, ids)

        for details in self.nodes("details"):
            self.assertTrue(any(child["tag"] == "summary" for child in details["children"]))
        for table in self.nodes("table"):
            headers = [node for node in descendants(table) if node["tag"] == "th"]
            self.assertTrue(headers)
            self.assertTrue(all(node["attributes"].get("scope") in {"col", "row"} for node in headers))

    def test_focus_styles_are_explicit_and_tab_order_has_no_positive_indices(self):
        for selector in ("a:focus-visible", "button:focus-visible", "input:focus-visible", "select:focus-visible", "summary:focus-visible"):
            self.assertIn(selector, self.css)
        self.assertIn("outline: calc(var(--border-width-default) * 3) solid var(--color-focus-visible)", self.css)
        self.assertIn("outline-offset: var(--space-unit)", self.css)
        self.assertNotRegex(self.css, r"outline\s*:\s*(?:none|0)(?:\s|;|})")
        for node in self.parser.nodes:
            tabindex = node["attributes"].get("tabindex")
            if tabindex is not None:
                self.assertLessEqual(int(tabindex), 0)

    def test_contrast_algorithm_handles_known_and_invalid_values(self):
        self.assertAlmostEqual(contrast_ratio("#000000", "#FFFFFF"), 21.0)
        self.assertAlmostEqual(contrast_ratio("#172033", "#172033"), 1.0)
        self.assertAlmostEqual(
            contrast_ratio("#172033", "#F5F7FB"),
            contrast_ratio("#F5F7FB", "#172033"),
        )
        self.assertLess(contrast_ratio("#777777", "#FFFFFF"), 4.5)
        self.assertGreaterEqual(contrast_ratio("#767676", "#FFFFFF"), 4.5)
        for invalid in ("", "#FFF", "#12345G", "rgb(0 0 0)"):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                relative_luminance(invalid)

    def test_final_text_control_and_focus_token_pairs_meet_local_thresholds(self):
        colors = {token["name"]: token["value"] for token in self.data["visual_tokens"]["color"]}
        surfaces = (colors["surface-page"], colors["surface-raised"])
        for name in ("text-primary", "text-secondary", "accent-primary"):
            for surface in surfaces:
                with self.subTest(token=name, surface=surface):
                    self.assertGreaterEqual(contrast_ratio(colors[name], surface), 4.5)
        for name in ("border-default", "focus-visible"):
            for surface in surfaces:
                with self.subTest(token=name, surface=surface):
                    self.assertGreaterEqual(contrast_ratio(colors[name], surface), 3.0)

    def test_research_and_browser_checks_record_the_acceptance_boundary(self):
        research = RESEARCH_PATH.read_text(encoding="utf-8")
        for text in ("## 观察结果", "## 可逐步执行的键盘检查", "## 限制", "## 未验证假设"):
            self.assertIn(text, research)
        for key in ("Tab", "Shift+Tab", "Enter", "Space", "预期"):
            self.assertIn(key, research)
        self.assertIn("未做屏幕阅读器实测", research)
        browser_test = BROWSER_TEST_PATH.read_text(encoding="utf-8")
        self.assertIn("Input.dispatchKeyEvent", browser_test)
        self.assertIn("Accessibility.getFullAXTree", browser_test)


if __name__ == "__main__":
    unittest.main()
