from functools import partial
from html.parser import HTMLParser
import http.client
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import shutil
import subprocess
import threading
import unittest
from urllib.parse import unquote, urlsplit

SPIKE_DIR = Path(__file__).resolve().parents[1]
PROTOTYPE_DIR = SPIKE_DIR / "prototypes"
INDEX_PATH = PROTOTYPE_DIR / "index.html"
TOPIC_PATH = PROTOTYPE_DIR / "topic-01.html"
EXPECTED_STATE_TITLES = {
    "entry": "流程入口",
    "empty": "空状态：尚无 Idea 草稿",
    "editing": "编辑草稿",
    "invalid": "校验失败",
    "valid": "校验通过：仅限结构有效",
    "yaml": "合成 YAML 预览",
    "cancelled": "已取消并暂停",
}


class IndexParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.anchors = []
        self.states = {}
        self._open_anchor = None
        self._open_state = None
        self._open_state_tag = None

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        if tag == "a":
            self._open_anchor = {"attrs": attributes, "text": []}
            self.anchors.append(self._open_anchor)
        state = attributes.get("data-state")
        if state:
            self._open_state = {"attrs": attributes, "text": []}
            self._open_state_tag = tag
            self.states[state] = self._open_state

    def handle_endtag(self, tag):
        if tag == "a":
            self._open_anchor = None
        if self._open_state is not None and tag == self._open_state_tag:
            self._open_state = None
            self._open_state_tag = None

    def handle_data(self, data):
        if self._open_anchor is not None:
            self._open_anchor["text"].append(data)
        if self._open_state is not None:
            self._open_state["text"].append(data)


class TopicParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.direct_entries = {}
        self.model_source = ""
        self._open_entry = None
        self._capture_model = False

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        state = attributes.get("data-enter-state")
        if tag == "button" and state:
            self._open_entry = {"attrs": attributes, "text": []}
            self.direct_entries[state] = self._open_entry
        if tag == "script" and attributes.get("id") == "state-model":
            self._capture_model = True

    def handle_endtag(self, tag):
        if tag == "button":
            self._open_entry = None
        if tag == "script" and self._capture_model:
            self._capture_model = False

    def handle_data(self, data):
        if self._open_entry is not None:
            self._open_entry["text"].append(data)
        if self._capture_model:
            self.model_source += data


class QuietRequestHandler(SimpleHTTPRequestHandler):
    def log_message(self, format, *args):
        pass


class Topic01SmokeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.index_parser = IndexParser()
        cls.index_parser.feed(INDEX_PATH.read_text(encoding="utf-8"))
        cls.topic_parser = TopicParser()
        cls.topic_parser.feed(TOPIC_PATH.read_text(encoding="utf-8"))

    def test_index_topic_link_is_local_and_resolves(self):
        topic_links = [
            anchor
            for anchor in self.index_parser.anchors
            if anchor["attrs"].get("href") == "topic-01.html"
        ]
        self.assertEqual(1, len(topic_links))
        self.assertIn("Topic 01", "".join(topic_links[0]["text"]))

        parsed = urlsplit(topic_links[0]["attrs"]["href"])
        self.assertFalse(parsed.scheme or parsed.netloc)
        target = (INDEX_PATH.parent / unquote(parsed.path)).resolve()
        self.assertTrue(target.is_relative_to(PROTOTYPE_DIR.resolve()))
        self.assertEqual(TOPIC_PATH, target)
        self.assertTrue(target.is_file())

    def test_index_and_linked_page_are_reachable_over_loopback(self):
        handler = partial(QuietRequestHandler, directory=str(PROTOTYPE_DIR))
        server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        connection = http.client.HTTPConnection(
            "127.0.0.1", server.server_port, timeout=5
        )
        try:
            for path, marker in (
                ("/index.html", 'href="topic-01.html"'),
                ("/topic-01.html", 'id="state-title"'),
            ):
                with self.subTest(path=path):
                    connection.request("GET", path)
                    response = connection.getresponse()
                    body = response.read().decode("utf-8")
                    self.assertEqual(200, response.status)
                    self.assertIn("text/html", response.getheader("Content-Type"))
                    self.assertIn(marker, body)
        finally:
            connection.close()
            server.shutdown()
            server.server_close()
            thread.join(timeout=5)

    def test_index_and_model_expose_recognizable_state_copy(self):
        self.assertEqual(set(EXPECTED_STATE_TITLES), set(self.index_parser.states))
        self.assertEqual(set(EXPECTED_STATE_TITLES), set(self.topic_parser.direct_entries))
        for state, entry in self.topic_parser.direct_entries.items():
            with self.subTest(state=state, entry="direct"):
                self.assertNotIn("hidden", entry["attrs"])
                self.assertIn("进入：", "".join(entry["text"]))

        node = shutil.which("node")
        if node is None:
            self.fail("本地 Node.js 运行时不可用，无法执行内联状态模型 smoke check")
        script = self.topic_parser.model_source + """
const api = globalThis.Topic01Model;
process.stdout.write(JSON.stringify(Object.fromEntries(
  api.STATE_ORDER.map((state) => [state, api.STATES[state]])
)));
"""
        result = subprocess.run(
            [node, "-e", script],
            check=False,
            capture_output=True,
            text=True,
            timeout=10,
        )
        self.assertEqual(0, result.returncode, result.stderr)
        definitions = json.loads(result.stdout)
        self.assertEqual(set(EXPECTED_STATE_TITLES), set(definitions))
        self.assertEqual(
            len(EXPECTED_STATE_TITLES),
            len({definition["title"] for definition in definitions.values()}),
        )
        for state, expected_title in EXPECTED_STATE_TITLES.items():
            with self.subTest(state=state, copy="model-and-index"):
                index_text = " ".join("".join(self.index_parser.states[state]["text"]).split())
                self.assertIn(expected_title, index_text)
                self.assertEqual(expected_title, definitions[state]["title"])
                self.assertTrue(definitions[state]["description"].strip())


if __name__ == "__main__":
    unittest.main()
