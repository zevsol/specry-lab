const { after, before, test } = require("node:test");
const assert = require("node:assert/strict");
const { spawn } = require("node:child_process");
const { once } = require("node:events");
const fs = require("node:fs/promises");
const http = require("node:http");
const path = require("node:path");

const SPIKE_ROOT = path.resolve(__dirname, "..");
const SITE_ROOT = path.join(SPIKE_ROOT, "site");
const CHROMIUM = process.env.CHROMIUM || "chromium";

let server;
let origin;
let browserProcess;
let browserStderr = "";
let profileDirectory;
let cdp;
let sessionId;

class DevToolsClient {
  constructor(url) {
    this.socket = new WebSocket(url);
    this.nextId = 0;
    this.pending = new Map();
    this.waiters = [];
    this.socket.addEventListener("message", (event) => this.receive(event.data));
    this.socket.addEventListener("close", () => {
      for (const { reject } of this.pending.values()) {
        reject(new Error("Chromium DevTools connection closed"));
      }
      this.pending.clear();
    });
  }

  async open() {
    if (this.socket.readyState === WebSocket.OPEN) return;
    await new Promise((resolve, reject) => {
      this.socket.addEventListener("open", resolve, { once: true });
      this.socket.addEventListener("error", reject, { once: true });
    });
  }

  receive(data) {
    const message = JSON.parse(data);
    if (message.id) {
      const pending = this.pending.get(message.id);
      if (!pending) return;
      this.pending.delete(message.id);
      clearTimeout(pending.timer);
      if (message.error) {
        pending.reject(new Error(`${pending.method}: ${message.error.message}`));
      } else {
        pending.resolve(message.result);
      }
      return;
    }

    const waiterIndex = this.waiters.findIndex(
      (waiter) => waiter.method === message.method && waiter.sessionId === message.sessionId,
    );
    if (waiterIndex >= 0) {
      const [waiter] = this.waiters.splice(waiterIndex, 1);
      clearTimeout(waiter.timer);
      waiter.resolve(message.params);
    }
  }

  send(method, params = {}, methodSessionId) {
    const id = ++this.nextId;
    const message = { id, method, params };
    if (methodSessionId) message.sessionId = methodSessionId;
    return new Promise((resolve, reject) => {
      const timer = setTimeout(() => {
        this.pending.delete(id);
        reject(new Error(`Timed out waiting for ${method}`));
      }, 10000);
      this.pending.set(id, { resolve, reject, timer, method });
      this.socket.send(JSON.stringify(message));
    });
  }

  waitFor(method, waiterSessionId) {
    return new Promise((resolve, reject) => {
      const waiter = { method, sessionId: waiterSessionId, resolve };
      waiter.timer = setTimeout(() => {
        this.waiters = this.waiters.filter((candidate) => candidate !== waiter);
        reject(new Error(`Timed out waiting for ${method}`));
      }, 10000);
      this.waiters.push(waiter);
    });
  }

  async close() {
    if (this.socket.readyState === WebSocket.CLOSED) return;
    const closed = once(this.socket, "close");
    this.socket.close();
    await closed;
  }
}

async function startServer() {
  const contentTypes = {
    ".css": "text/css; charset=utf-8",
    ".html": "text/html; charset=utf-8",
    ".js": "text/javascript; charset=utf-8",
    ".json": "application/json; charset=utf-8",
  };
  server = http.createServer(async (request, response) => {
    try {
      const pathname = decodeURIComponent(new URL(request.url, "http://127.0.0.1").pathname);
      const relativePath = pathname === "/" ? "index.html" : pathname.replace(/^\/+/, "");
      const filePath = path.resolve(SITE_ROOT, relativePath);
      if (!filePath.startsWith(`${SITE_ROOT}${path.sep}`)) {
        response.writeHead(403).end("Forbidden");
        return;
      }
      const content = await fs.readFile(filePath);
      response.writeHead(200, {
        "Content-Type": contentTypes[path.extname(filePath)] || "application/octet-stream",
        "Cache-Control": "no-store",
      });
      response.end(content);
    } catch (error) {
      response.writeHead(error.code === "ENOENT" ? 404 : 400).end("Not found");
    }
  });
  server.listen(0, "127.0.0.1");
  await once(server, "listening");
  origin = `http://127.0.0.1:${server.address().port}`;
}

