# 任务 1.6：视觉 token 和品牌基线的状态与恢复

## 范围与结论边界

本记录只覆盖 `spike-15-project-site` 的任务 1.6。实现是可替换的 Phase-0 静态原型，不是已批准的 Specry 设计系统、搜索架构或生产错误处理规范。页面、故障注入和测试只使用本地合成数据，没有调用外部模型、付费 API 或公网服务。

## Source

- 研究范围：[`openspec/changes/spike-15-project-site/proposal.md`](../../../../openspec/changes/spike-15-project-site/proposal.md)。
- 标准库、合成数据和可复现要求：[`openspec/changes/spike-15-project-site/design.md`](../../../../openspec/changes/spike-15-project-site/design.md)。
- 静态内容与可访问性契约：[`openspec/changes/spike-15-project-site/specs/project-site/spec.md`](../../../../openspec/changes/spike-15-project-site/specs/project-site/spec.md)。
- 任务验收原文：[`openspec/changes/spike-15-project-site/tasks.md`](../../../../openspec/changes/spike-15-project-site/tasks.md) 中任务 1.6；本记录没有修改其勾选状态。
- 探索性 token 与品牌边界：[`docs/research/spike-15-project-site/topics/01-视觉-token-和品牌基线.md`](../topics/01-视觉-token-和品牌基线.md)。

## 原型行为

- [`render_site.py`](../../../../spikes/spike-15-project-site/render_site.py) 为 token 行提供本地筛选文本，并在所有 token 分组为空时省略空分组和跳转链接，直接生成可见的空数据说明及“继续阅读品牌文案基线”链接。正常页面中的增强状态、重试按钮和筛选表单初始隐藏。
- [`site/assets/js/brand-interactions.js`](../../../../spikes/spike-15-project-site/site/assets/js/brand-interactions.js) 在本地执行筛选。无匹配时显示包含关键词的说明及“清除筛选”恢复路径；清除后恢复全部分组和行，并把焦点交还筛选输入框。
- 初始化和交互事件均由错误边界保护。合成运行错误会隐藏增强控件、重新显示静态 token 行与分组，并显示运行错误说明及“重试”按钮；故障消失后可重新初始化。重试只重新检查当前 DOM，不请求远程数据，也不会自动修复本地文件。
- [`site/index.html`](../../../../spikes/spike-15-project-site/site/index.html) 的 `<noscript>` 静态说明明确覆盖空数据、无匹配和运行错误：无脚本时核心 token 仍直接可读，空数据由静态生成结果说明，筛选和运行错误后的重试则需要 JavaScript；读者可使用原生分组、品牌基线链接和“本地内容数据”链接。
- [`site/assets/css/site.css`](../../../../spikes/spike-15-project-site/site/assets/css/site.css) 让状态文字可换行，并为状态、筛选和恢复控件提供可见布局。此处只声明结构观察，不把样式存在当作可访问性验收。

## 观察结果

以下观察仅来自当前合成页面和本地工具链。

### 静态与单元测试观察

1. 空数据夹具生成一个可见的 `data-state="empty"` 状态，文案为“暂无可显示的视觉 token”，保留品牌基线恢复链接；空分组不生成，增强表单和静态重试按钮保持隐藏。
2. 无匹配夹具显示关键词、无匹配原因和“清除筛选”操作；清除后全部合成行与分组恢复可见。
3. 两类合成运行错误均已覆盖：初始化读取分组失败，以及筛选到中途读取数据失败。后者在失败前已隐藏部分行，错误处理会把所有行和分组恢复为可见；修复故障后，重试可恢复控件，后续筛选仍可执行。
4. 静态 `<noscript>` 检查确认说明同时包含“空数据”“无匹配”“运行错误”“重试”“本地内容数据”和“核心内容不需要脚本”。

### Chromium 交互观察

