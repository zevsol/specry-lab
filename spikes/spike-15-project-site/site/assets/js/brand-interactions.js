(function () {
  "use strict";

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

  function initialize(documentRoot) {
    const controls = documentRoot.querySelector("[data-token-controls]");
    if (!controls) {
      return;
    }

    const groups = Array.from(documentRoot.querySelectorAll("[data-token-group]"));
    const expandButton = controls.querySelector("[data-expand-all]");
    const collapseButton = controls.querySelector("[data-collapse-all]");
    const status = controls.querySelector("[data-token-status]");
    if (groups.length === 0 || !expandButton || !collapseButton || !status) {
      return;
    }

    function synchronize() {
      const openCount = groups.filter((group) => group.open).length;
      status.textContent = formatGroupStatus(groups);
      expandButton.disabled = openCount === groups.length;
      collapseButton.disabled = openCount === 0;
    }

    for (const group of groups) {
      group.addEventListener("toggle", synchronize);
    }
    expandButton.addEventListener("click", () => {
      setAllGroups(groups, true);
      synchronize();
    });
    collapseButton.addEventListener("click", () => {
      setAllGroups(groups, false);
      synchronize();
    });

    controls.hidden = false;
    synchronize();
  }

  if (typeof module !== "undefined" && module.exports) {
    module.exports = { formatGroupStatus, initialize, setAllGroups };
  }

  if (typeof document !== "undefined") {
    initialize(document);
  }
})();