async function startChromium() {
  profileDirectory = await fs.mkdtemp(path.join(__dirname, ".browser-accessibility-"));
  browserProcess = spawn(CHROMIUM, [
    "--headless=new",
    "--no-sandbox",
    "--disable-gpu",
    "--disable-dev-shm-usage",
    "--disable-background-networking",
    "--disable-component-update",
    "--no-first-run",
    "--no-default-browser-check",
    "--remote-debugging-port=0",
    `--user-data-dir=${profileDirectory}`,
    "--window-size=1280,900",
    "about:blank",
  ], { stdio: ["ignore", "ignore", "pipe"] });

  const devtoolsUrl = await new Promise((resolve, reject) => {
    const timer = setTimeout(() => reject(new Error(`Chromium startup timed out\n${browserStderr}`)), 15000);
    browserProcess.stderr.on("data", (chunk) => {
      browserStderr += chunk.toString();
      const match = browserStderr.match(/DevTools listening on (ws:\/\/[^\s]+)/);
      if (match) {
        clearTimeout(timer);
        resolve(match[1]);
      }
    });
    browserProcess.once("error", (error) => {
      clearTimeout(timer);
      reject(error);
    });
    browserProcess.once("exit", (code) => {
      clearTimeout(timer);
      reject(new Error(`Chromium exited before startup (${code})\n${browserStderr}`));
    });
  });
  cdp = new DevToolsClient(devtoolsUrl);
  await cdp.open();

  const { targetId } = await cdp.send("Target.createTarget", { url: "about:blank" });
  await cdp.send("Target.activateTarget", { targetId });
  ({ sessionId } = await cdp.send("Target.attachToTarget", { targetId, flatten: true }));
  await cdp.send("Page.enable", {}, sessionId);
  await cdp.send("Runtime.enable", {}, sessionId);
  await cdp.send("Accessibility.enable", {}, sessionId);
}

async function evaluate(expression) {
  const response = await cdp.send("Runtime.evaluate", {
    expression,
    awaitPromise: true,
    returnByValue: true,
  }, sessionId);
  if (response.exceptionDetails) {
    throw new Error(response.exceptionDetails.text || "Browser evaluation failed");
  }
  return response.result.value;
}

async function settle() {
  await evaluate("new Promise((resolve) => requestAnimationFrame(() => requestAnimationFrame(() => resolve(true))))");
}

async function navigate() {
  const loaded = cdp.waitFor("Page.loadEventFired", sessionId);
  await cdp.send("Page.navigate", { url: `${origin}/index.html` }, sessionId);
  await loaded;
  await settle();
}

const KEYS = {
  Tab: { key: "Tab", code: "Tab", windowsVirtualKeyCode: 9 },
  Enter: { key: "Enter", code: "Enter", windowsVirtualKeyCode: 13, text: "\r" },
  Space: { key: " ", code: "Space", windowsVirtualKeyCode: 32, text: " " },
};

async function press(name, shift = false) {
  const key = KEYS[name];
  const modifiers = shift ? 8 : 0;
  await cdp.send("Input.dispatchKeyEvent", {
    type: "keyDown",
    ...key,
    nativeVirtualKeyCode: key.windowsVirtualKeyCode,
    modifiers,
  }, sessionId);
  const { text, ...keyUp } = key;
  await cdp.send("Input.dispatchKeyEvent", {
    type: "keyUp",
    ...keyUp,
    nativeVirtualKeyCode: key.windowsVirtualKeyCode,
    modifiers,
  }, sessionId);
  await settle();
}