1. 增强页面的 20 项检查全部为 `PASS`，其中包括无匹配、清除恢复、本地命中、合成运行错误及修复后的重试。
2. 禁止 iframe 脚本的 8 项检查全部为 `PASS`：20 条 token 具有非零可见布局，增强控件保持隐藏，静态说明可见且覆盖三类状态，原生分组仍可收起和展开。
3. 新增控件后，默认动效与强制减少动态效果两轮响应式回归均为 `PASS`。320 × 800 下 `clientWidth/documentScrollWidth/bodyScrollWidth` 均为 305；1440 × 900 下三者均为 1425，没有观察到页面级横向溢出。

## 复现命令与实际结果

运行环境：Python 3.14.4、Node.js v24.22.3、Chromium 158.0.8127.0。命令均从仓库根目录执行。

### 生成与 Python discovery

```sh
python spikes/spike-15-project-site/render_site.py
python -m unittest discover -s spikes/spike-15-project-site/tests -v
```

实际结果：生成命令退出码为 0；测试 `Ran 19 tests`，最终 `OK`。Python 套件内部也调用了 JavaScript 测试。

### JavaScript 单元测试

```sh
node --test spikes/spike-15-project-site/tests/brand-interactions.test.cjs
```

实际结果：`tests 11`、`pass 11`、`fail 0`。

### 本地浏览器检查

```sh
python -m http.server 8765 --bind 127.0.0.1 --directory spikes/spike-15-project-site
```

在另一个终端运行：

```sh
chromium --headless=new --no-sandbox --disable-gpu --disable-dev-shm-usage --disable-background-networking --window-size=1280,900 --virtual-time-budget=4000 --dump-dom http://127.0.0.1:8765/tests/browser_interaction_harness.html
chromium --headless=new --no-sandbox --disable-gpu --disable-dev-shm-usage --disable-background-networking --window-size=1600,1000 --virtual-time-budget=4000 --dump-dom http://127.0.0.1:8765/tests/browser_responsive_harness.html
chromium --headless=new --no-sandbox --disable-gpu --disable-dev-shm-usage --disable-background-networking --force-prefers-reduced-motion --window-size=1600,1000 --virtual-time-budget=4000 --dump-dom http://127.0.0.1:8765/tests/browser_responsive_harness.html
```

实际结果：`#result` 和 `#no-script-result` 均为 `data-status="pass"`；两轮响应式检查的 `#summary`、`#narrow-result` 和 `#wide-result` 均为 `data-status="pass"`。本次通过解析 `--dump-dom` 输出让缺失或失败状态返回非零退出码；直接手工复现时需检查输出中的状态，命令本身不会因 harness 失败而自动失败。检查后已停止本地服务器。

## 限制

- “文案可读、可恢复”的验证范围是静态文本断言、DOM 状态、可见布局和 Chromium 操作结果；未进行真人阅读理解评估、屏幕阅读器实测或 live-region 宣告验证。
- 空数据的静态 HTML 由内存夹具生成检查，动态恢复使用合成 DOM；没有把仓库中的正常数据文件改成空数据，也没有部署一份空数据站点。
- “重试”只重新初始化当前页面内容。若磁盘中的 JSON 已更新，读者仍需重新加载页面；原型没有网络请求、持久化或自动修复能力。
- 禁脚本结果来自 Chromium sandbox 禁止 iframe 脚本，不等同于验证所有浏览器的全局 JavaScript 设置。
- 浏览器观察只覆盖本机 Headless Chromium；未覆盖 Firefox、Safari/WebKit、真实移动设备或辅助技术。
- 未做键盘顺序、焦点可见性、颜色对比度、文本缩放或屏幕阅读器专项验收；这些不能由本次状态测试推定通过。
- 未部署到 GitHub Pages，未验证发布后的来源链接或 project-page base path。

## 未验证假设

- 假设当前中文状态文案和“清除筛选”“重试”“继续阅读品牌文案基线”足以让目标读者理解下一步；尚无真人可用性证据。
- 假设当前本地子串筛选足以演示无匹配状态；它不是对未来全站搜索、组合筛选或索引设计的批准。
- 假设出错后显示全部静态 token、隐藏增强控件是适合本主题的恢复策略；更长内容和更复杂交互下的适用性尚未验证。
- 假设本原型使用的事件处理与重试方式适合目标浏览器；目前只有上述 Chromium 实测，未形成跨浏览器结论。
