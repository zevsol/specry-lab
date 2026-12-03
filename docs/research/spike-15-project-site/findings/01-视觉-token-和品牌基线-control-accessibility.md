# 任务 1.15：视觉 token 和品牌基线控件专项检查

## 范围与结论边界

本记录只覆盖 `spike-15-project-site` 的任务 1.15，逐项检查当前主题原型的 **keyboard order、focus visibility 和 accessible name**。页面与测试仍是可替换的 Phase-0 合成原型，不是已批准的 Specry 设计系统、交互规范、无障碍合规结论或生产架构。

本次没有修改页面 HTML、CSS 或交互 JavaScript 的行为；只修正既有 Chromium 检查中遗漏“Token 分组”下拉框的旧顺序预期，补充对应断言，并记录本次实测。所有输入均为本地合成数据，浏览器只加载测试自行启动的回环静态服务器；未调用外部模型、付费 API 或公网服务。

**本次执行的是自动化浏览器检查，不是人工逐项键盘验收；未做屏幕阅读器实测。** 下文不会把 DevTools 键事件、计算样式或 Chromium 可访问性树描述成人工视觉验收或辅助技术朗读结果。

## Source

| 类型 | 本地来源 | 用途 |
| --- | --- | --- |
| 任务范围 | [`openspec/changes/spike-15-project-site/tasks.md`](../../../../openspec/changes/spike-15-project-site/tasks.md) | 任务 1.15 要求分别检查 keyboard order、focus visibility、accessible name，并声明实测边界。 |
| 可访问性契约 | [`openspec/changes/spike-15-project-site/specs/project-site/spec.md`](../../../../openspec/changes/spike-15-project-site/specs/project-site/spec.md) | 键盘导航需要可见焦点和可访问名称。 |
| 研究边界 | [`openspec/changes/spike-15-project-site/proposal.md`](../../../../openspec/changes/spike-15-project-site/proposal.md)、[`design.md`](../../../../openspec/changes/spike-15-project-site/design.md) | 结果仅属于隔离、可替换的 Spike，使用确定性合成数据并记录限制。 |
| 当前页面与控件 | [`site/index.html`](../../../../spikes/spike-15-project-site/site/index.html)、[`site/assets/js/brand-interactions.js`](../../../../spikes/spike-15-project-site/site/assets/js/brand-interactions.js) | 核对原生链接、搜索框、分组下拉框、按钮和 `<summary>` 的 DOM 顺序、名称来源及焦点恢复行为。 |
| 焦点样式 | [`site/assets/css/site.css`](../../../../spikes/spike-15-project-site/site/assets/css/site.css) | 核对 `:focus-visible` 样式来源；实际计算值由浏览器检查读取。 |
| 本次检查实现 | [`tests/browser_accessibility.test.cjs`](../../../../spikes/spike-15-project-site/tests/browser_accessibility.test.cjs) | 使用 Chromium DevTools Protocol 执行 Tab、Shift+Tab、Enter、Space，读取焦点、计算样式和 AX tree。 |
| 既有基础与静态检查 | [`01-视觉-token-和品牌基线-accessibility.md`](01-视觉-token-和品牌基线-accessibility.md)、[`tests/test_brand_baseline_accessibility.py`](../../../../spikes/spike-15-project-site/tests/test_brand_baseline_accessibility.py) | 复用本地检查方法；静态名称来源和无正数 `tabindex` 检查不作为浏览器实测的替代。 |

## 检查方法

运行环境为 Python 3.14.4、Node.js v24.22.3、Chromium 158.0.8127.0。命令均从仓库根目录执行。

- **Keyboard order**：浏览器视口为 1280×900。测试通过 `Input.dispatchKeyEvent` 发送键事件并读取 `document.activeElement`。页头路径从重新加载后的第一次 Tab 开始；token 控件路径先用脚本把焦点放到“色彩”快速跳转链接，再发送后续键事件。合成无匹配关键词也是通过脚本赋值并派发 `input` 事件，不宣称由人工键入。
- **Focus visibility**：对测试明确调用了 `assertVisibleFocus()` 的停靠点，等待两个 animation frame 并最多继续等待滚动稳定；断言 `outline-style` 为 `solid`、宽度至少 3px、颜色为 `rgb(154, 52, 18)`、offset 至少 4px，且元素包围盒位于当前视口内。这里没有把元素包围盒检查扩大解释为人工确认了焦点轮廓完全无遮挡。
- **Accessible name**：通过 `Accessibility.getFullAXTree` 读取当前 Chromium AX tree，对 link、button、searchbox、combobox 和 DisclosureTriangle 检查非空名称，并精确核对关键控件名称。另以 Python 标准库检查 HTML 中链接/按钮文字、显式 label 和无正数 `tabindex`；静态检查与浏览器观察分别声明。

