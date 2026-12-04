import json
from html.parser import HTMLParser
from pathlib import Path
import shutil
import subprocess
import unittest

SPIKE_DIR = Path(__file__).resolve().parents[1]
PROTOTYPE_PATH = SPIKE_DIR / "prototypes" / "topic-01.html"
EXPECTED_STATES = {"entry", "empty", "editing", "invalid", "valid", "yaml", "cancelled"}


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


class Topic01PrototypeTests(unittest.TestCase):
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

    def test_every_state_can_rejoin_continuable_main_flow(self):
        output = self.run_model(
            """
            const api = globalThis.Topic01Model;
            const recoveryActions = {
              entry: "start",
              empty: "start",
              editing: "validate",
              invalid: "repair",
              valid: "edit",
              yaml: "back-yaml",
              cancelled: "resume"
            };
            const results = {};
            for (const [state, action] of Object.entries(recoveryActions)) {
              let model = api.enterState(api.createModel(), state);
              model = api.reduce(model, action);
              const recoveryState = model.state;
              if (model.state === "editing" && model.draft.ideas[0].statement === "") {
                model.draft = api.makeDraft(
                  model.draft.ideas[0].id,
                  "恢复后的合成想法"
                );
              }
              if (model.state === "editing") {
                model = api.reduce(model, "validate");
              }
              results[state] = { action, recoveryState, finalState: model.state };
            }
            console.log(JSON.stringify(results));
            """
        )
        results = json.loads(output)
        expected_recovery_states = {
            "entry": "editing",
            "empty": "editing",
            "editing": "valid",
            "invalid": "editing",
            "valid": "editing",
            "yaml": "valid",
            "cancelled": "editing",
        }
        self.assertEqual(EXPECTED_STATES, set(results))
        for state, expected_recovery in expected_recovery_states.items():
            with self.subTest(state=state):
                self.assertEqual(expected_recovery, results[state]["recoveryState"])
                self.assertEqual("valid", results[state]["finalState"])

    def test_empty_state_can_start_and_validate_a_new_draft(self):
        output = self.run_model(
            """
            const api = globalThis.Topic01Model;
            const empty = api.enterState(api.createModel(), "empty");
            const editing = api.reduce(empty, "start");
            editing.draft = api.makeDraft(
              editing.draft.ideas[0].id,
              "从空状态录入的合成想法"
            );
            const valid = api.reduce(editing, "validate");
            console.log(JSON.stringify({ empty, editing, valid }));
            """
        )
        result = json.loads(output)
        self.assertEqual("empty", result["empty"]["state"])
        self.assertEqual([], result["empty"]["draft"]["ideas"])
        self.assertEqual("editing", result["editing"]["state"])
        self.assertEqual("idea.synthetic.first-project", result["valid"]["draft"]["ideas"][0]["id"])
        self.assertEqual("从空状态录入的合成想法", result["valid"]["draft"]["ideas"][0]["statement"])
        self.assertEqual("valid", result["valid"]["state"])

    def test_cancel_and_resume_preserve_draft_from_every_cancellable_state(self):
        cancel_states = {
            state
            for button in self.parser.buttons
            if button["attrs"].get("data-action") == "cancel"
            for state in button["attrs"].get("data-states", "").split()
        }
        self.assertEqual({"editing", "invalid", "valid", "yaml"}, cancel_states)

        output = self.run_model(
            """
            const api = globalThis.Topic01Model;
            const results = {};
            for (const state of ["editing", "invalid", "valid", "yaml"]) {
              let model = api.enterState(api.createModel(), state);
              model.draft = api.makeDraft(
                "idea.synthetic.cancel-" + state,
                state === "invalid" ? "" : "取消后保留 " + state
              );
              const cancelled = api.reduce(model, "cancel");
              const resumed = api.reduce(cancelled, "resume");
              const resumedDraft = resumed.draft;
              if (resumed.state === "editing" && resumed.draft.ideas[0].statement === "") {
                resumed.draft = api.makeDraft(
                  resumed.draft.ideas[0].id,
                  "取消后修复的合成想法"
                );
              }
              const continued = resumed.state === "editing"
                ? api.reduce(resumed, "validate")
                : resumed;
              results[state] = {
                cancelledState: cancelled.state,
                resumedState: resumed.state,
                continuedState: continued.state,
                resumedDraft
              };
            }
            console.log(JSON.stringify(results));
            """
        )
        results = json.loads(output)
        for state, result in results.items():
            with self.subTest(state=state):
                self.assertEqual("cancelled", result["cancelledState"])
                self.assertEqual("editing", result["resumedState"])
                self.assertEqual("valid", result["continuedState"])
                self.assertEqual(
                    "idea.synthetic.cancel-" + state,
                    result["resumedDraft"]["ideas"][0]["id"],
                )
                expected_statement = "" if state == "invalid" else "取消后保留 " + state
                self.assertEqual(
                    expected_statement,
                    result["resumedDraft"]["ideas"][0]["statement"],
                )

    def test_page_is_self_contained_and_blocks_network_connections(self):
        self.assertEqual([], self.parser.external_references)
        self.assertIn("default-src 'none'", self.parser.csp)
        self.assertIn("connect-src 'none'", self.parser.csp)
        self.assertNotIn("fetch(", self.html)
        self.assertNotIn("XMLHttpRequest", self.html)

    def test_creation_and_persistence_boundaries_are_visible(self):
        visible_text = " ".join(self.parser.text_parts)
        self.assertIn("不创建、确认或保存项目", visible_text)
        self.assertIn("不表示项目已创建", visible_text)
        self.assertIn("未验证假设", visible_text)
        self.assertIn("限制", visible_text)
        self.assertIn("观察结果", visible_text)

    def test_empty_statement_and_empty_id_have_stable_diagnostics(self):
        output = self.run_model(
            """
            const api = globalThis.Topic01Model;
            const bothEmpty = api.makeDraft("", "");
            console.log(JSON.stringify({
              valid: api.validateDraft(api.validDraft()),
              invalid: api.validateDraft(api.invalidDraft()),
              emptyId: api.validateDraft(bothEmpty)
            }));
            """
        )
        result = json.loads(output)
        self.assertEqual([], result["valid"])
        self.assertEqual(
            [
                {
                    "code": "invalid_text",
                    "path": "/ideas/0/statement",
                    "message": "想法 'idea.synthetic.first-project' 的 'statement' 必须是非空字符串。",
                }
            ],
            result["invalid"],
        )
        self.assertEqual(
            ["invalid_id", "invalid_text"],
            [item["code"] for item in result["emptyId"]],
        )
        self.assertEqual(
            ["/ideas/0/id", "/ideas/0/statement"],
            [item["path"] for item in result["emptyId"]],
        )

    def test_unicode_draft_is_accepted_without_normalization(self):
        output = self.run_model(
            """
            const api = globalThis.Topic01Model;
            const draft = api.makeDraft(
              "idea.synthetic.首次项目-💡",
              "保留分解形式 e\\u0301 与非 BMP 字符 💡"
            );
            const before = JSON.stringify(draft);
            const diagnostics = api.validateDraft(draft);
            console.log(JSON.stringify({ diagnostics, unchanged: before === JSON.stringify(draft) }));
            """
        )
        result = json.loads(output)
        self.assertEqual([], result["diagnostics"])
        self.assertTrue(result["unchanged"])

    def test_valid_yaml_and_entry_return_paths_preserve_draft(self):
        output = self.run_model(
            """
            const api = globalThis.Topic01Model;
            let model = api.reduce(api.createModel(), "start");
            model.draft = api.makeDraft("idea.synthetic.keep", "返回后保留这段合成文本");
            const valid = api.reduce(model, "validate");
            const yaml = api.reduce(valid, "open-yaml");
            const back = api.reduce(yaml, "back-yaml");
            const home = api.reduce(back, "home");
            const restarted = api.reduce(home, "start");
            const yamlFromEntry = api.reduce(api.createModel(), "open-yaml");
            const backToEntry = api.reduce(yamlFromEntry, "back-yaml");
            console.log(JSON.stringify({
              validState: valid.state,
              yamlState: yaml.state,
              backState: back.state,
              restartedState: restarted.state,
              preservedDraft: restarted.draft,
              backToEntry: backToEntry.state
            }));
            """
        )
        result = json.loads(output)
        self.assertEqual("valid", result["validState"])
        self.assertEqual("yaml", result["yamlState"])
        self.assertEqual("valid", result["backState"])
        self.assertEqual("editing", result["restartedState"])
        self.assertEqual("idea.synthetic.keep", result["preservedDraft"]["ideas"][0]["id"])
        self.assertEqual(
            "返回后保留这段合成文本",
            result["preservedDraft"]["ideas"][0]["statement"],
        )
        self.assertEqual("entry", result["backToEntry"])

    def test_invalid_state_can_repair_and_revalidate_without_losing_id(self):
        output = self.run_model(
            """
            const api = globalThis.Topic01Model;
            const invalid = api.enterState(api.createModel(), "invalid");
            const editing = api.reduce(invalid, "repair");
            editing.draft = api.makeDraft(
              invalid.draft.ideas[0].id,
              "修复后的合成想法"
            );
            const valid = api.reduce(editing, "validate");
            console.log(JSON.stringify({ invalid, editing, valid }));
            """
        )
        result = json.loads(output)
        self.assertEqual("invalid", result["invalid"]["state"])
        self.assertEqual("editing", result["editing"]["state"])
        self.assertEqual("valid", result["valid"]["state"])
        self.assertEqual(
            "idea.synthetic.first-project",
            result["valid"]["draft"]["ideas"][0]["id"],
        )
        self.assertEqual(
            "修复后的合成想法", result["valid"]["draft"]["ideas"][0]["statement"]
        )

    def test_unknown_state_and_yaml_return_fall_back_to_entry(self):
        output = self.run_model(
            """
            const api = globalThis.Topic01Model;
            const editing = api.enterState(api.createModel(), "editing");
            editing.draft = api.makeDraft("idea.synthetic.fallback", "保留草稿");
            const unknown = api.enterState(editing, "not-a-state");
            const yaml = api.reduce(api.createModel(), "open-yaml");
            yaml.returnState = "yaml";
            const malformedReturn = api.reduce(yaml, "back-yaml");
            console.log(JSON.stringify({ unknown, malformedReturn }));
            """
        )
        result = json.loads(output)
        self.assertEqual("entry", result["unknown"]["state"])
        self.assertEqual(
            "idea.synthetic.fallback", result["unknown"]["draft"]["ideas"][0]["id"]
        )
        self.assertEqual("entry", result["malformedReturn"]["state"])

    def test_yaml_preview_escapes_multiline_and_quoted_text(self):
        output = self.run_model(
            """
            const api = globalThis.Topic01Model;
            const draft = api.makeDraft(
              "idea.synthetic.\\\"quoted\\\"",
              "第一行\\n第二行 \\\"quoted\\\" \\\\ 💡"
            );
            process.stdout.write(api.draftToYaml(draft));
            """
        )
        idea_id = 'idea.synthetic."quoted"'
        statement = '第一行\n第二行 "quoted" \\ 💡'
        expected = "\n".join(
            [
                "ideas:",
                "  - id: " + json.dumps(idea_id, ensure_ascii=False),
                "    statement: " + json.dumps(statement, ensure_ascii=False),
                "architecture: []",
                "flows: []",
                "tasks: []",
                "",
            ]
        )
        self.assertEqual(expected, output)
        self.assertEqual(6, len(output.splitlines()))
        self.assertIn("第一行\\n第二行", output)


if __name__ == "__main__":
    unittest.main()
