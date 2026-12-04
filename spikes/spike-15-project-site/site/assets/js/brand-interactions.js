(function () {
  "use strict";

  const EMPTY_DATA_MESSAGE = "暂无可显示的视觉 token。可选择“重试”重新检查本页内容，或继续阅读品牌文案基线；也可打开上方“本地内容数据”检查，更新后重新加载本页。";
  const RUNTIME_ERROR_MESSAGE = "交互暂时不可用。静态 token 仍可阅读；可选择“重试”恢复筛选和批量控制，或继续使用每组标题展开内容。";

  function formatGroupStatus(groups) {
    const openGroups = groups.filter((group) => group.open);
    const total = groups.length;

    if (total === 0) {
      return "没有可控制的 token 分组。";
    }
    if (openGroups.length === total) {
      return `${total} 组全部展开。`;
    }
    if (openGroups.length === 0) {
      return `${total} 组全部收起；可逐组展开阅读核心 token。`;
    }

    const labels = openGroups.map((group) => group.dataset.label);
    return `已展开 ${openGroups.length} / ${total} 组：${labels.join("、")}。`;
  }

  function setAllGroups(groups, open) {
    for (const group of groups) {
      group.open = open;
    }
  }

  function normalizeQuery(query) {
    return query.trim().toLowerCase();
  }

  function buildTokenIndex(rows) {
    return rows.map((row) => ({
      row,
      groupKey: row.dataset.groupKey || "",
      searchText: normalizeQuery(row.dataset.search || ""),
    }));
  }

  function filterTokenIndex(index, query, groupKey = "") {
    const normalized = normalizeQuery(query);
    return index.filter((entry) =>
      (!groupKey || entry.groupKey === groupKey)
      && (!normalized || entry.searchText.includes(normalized)),
    );
  }

  function formatFilterStatus(total, matchCount, query, groupLabel = "") {
    const normalized = normalizeQuery(query);
    if (!normalized && !groupLabel) {
      return "";
    }
    if (!groupLabel) {
      if (matchCount === 0) {
        return `没有匹配“${query.trim()}”的 token。请更换关键词，或选择“清除筛选”恢复全部 ${total} 条。`;
      }
      return `找到 ${matchCount} 条匹配 token；选择“清除筛选”可恢复全部 ${total} 条。`;
    }

    const conditions = [`分组“${groupLabel}”`];
    if (normalized) {
      conditions.push(`关键词“${query.trim()}”`);
    }
    const description = `条件（${conditions.join("、")}）`;
    if (matchCount === 0) {
      return `没有匹配${description}的 token。请更换条件，或选择“清除筛选”恢复全部 ${total} 条。`;
    }
    return `${description}命中 ${matchCount} 条 token；选择“清除筛选”可恢复全部 ${total} 条。`;
  }

  function showState(parts, stateName, message) {
    parts.container.hidden = false;
    parts.container.dataset.state = stateName;
    parts.message.textContent = message;
    parts.retryButton.hidden = stateName !== "empty" && stateName !== "error";
    parts.emptyRecovery.hidden = stateName !== "empty";
  }

  function hideState(parts) {
    parts.container.hidden = true;
    parts.container.dataset.state = "ready";
    parts.message.textContent = "";
    parts.retryButton.hidden = true;
    parts.emptyRecovery.hidden = true;
  }

  function showRuntimeError(parts, controls, groups = [], rows = []) {
    for (const row of rows) {
      row.hidden = false;
    }
    for (const group of groups) {
      group.hidden = false;
    }
    if (controls) {
      controls.hidden = true;
    }
    showState(parts, "error", RUNTIME_ERROR_MESSAGE);
  }

  function initialize(documentRoot) {
    let parts = null;
    let controls = null;
    let groups = [];
    let rows = [];

    try {
      const state = documentRoot.querySelector("[data-token-state]");
      if (!state) {
        return;
      }

      const message = state.querySelector("[data-token-state-message]");
      const retryButton = state.querySelector("[data-token-retry]");
      const emptyRecovery = state.querySelector("[data-empty-recovery]");
      if (!message || !retryButton || !emptyRecovery) {
        return;
      }

      parts = {
        container: state,
        message,
        retryButton,
        emptyRecovery,
      };
      retryButton.onclick = () => initialize(documentRoot);
      controls = documentRoot.querySelector("[data-token-controls]");
      if (!controls) {
        showRuntimeError(parts, controls);
        return;
      }

      groups = Array.from(documentRoot.querySelectorAll("[data-token-group]"));
      rows = Array.from(documentRoot.querySelectorAll("[data-token-row]"));
      if (groups.length === 0 || rows.length === 0) {
        controls.hidden = true;
        showState(parts, "empty", EMPTY_DATA_MESSAGE);
        return;
      }

      const expandButton = controls.querySelector("[data-expand-all]");
      const collapseButton = controls.querySelector("[data-collapse-all]");
      const filterInput = controls.querySelector("[data-token-filter]");
      const groupFilter = controls.querySelector("[data-token-group-filter]");
      const clearButton = controls.querySelector("[data-clear-filter]");
      const status = controls.querySelector("[data-token-status]");
      if (!expandButton || !collapseButton || !filterInput || !groupFilter || !clearButton || !status) {
        showRuntimeError(parts, controls);
        return;
      }

      function visibleGroups() {
        return groups.filter((group) => !group.hidden);
      }

      function synchronize() {
        const visible = visibleGroups();
        const openCount = visible.filter((group) => group.open).length;
        status.textContent = formatGroupStatus(visible);
        expandButton.disabled = visible.length === 0 || openCount === visible.length;
        collapseButton.disabled = visible.length === 0 || openCount === 0;
      }

      const tokenIndex = buildTokenIndex(rows);

      function applyFilter() {
        const query = filterInput.value;
        const normalized = normalizeQuery(query);
        const groupKey = groupFilter.value;
        const matchingEntries = filterTokenIndex(tokenIndex, query, groupKey);
        const matchingRows = new Set(matchingEntries.map((entry) => entry.row));
        const matchCount = matchingEntries.length;

        for (const row of rows) {
          row.hidden = !matchingRows.has(row);
        }

        for (const group of groups) {
          group.hidden = !matchingEntries.some(
            (entry) => entry.groupKey === group.dataset.groupKey,
          );
          if ((normalized || groupKey) && !group.hidden) {
            group.open = true;
          }
        }

        clearButton.disabled = !normalized && !groupKey;
        synchronize();
        const selectedGroup = groups.find((group) => group.dataset.groupKey === groupKey);
        const groupLabel = selectedGroup ? selectedGroup.dataset.label : groupKey;
        const filterStatus = formatFilterStatus(rows.length, matchCount, query, groupLabel);
        if (filterStatus) {
          showState(parts, matchCount === 0 ? "no-match" : "matches", filterStatus);
        } else {
          hideState(parts);
        }
      }

      function guard(callback) {
        return () => {
          try {
            callback();
          } catch (error) {
            showRuntimeError(parts, controls, groups, rows);
          }
        };
      }

      for (const group of groups) {
        group.ontoggle = guard(synchronize);
      }
      expandButton.onclick = guard(() => {
        const moveFocus = documentRoot.activeElement === expandButton;
        setAllGroups(visibleGroups(), true);
        synchronize();
        if (moveFocus) {
          collapseButton.focus();
        }
      });
      collapseButton.onclick = guard(() => {
        const moveFocus = documentRoot.activeElement === collapseButton;
        setAllGroups(visibleGroups(), false);
        synchronize();
        if (moveFocus) {
          expandButton.focus();
        }
      });
      filterInput.oninput = guard(applyFilter);
      groupFilter.onchange = guard(applyFilter);
      clearButton.onclick = guard(() => {
        filterInput.value = "";
        groupFilter.value = "";
        applyFilter();
        filterInput.focus();
      });

      controls.hidden = false;
      applyFilter();
    } catch (error) {
      if (parts) {
        showRuntimeError(parts, controls, groups, rows);
      }
    }
  }

  if (typeof module !== "undefined" && module.exports) {
    module.exports = {
      buildTokenIndex,
      filterTokenIndex,
      formatGroupStatus,
      initialize,
      setAllGroups,
    };
  }

  if (typeof document !== "undefined") {
    initialize(document);
  }
})();
