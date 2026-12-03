# 任务 1.7：视觉 token 和品牌基线的可访问性检查

## 范围与结论边界

本记录只覆盖 `spike-15-project-site` 的任务 1.7。页面、颜色与交互仍是可替换的 Phase-0 合成原型，不是已批准的 Specry 品牌规范、设计系统、无障碍合规声明或生产架构。所有输入均为本地合成数据，没有调用外部模型、付费 API 或公网服务。

**本次未做屏幕阅读器实测。** Chromium 可访问性树中的 role/name 与真实键盘事件只能作为浏览器层观察，不能替代 NVDA、JAWS、VoiceOver 等辅助技术的实际朗读、导航和交互验证。

## Source

| 类型 | 本地来源 | 用途 |
| --- | --- | --- |
| 范围事实 | [`openspec/changes/spike-15-project-site/proposal.md`](../../../../openspec/changes/spike-15-project-site/proposal.md) | 限定为可替换研究，不批准生产 API 或产品架构。 |
| 设计与测试约束 | [`openspec/changes/spike-15-project-site/design.md`](../../../../openspec/changes/spike-15-project-site/design.md) | 使用标准库、确定性合成数据、隔离产物和 Python unittest discovery。 |
| 键盘与名称契约 | [`openspec/changes/spike-15-project-site/specs/project-site/spec.md`](../../../../openspec/changes/spike-15-project-site/specs/project-site/spec.md) | 键盘导航需要可见焦点和可访问名称。 |
| 探索性主题基线 | [`docs/research/spike-15-project-site/topics/01-视觉-token-和品牌基线.md`](../topics/01-视觉-token-和品牌基线.md) | token 数值和品牌文案均不是已批准决定。 |
| 生成与页面实现 | [`render_site.py`](../../../../spikes/spike-15-project-site/render_site.py)、[`site/index.html`](../../../../spikes/spike-15-project-site/site/index.html) | 跳过导航、主区焦点目标、原生控件和语义结构。 |
| 样式与交互 | [`site/assets/css/site.css`](../../../../spikes/spike-15-project-site/site/assets/css/site.css)、[`site/assets/js/brand-interactions.js`](../../../../spikes/spike-15-project-site/site/assets/js/brand-interactions.js) | 焦点外观和按钮禁用前的焦点转移。 |
| 检查实现 | [`tests/test_brand_baseline_accessibility.py`](../../../../spikes/spike-15-project-site/tests/test_brand_baseline_accessibility.py)、[`tests/browser_accessibility.test.cjs`](../../../../spikes/spike-15-project-site/tests/browser_accessibility.test.cjs) | 标准库静态/对比度检查与独立 Chromium 键盘/AX-tree 检查。 |

## 检查方法与本地阈值

1. **静态结构**：使用 Python `html.parser` 检查唯一 ID、标题层级、landmark、section 标签来源、表头 scope、链接/按钮文字、输入框 label 和没有正数 `tabindex`。这些是可访问名称的静态来源，不是对名称计算算法的完整重新实现。
2. **浏览器名称与语义**：使用 Chromium DevTools Protocol 的 `Accessibility.getFullAXTree` 读取当前页面的 role/name；不据此推断任何屏幕阅读器的朗读顺序或语音提示。
3. **键盘**：使用 `Input.dispatchKeyEvent` 发送 Tab、Shift+Tab、Enter 和 Space，读取 `document.activeElement`、原生 `open` 状态和计算后的焦点样式。 token 控件用例先把焦点放到首个快速跳转链接作为测试起点，之后均使用真实键事件。
4. **对比度**：按 sRGB 线性化和相对亮度公式计算 `(L1 + 0.05) / (L2 + 0.05)`。本地探索性阈值是普通文字至少 4.5:1，必要控件边界及焦点与相邻表面至少 3:1；这些检查不构成完整 WCAG 认证。

## 观察结果

以下只描述当前合成页面和本地工具链中的最终观察。

### 键盘焦点与恢复

