# 视觉 token 和品牌基线

## 范围与标注规则

本简报只对应 `spike-15-project-site` 的任务 1.1，为可替换的 Phase-0 静态站点原型整理事实、证据缺口和后续验收口径。它不是已批准的 Specry 品牌手册、设计系统或生产架构。

- **仓库事实**：当前仓库文件直接陈述的名称、目标或契约；契约中的 `MUST` 表示待实现要求，不代表已经实现或验证。
- **本地观察**：对当前仓库静态文件的可读观察，不等同于浏览器渲染、用户研究或品牌批准。
- **探索性基线**：供本 Spike 后续原型使用的候选组织方式，可以被替换，不升格为产品决定。
- **Unknown**：当前材料不能回答、仍需证据或有权者决定的问题。

## Source

### 仓库事实与约束

| ID | 类型 | 事实或要求 | Source |
| --- | --- | --- | --- |
| F-01 | 仓库事实 | 项目名称为 **Specry**；本 Spike 的目标物是项目与研究展示站。 | [`openspec/changes/spike-15-project-site/proposal.md:5`](../../../../openspec/changes/spike-15-project-site/proposal.md) |
| F-02 | 仓库事实 | 站点目标是精致、响应式、可访问，并可静态托管到 GitHub Pages；这些是体验与部署目标，不是视觉验收结果。 | [`openspec/changes/spike-15-project-site/proposal.md:5`](../../../../openspec/changes/spike-15-project-site/proposal.md)、[`openspec/changes/spike-15-project-site/specs/project-site/spec.md:3-5`](../../../../openspec/changes/spike-15-project-site/specs/project-site/spec.md) |
| F-03 | 契约要求 | 页面必须区分仓库事实、探索结果、假设和未决产品选择；研究页面需要来源链接和证据边界。 | [`openspec/changes/spike-15-project-site/specs/project-site/spec.md:9-16`](../../../../openspec/changes/spike-15-project-site/specs/project-site/spec.md) |
| F-04 | 契约要求 | 核心导航须支持键盘，交互需要可见焦点和可访问名称，窄屏与宽屏都应可读。 | [`openspec/changes/spike-15-project-site/specs/project-site/spec.md:27-34`](../../../../openspec/changes/spike-15-project-site/specs/project-site/spec.md) |
| F-05 | 契约要求 | 静态产物须适配 repository project-page 路径，不依赖构建服务器或外部运行时服务。 | [`openspec/changes/spike-15-project-site/specs/project-site/spec.md:36-43`](../../../../openspec/changes/spike-15-project-site/specs/project-site/spec.md) |
| F-06 | 设计约束 | 本 Spike 使用仓库内容、标准库和确定性合成数据，不自行增加服务依赖；各主题须记录来源、观察、假设和限制。 | [`openspec/changes/spike-15-project-site/design.md:19-24`](../../../../openspec/changes/spike-15-project-site/design.md) |
| F-07 | 范围事实 | 该工作是可替换的 Phase-0 研究，不批准产品架构或生产 API。 | [`openspec/changes/spike-15-project-site/proposal.md:24-26`](../../../../openspec/changes/spike-15-project-site/proposal.md) |

### 本地观察

| ID | 观察 | 证据边界 |
| --- | --- | --- |
| O-01 | 当前 change 的提案、设计和 spec delta 给出了体验与证据契约，但没有指定色值、字体、字号、间距、圆角、阴影、图标或标志资产。 | 本次已阅读的 Source 文件；这是一份静态文档观察，不是对整个仓库品牌资产的穷尽审计。 |
| O-02 | 当前任务开始时，本主题研究目录没有既有文件，因此没有可继承的 Spike-15 主题级视觉 token 清单。 | `docs/research/spike-15-project-site/topics/` 的本地目录观察；不排除其他目录存在独立原型样式。 |

## 探索性基线（非品牌批准）

后续原型可先按**角色**而非颜色名称组织 token，避免把某个色值误写成永久品牌色。最低集合如下；本任务不冻结具体数值。

