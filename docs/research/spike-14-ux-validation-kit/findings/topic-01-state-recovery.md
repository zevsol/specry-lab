# Topic 01：空状态、失败状态与取消恢复检查（任务 1.13）

> 范围：这是可替换的 Phase-0 研究原型与本地合成实验，不是已批准的 Specry 产品流程、生产 API 或架构。页面只操作当前会话中的首个 Idea 草稿，不创建、确认、删除或保存项目。

## 范围与判定口径

- 任务：`openspec/changes/spike-14-ux-validation-kit/tasks.md` 的 1.13；本记录不改变任务勾选状态。
- 原型：`spikes/spike-14-ux-validation-kit/prototypes/topic-01.html:90-135`。
- 状态模型：`spikes/spike-14-ux-validation-kit/prototypes/topic-01.html:154-337`。
- 单元测试：`spikes/spike-14-ux-validation-kit/tests/test_topic_01_prototype.py:77-277`，另沿用既有校验失败修复测试 `test_topic_01_prototype.py:329-353`。
- “可继续的主流程”在本检查中具体指到达可编辑的 `editing` 或结构校验通过的 `valid`，而不是只回到一个静态说明页。七个状态均通过实际状态转移到达 `valid`。
- 失败状态复用既有 `invalid`，只表示本地合成草稿结构校验失败；本任务没有虚构网络、存储或外部模型失败。

## 状态与恢复矩阵

直接入口用于审阅，会载入对应的固定合成场景。下表中的“修复输入”只在原合成 `statement` 为空时进行，统一填入非空合成文本后再校验。

| 当前状态 | 合成场景 | 可见恢复操作 | 已检查的继续路径 |
| --- | --- | --- | --- |
| `entry` 流程入口 | 一个有效合成 Idea | 开始编辑首个 Idea | `entry → editing → valid` |
| `empty` 空状态 | `ideas: []`，三个后续阶段数组也为空 | 开始编辑首个 Idea | `empty → editing → valid`；开始时建立 `idea.synthetic.first-project` 和空 `statement`，录入后通过校验 |
| `editing` 编辑草稿 | 一个有效合成 Idea | 校验草稿 | `editing → valid` |
| `invalid` 校验失败 | 既有无效场景：`statement` 为空 | 返回编辑并保留输入 | `invalid → editing → valid`；保留 `id`，修复陈述后通过校验 |
| `valid` 校验通过 | 一个结构有效的合成 Idea | 返回修改草稿 | `valid → editing → valid` |
| `yaml` 合成 YAML 预览 | 当前有效草稿的只读文本 | 返回上一状态 | `yaml → valid` |
| `cancelled` 取消暂停 | 保留一个有效合成草稿 | 继续编辑保留的草稿 | `cancelled → editing → valid` |

取消流程另从四种进行中状态分别检查：

| 取消来源 | 已检查路径 | 草稿观察 |
| --- | --- | --- |
| `editing` | `editing → cancelled → editing → valid` | 取消前后 `id` 与 `statement` 相同 |
| `invalid` | `invalid → cancelled → editing → valid` | 取消前后原 `id` 与空 `statement` 相同；恢复后修复陈述再校验 |
| `valid` | `valid → cancelled → editing → valid` | 取消前后 `id` 与 `statement` 相同 |
| `yaml` | `yaml → cancelled → editing → valid` | 取消前后 `id` 与 `statement` 相同 |

`cancelled` 也提供“返回流程入口（保留草稿）”；本次逐状态主流程验收使用更直接的“继续编辑保留的草稿”，不将入口页本身当作恢复完成。

## 观察结果

以下是代码检查、本地状态模型实验和本机浏览器操作结果，不是真实用户观察。

### 静态与状态模型

- 页面现有七个常驻直接入口；`empty` 和 `cancelled` 分别位于 `topic-01.html:93` 与 `topic-01.html:98`，每个状态均配置至少一个有文案的面板操作。
- 空状态由 `emptyDraft()` 确定性产生 `ideas: []`，开始操作只在空数组场景建立一个带固定合成 `id`、空 `statement` 的可编辑草稿，见 `topic-01.html:201-209` 和 `topic-01.html:275-282`。
- `cancel` 只转为 `cancelled`；`resume` 只回到 `editing`，二者均通过对象展开保留当前草稿，见 `topic-01.html:284-290`。
- 表单写入兼容空 `ideas`，见 `topic-01.html:352-356`；直接进入空状态不会因读取不存在的 `ideas[0]` 而中断。
- `test_every_state_can_rejoin_continuable_main_flow` 对七个状态逐一断言恢复状态和最终 `valid`；空状态与四种取消来源另有独立断言，见 `test_topic_01_prototype.py:102-232`。既有 `invalid` 修复测试继续通过。
- 页面仍无远程脚本、样式、图片或框架依赖；CSP 保持 `default-src 'none'` 与 `connect-src 'none'`。