- 页面首个 Tab 停靠点是“跳到主要内容”。它只在聚焦时进入视口；Enter 后 `main#main-content` 获得焦点，下一次 Tab 到达主区内第一条事实来源链接。
- 重新加载后，自动检查观察到的起始顺序为：跳过链接 → 品牌链接 → 当前页“品牌基线” → “事实来源” → “本地内容数据”；Shift+Tab 可反向返回。
- 链接、按钮、搜索输入框和 summary 的计算样式均为 `3px solid rgb(154, 52, 18)`，`outline-offset` 为 4px。测试等待平滑滚动结束后确认被测焦点进入视口，没有把瞬时滚动中的离屏位置当作通过。
- 初始“全部展开”和“清除筛选”为 disabled，Tab 会跳过它们。快速跳转后的关键顺序为“全部收起” → “筛选 token” → 第一组 summary。
- 激活“全部收起”后，脚本在禁用该按钮前把焦点转到“全部展开”；反向操作把焦点转回“全部收起”。这避免当前操作按钮被禁用后没有明确的键盘焦点去向。
- 输入合成关键词 `不存在的-token` 后，Tab 到达“清除筛选”；Enter 恢复全部 20 条 token 并把焦点交还搜索框。summary 获得焦点后，Space 可收起、再次 Space 可展开，焦点保持在原 summary。

### 可访问名称与语义结构

- Chromium AX tree 中观察到 36 个具有非空名称的交互节点，覆盖 link、button、searchbox 和 DisclosureTriangle；搜索框名称为“筛选 token”，三个增强按钮分别具有可见文字名称。
- 页面暴露一个 main、一个 banner、一个 contentinfo 和一个名为“主导航”的 navigation；增强表单名为“Token 筛选与分组显示控制”。
- 四组 `<details>/<summary>` 均暴露为 DisclosureTriangle。四个表格具有列标题和 20 个行标题；静态检查同时要求每个 `<th>` 使用 `scope="col"` 或 `scope="row"`。
- 静态检查覆盖唯一 `h1`、不向后跳级的标题、带可解析 `aria-labelledby` 的 section、所有链接和按钮的文字或 `aria-label`，以及搜索输入框的显式 `<label for="token-filter">`。
- 没有正数 `tabindex`。只有主区使用 `tabindex="-1"` 作为跳过链接的编程焦点目标，没有重排原生 Tab 顺序。

### 最终 token 对比度

下表数值由本地 Python 计算，四舍五入到小数点后三位。普通文字两列均使用 4.5:1 阈值；边界和焦点两列均使用 3:1 阈值。

| Token / 用途 | 色值 | 对 `#FFFFFF` | 对 `#F5F7FB` | 本地结果 |
| --- | --- | ---: | ---: | --- |
| `text-primary` / 主要文字 | `#172033` | 16.268:1 | 15.168:1 | 通过 4.5:1 |
| `text-secondary` / 次要文字 | `#445069` | 8.086:1 | 7.539:1 | 通过 4.5:1 |
| `accent-primary` / 链接与强调 | `#1D4ED8` | 6.702:1 | 6.248:1 | 通过 4.5:1 |
| `border-default` / 必要控件边界 | `#748094` | 3.994:1 | 3.724:1 | 通过 3:1 |
| `focus-visible` / 焦点邻接色 | `#9A3412` | 7.307:1 | 6.813:1 | 通过 3:1 |

修改前的合成 `border-default=#C4CEDC` 对白色和页面背景分别只有 1.590:1 与 1.482:1，未达到本任务为必要控件边界设定的 3:1 阈值，因此改为 `#748094`。这只是针对当前原型观察的局部修正，不代表该颜色已获品牌批准，也不证明每个未来组件都适用同一边界色。

## 可逐步执行的键盘检查

以下清单可由审阅者手工逐步复现；**本次没有宣称已由人工逐项执行或通过**。自动覆盖范围以“观察结果”和浏览器测试命令为准，不能用自动化代替人工感受焦点是否清楚、易被遮挡或容易迷失。

