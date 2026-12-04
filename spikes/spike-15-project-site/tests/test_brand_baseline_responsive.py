import re
import unittest
from pathlib import Path

SPIKE_ROOT = Path(__file__).resolve().parents[1]
REPOSITORY_ROOT = SPIKE_ROOT.parents[1]
SITE_CSS_PATH = SPIKE_ROOT / "site" / "assets" / "css" / "site.css"
BROWSER_HARNESS_PATH = SPIKE_ROOT / "tests" / "browser_responsive_harness.html"
CHECKLIST_PATH = (
    REPOSITORY_ROOT
    / "docs"
    / "research"
    / "spike-15-project-site"
    / "findings"
    / "01-视觉-token-和品牌基线-responsive.md"
)


class BrandBaselineResponsiveTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.css = SITE_CSS_PATH.read_text(encoding="utf-8")

    def css_rule(self, selector):
        match = re.search(rf"{re.escape(selector)}\s*\{{([^}}]+)\}}", self.css)
        self.assertIsNotNone(match, selector)
        return match.group(1)

    def test_narrow_and_wide_media_queries_are_present(self):
        self.assertIn("@media (max-width: 47.99rem)", self.css)
        self.assertIn("@media (min-width: 64rem)", self.css)

    def test_long_sources_wrap_and_tables_contain_their_own_overflow(self):
        self.assertNotIn("white-space: nowrap", self.css)
        self.assertIn("overflow-wrap: anywhere", self.css_rule(".source-lines"))

        table_scroll = self.css_rule(".table-scroll")
        self.assertIn("max-width: 100%", table_scroll)
        self.assertIn("overflow-x: auto", table_scroll)

        shell = self.css_rule(".shell")
        self.assertIn("width: min(calc(100% - 2rem), var(--content-max-width))", shell)

    def test_reduced_motion_disables_non_essential_motion(self):
        self.assertIn("scroll-behavior: smooth", self.css)
        self.assertIn("@media (prefers-reduced-motion: reduce)", self.css)
        self.assertIn("--duration-normal: var(--duration-reduced)", self.css)
        self.assertIn("scroll-behavior: auto !important", self.css)
        self.assertIn("animation-duration: var(--duration-reduced) !important", self.css)
        self.assertIn("transition-duration: var(--duration-reduced) !important", self.css)

    def test_browser_harness_measures_two_viewports(self):
        harness = BROWSER_HARNESS_PATH.read_text(encoding="utf-8")
        self.assertIn('data-width="320"', harness)
        self.assertIn('data-width="1440"', harness)
        self.assertIn("root.scrollWidth <= root.clientWidth", harness)
        self.assertIn('matchMedia("(prefers-reduced-motion: reduce)")', harness)

    def test_research_checklist_records_both_viewports_and_evidence_boundaries(self):
        checklist = CHECKLIST_PATH.read_text(encoding="utf-8")
        self.assertIn("320 × 800", checklist)
        self.assertIn("1440 × 900", checklist)
        self.assertIn("## 观察结果", checklist)
        self.assertIn("## 限制", checklist)
        self.assertIn("## 未验证假设", checklist)


if __name__ == "__main__":
    unittest.main()
