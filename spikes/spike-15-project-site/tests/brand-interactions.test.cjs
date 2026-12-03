const test = require("node:test");
const assert = require("node:assert/strict");
const {
  formatGroupStatus,
  initialize,
  setAllGroups,
} = require("../site/assets/js/brand-interactions.js");

function eventTarget(properties = {}) {
  const listeners = new Map();
  return {
    ...properties,
    addEventListener(type, listener) {
      listeners.set(type, listener);
    },
    dispatch(type) {
      const listener = listeners.get(type);
      if (listener) {
        listener();
      }
    },
  };
}

function createPage(labels) {
  const groups = labels.map((label) =>
    eventTarget({ open: true, dataset: { label } }),
  );
  const controls = eventTarget({ hidden: true });
  const expandButton = eventTarget({ disabled: false });
  const collapseButton = eventTarget({ disabled: false });
  const status = eventTarget({ textContent: "" });
  const controlParts = {
    "[data-expand-all]": expandButton,
    "[data-collapse-all]": collapseButton,
    "[data-token-status]": status,
  };
  controls.querySelector = (selector) => controlParts[selector] || null;

  return {
    controls,
    expandButton,
    collapseButton,
    status,
    groups,
    documentRoot: {
      querySelector(selector) {
        return selector === "[data-token-controls]" ? controls : null;
      },
      querySelectorAll(selector) {
        return selector === "[data-token-group]" ? groups : [];
      },
    },
  };
}

test("empty groups have an explicit status", () => {
  assert.equal(formatGroupStatus([]), "没有可控制的 token 分组。");
});

test("all-expanded status includes the group count", () => {
  const groups = createPage(["色彩", "字体"]).groups;
  assert.equal(formatGroupStatus(groups), "2 组全部展开。");
});

test("all-collapsed status explains how to read the content", () => {
  const groups = createPage(["色彩", "字体"]).groups;
  setAllGroups(groups, false);
  assert.equal(
    formatGroupStatus(groups),
    "2 组全部收起；可逐组展开阅读核心 token。",
  );
});

test("partial status includes only expanded labels in source order", () => {
  const groups = createPage(["色彩", "字体", "动效候选"]).groups;
  groups[0].open = false;
  assert.equal(formatGroupStatus(groups), "已展开 2 / 3 组：字体、动效候选。");
});

test("bulk updates are reversible", () => {
  const groups = createPage(["色彩", "字体"]).groups;
  setAllGroups(groups, false);
  assert.deepEqual(groups.map((group) => group.open), [false, false]);
  setAllGroups(groups, true);
  assert.deepEqual(groups.map((group) => group.open), [true, true]);
});

test("enhancement synchronizes visible status and disabled states", () => {
  const page = createPage(["色彩", "字体", "动效候选"]);
  initialize(page.documentRoot);

  assert.equal(page.controls.hidden, false);
  assert.equal(page.status.textContent, "3 组全部展开。");
  assert.equal(page.expandButton.disabled, true);
  assert.equal(page.collapseButton.disabled, false);

  page.collapseButton.dispatch("click");
  assert.deepEqual(page.groups.map((group) => group.open), [false, false, false]);
  assert.equal(page.expandButton.disabled, false);
  assert.equal(page.collapseButton.disabled, true);

  page.groups[1].open = true;
  page.groups[1].dispatch("toggle");
  assert.equal(page.status.textContent, "已展开 1 / 3 组：字体。");
  assert.equal(page.expandButton.disabled, false);
  assert.equal(page.collapseButton.disabled, false);

  page.expandButton.dispatch("click");
  assert.deepEqual(page.groups.map((group) => group.open), [true, true, true]);
  assert.equal(page.status.textContent, "3 组全部展开。");
  assert.equal(page.expandButton.disabled, true);
});

test("missing or empty enhancement targets stay inert", () => {
  assert.doesNotThrow(() => initialize({ querySelector: () => null }));

  const emptyPage = createPage([]);
  assert.doesNotThrow(() => initialize(emptyPage.documentRoot));
  assert.equal(emptyPage.controls.hidden, true);

  const incompletePage = createPage(["色彩"]);
  incompletePage.controls.querySelector = () => null;
  assert.doesNotThrow(() => initialize(incompletePage.documentRoot));
  assert.equal(incompletePage.controls.hidden, true);
});
