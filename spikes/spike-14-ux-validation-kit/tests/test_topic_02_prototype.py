from dataclasses import asdict, replace
from html.parser import HTMLParser
import json
from pathlib import Path
import shutil
import subprocess
import sys
import unittest

SPIKE_DIR = Path(__file__).resolve().parents[1]
PROTOTYPE_PATH = SPIKE_DIR / "prototypes" / "topic-02.html"
EXPECTED_STATES = {"entry", "selecting", "valid", "invalid", "slice"}
sys.path.insert(0, str(SPIKE_DIR / "src"))

from 查看既有_yaml_的入口 import load_project


class PrototypeHTMLParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.buttons = []
        self.external_references = []
        self.model_source = ""
        self.csp = ""
        self.text_parts = []
        self._open_button = None
        self._capture_model = False

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        if tag == "button":
            self._open_button = {"attrs": attributes, "text": []}
            self.buttons.append(self._open_button)
        if tag == "script" and attributes.get("id") == "state-model":
            self._capture_model = True
        if tag in {"script", "img", "iframe", "audio", "video"} and attributes.get("src"):
            self.external_references.append(attributes["src"])
        if tag == "link" and attributes.get("href"):
            self.external_references.append(attributes["href"])
        if (
            tag == "meta"
            and attributes.get("http-equiv", "").lower() == "content-security-policy"
        ):
            self.csp = attributes.get("content", "")

    def handle_endtag(self, tag):
        if tag == "button":
            self._open_button = None
        if tag == "script" and self._capture_model:
            self._capture_model = False

    def handle_data(self, data):
        self.text_parts.append(data)
        if self._open_button is not None:
            self._open_button["text"].append(data)
        if self._capture_model:
            self.model_source += data


