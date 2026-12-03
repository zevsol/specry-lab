# 任务 1.4：视觉 token 和品牌基线的渐进增强交互

## 范围与结论边界

本记录只覆盖 `spike-15-project-site` 的任务 1.4。实现是可替换的 Phase-0 静态原型，不是已批准的 Specry 设计系统、交互规范或生产架构。页面与测试仅使用本地合成 token 数据，不调用外部模型、付费 API 或公网服务。

## Source

| 类型 | 本地来源 | 与本任务的关系 |
| --- | --- | --- |
| 范围事实 | [`openspec/changes/spike-15-project-site/proposal.md:24-26`](../../../../openspec/changes/spike-15-project-site/proposal.md) | 原型属于 Phase-0 研究，不批准生产 API 或产品架构。 |
| 设计约束 | [`openspec/changes/spike-15-project-site/design.md:19-24`](../../../../openspec/changes/spike-15-project-site/design.md) | 使用标准库、确定性合成数据、隔离产物和 Python unittest discovery。 |
| 可访问性契约 | [`openspec/changes/spike-15-project-site/specs/project-site/spec.md:27-34`](../../../../openspec/changes/spike-15-project-site/specs/project-site/spec.md) | 交互最终需要键盘支持、可见焦点和可访问名称；本任务不宣称已完成后续专项验收。 |
| 静态部署契约 | [`openspec/changes/spike-15-project-site/specs/project-site/spec.md:36-43`](../../../../openspec/changes/spike-15-project-site/specs/project-site/spec.md) | 资源必须本地、可移植且不依赖外部运行时服务。 |
| 主题基线 | [`docs/research/spike-15-project-site/topics/01-视觉-token-和品牌基线.md:33-48`](../topics/01-视觉-token-和品牌基线.md) | token 数值与品牌表达均为合成、探索性候选。 |

## 原型组织

- [`render_site.py`](../../../../spikes/spike-15-project-site/render_site.py) 生成原生跳转链接、默认展开的 `<details>/<summary>`、初始隐藏的批量控制表单和 `<noscript>` 说明。
- [`site/index.html`](../../../../spikes/spike-15-project-site/site/index.html) 保留全部仓库事实、token、品牌基线、观察、限制、假设和来源链接；核心内容不是由 JavaScript 注入。
- [`site/assets/css/site.css`](../../../../spikes/spike-15-project-site/site/assets/css/site.css) 为原生分组显示“展开”或“收起”文字，并为链接、按钮和 summary 提供焦点样式。
- [`site/assets/js/brand-interactions.js`](../../../../spikes/spike-15-project-site/site/assets/js/brand-interactions.js) 只增强批量展开/收起、状态文本和重复操作按钮的 disabled 状态；无网络请求、第三方包或动态代码执行。
- [`tests/brand-interactions.test.cjs`](../../../../spikes/spike-15-project-site/tests/brand-interactions.test.cjs) 使用 Node 内置测试模块和合成 DOM 夹具覆盖空分组、全部展开、全部收起、部分展开、可逆操作及缺失目标。
- [`tests/test_brand_baseline_interactions.py`](../../../../spikes/spike-15-project-site/tests/test_brand_baseline_interactions.py) 使用 Python 标准库检查静态 fallback、本地 deferred 脚本和可见状态，并调用 JavaScript 单元测试。
- [`tests/browser_interaction_harness.html`](../../../../spikes/spike-15-project-site/tests/browser_interaction_harness.html) 是本地浏览器检查页；无脚本 iframe 使用 `sandbox="allow-same-origin"`，不提供 `allow-scripts`，因此 frame 内脚本被禁止，外层检查脚本仍可读取布局和状态。

## 本地观察

以下仅是上述合成页面在当前本地工具链中的观察，不外推为真实用户结论。

### 无 JavaScript 基线

1. 静态 HTML 中四个 token 分组都带 `open`，20 条 token 行直接存在；批量控制表单带 `hidden`。
2. `<noscript>` 明确说明全部 token 默认展开、每组可原生收起或展开、核心内容不需要脚本。
3. Chromium 的禁脚本 iframe 实测中，增强表单没有可见布局，四组均展开，20 条 token 行都有非零可见布局，fallback 说明可见。
4. 禁脚本时点击原生 summary 后，对应分组收起；CSS 状态文字由“收起”变为“展开”。