| 类别 | 候选 token 角色 | 基线用途 |
| --- | --- | --- |
| 色彩 | `surface-page`、`surface-raised`、`text-primary`、`text-secondary`、`border-default`、`accent-primary`、`focus-visible` | 区分页面、内容、边界、强调和键盘焦点；语义、成功、警告和错误色不得只靠颜色传递状态。 |
| 字体 | `font-family-body`、`font-family-code`、正文/标题字号与行高 | 优先本地系统字体栈；代码与研究标识可使用等宽字体栈，不引入远程字体。 |
| 空间与形状 | 内容宽度、间距阶梯、边框宽度、圆角、阴影 | 保持导航、卡片、状态与来源说明的一致节奏；数值仍需原型验证。 |
| 动效 | `duration-normal`、`duration-reduced` 或等价角色 | 只作为候选接口；必须尊重 `prefers-reduced-motion`，且信息理解不得依赖动画。 |

品牌文案基线仅包括：

1. 名称写作 `Specry`，不自行扩展全称、口号或标志含义。
2. 视觉与文案优先呈现“研究可追溯、探索边界可见”，不得把合成演示包装成生产发现。
3. 在 Unknown 关闭前，候选配色、字体和图形只能标注为原型选择，不能称为“官方品牌规范”。

## Unknown

| ID | 未知项 | 关闭所需证据或决定 |
| --- | --- | --- |
| U-01 | 是否已有获批准的 Specry 标志、图形资产、标准制图和留白规则。 | 可审查的品牌资产与明确批准记录；在缺失时不创造“官方 logo”。 |
| U-02 | 是否存在正式品牌色、语义色及浅色/深色主题要求。 | 品牌决定，以及实际页面对比度和状态可辨识性检查。 |
| U-03 | 中英文字体、代码字体、字重、字号阶梯与授权要求。 | 字体选择、许可证检查和窄屏/宽屏实渲染观察。 |
| U-04 | 既有仓库原型的样式是否应复用，还是仅为各自实验的局部选择。 | 对具体来源逐项审查；重复出现的数值本身不构成品牌批准。 |
| U-05 | 目标受众对“精致”的评价、品牌感知与内容密度偏好。 | 后续真人评估；当前仓库证据不足以代替用户判断。 |
| U-06 | 候选 token 在真实页面上的对比度、缩放、焦点可见性、减少动态效果和屏幕阅读器体验。 | 后续实现后的本地浏览器与辅助技术检查；本任务未执行这些实测。 |

## Acceptance

### 本任务 1.1 的可检查条件

- [x] 文件位于 `docs/research/spike-15-project-site/topics/01-视觉-token-和品牌基线.md`。
- [x] 含独立的 **Source**、**Unknown**、**Acceptance** 小节。
- [x] 每项仓库事实或契约要求均有当前仓库相对路径来源，并区分事实、要求与本地观察。
- [x] 明确记录视觉资产和 token 的未知项，不把探索性候选描述为已批准的 Specry 架构或品牌规范。

### 后续视觉原型的验收口径（尚未执行）

1. **来源可追溯**：展示为事实的名称、研究内容和品牌陈述均有仓库来源；候选视觉值标记为探索性。
2. **角色完整**：页面至少使用统一角色表达页面/内容表面、主要/次要文字、边界、强调和可见焦点；具体组件不私自定义互相冲突的同义角色。
3. **本地可移植**：字体和视觉资产不依赖远程运行时请求，样式资源在 project-page base path 下仍可解析。
4. **可访问性可检查**：正文与交互状态不只靠颜色表达；焦点清晰可见，并在后续记录对比度、键盘、缩放和减少动态效果的实际检查结果。
5. **响应式可观察**：在后续选定的窄屏与宽屏 viewport 分别记录无横向溢出、文本可读和来源链接可见的结果；未实测前不得标记通过。
6. **边界诚实**：页面保留 Spike、合成数据和来源状态说明，不使用“官方”“生产就绪”或“已验证”描述未经批准的视觉选择。

## 限制与未验证假设

### 限制

- 本任务只进行仓库静态材料阅读与简报编写，没有创建页面、选择最终色值、运行浏览器、测量对比度或进行屏幕阅读器实测。
- 本任务不要求测试，因此没有新增测试通过声明；后续实现仍须执行任务清单指定的本地命令。
- 其他 Spike 的局部样式即使存在，也只能作为候选参考，不能自动视为本站点共享 token。

### 未验证假设

- 假设按语义角色组织少量 token 足以支撑首个可替换原型；是否足够需由后续页面和状态覆盖情况验证。
- 假设系统字体栈能满足中英研究内容与代码标识的可读性；尚未经过字体回退和实际渲染验证。
- 假设“研究可追溯、边界可见”适合作为本 Spike 的视觉表达重点；这只是由来源契约推导的探索方向，不是用户研究结论或品牌定位批准。