准备：在仓库根目录启动仅绑定回环地址的服务，然后用浏览器打开 `http://127.0.0.1:8765/site/index.html`。测试后停止服务。

```sh
python -m http.server 8765 --bind 127.0.0.1 --directory spikes/spike-15-project-site
```

1. **首次 Tab 与跳过链接**：重新打开页面，不点击页面内容；按一次 **Tab**。预期：“跳到主要内容”进入视口，焦点轮廓完整可见，且不是只靠颜色变化表示焦点。
2. **跳到主区**：按 **Enter**。预期：页面定位到主区且主区获得焦点；再按 **Tab**，焦点进入主区第一条来源链接，而不是重新经过整组页头导航。
3. **页头正向顺序**：重新加载页面，从首个 Tab 开始逐次按 **Tab**。预期顺序为“跳到主要内容” → `Specry Spike 15` → “品牌基线” → “事实来源” → “本地内容数据”；每一步均有可见焦点。
4. **反向顺序**：在“本地内容数据”上连续按 **Shift+Tab**。预期按相反顺序返回“事实来源”和“品牌基线”，无焦点陷阱或突然跳到页面外。
5. **来源与快速跳转**：继续按 **Tab** 穿过来源链接，到达“色彩 / 字体 / 空间与形状 / 动效候选”。逐项检查焦点是否被卡片、表格或视口边缘遮挡；在快速跳转链接上按 **Enter**，预期目标标题进入视口且原链接文字仍可辨认。
6. **增强控件初始顺序**：从“色彩”快速跳转链接继续按 **Tab**。预期依次经过“字体”“空间与形状”“动效候选”“全部收起”“筛选 token”和第一组 summary；初始禁用的“全部展开”“清除筛选”不进入顺序。
7. **批量收起与展开**：在“全部收起”按 **Enter**。预期四组收起且焦点转到“全部展开”；再按 **Enter**，预期四组展开且焦点返回“全部收起”，读者不需要用鼠标重新定位。
8. **无匹配恢复**：在“筛选 token”输入合成关键词 `不存在的-token`，然后按 **Tab** 到“清除筛选”并按 **Enter**。预期先出现无匹配说明，清除后全部 token 恢复、说明消失且焦点回到搜索框。
9. **原生分组**：从搜索框按 **Tab** 到第一组 summary；分别用 **Space** 和 **Enter** 收起、展开。预期组状态和“展开/收起”文字同步，焦点保持在同一 summary，页面不会意外滚动到顶部。
10. **全程反向退出**：对以上各状态使用 **Shift+Tab** 反向返回。预期没有键盘陷阱；若出现错误、重试或空数据恢复控件，也应能用 Tab 到达并用 Enter 激活，激活后的焦点位置应可从可见状态判断。

## 复现命令与实际结果

运行环境：Python 3.14.4、Node.js v24.22.3、Chromium 158.0.8127.0。命令均从仓库根目录执行；浏览器测试自行启动随机端口的回环静态服务器，并在结束后清理其位于本 Spike 测试目录内的临时浏览器配置。

### 生成与数据解析

```sh
python spikes/spike-15-project-site/render_site.py
python -m json.tool spikes/spike-15-project-site/site/assets/data/01-视觉-token-和品牌基线.json
```

实际结果：两个命令退出码均为 0；生成器同步更新了页面中的 token 值和 CSS token 文件。

### JavaScript 交互单元测试

```sh
node --test spikes/spike-15-project-site/tests/brand-interactions.test.cjs
```

实际结果：`tests 12`、`pass 12`、`fail 0`；其中新增用例覆盖激活按钮禁用前及清除筛选后的焦点去向。

### Chromium 键盘与 AX-tree 检查

```sh
node --test spikes/spike-15-project-site/tests/browser_accessibility.test.cjs
```

实际结果：`tests 4`、`pass 4`、`fail 0`。三组子检查分别覆盖 AX 名称与语义、跳过链接及正反向顺序、token 控件焦点与恢复；顶层测试汇总它们的结果。第一次运行为发现问题的中间结果，不计入最终通过声明。

