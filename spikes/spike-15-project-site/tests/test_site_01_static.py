import importlib.util
from pathlib import Path

TEST_FILE = Path(__file__).with_name("test_site_01-视觉-token-和品牌基线.py")
SPEC = importlib.util.spec_from_file_location("spike_15_site_01_static", TEST_FILE)
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)

BrandBaselineStaticTest = MODULE.BrandBaselineStaticTest
