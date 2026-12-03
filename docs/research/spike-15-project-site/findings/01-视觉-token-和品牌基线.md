# 任务 1.10：视觉 token 和品牌基线收尾记录

## 范围与结论边界

本记录只收尾 `spike-15-project-site` 的任务 1.10，汇总任务 1.1–1.9 已提交的本地材料与本次实际复验结果。当前产物是**可替换的 Phase-0 静态研究原型**，不是已批准的 Specry 品牌手册、设计系统、无障碍合规声明或生产架构。范围依据为 [`proposal.md:24-26`](../../../../openspec/changes/spike-15-project-site/proposal.md)，隔离、标准库、合成数据和证据记录约束依据为 [`design.md:19-24`](../../../../openspec/changes/spike-15-project-site/design.md)。

本次只新增本记录；没有修改 OpenSpec 产物、任务勾选状态、站点实现、其他 worker 材料或根目录配置，也没有提交、推送、调用外部模型、付费 API 或公网服务。

## 实现边界

- 内容入口是 [`01-视觉-token-和品牌基线.json`](../../../../spikes/spike-15-project-site/site/assets/data/01-视觉-token-和品牌基线.json)。仓库事实、契约要求、本地观察、合成 token、Unknown、限制和假设分别建模；token 标记为 `synthetic-exploratory-unapproved`，具体数值不是仓库品牌事实。
- [`render_site.py`](../../../../spikes/spike-15-project-site/render_site.py) 从本地 JSON 确定性生成 [`site/index.html`](../../../../spikes/spike-15-project-site/site/index.html) 和 [`tokens.css`](../../../../spikes/spike-15-project-site/site/assets/css/tokens.css)。Python 只用于本地生成与检查，已生成页面不需要构建服务器。
- [`site.css`](../../../../spikes/spike-15-project-site/site/assets/css/site.css) 提供共享导航、焦点、窄屏/宽屏和减少动态效果样式；[`brand-interactions.js`](../../../../spikes/spike-15-project-site/site/assets/js/brand-interactions.js) 只增强本地 token 筛选、分组、状态和恢复。无脚本时，事实、来源和 token 仍直接存在于 HTML。
- 当前主题只有这一页及其本地 CSS、JavaScript、JSON。这里不宣称已完成任务 1.11–1.18 的全站搜索索引、组合筛选、深链接专项验证或最终 site artifact 收尾。
- 来源链接按**当前仓库工作树**解析；只部署 `site/` 不会自动带上仓库 Markdown 来源。本记录不把本地文件存在性等同于 GitHub Pages 发布后来源链接可用。

## 事实来源

下表只转述本地仓库材料；`MUST` 是契约要求，不是已经通过验收的事实。

| ID | 类型 | 本地事实或要求 | Source |
| --- | --- | --- | --- |
| F-01 | 仓库事实 | 项目名称为 Specry，本 Spike 的目标物是项目与研究展示站。 | [`proposal.md:5`](../../../../openspec/changes/spike-15-project-site/proposal.md) |
| F-02 | 仓库目标 | 站点目标包括精致、响应式、可访问和 GitHub Pages 静态托管。 | [`proposal.md:5`](../../../../openspec/changes/spike-15-project-site/proposal.md)、[`spec.md:3-5`](../../../../openspec/changes/spike-15-project-site/specs/project-site/spec.md) |
| F-03 | 契约要求 | 页面须区分事实、探索结果、假设和未决选择，并链接来源、标明证据边界。 | [`spec.md:9-16`](../../../../openspec/changes/spike-15-project-site/specs/project-site/spec.md) |
| F-04 | 契约要求 | 核心导航须支持键盘、可见焦点、可访问名称及窄屏/宽屏可读布局。 | [`spec.md:27-34`](../../../../openspec/changes/spike-15-project-site/specs/project-site/spec.md) |
| F-05 | 契约要求 | 静态资源须适配 repository project-page 路径，不依赖构建服务器或外部运行时。 | [`spec.md:36-43`](../../../../openspec/changes/spike-15-project-site/specs/project-site/spec.md) |
| F-06 | 设计约束 | 使用标准库和确定性合成数据，按主题记录来源、观察、假设和限制。 | [`design.md:19-24`](../../../../openspec/changes/spike-15-project-site/design.md) |
| F-07 | 范围事实 | 本工作是可替换的 Phase-0 研究，不批准产品架构或生产 API。 | [`proposal.md:24-26`](../../../../openspec/changes/spike-15-project-site/proposal.md) |

主题的初始事实、Unknown 和验收口径见 [`topics/01-视觉-token-和品牌基线.md`](../topics/01-视觉-token-和品牌基线.md)。后续专项证据分别见：