### 增强交互与可见状态

1. 初始化成功后才显示批量控制；初始状态为“4 组全部展开。”，重复的“全部展开”按钮禁用。
2. 全部收起后，四组原生 `open` 状态均关闭，状态文本明确显示“4 组全部收起”，重复的“全部收起”按钮禁用。
3. 单独展开一组后，状态文本显示展开数量和组名；再次全部展开可恢复初始状态。
4. 单元测试还观察到空分组、缺失控制目标和空目标列表保持惰性，不显示不完整增强控件。

## 复现命令与实际结果

运行环境：Python 3.14.4、Node.js v24.22.3、Chromium 158.0.8127.0。所有命令均从仓库根目录执行。

### Python discovery

```bash
python -m unittest discover -s spikes/spike-15-project-site/tests -v
```

实际结果：`Ran 11 tests`，`OK`。其中交互测试 4 项、语义与生成测试 7 项；交互测试内部调用的 7 项 JavaScript 测试也通过。

### JavaScript 单元测试

```bash
node --test spikes/spike-15-project-site/tests/brand-interactions.test.cjs
```

实际结果：`tests 7`、`pass 7`、`fail 0`。

### 本地 Chromium 浏览器检查

先在一个终端启动仅绑定回环地址的静态服务器：

```bash
python -m http.server 8765 --bind 127.0.0.1 --directory spikes/spike-15-project-site
```

再在另一个终端运行：

```bash
chromium --headless --no-sandbox --disable-gpu --disable-background-networking --log-level=3 --virtual-time-budget=2000 --dump-dom http://127.0.0.1:8765/tests/browser_interaction_harness.html
```

实际结果：`#result` 为 `data-status="pass"`，13 项增强交互检查全部 `PASS`；`#no-script-result` 为 `data-status="pass"`，7 项禁脚本检查全部 `PASS`。测试后已停止本地服务器。

## 任务 1.4 验收映射

- **脚本关闭时核心内容仍可读**：静态结构检查和 Chromium 禁脚本 iframe 均确认核心 token 直接存在且默认展开；浏览器中还测量了 20 条 token 行的可见布局和 fallback 的可见性。
- **交互状态可见**：无脚本时原生分组显示“展开/收起”；增强后另有全部、部分、收起状态文本以及重复操作按钮的 disabled 状态。
- **优先原生链接/表单和无依赖 JavaScript**：跳转使用片段链接，逐组交互使用 `<details>/<summary>`，批量控制使用表单按钮；脚本只使用浏览器 API，测试只使用 Python 与 Node 内置模块。

## 限制

- 浏览器观察只覆盖本机 headless Chromium。未实测 Firefox、Safari/WebKit、移动浏览器或不同操作系统。
- 禁脚本观察来自禁止 frame 脚本的 Chromium sandbox，不等同于逐项验证各浏览器的全局 JavaScript 设置。
- 浏览器检查通过脚本调用 `.click()`，没有进行人工键盘、焦点顺序、触摸或屏幕阅读器实测；状态文本的 live-region 宣告也未验证。
- 未测量窄屏/宽屏横向溢出、颜色对比度、缩放或减少动态效果；这些属于后续专项任务。
- 未部署到 GitHub Pages，未验证发布后的来源链接、深链接或 project-page base path。
- 浏览器 harness 不计入 Python unittest discovery 的 11 项测试，避免把本机浏览器变成标准库静态测试的隐含依赖。

## 未验证假设

- 假设目标浏览器对 `<details>/<summary>`、片段跳转和 `hidden` 的行为与本次 Chromium 观察一致；跨浏览器行为仍待验证。
- 假设“展开/收起”文字和批量状态文本对目标用户足够清楚；尚未进行真人可用性评估或辅助技术检查。
- 假设批量展开/收起是该主题有价值的增强；当前合成页面不能证明真实研究目录也需要相同控制。
- 假设禁脚本时始终展开全部内容是合适默认；更长真实内容下的阅读效率尚未验证。