### Firefox 实际交互

2026-12-03 在本机使用 Firefox 160.0.1、GeckoDriver 和 Python 标准库 WebDriver 命令，通过仅绑定 `127.0.0.1` 的临时 `python -m http.server` 打开原型并实际点击、清空和输入：

- 逐一进入七个状态时，七个直接入口均有布局且可见，当前状态标题正确，每个状态至少有一个实际可见操作。
- 对七个状态分别点击上表恢复操作；需要输入时填写“浏览器恢复后的合成想法 💡”，七次最终均到达 `valid`。
- `invalid` 实际显示 `invalid_text`、`/ideas/0/statement` 和对应修复消息。
- 从 `editing`、`invalid`、`valid`、`yaml` 分别点击“取消并暂停（保留草稿）”，再点击“继续编辑保留的草稿”；四次均回到 `editing`，字段值与取消前一致，修复空陈述后均到达 `valid`。
- 浏览器资源条目为空，没有加载子资源。HTTP/HTTPS 代理指向本机不可用端口且禁止直接回退，仅回环地址绕过代理；未安装依赖，未调用外部模型、付费 API 或公网服务。
- 实测结束后已关闭浏览器会话、WebDriver 和临时 HTTP 服务；未保留截图或临时浏览器脚本作为验收产物。

### 本地单元测试

在仓库根目录运行：

```bash
python -m unittest discover -s spikes/spike-14-ux-validation-kit/tests -v
```

本次实际结果为 `Ran 24 tests in 0.270s`、`OK`。其中 Topic 01 原型测试 12 项，既有同主题校验、比较和基准测试 12 项；全部使用本地合成数据和内联 Node.js 状态模型，不需要网络凭据。

## 限制

- 所有结论只覆盖固定合成场景和所选操作序列，不代表真实项目分布、真实错误分布或用户恢复成功率。
- `invalid` 只覆盖本地结构校验失败，尤其是空 `statement`；没有模拟或验证网络、文件写入、解析器、权限、存储、外部模型或系统异常，因为这些不属于本原型的已接入能力。
- `empty` 是直接入口载入的审阅场景，不是从存储查询、历史记录或真实项目状态推导出的空结果。
- 取消只表示当前页面内存中的暂停与继续；没有实现或验证取消确认、丢弃草稿、撤销、跨会话恢复、刷新、崩溃恢复、浏览器后退/前进或持久化。
- 直接入口会重置为固定场景，不能与普通返回、取消恢复或持久化恢复混为一谈。
- 浏览器实测仅覆盖本机 headless Firefox 的默认环境；未覆盖 Chromium、其他浏览器、不同 viewport、缩放、移动设备或辅助技术。
- 本次没有形成中文字体、排版、对比度、完整键盘顺序、焦点管理或状态播报结论；这些分别留给后续任务，不能由“按钮可见且可点击”推定。
- 单元测试通过和脚本化浏览器操作通过只证明实现满足所选断言，不证明首次使用者能发现、理解或主动选择恢复入口。
- 未执行真实用户研究，没有完成率、恢复率、耗时、理解度或满意度数据。

## 未验证假设

- 空状态点击开始后使用固定合成 `id` 和空 `statement` 是否清楚、是否符合真实首次使用预期，尚未验证；这不批准 ID 生成或数据模型方案。
- “取消并暂停”与“继续编辑”的命名、取消时保留草稿、以及从 `valid` 或 `yaml` 取消后回到 `editing` 是否符合使用者心智模型，尚未验证。
- 常驻状态入口可能便于审阅，但是否应成为真实产品导航仍未验证，不构成 Specry 导航或路由决策。
- 结构校验失败的修复路径是否适用于其他失败类型，以及产品还需要哪些操作性失败状态，仍是待独立验证的问题。
- 保留当前内存草稿是否足以支持真实恢复，以及草稿应在何时清除或持久化，均未裁决。

## 手动复现

在仓库根目录启动仅绑定回环地址的静态服务：

```bash
python -m http.server 8765 --bind 127.0.0.1 --directory spikes/spike-14-ux-validation-kit/prototypes
```

用本地浏览器打开 `http://127.0.0.1:8765/topic-01.html`：

1. 依次点击七个“进入：…”按钮，确认七个入口始终可见且当前状态有操作。
2. 进入“空状态”，开始编辑，填写非空合成陈述并校验，确认到达“校验通过”。
3. 进入“校验失败”，返回编辑并保留输入，修复陈述后重新校验。
4. 分别从编辑、校验失败、校验通过和 YAML 预览点击“取消并暂停（保留草稿）”，再继续编辑；核对字段保留，必要时修复后校验。
5. 直接进入“取消暂停”，点击“继续编辑保留的草稿”，确认可以再次校验。
6. 结束后关闭本地服务。也可以直接打开 HTML 文件；上述 HTTP 服务只用于本次浏览器实测，不是原型运行依赖。
