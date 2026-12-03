import sys
import tempfile
import unittest
from pathlib import Path, PurePosixPath


sys.path.insert(0, str(Path(__file__).parents[1]))

from path_linter import Diagnostic, RuleResult, scan


def snapshot_tree(root):
    return [
        (
            path.relative_to(root).as_posix(),
            path.is_dir(),
            None if path.is_dir() else path.read_bytes(),
        )
        for path in sorted(root.rglob("*"), key=lambda path: path.as_posix())
    ]


def selected_paths_rule(path):
    if path.name in {"alpha.txt", "beta.txt", "nested"}:
        yield RuleResult("TEST002", "synthetic second rule")
        yield RuleResult("TEST001", "synthetic first rule")


def reversed_selected_paths_rule(path):
    yield from reversed(tuple(selected_paths_rule(path)))


class ScannerTests(unittest.TestCase):
    def test_diagnostics_are_explainable_relative_and_deterministic(self):
        with tempfile.TemporaryDirectory() as first_root, tempfile.TemporaryDirectory() as second_root:
            first = Path(first_root)
            second = Path(second_root)
            for root, names in (
                (first, ("z/alpha.txt", "a/beta.txt", "a/nested")),
                (second, ("a/nested", "a/beta.txt", "z/alpha.txt")),
            ):
                for name in names:
                    path = root / PurePosixPath(name)
                    if path.suffix:
                        path.parent.mkdir(parents=True, exist_ok=True)
                        path.write_text(name, encoding="utf-8")
                    else:
                        path.mkdir(parents=True)

            expected = [
                Diagnostic("TEST001", "a/beta.txt", "synthetic first rule"),
                Diagnostic("TEST002", "a/beta.txt", "synthetic second rule"),
                Diagnostic("TEST001", "a/nested", "synthetic first rule"),
                Diagnostic("TEST002", "a/nested", "synthetic second rule"),
                Diagnostic("TEST001", "z/alpha.txt", "synthetic first rule"),
                Diagnostic("TEST002", "z/alpha.txt", "synthetic second rule"),
            ]
            self.assertEqual(scan(first, [selected_paths_rule]), expected)
            self.assertEqual(scan(second, [reversed_selected_paths_rule]), expected)
            self.assertEqual(scan(first, [selected_paths_rule]), expected)

    def test_scan_does_not_change_fixture_tree(self):
        with tempfile.TemporaryDirectory() as temporary_root:
            root = Path(temporary_root)
            (root / "empty").mkdir()
            (root / "capabilities" / "ja").mkdir(parents=True)
            (root / "capabilities" / "ja" / "認証.txt").write_text(
                "合成データ\n", encoding="utf-8"
            )
            (root / "capabilities" / "en").mkdir()
            (root / "capabilities" / "en" / "authentication.txt").write_bytes(
                b"synthetic\x00data\n"
            )
            before = snapshot_tree(root)

            diagnostics = scan(root, [selected_paths_rule])

            self.assertEqual(snapshot_tree(root), before)
            self.assertEqual(diagnostics, [])

    def test_empty_tree_has_no_diagnostics(self):
        with tempfile.TemporaryDirectory() as temporary_root:
            self.assertEqual(scan(Path(temporary_root), [selected_paths_rule]), [])


if __name__ == "__main__":
    unittest.main()
