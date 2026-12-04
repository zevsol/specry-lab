# 任务 1.14：视觉 token 和品牌基线的无 JavaScript fallback

## 范围与结论边界

本记录只覆盖 `spike-15-project-site` 的任务 1.14。结果属于可替换的 Phase-0 探索原型，不是已批准的 Specry 品牌规范、站点架构、通用状态模型或生产错误处理规范。实现和测试只使用当前仓库文件与本地合成数据，没有调用外部模型、付费 API 或公网服务，也没有修改任务勾选状态。

## Source

- 探索范围与可替换边界：[`openspec/changes/spike-15-project-site/proposal.md`](../../../../openspec/changes/spike-15-project-site/proposal.md)。
- 标准库、合成数据与可复现要求：[`openspec/changes/spike-15-project-site/design.md`](../../../../openspec/changes/spike-15-project-site/design.md)。
- 静态内容、来源与可访问性契约：[`openspec/changes/spike-15-project-site/specs/project-site/spec.md`](../../../../openspec/changes/spike-15-project-site/specs/project-site/spec.md)。
- 验收原文：[`openspec/changes/spike-15-project-site/tasks.md`](../../../../openspec/changes/spike-15-project-site/tasks.md) 中任务 1.14。
- 既有状态实现及证据边界：[`01-视觉-token-和品牌基线-states.md`](01-视觉-token-和品牌基线-states.md)。

## 原型补充

- [`render_site.py`](../../../../spikes/spike-15-project-site/render_site.py) 继续把事实、token、品牌文案和来源直接生成到 HTML；增强表单保持初始 `hidden`，token 分组保持原生 `details open`。无脚本说明现在包含可直达仓库事实、品牌文案、事实来源和本地 JSON 的普通链接，不增加第二个导航 landmark。
- 正常数据的 `<noscript>` 说明保留空数据、无匹配、运行错误和重试的边界。合成空数据夹具改用“当前没有可显示的 token”，不再出现与实际 DOM 矛盾的“全部 token 默认展开”；空态、品牌文案和来源仍保留在静态 HTML 中。
- [`test_brand_baseline_no_script_fallback.py`](../../../../spikes/spike-15-project-site/tests/test_brand_baseline_no_script_fallback.py) 检查提交页面的全部核心事实、20 条合成 token、品牌原则与来源文本，检查 fallback 的相对链接、片段目标和本地文件，并覆盖空数据边界。
- [`browser_interaction_harness.html`](../../../../spikes/spike-15-project-site/tests/browser_interaction_harness.html) 增加禁脚本下核心区域可见、fallback 链接可见和品牌基线锚点可跳转的浏览器检查。
- 本主题没有异步数据请求，核心内容随首个 HTML 文档交付，因此未增加虚构的“加载”状态。脚本只增强筛选和批量展开，不负责生成核心内容。

## 观察结果

以下结果仅来自当前本地合成页面和工具链。

1. 新增的 3 项 Python 测试通过：正常页面在脚本执行前已包含所有核心文本；fallback 的 4 类原生链接可解析到现有片段或本地文件；空数据页面保留可见空态、品牌原则和数据链接，且没有错误的默认展开声明。
2. 完整 Python discovery 最终运行 42 项测试，全部通过。Python 套件内部也执行了既有 JavaScript 单元测试。
3. Headless Chromium 的增强交互结果为 `data-status="pass"`。sandbox 禁止 iframe 脚本后，无脚本检查为 11 项 `PASS`、0 项 `FAIL`：20 条 token 具有非零可见布局，事实、品牌文案和来源区域可见，增强控件保持隐藏，fallback 说明和链接可见，原生分组与品牌基线锚点可操作。
4. 空数据结论来自内存合成夹具的静态 HTML 检查；本次浏览器检查使用正常的 20 条合成 token，没有把仓库数据文件改为空数据。

## 复现命令与实际结果

运行环境：Python 3.14.4、Node.js v24.22.3、Chromium 158.0.8127.0。命令均从仓库根目录执行。

### 生成与完整测试

```sh
python spikes/spike-15-project-site/render_site.py
PYTHONDONTWRITEBYTECODE=1 python -m unittest discover -s spikes/spike-15-project-site/tests -v
```

实际结果：生成命令退出码为 0；最终测试输出 `Ran 42 tests` 和 `OK`。`PYTHONDONTWRITEBYTECODE=1` 只用于避免测试产生字节码差异，不是功能要求。

### 本地浏览器手工复现

```sh
python -m http.server 8765 --bind 127.0.0.1 --directory spikes/spike-15-project-site
```

在另一个终端运行：

```sh
chromium --headless=new --no-sandbox --disable-gpu --disable-dev-shm-usage --disable-background-networking --window-size=1280,900 --virtual-time-budget=4000 --dump-dom http://127.0.0.1:8765/tests/browser_interaction_harness.html
```

本次实际验证通过等效的随机回环端口本地 HTTP 服务运行同一 harness，并自动解析 `--dump-dom` 输出。`#result` 与 `#no-script-result` 均为 `data-status="pass"`；后者包含 11 项 `PASS`。手工运行时需检查输出状态，因为 Chromium 进程退出码本身不会在 harness 断言失败时可靠地变为非零。

## 限制

- Python 检查证明静态结构和链接目标存在，不能单独证明浏览器可读性；可见布局与锚点操作只由上述 Headless Chromium 检查补充。
- 禁脚本结果来自 Chromium sandbox 禁止 iframe 脚本，不等同于所有浏览器的全局 JavaScript 设置；未覆盖 Firefox、Safari/WebKit、真实移动设备或辅助技术。
- 未进行屏幕阅读器、键盘顺序、焦点可见性、对比度、文本缩放或真人阅读理解专项验收；本记录不推定这些项目通过。
- 空数据仅由内存夹具验证，没有部署独立空数据站点。脚本文件缺失、样式加载失败和慢速网络也未做专项故障注入。
- 未部署到 GitHub Pages，未验证发布后的来源链接、JSON 展示方式或 project-page base path；本地静态路径检查不构成部署验收。
- “无加载状态”只描述当前无异步数据请求的局部原型，不是对未来 Specry 页面或数据源的设计决定。

## 未验证假设

- 假设“阅读仓库事实”“阅读品牌文案基线”“查看事实来源”和“打开本地内容数据”足以让目标读者理解恢复路径；尚无真人可用性证据。
- 假设直接打开本地 JSON 对需要检查源数据的读者有帮助；不同浏览器的 JSON 展示和可访问性尚未验证。
- 假设原生 `details`、链接和片段跳转适合目标浏览器；当前只有上述 Chromium 实测，未形成跨浏览器结论。
- 假设保持核心内容直接内嵌、脚本仅做增强适合本主题；更长内容、其他主题或未来异步数据是否适用仍待独立探索，不构成就绪的 Specry 架构建议。