async function assertActive(selector) {
  assert.equal(
    await evaluate(`document.activeElement.matches(${JSON.stringify(selector)})`),
    true,
    `Expected focus on ${selector}; received ${await evaluate("document.activeElement.outerHTML")}`,
  );
}

async function focusSnapshot() {
  return evaluate(`(() => {
    const element = document.activeElement;
    const style = getComputedStyle(element);
    const rect = element.getBoundingClientRect();
    return {
      outlineStyle: style.outlineStyle,
      outlineWidth: style.outlineWidth,
      outlineColor: style.outlineColor,
      outlineOffset: style.outlineOffset,
      transform: style.transform,
      left: rect.left,
      top: rect.top,
      right: rect.right,
      bottom: rect.bottom,
      width: innerWidth,
      height: innerHeight,
    };
  })()`);
}

async function assertVisibleFocus() {
  let snapshot;
  for (let attempt = 0; attempt < 60; attempt += 1) {
    snapshot = await focusSnapshot();
    const inViewport = snapshot.left >= 0 && snapshot.top >= 0
      && snapshot.right <= snapshot.width && snapshot.bottom <= snapshot.height;
    if (inViewport) break;
    await settle();
  }
  assert.equal(snapshot.outlineStyle, "solid");
  assert.ok(Number.parseFloat(snapshot.outlineWidth) >= 3, JSON.stringify(snapshot));
  assert.equal(snapshot.outlineColor, "rgb(154, 52, 18)");
  assert.ok(Number.parseFloat(snapshot.outlineOffset) >= 4, JSON.stringify(snapshot));
  assert.ok(snapshot.left >= 0 && snapshot.top >= 0, JSON.stringify(snapshot));
  assert.ok(snapshot.right <= snapshot.width && snapshot.bottom <= snapshot.height, JSON.stringify(snapshot));
  return snapshot;
}

before(async () => {
  await startServer();
  await startChromium();
  await navigate();
});

after(async () => {
  if (cdp) await cdp.close();
  if (browserProcess && browserProcess.exitCode === null) {
    const exited = once(browserProcess, "exit");
    browserProcess.kill("SIGTERM");
    await exited;
  }
  if (server) {
    server.closeAllConnections();
    server.close();
    await once(server, "close");
  }
  if (profileDirectory) {
    await fs.rm(profileDirectory, { recursive: true, force: true });
  }
});

