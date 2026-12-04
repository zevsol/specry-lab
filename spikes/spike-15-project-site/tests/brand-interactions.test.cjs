const test = require("node:test");
const assert = require("node:assert/strict");
const {
  buildTokenIndex,
  filterTokenIndex,
  formatGroupStatus,
  initialize,
  setAllGroups,
} = require("../site/assets/js/brand-interactions.js");

function eventTarget(properties = {}) {
  return {
    ...properties,
    dispatch(type) {
      const listener = this[`on${type}`];
      if (listener) {
        listener();
      }
    },
  };
}

function createPage(labels) {
  const groups = labels.map((label, index) =>
    eventTarget({
      open: true,
      hidden: false,
      dataset: { label, groupKey: `group-${index}` },
    }),
  );
  const rows = labels.map((label, index) =>
    eventTarget({
      hidden: false,
      dataset: {
        groupKey: `group-${index}`,
        search: `${label} token-${index} synthetic-value`,
      },
    }),
  );
  const controls = eventTarget({ hidden: true });
  const expandButton = eventTarget({ disabled: false });
  const collapseButton = eventTarget({ disabled: false });
  const filterInput = eventTarget({ value: "", focus() {} });
  const groupFilter = eventTarget({ value: "" });
  const clearButton = eventTarget({ disabled: true });
  const status = eventTarget({ textContent: "" });
  const controlParts = {
    "[data-expand-all]": expandButton,
    "[data-collapse-all]": collapseButton,
    "[data-token-filter]": filterInput,
    "[data-token-group-filter]": groupFilter,
    "[data-clear-filter]": clearButton,
    "[data-token-status]": status,
  };
  controls.querySelector = (selector) => controlParts[selector] || null;

  const state = eventTarget({ hidden: true, dataset: { state: "ready" } });
  const stateMessage = eventTarget({ textContent: "" });
  const retryButton = eventTarget({ hidden: true });
  const emptyRecovery = eventTarget({ hidden: true });
  const stateParts = {
    "[data-token-state-message]": stateMessage,
    "[data-token-retry]": retryButton,
    "[data-empty-recovery]": emptyRecovery,
  };
  state.querySelector = (selector) => stateParts[selector] || null;

  const documentRoot = {
    activeElement: null,
    querySelector(selector) {
      if (selector === "[data-token-controls]") return controls;
      if (selector === "[data-token-state]") return state;
      return null;
    },
    querySelectorAll(selector) {
      if (selector === "[data-token-group]") return groups;
      if (selector === "[data-token-row]") return rows;
      return [];
    },
  };
  expandButton.focus = () => {
    documentRoot.activeElement = expandButton;
  };
  collapseButton.focus = () => {
    documentRoot.activeElement = collapseButton;
  };
  filterInput.focus = () => {
    documentRoot.activeElement = filterInput;
  };
  clearButton.focus = () => {
    documentRoot.activeElement = clearButton;
  };

  return {
    controls,
    expandButton,
    collapseButton,
    filterInput,
    groupFilter,
    clearButton,
    status,
    state,
    stateMessage,
    retryButton,
    emptyRecovery,
    groups,
    rows,
    documentRoot,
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

test("keyboard focus moves before an activated control becomes disabled", () => {
  const page = createPage(["色彩", "字体"]);
  initialize(page.documentRoot);

  page.collapseButton.focus();
  page.collapseButton.dispatch("click");
  assert.equal(page.collapseButton.disabled, true);
  assert.equal(page.documentRoot.activeElement, page.expandButton);

  page.expandButton.dispatch("click");
  assert.equal(page.expandButton.disabled, true);
  assert.equal(page.documentRoot.activeElement, page.collapseButton);

  page.filterInput.value = "没有匹配";
  page.filterInput.dispatch("input");
  page.clearButton.focus();
  page.clearButton.dispatch("click");
  assert.equal(page.clearButton.disabled, true);
  assert.equal(page.documentRoot.activeElement, page.filterInput);
});

test("local token index applies query and group as AND conditions", () => {
  const page = createPage(["色彩", "字体", "动效候选"]);
  const index = buildTokenIndex(page.rows);

  assert.equal(index.length, 3);
  assert.deepEqual(
    filterTokenIndex(index, " TOKEN-1 ", "group-1").map((entry) => entry.row),
    [page.rows[1]],
  );
  assert.deepEqual(filterTokenIndex(index, "token-1", "group-0"), []);
  assert.equal(filterTokenIndex(index, " ", "").length, 3);
});

test("combined filters expose hits, no matches, and clearing", () => {
  const page = createPage(["色彩", "字体", "动效候选"]);
  initialize(page.documentRoot);

  page.groupFilter.value = "group-1";
  page.groupFilter.dispatch("change");
  page.filterInput.value = "token-1";
  page.filterInput.dispatch("input");

  assert.equal(page.state.hidden, false);
  assert.equal(page.state.dataset.state, "matches");
  assert.match(page.stateMessage.textContent, /分组“字体”/);
  assert.match(page.stateMessage.textContent, /关键词“token-1”/);
  assert.match(page.stateMessage.textContent, /命中 1 条/);
  assert.deepEqual(page.rows.map((row) => row.hidden), [true, false, true]);
  assert.deepEqual(page.groups.map((group) => group.hidden), [true, false, true]);
  assert.equal(page.clearButton.disabled, false);

  page.groupFilter.value = "group-0";
  page.groupFilter.dispatch("change");

  assert.equal(page.state.dataset.state, "no-match");
  assert.match(page.stateMessage.textContent, /没有匹配/);
  assert.match(page.stateMessage.textContent, /分组“色彩”/);
  assert.match(page.stateMessage.textContent, /关键词“token-1”/);
  assert.ok(page.rows.every((row) => row.hidden));
  assert.ok(page.groups.every((group) => group.hidden));

  page.clearButton.dispatch("click");

  assert.equal(page.filterInput.value, "");
  assert.equal(page.groupFilter.value, "");
  assert.equal(page.clearButton.disabled, true);
  assert.equal(page.state.hidden, true);
  assert.ok(page.rows.every((row) => !row.hidden));
  assert.ok(page.groups.every((group) => !group.hidden));
});

test("no-match state explains recovery and clearing restores every row", () => {
  const page = createPage(["色彩", "字体"]);
  initialize(page.documentRoot);

  page.filterInput.value = "不存在的 token";
  page.filterInput.dispatch("input");

  assert.equal(page.state.hidden, false);
  assert.equal(page.state.dataset.state, "no-match");
  assert.match(page.stateMessage.textContent, /没有匹配“不存在的 token”/);
  assert.match(page.stateMessage.textContent, /清除筛选/);
  assert.equal(page.clearButton.disabled, false);
  assert.ok(page.rows.every((row) => row.hidden));
  assert.ok(page.groups.every((group) => group.hidden));

  page.clearButton.dispatch("click");

  assert.equal(page.filterInput.value, "");
  assert.equal(page.state.hidden, true);
  assert.equal(page.clearButton.disabled, true);
  assert.ok(page.rows.every((row) => !row.hidden));
  assert.ok(page.groups.every((group) => !group.hidden));
});

test("empty data has readable recovery and retry can restore local content", () => {
  const page = createPage([]);
  initialize(page.documentRoot);

  assert.equal(page.controls.hidden, true);
  assert.equal(page.state.hidden, false);
  assert.equal(page.state.dataset.state, "empty");
  assert.match(page.stateMessage.textContent, /暂无可显示的视觉 token/);
  assert.match(page.stateMessage.textContent, /重试/);
  assert.equal(page.retryButton.hidden, false);
  assert.equal(page.emptyRecovery.hidden, false);

  const recovered = createPage(["色彩"]);
  page.groups.push(...recovered.groups);
  page.rows.push(...recovered.rows);
  page.retryButton.onclick();

  assert.equal(page.controls.hidden, false);
  assert.equal(page.state.hidden, true);
  assert.equal(page.retryButton.hidden, true);
  assert.ok(page.rows.every((row) => !row.hidden));
});

test("runtime error preserves static rows and retry reinitializes", () => {
  const page = createPage(["色彩", "字体"]);
  const querySelectorAll = page.documentRoot.querySelectorAll;
  let shouldFail = true;
  page.documentRoot.querySelectorAll = (selector) => {
    if (shouldFail && selector === "[data-token-group]") {
      throw new Error("synthetic DOM failure");
    }
    return querySelectorAll(selector);
  };

  assert.doesNotThrow(() => initialize(page.documentRoot));
  assert.equal(page.controls.hidden, true);
  assert.equal(page.state.hidden, false);
  assert.equal(page.state.dataset.state, "error");
  assert.match(page.stateMessage.textContent, /交互暂时不可用/);
  assert.match(page.stateMessage.textContent, /静态 token 仍可阅读/);
  assert.equal(page.retryButton.hidden, false);
  assert.ok(page.rows.every((row) => !row.hidden));

  shouldFail = false;
  page.retryButton.onclick();

  assert.equal(page.controls.hidden, false);
  assert.equal(page.state.hidden, true);
  assert.equal(page.retryButton.hidden, true);
  assert.equal(page.status.textContent, "2 组全部展开。");
});

test("filter runtime errors restore static content and can be retried", () => {
  const page = createPage(["色彩", "字体", "动效候选"]);
  initialize(page.documentRoot);

  let shouldFail = true;
  let query = "";
  Object.defineProperty(page.filterInput, "value", {
    configurable: true,
    get() {
      if (shouldFail) {
        throw new Error("synthetic filter failure");
      }
      return query;
    },
    set(value) {
      query = value;
    },
  });

  page.filterInput.value = "无匹配";
  assert.doesNotThrow(() => page.filterInput.dispatch("input"));

  assert.equal(page.controls.hidden, true);
  assert.equal(page.state.hidden, false);
  assert.equal(page.state.dataset.state, "error");
  assert.match(page.stateMessage.textContent, /静态 token 仍可阅读/);
  assert.ok(page.rows.every((row) => !row.hidden));
  assert.ok(page.groups.every((group) => !group.hidden));

  shouldFail = false;
  page.filterInput.value = "";
  page.retryButton.onclick();

  assert.equal(page.controls.hidden, false);
  assert.equal(page.state.hidden, true);
  assert.equal(page.retryButton.hidden, true);
  assert.equal(page.status.textContent, "3 组全部展开。");

  page.filterInput.value = "字体";
  page.filterInput.dispatch("input");
  assert.equal(page.state.dataset.state, "matches");
  assert.deepEqual(page.rows.map((row) => row.hidden), [true, false, true]);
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