## 观察结果

### 1. Keyboard order

最终 Chromium 检查实际观察到以下顺序，均与断言一致：

1. **首次 Tab 与跳过链接**：第一次 Tab 到“跳到主要内容”；Enter 后 `main#main-content` 成为活动元素且 URL fragment 为 `#main-content`；下一次 Tab 到主区第一条事实来源链接。
2. **页头正向顺序**：重新加载后依次为“跳到主要内容” → `Specry Spike 15` → 当前页“品牌基线” → “事实来源” → “本地内容数据”。从“本地内容数据”按 Shift+Tab，实测依次返回“事实来源”和当前页“品牌基线”。
3. **快速跳转与批量控件**：从脚本设定的“色彩”起点继续 Tab，依次到“字体” → “空间与形状” → “动效候选” → “全部收起”。初始禁用的“全部展开”没有插入该路径。
4. **批量操作后的焦点恢复**：在“全部收起”按 Enter 后，四组收起且焦点转到“全部展开”；再按 Enter 后，四组展开且焦点返回“全部收起”。
5. **筛选、分组和清除**：从“全部收起”Tab 到“筛选 token”；设置合成无匹配条件后，下一次 Tab 实际到 **“Token 分组”下拉框**，再一次 Tab 才到“清除筛选”。在“清除筛选”按 Enter 后焦点回到搜索框，全部 20 条合成 token 恢复。
6. **清除后的正向与反向顺序**：清除后“清除筛选”重新禁用；从搜索框 Tab 依次到“Token 分组”和第一组 `<summary>`。第一组通过 Space 收起、再展开时焦点保持在原 `<summary>`；随后 Shift+Tab 依次返回“Token 分组”和“筛选 token”。
7. Python discovery 中的静态检查同时通过：页面没有正数 `tabindex`；这支持 DOM/原生顺序检查，但不等同于遍历了页面全部链接和全部状态。

**中间失败及处理**：修改测试前首次运行同一浏览器命令退出码为 1，结果为 `tests 4`、`pass 2`、`fail 2`。失败原因是旧断言在搜索框之后直接期待“清除筛选”，而实际活动元素是当前 DOM 中位于两者之间的 `<select id="token-group-filter">`。该结果暴露的是旧测试顺序预期遗漏控件；本次没有据此宣称页面存在键盘陷阱，也没有为让测试通过而重排页面。修正后测试显式经过该下拉框，并增加反向顺序、名称和焦点检查。

### 2. Focus visibility

- 最终检查对页头正反向停靠点、快速跳转后的 token 控件、搜索框、**“Token 分组”下拉框**、“清除筛选”、批量按钮焦点转移目标和第一组 `<summary>` 执行了计算样式与视口包围盒断言，全部通过。
- 通过条件为 `solid`、宽度至少 3px、颜色 `rgb(154, 52, 18)`、offset 至少 4px；这些值来自当前本地断言，不是人工视觉评分，也不是所有浏览器或显示设置的结论。
- 跳过链接另外通过 `transform` 为 `none` 或单位矩阵的检查，与其聚焦时进入视口的实现一致。
- Enter 激活批量按钮和清除按钮后，测试确认焦点去向；Space 操作 `<summary>` 后确认活动元素未丢失。焦点恢复和焦点样式是分别断言的，没有把其中一项通过当作另一项的替代证据。

### 3. Accessible name

- 最终 AX-tree 检查报告 **37 个具有非空名称的交互节点**，统计角色为 link、button、searchbox、combobox 和 DisclosureTriangle；这些角色中没有观察到空名称节点。
- 精确名称断言通过：搜索框为 **“筛选 token”**，分组下拉框为 **“Token 分组”**；按钮集合中分别存在 **“全部展开”**、**“全部收起”** 和 **“清除筛选”**。
- Python 静态检查通过所有链接和按钮具有文字或 `aria-label`、搜索框和下拉框具有对应显式 `<label>`、所有 `<summary>` 具有文字，以及导航和增强表单具有名称来源。
- 以上是当前 Chromium AX tree 与 HTML 名称来源的观察。**没有执行 NVDA、JAWS、VoiceOver 或其他屏幕阅读器实测，也没有记录实际朗读内容、顺序或语音提示。**