test("Chromium keyboard, accessible names, and semantics", { timeout: 45000 }, async (t) => {
  await t.test("accessibility tree exposes named controls and semantic structure", async () => {
    await navigate();
    const { nodes } = await cdp.send("Accessibility.getFullAXTree", {}, sessionId);
    const exposed = nodes.filter((node) => !node.ignored);
    const byRole = (role) => exposed.filter((node) => node.role?.value === role);
    const name = (node) => node.name?.value?.trim() || "";

    assert.equal(byRole("main").length, 1);
    assert.equal(byRole("banner").length, 1);
    assert.equal(byRole("contentinfo").length, 1);
    assert.equal(name(byRole("navigation")[0]), "主导航");
    assert.equal(name(byRole("form")[0]), "Token 筛选与分组显示控制");
    assert.ok(byRole("heading").some((node) => name(node) === "视觉 token 和品牌基线"));
    assert.equal(byRole("table").length, 4);
    assert.equal(byRole("DisclosureTriangle").length, 4);
    assert.ok(byRole("columnheader").length >= 12);
    assert.equal(byRole("rowheader").length, 20);

    const interactiveRoles = new Set(["link", "button", "searchbox", "combobox", "DisclosureTriangle"]);
    const interactive = exposed.filter((node) => interactiveRoles.has(node.role?.value));
    assert.ok(interactive.length >= 20);
    assert.deepEqual(interactive.filter((node) => !name(node)).map((node) => node.role.value), []);
    assert.equal(name(byRole("searchbox")[0]), "筛选 token");
    assert.equal(name(byRole("combobox")[0]), "Token 分组");
    for (const label of ["全部展开", "全部收起", "清除筛选"]) {
      assert.ok(byRole("button").some((node) => name(node) === label));
    }
    t.diagnostic(`AX tree: ${interactive.length} named interactive elements, ${byRole("table").length} tables`);
  });

  await t.test("skip link, forward order, and reverse order use real key events", async () => {
    await navigate();
    await press("Tab");
    await assertActive(".skip-link");
    const skipFocus = await assertVisibleFocus();
    assert.ok(["none", "matrix(1, 0, 0, 1, 0, 0)"].includes(skipFocus.transform));
    await press("Enter");
    await assertActive("#main-content");
    assert.equal(await evaluate("location.hash"), "#main-content");
    await press("Tab");
    await assertActive(".evidence-item .source-link");
    await assertVisibleFocus();

    await navigate();
    await press("Tab");
    await assertActive(".skip-link");
    await assertVisibleFocus();
    await press("Tab");
    await assertActive(".brand");
    await assertVisibleFocus();
    await press("Tab");
    await assertActive('nav a[aria-current="page"]');
    await assertVisibleFocus();
    await press("Tab");
    await assertActive('nav a[href="#sources"]');
    await assertVisibleFocus();
    await press("Tab");
    await assertActive('nav a[href$=".json"]');
    await assertVisibleFocus();
    await press("Tab", true);
    await assertActive('nav a[href="#sources"]');
    await assertVisibleFocus();
    await press("Tab", true);
    await assertActive('nav a[aria-current="page"]');
    await assertVisibleFocus();
  });

  await t.test("token controls retain focus through keyboard activation and recovery", async () => {
    await navigate();
    await evaluate('document.querySelector(\'a[href="#tokens-color"]\').focus()');
    await press("Tab");
    await assertActive('a[href="#tokens-typography"]');
    await assertVisibleFocus();
    await press("Tab");
    await assertActive('a[href="#tokens-space_and_shape"]');
    await assertVisibleFocus();
    await press("Tab");
    await assertActive('a[href="#tokens-motion"]');
    await assertVisibleFocus();
    await press("Tab");
    await assertActive("[data-collapse-all]");
    await assertVisibleFocus();

    await press("Enter");
    await assertActive("[data-expand-all]");
    await assertVisibleFocus();
    assert.equal(await evaluate('[...document.querySelectorAll("[data-token-group]")].every((group) => !group.open)'), true);
    await press("Enter");
    await assertActive("[data-collapse-all]");
    await assertVisibleFocus();
    assert.equal(await evaluate('[...document.querySelectorAll("[data-token-group]")].every((group) => group.open)'), true);

    await press("Tab");
    await assertActive("[data-token-filter]");
    await assertVisibleFocus();
    await evaluate(`(() => {
      const input = document.querySelector("[data-token-filter]");
      input.value = "不存在的-token";
      input.dispatchEvent(new Event("input", { bubbles: true }));
    })()`);
    await press("Tab");
    await assertActive("[data-token-group-filter]");
    await assertVisibleFocus();
    await press("Tab");
    await assertActive("[data-clear-filter]");
    await assertVisibleFocus();
    await press("Enter");
    await assertActive("[data-token-filter]");
    assert.equal(await evaluate('document.querySelector("[data-token-state]").hidden'), true);
    assert.equal(await evaluate('[...document.querySelectorAll("[data-token-row]")].every((row) => !row.hidden)'), true);

    await press("Tab");
    await assertActive("[data-token-group-filter]");
    await assertVisibleFocus();
    await press("Tab");
    await assertActive(".token-group summary");
    await assertVisibleFocus();
    await press("Space");
    await assertActive(".token-group summary");
    assert.equal(await evaluate('document.querySelector("[data-token-group]").open'), false);
    await press("Space");
    await assertActive(".token-group summary");
    assert.equal(await evaluate('document.querySelector("[data-token-group]").open'), true);
    await press("Tab", true);
    await assertActive("[data-token-group-filter]");
    await assertVisibleFocus();
    await press("Tab", true);
    await assertActive("[data-token-filter]");
    await assertVisibleFocus();
  });
});
