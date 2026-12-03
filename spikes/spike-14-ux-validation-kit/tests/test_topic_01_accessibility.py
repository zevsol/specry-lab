from collections import Counter
from html.parser import HTMLParser
from pathlib import Path
import re
import unittest

PROTOTYPE_PATH = (
    Path(__file__).resolve().parents[1] / "prototypes" / "topic-01.html"
)


class AccessibilityInventoryParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.elements = []
        self.id_counts = Counter()
        self.by_id = {}
        self.field_notes = []
        self.live_regions = []
        self._open_note = None

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        self.elements.append((tag, attributes))
        element_id = attributes.get("id")
        if element_id:
            self.id_counts[element_id] += 1
            self.by_id[element_id] = (tag, attributes)
        if "field-note" in attributes.get("class", "").split():
            self._open_note = {"attrs": attributes, "text": []}
            self.field_notes.append(self._open_note)
        if attributes.get("role") in {"alert", "status", "log", "timer"} or attributes.get(
            "aria-live"
        ):
            self.live_regions.append((tag, attributes))

    def handle_endtag(self, tag):
        if tag == "span" and self._open_note is not None:
            self._open_note = None

    def handle_data(self, data):
        if self._open_note is not None:
            self._open_note["text"].append(data)


def relative_luminance(color):
    if not re.fullmatch(r"#[0-9a-fA-F]{6}", color):
        raise ValueError("expected a #RRGGBB color")
    channels = [int(color[index : index + 2], 16) / 255 for index in (1, 3, 5)]
    linear = [
        channel / 12.92
        if channel <= 0.04045
        else ((channel + 0.055) / 1.055) ** 2.4
        for channel in channels
    ]
    return 0.2126 * linear[0] + 0.7152 * linear[1] + 0.0722 * linear[2]


def contrast_ratio(first, second):
    lighter, darker = sorted(
        (relative_luminance(first), relative_luminance(second)), reverse=True
    )
    return (lighter + 0.05) / (darker + 0.05)


class Topic01AccessibilityInventoryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.parser = AccessibilityInventoryParser()
        cls.parser.feed(PROTOTYPE_PATH.read_text(encoding="utf-8"))

    def element(self, element_id):
        return self.parser.by_id[element_id]

    def test_landmarks_headings_and_native_control_inventory(self):
        elements = self.parser.elements
        self.assertEqual("zh-CN", elements[0][1].get("lang"))
        for tag in ("header", "main", "nav", "footer"):
            with self.subTest(landmark=tag):
                self.assertEqual(1, sum(item[0] == tag for item in elements))
        self.assertEqual(1, sum(item[0] == "h1" for item in elements))
        self.assertTrue(all(count == 1 for count in self.parser.id_counts.values()))

        nav_attributes = next(attrs for tag, attrs in elements if tag == "nav")
        self.assertEqual("state-nav-title", nav_attributes.get("aria-labelledby"))
        for tag, attrs in elements:
            if tag == "section":
                with self.subTest(section=attrs.get("id") or attrs.get("class")):
                    self.assertIn(attrs.get("aria-labelledby"), self.parser.by_id)
            if tag == "button":
                with self.subTest(button=attrs.get("data-action") or attrs.get("data-enter-state")):
                    self.assertEqual("button", attrs.get("type"))

        self.assertEqual(
            "当前内存草稿的合成 YAML 文本预览",
            self.element("yaml-output")[1].get("aria-label"),
        )

    def test_form_label_description_and_error_association_inventory(self):
        labels = [attrs.get("for") for tag, attrs in self.parser.elements if tag == "label"]
        self.assertEqual({"idea-id", "idea-statement"}, set(labels))
        self.assertEqual(2, len(self.parser.field_notes))
        for note in self.parser.field_notes:
            self.assertTrue("".join(note["text"]).strip())

        expected_tags = {"idea-id": "input", "idea-statement": "textarea"}
        for field_id, expected_tag in expected_tags.items():
            with self.subTest(field=field_id):
                tag, attrs = self.element(field_id)
                self.assertEqual(expected_tag, tag)
                self.assertIn(field_id, labels)
                self.assertNotIn("aria-describedby", attrs)
                self.assertNotIn("aria-invalid", attrs)

    def test_live_region_inventory_covers_only_diagnostic_alert(self):
        diagnostic_tag, diagnostic_attrs = self.element("diagnostic")
        self.assertEqual("div", diagnostic_tag)
        self.assertEqual("alert", diagnostic_attrs.get("role"))
        self.assertIn("hidden", diagnostic_attrs)
        self.assertEqual(["diagnostic"], [attrs.get("id") for _, attrs in self.parser.live_regions])

        for element_id in ("state-position", "state-title", "state-description", "yaml-output"):
            with self.subTest(dynamic_element=element_id):
                _, attrs = self.element(element_id)
                self.assertNotIn("aria-live", attrs)
                self.assertNotIn(attrs.get("role"), {"alert", "status", "log", "timer"})


class Topic01ContrastTests(unittest.TestCase):
    def test_relative_luminance_reference_and_invalid_values(self):
        self.assertAlmostEqual(21.0, contrast_ratio("#000000", "#ffffff"))
        self.assertEqual(1.0, contrast_ratio("#17202a", "#17202a"))
        self.assertAlmostEqual(
            contrast_ratio("#174a73", "#ffffff"),
            contrast_ratio("#ffffff", "#174a73"),
        )
        for invalid in ("17202a", "#123", "#gg0000"):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                relative_luminance(invalid)

    def test_declared_color_pairs_meet_selected_wcag_thresholds(self):
        cases = [
            ("正文/页面", "#17202a", "#f4f6f8", 4.5, 15.185935),
            ("正文/白色卡片", "#17202a", "#ffffff", 4.5, 16.451622),
            ("次要文字/页面", "#425466", "#f4f6f8", 4.5, 7.201698),
            ("次要文字/白色卡片", "#425466", "#ffffff", 4.5, 7.801931),
            ("边界说明文字/浅黄底", "#17202a", "#fff7e8", 4.5, 15.450067),
            ("主按钮及次按钮文字/各自底色", "#ffffff", "#174a73", 4.5, 9.277649),
            ("诊断正文/浅红底", "#17202a", "#fff0f0", 4.5, 14.864659),
            ("诊断标题/浅红底", "#7d1c1c", "#fff0f0", 4.5, 9.233840),
            ("只读字段文字/灰底", "#344452", "#edf1f4", 4.5, 8.826727),
            ("YAML 文字/深底", "#f4f6f8", "#17202a", 4.5, 15.185935),
            ("焦点与当前步骤轮廓/白底", "#9a5b00", "#ffffff", 3.0, 5.425741),
            ("输入框边框/白底", "#5c6b78", "#ffffff", 3.0, 5.483954),
            ("诊断边框/浅红底", "#a62525", "#fff0f0", 3.0, 6.514241),
        ]
        for name, foreground, background, threshold, expected in cases:
            with self.subTest(pair=name):
                actual = contrast_ratio(foreground, background)
                self.assertAlmostEqual(expected, actual, delta=0.000001)
                self.assertGreaterEqual(actual, threshold)


if __name__ == "__main__":
    unittest.main()