- [`渐进增强记录`](01-视觉-token-和品牌基线-progressive-enhancement.md)：原生链接、`details/summary`、无脚本内容和增强状态。
- [`响应式记录`](01-视觉-token-和品牌基线-responsive.md)：320 × 800、1440 × 900 与 `prefers-reduced-motion` 检查。
- [`状态记录`](01-视觉-token-和品牌基线-states.md)：空数据、无匹配、运行错误和恢复路径。
- [`可访问性记录`](01-视觉-token-和品牌基线-accessibility.md)：键盘、AX tree、语义结构、局部对比度及人工检查清单。
- [`静态安全记录`](01-视觉-token-和品牌基线-static-safety.md)：`eval`、远程脚本和绝对站点根路径的限定静态检查。

## 本次本地观察

运行环境为 Python 3.14.4、Node.js v24.22.3、Chromium 158.0.8127.0。以下均为任务 1.10 本次从仓库根目录实际执行的结果，而不是转抄此前记录的通过声明。

1. 完整 Python unittest discovery 实际运行 **34 项**，结果为 `OK`、退出码 0。覆盖标题、唯一主区、来源链接、本地资源、可重复生成、转义、渐进增强、状态、响应式静态断言、可访问性静态断言及任务 1.9 安全/路径检查。
2. JavaScript 交互套件实际运行 **12 项**，`pass 12`、`fail 0`。
3. Chromium 键盘、可访问名称和语义套件实际运行 **4 项**，`pass 4`、`fail 0`；本次输出观察到 36 个有名称的交互节点和 4 个表格。该结果不是屏幕阅读器实测。
4. 本地浏览器 harness 在随机回环端口实际复验：交互页 `#result` 与 `#no-script-result` 均为 `pass`；默认动效及强制减少动态效果两轮响应式页的 `#summary`、`#narrow-result`、`#wide-result` 均为 `pass`。三个 Chromium 进程退出码均为 0，检查后本地服务器已关闭。
5. 本地内容 JSON 经 `python -m json.tool` 解析，退出码 0。
6. 当前页面的来源链接指向上述四个仓库来源文件；导航、片段、JSON、CSS 和 JavaScript 引用也都指向本地页面、片段或文件。最终链接审计结果记录于下方“链接可追溯性”。

这些观察只适用于当前合成页面和上述本地工具链，不能外推为真实用户、其他浏览器或已部署站点的结论。

## 复现命令

### 数据与完整 Python 测试

```sh
python -m json.tool spikes/spike-15-project-site/site/assets/data/01-视觉-token-和品牌基线.json >/dev/null
python -m unittest discover -s spikes/spike-15-project-site/tests -v
```

只复验任务 1.8–1.9 的 ASCII discovery 别名时，可运行：

```sh
python -m unittest discover -s spikes/spike-15-project-site/tests -p 'test_site_01_static.py' -v
```

### JavaScript 与 Chromium 自动化

```sh
node --test spikes/spike-15-project-site/tests/brand-interactions.test.cjs
node --test spikes/spike-15-project-site/tests/browser_accessibility.test.cjs
```

第二个命令自行启动随机端口的回环服务器和本机 Chromium，并清理其位于本 Spike 测试目录内的临时浏览器配置；无需公网。

### 交互与响应式 harness

在一个终端启动仅绑定回环地址的服务：

```sh
python -m http.server 8765 --bind 127.0.0.1 --directory spikes/spike-15-project-site
```

在另一个终端运行：

```sh
chromium --headless=new --no-sandbox --disable-gpu --disable-dev-shm-usage --disable-background-networking --window-size=1280,900 --virtual-time-budget=4000 --dump-dom http://127.0.0.1:8765/tests/browser_interaction_harness.html
chromium --headless=new --no-sandbox --disable-gpu --disable-dev-shm-usage --disable-background-networking --window-size=1600,1000 --virtual-time-budget=4000 --dump-dom http://127.0.0.1:8765/tests/browser_responsive_harness.html
chromium --headless=new --no-sandbox --disable-gpu --disable-dev-shm-usage --disable-background-networking --force-prefers-reduced-motion --window-size=1600,1000 --virtual-time-budget=4000 --dump-dom http://127.0.0.1:8765/tests/browser_responsive_harness.html
```

检查第一条输出的 `#result`、`#no-script-result`，以及后两条输出的 `#summary`、`#narrow-result`、`#wide-result` 是否均为 `data-status="pass"`，然后停止服务器。`--dump-dom` 自身不会因 harness 状态为 `fail` 而必然返回非零退出码，不能只看进程退出状态。