class Topic02PrototypeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.html = PROTOTYPE_PATH.read_text(encoding="utf-8")
        cls.parser = PrototypeHTMLParser()
        cls.parser.feed(cls.html)
        cls.node = shutil.which("node")

    def run_model(self, body):
        if self.node is None:
            self.fail("本地 Node.js 运行时不可用，无法执行内联状态模型测试")
        script = self.parser.model_source + "\n(function () {\n" + body + "\n})();"
        result = subprocess.run(
            [self.node, "-e", script],
            check=False,
            capture_output=True,
            text=True,
            timeout=10,
        )
        self.assertEqual(0, result.returncode, result.stderr)
        return result.stdout

    def test_every_state_has_a_visible_direct_entry_and_action(self):
        direct_entries = {}
        for button in self.parser.buttons:
            state = button["attrs"].get("data-enter-state")
            if state:
                direct_entries[state] = button

        self.assertEqual(EXPECTED_STATES, set(direct_entries))
        for state, button in direct_entries.items():
            with self.subTest(state=state, entry="direct"):
                self.assertNotIn("hidden", button["attrs"])
                self.assertIn("进入：", "".join(button["text"]))

        for state in EXPECTED_STATES:
            actions = [
                button
                for button in self.parser.buttons
                if state in button["attrs"].get("data-states", "").split()
            ]
            with self.subTest(state=state, entry="action"):
                self.assertTrue(actions)
                self.assertTrue(
                    all("".join(button["text"]).strip() for button in actions)
                )

    def test_embedded_snapshots_match_fixtures_and_python_diagnostics(self):
        output = self.run_model(
            """
            const api = globalThis.Topic02Model;
            console.log(JSON.stringify({
              valid: api.enterState(api.createModel(), "valid"),
              invalid: api.enterState(api.createModel(), "invalid")
            }));
            """
        )
        result = json.loads(output)
        for kind in ("valid", "invalid"):
            fixture_path = (
                SPIKE_DIR / "fixtures" / f"查看既有-yaml-的入口-{kind}.json"
            )
            with fixture_path.open(encoding="utf-8") as stream:
                expected_document = json.load(stream)
            loaded = load_project(fixture_path)
            relative_source = f"fixtures/{fixture_path.name}"
            expected_diagnostics = [
                asdict(replace(item, source=relative_source))
                for item in loaded.diagnostics
            ]
            with self.subTest(fixture=kind):
                self.assertEqual(expected_document, result[kind]["document"])
                self.assertEqual(relative_source, result[kind]["source"])
                self.assertEqual(expected_diagnostics, result[kind]["diagnostics"])
                self.assertEqual(kind, result[kind]["state"])

    def test_valid_slice_entry_home_and_resume_preserve_current_snapshot(self):
        output = self.run_model(
            """
            const api = globalThis.Topic02Model;
            let model = api.reduce(api.createModel(), "choose");
            const selecting = model.state;
            model = api.reduce(model, "open-valid");
            const opened = JSON.stringify(model.document);
            const openedSource = model.source;
            model = api.reduce(model, "open-slice");
            const sliceState = model.state;
            model = api.selectSlice(model, "slice.mobile-checkout");
            const selectedSliceId = model.selectedSliceId;
            model = api.reduce(model, "back-viewer");
            const backState = model.state;
            model = api.reduce(model, "home");
            const homeState = model.state;
            model = api.reduce(model, "resume");
            console.log(JSON.stringify({
              selecting,
              sliceState,
              selectedSliceId,
              backState,
              homeState,
              resumedState: model.state,
              resumedSource: model.source,
              unchanged: opened === JSON.stringify(model.document),
              openedSource
            }));
            """
        )
        result = json.loads(output)
        self.assertEqual("selecting", result["selecting"])
        self.assertEqual("slice", result["sliceState"])
        self.assertEqual("slice.mobile-checkout", result["selectedSliceId"])
        self.assertEqual("valid", result["backState"])
        self.assertEqual("entry", result["homeState"])
        self.assertEqual("valid", result["resumedState"])
        self.assertEqual(result["openedSource"], result["resumedSource"])
        self.assertTrue(result["unchanged"])

    def test_invalid_snapshot_can_return_then_be_replaced_not_repaired(self):
        output = self.run_model(
            """
            const api = globalThis.Topic02Model;
            const invalid = api.enterState(api.createModel(), "invalid");
            const originalDocument = JSON.stringify(invalid.document);
            const slice = api.reduce(invalid, "open-slice");
            const back = api.reduce(slice, "back-viewer");
            const home = api.reduce(back, "home");
            const resumed = api.reduce(home, "resume");
            const selecting = api.reduce(resumed, "choose");
            const replaced = api.reduce(selecting, "open-valid");
            console.log(JSON.stringify({
              invalid,
              sliceState: slice.state,
              backState: back.state,
              resumedState: resumed.state,
              resumedUnchanged: originalDocument === JSON.stringify(resumed.document),
              selectingState: selecting.state,
              selectingPreserved: originalDocument === JSON.stringify(selecting.document),
              replaced
            }));
            """
        )
        result = json.loads(output)
        self.assertEqual("invalid", result["invalid"]["state"])
        self.assertEqual("missing-reference", result["invalid"]["diagnostics"][0]["code"])
        self.assertEqual("slice", result["sliceState"])
        self.assertEqual("invalid", result["backState"])
        self.assertEqual("invalid", result["resumedState"])
        self.assertTrue(result["resumedUnchanged"])
        self.assertEqual("selecting", result["selectingState"])
        self.assertTrue(result["selectingPreserved"])
        self.assertEqual("valid", result["replaced"]["state"])
        self.assertEqual([], result["replaced"]["diagnostics"])
        self.assertEqual("fixtures/查看既有-yaml-的入口-valid.json", result["replaced"]["source"])
        self.assertEqual("data.cart", result["replaced"]["document"]["operations"][0]["input_ids"][0])

    def test_entry_without_snapshot_returns_to_selection(self):
        output = self.run_model(
            """
            const api = globalThis.Topic02Model;
            const selecting = api.reduce(api.createModel(), "choose");
            const entry = api.reduce(selecting, "home");
            const resumed = api.reduce(entry, "resume");
            console.log(JSON.stringify({
              selectingState: selecting.state,
              entryState: entry.state,
              resumedState: resumed.state,
              document: resumed.document,
              diagnostics: resumed.diagnostics
            }));
            """
        )
        result = json.loads(output)
        self.assertEqual("selecting", result["selectingState"])
        self.assertEqual("entry", result["entryState"])
        self.assertEqual("selecting", result["resumedState"])
        self.assertIsNone(result["document"])
        self.assertEqual([], result["diagnostics"])

    def test_unknown_state_and_malformed_return_have_deterministic_fallbacks(self):
        output = self.run_model(
            """
            const api = globalThis.Topic02Model;
            const invalid = api.enterState(api.createModel(), "invalid");
            const unknown = api.enterState(invalid, "not-a-state");
            const resumed = api.reduce(unknown, "resume");
            const slice = api.reduce(api.enterState(api.createModel(), "valid"), "open-slice");
            slice.returnState = "slice";
            const malformedReturn = api.reduce(slice, "back-viewer");
            const noDocument = api.createModel();
            noDocument.state = "slice";
            const emptyReturn = api.reduce(noDocument, "back-viewer");
            console.log(JSON.stringify({ unknown, resumed, malformedReturn, emptyReturn }));
            """
        )
        result = json.loads(output)
        self.assertEqual("entry", result["unknown"]["state"])
        self.assertEqual("invalid", result["resumed"]["state"])
        self.assertEqual("data.missing", result["resumed"]["document"]["operations"][0]["input_ids"][0])
        self.assertEqual("valid", result["malformedReturn"]["state"])
        self.assertEqual("selecting", result["emptyReturn"]["state"])

    def test_slice_selection_rejects_unknown_id_and_direct_entries_reset_snapshots(self):
        output = self.run_model(
            """
            const api = globalThis.Topic02Model;
            const slice = api.enterState(api.createModel(), "slice");
            const unknown = api.selectSlice(slice, "slice.not-defined");
            const outside = api.selectSlice(api.enterState(api.createModel(), "valid"), "slice.mobile-checkout");
            const mutated = api.enterState(api.createModel(), "valid");
            mutated.document.operations[0].input_ids[0] = "data.local-mutation";
            const reset = api.enterState(mutated, "valid");
            console.log(JSON.stringify({ unknown, outside, reset }));
            """
        )
        result = json.loads(output)
        self.assertEqual("slice.web-checkout", result["unknown"]["selectedSliceId"])
        self.assertEqual("valid", result["outside"]["state"])
        self.assertEqual("slice.web-checkout", result["outside"]["selectedSliceId"])
        self.assertEqual("data.cart", result["reset"]["document"]["operations"][0]["input_ids"][0])

    def test_page_is_self_contained_and_blocks_network_connections(self):
        self.assertEqual([], self.parser.external_references)
        self.assertIn("default-src 'none'", self.parser.csp)
        self.assertIn("connect-src 'none'", self.parser.csp)
        self.assertNotIn("fetch(", self.html)
        self.assertNotIn("XMLHttpRequest", self.html)
        self.assertNotIn("FileReader", self.html)

    def test_snapshot_recovery_and_evidence_boundaries_are_visible(self):
        visible_text = " ".join(self.parser.text_parts)
        for marker in (
            "不读取磁盘文件",
            "不解析 YAML",
            "不是原始 YAML 文本",
            "换开有效快照不代表修复原文件",
            "观察结果",
            "限制",
            "未验证假设",
            "topic-01.html",
        ):
            with self.subTest(marker=marker):
                self.assertIn(marker, visible_text)


if __name__ == "__main__":
    unittest.main()