## 复现命令与本次实际结果

### Chromium 专项实测

```sh
node --test spikes/spike-15-project-site/tests/browser_accessibility.test.cjs
```

- 修正旧顺序断言前：退出码 1；`tests 4`、`pass 2`、`fail 2`，失败详情已在上文声明。
- 修正并补充断言后：退出码 0；`tests 4`、`pass 4`、`fail 0`、`cancelled 0`、`skipped 0`；诊断输出为 `AX tree: 37 named interactive elements, 4 tables`。
- 三个子检查分别通过：AX 名称与语义、跳过链接及正反向顺序、token 控件键盘激活与恢复；第四项计数是它们的顶层汇总。

### Python 标准库 discovery

```sh
python -m unittest discover -s spikes/spike-15-project-site/tests -v
```

实际结果：退出码 0；`Ran 42 tests in 0.636s`，最终 `OK`。该命令覆盖静态名称来源、焦点样式规则、无正数 `tabindex` 及既有主题回归；它不启动上述 Chromium 专项检查，因此两项命令的结果不互相替代。

## 任务 1.15 逐项验收映射

| 检查项 | 本地材料与实际证据 | 本次结论边界 |
| --- | --- | --- |
| Keyboard order | 本记录列出页头、快速跳转、批量按钮、搜索框、分组下拉框、清除按钮和首个分组的实际键事件顺序；最终专项检查 4/4 通过。 | 自动化关键路径，不是人工遍历全部链接、全部分组或全部动态状态。 |
| Focus visibility | 对被测停靠点执行计算样式和视口包围盒断言，并补充下拉框及批量恢复目标；最终专项检查通过。 | 不是人工视觉验收，不证明焦点在所有遮挡、缩放或显示模式下都清楚可见。 |
| Accessible name | 37 个目标角色交互节点名称非空；搜索框、下拉框和三个按钮有精确名称断言；42 项 Python 测试通过。 | Chromium AX tree 与静态来源检查，不是屏幕阅读器朗读实测。 |

## 限制

- 只实测本机 headless Chromium 158.0.8127.0、1280×900 默认样式环境；未实测 Firefox、Safari/WebKit、移动浏览器、其他操作系统、浏览器扩展或不同主题设置。
- **未做人工逐项键盘验收，也未做屏幕阅读器实测。** CDP 键事件不能证明人工操作感受、焦点是否易于辨认或辅助技术实际朗读效果。
- token 路径使用脚本设置“色彩”链接为起点，无匹配关键词也由脚本设置；没有宣称从页头人工连续遍历到所有 token 控件。
- 键盘路径没有遍历所有重复来源链接、其余三个 `<summary>`、下拉框选项的箭头键选择，以及隐藏状态下的“重试”和空数据恢复链接；这些项目不在本次通过声明内。
- 焦点可见性只覆盖实际调用断言的停靠点。元素包围盒位于视口内不能排除所有覆盖层、裁剪或轮廓外扩遮挡；未检查 200%/400% 缩放、文字放大、forced-colors、高对比度模式或窄屏焦点。
- AX-tree 的 37 个节点只反映最终检查时的可见页面状态；隐藏或禁用控件可能不会以相同方式出现，不能据此宣称所有动态状态都已做名称实测。
- 本次未部署到 GitHub Pages，未验证发布后的键盘、焦点或名称行为。

## 未验证假设

- 假设当前 DOM 顺序与目标读者的阅读和操作预期一致；本次只验证选定路径可按预期停靠，没有进行真人可用性评估。
- 假设“筛选 token”“Token 分组”等名称对目标读者足够清楚；AX tree 中存在名称不等于名称易懂，仍需目标用户和辅助技术验证。
- 假设当前焦点轮廓厚度、offset 和颜色足以满足实际使用场景的可见性；计算样式断言不能替代人工视觉、缩放和高对比度模式检查。
- 假设批量操作后的焦点转移策略符合用户预期；当前只确认焦点去向明确且没有留在被禁用按钮上，尚未比较其他策略。
- 假设其他浏览器会暴露相近的键盘顺序和 AX 名称；跨浏览器及辅助技术组合仍未验证。