## 链接可追溯性

- 页面 `.source-link` 使用相对路径回到仓库根目录下的 `openspec/` 和 `docs/research/`；[`test_site_01-视觉-token-和品牌基线.py`](../../../../spikes/spike-15-project-site/tests/test_site_01-视觉-token-和品牌基线.py) 与 [`test_brand_baseline_semantics.py`](../../../../spikes/spike-15-project-site/tests/test_brand_baseline_semantics.py) 断言链接文字可见、无 scheme/netloc、非站点根绝对路径且目标文件存在。
- 本地资源由同一静态测试检查；生成页面的片段链接另在本次审计中核对目标 ID。JSON 中的 `source.path` 从仓库根目录解析，并核对引用行号不超出当前文件范围。
- 本记录及五份专项记录中的 Markdown 链接均相对各自文件解析；本次审计要求目标存在且仍位于当前仓库内，没有使用外部链接。

本次 Python 标准库审计的最终实际结果为：7 份主题文档中的 **78 个 Markdown 链接**全部解析到本地文件；页面的 **32 个 `href`/`src` 引用及本地片段**全部通过文件或目标 ID 检查；JSON 的 **27 个 `source.path`** 均指向本地文件且引用行号有效；**7 条事实均具有来源条目**。行号范围按仓库阅读器计入末尾空行的口径核对。

链接检查证明的是**当前工作树中的路径可追溯性**，不证明引文语义永远正确，也不证明只包含 `site/` 的发布产物能访问仓库研究文档。

## 限制

- Python 静态检查不是完整 HTML/CSS/JavaScript 解析、数据流分析、CSP 或全面 XSS 审计；任务 1.9 只覆盖其明确列出的词项和路径形式。
- 浏览器实测仅覆盖本机 Headless Chromium。未覆盖 Firefox、Safari/WebKit、真实移动设备、不同操作系统和中间断点。
- **未做屏幕阅读器实测**，也未验证 live-region 宣告、中文语音、表格导航或浏览/表单模式切换。自动键盘与 AX tree 检查不能替代人工和辅助技术验收。
- 响应式观察只覆盖 320 × 800 与 1440 × 900；未覆盖 200%/400% 缩放、文字放大、forced-colors 和全部焦点遮挡场景。既有截图中的中文方框字形不能作为中文可读性或视觉品质通过证据。
- 对比度只计算选定纯色 token 对两种表面的局部组合，不等于整页或完整 WCAG 合规。
- 未部署到 GitHub Pages，未在 repository project-page base path 下实测发布后资源、深链接或来源文档可达性。
- 当前内容、故障注入和交互数据均为合成材料；没有真实项目分布、真实用户资料或用户研究结论。

## 未验证事项 / Unknown

- 是否已有获批准的 Specry 标志、品牌色、语义色、主题要求、字体及授权规则仍未决定。
- 是否应复用其他 Spike 的局部样式仍未决定；重复出现的数值不构成品牌批准。
- 目标受众对“精致”、品牌感知和内容密度的偏好仍需真人评估。
- 初始简报中的 U-06 只获得局部后续证据：当前已观察若干对比度、焦点和减少动态效果行为，但缩放、屏幕阅读器和跨浏览器体验仍未关闭。初始 JSON 保留任务 1.1 快照，不应被读作“后续所有检查均未执行”。
- 只部署 `site/` 时应如何保留仓库来源的可访问副本，仍是发布设计问题；本任务没有选择方案。

## 未验证假设

- 假设当前少量语义 token 足以支撑这个单页原型；它是否适合更多页面和状态尚未验证。
- 假设系统字体栈适合目标环境的中英文与代码内容；当前环境的中文方框字形表明该假设不能视为通过。
- 假设“研究可追溯、边界可见”适合作为本 Spike 的视觉表达重点；这不是用户研究或品牌定位批准。
- 假设当前断点、局部子串筛选、批量操作后的焦点转移和错误恢复策略适合目标读者；尚未经过跨浏览器或真人可用性验证。
- 假设现有相对资源结构在预期 project-page base path 下保持可用；仍需后续深链接检查和实际部署证据。

## 验收映射

- **实现边界、事实来源、复现命令和未验证事项**：分别由上方独立小节记录，且探索结论未描述为已批准架构。
- **站点测试全通过**：本次完整 Python discovery 34 项、JavaScript 12 项、Chromium 自动化 4 项及三组浏览器 harness 均实际通过。
- **所有链接可追溯到本地材料**：页面来源/资源、JSON 来源路径及本记录 Markdown 链接均以本地文件、页面或片段为边界；最终审计结果见“链接可追溯性”。