### 既有交互与响应式浏览器回归

在 `python -m http.server 8765 --bind 127.0.0.1 --directory spikes/spike-15-project-site` 运行期间，按既有研究记录中的 Chromium 命令分别加载 `browser_interaction_harness.html` 和 `browser_responsive_harness.html`；响应式检查分别使用默认动效和 `--force-prefers-reduced-motion`。解析 `--dump-dom` 的状态后停止本地服务器。

实际结果：交互页的 `#result`、`#no-script-result` 均为 `data-status="pass"`；两轮响应式页的 `#summary`、`#narrow-result`、`#wide-result` 均为 `data-status="pass"`。交互命令的 stderr 另出现一次 `Hash Manager Error : 1`，但退出和页面断言成功；本记录不据此推断该 Chromium 内部诊断的原因或影响。

### Python discovery

```sh
python -m unittest discover -s spikes/spike-15-project-site/tests -v
```

实际结果：`Ran 26 tests`，最终 `OK`。其中任务 1.7 新增 7 项 Python 检查；交互测试内部再次调用 JavaScript 套件并确认 12 项通过。

## 任务 1.7 验收映射

- **键盘焦点**：提供首屏跳过链接、无正数 `tabindex`、明确焦点样式、按钮禁用前的焦点转移，以及可逐步执行的人工键盘清单。
- **可访问名称**：静态检查所有交互控件的名称来源，并在 Chromium AX tree 中核对实际浏览器 role/name；没有把它描述为屏幕阅读器朗读结果。
- **语义结构**：检查 main/banner/contentinfo/navigation、标题、命名 section、原生 details/summary 和表格 scope。
- **对比度**：记录算法、阈值、修改前缺口和最终十组 token/表面计算结果，并用边界案例测试算法。
- **明确限制**：本记录多处明确标注**未做屏幕阅读器实测**，且没有把自动键盘或 AX-tree 观察写成完整无障碍合规结论。

## 限制

- 浏览器观察只覆盖本机 Headless Chromium 158.0.8127.0。未实测 Firefox、Safari/WebKit、移动浏览器、不同操作系统或浏览器扩展。
- **未做屏幕阅读器实测**，也未验证 live-region 宣告、浏览/表单模式切换、朗读标点、中文语音、表格导航或 Landmark 导航体验。
- CDP 发送的是浏览器接收的真实键事件，但不是人工逐项键盘验收。token 控件用例使用脚本设置测试起点，不能据此声称已经从页头手工遍历所有来源链接。
- 焦点检查覆盖关键控件与计算样式，没有覆盖所有链接、200%/400% 缩放、文字放大、forced-colors/Windows 高对比度模式或焦点被固定内容遮挡的全部场景。
- 对比度只计算列出的纯色 token 对两种表面。没有审计所有 hover/active/disabled 合成色、抗锯齿、字体粗细、背景图、未来组件或真实内容的组合；通过十组计算不等于整页或完整 WCAG 合规。
- `border-default` 的全局变深也会影响卡片和表格分隔线；本次只证明其满足局部数值阈值，没有完成视觉品质或每个边界是否属于必要信息的评估。
- 未部署到 GitHub Pages，未验证发布后的键盘行为、来源链接或 project-page base path。

## 未验证假设

- 假设 3px 焦点轮廓和 4px offset 在目标浏览器、缩放和高对比度设置下都足够明显；当前只有 Chromium 默认样式环境的局部证据。
- 假设“跳到主要内容”、按钮、筛选和分组名称对目标读者清楚；尚未经过真人可用性评估或屏幕阅读器用户验证。
- 假设批量操作后把焦点转移到反向操作按钮符合用户预期；它避免了焦点停在 disabled 控件上，但尚未比较其他焦点管理策略。
- 假设 `#748094` 可作为当前原型的共享边界候选；它仍是合成值，是否适合未来所有语义组件和品牌视觉仍未决定。
- 假设 Chromium AX tree 中的名称和角色能在其他浏览器形成近似结构；跨浏览器及辅助技术组合尚未验证。
