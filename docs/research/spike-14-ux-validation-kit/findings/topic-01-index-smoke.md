# Topic 01：原型索引与 smoke check（任务 1.17）

> 范围：本文只记录 Spike-14 任务 1.17 的可替换 Phase-0 本地原型与检查，不是已批准的 Specry 产品流程、导航、生产 API 或架构。所有页面与输入均为本地合成材料，不创建、确认或保存项目，也不改变任务勾选状态。

## 产物与判定口径

- 索引：`spikes/spike-14-ux-validation-kit/prototypes/index.html`，以相对链接 `topic-01.html` 指向现有 Topic 01 原型，并静态列出七个状态标识及中文标题。
- smoke check：`spikes/spike-14-ux-validation-kit/tests/test_topic_01_smoke.py`，仅使用 Python 标准库和本机已有 Node.js 执行既有内联状态模型。
- “页面链接可达”在本任务中指：索引链接不带外部 scheme 或主机，解析到现有本地文件；临时服务仅绑定 `127.0.0.1`，`/index.html` 与 `/topic-01.html` 均返回 HTTP 200 和 HTML 内容。它不是公网部署或外部链接检查。
- “文案状态可识别”在本任务中指：`entry`、`empty`、`editing`、`invalid`、`valid`、`yaml`、`cancelled` 均在索引中具有标题，原型状态模型具有相同且唯一的标题和非空说明，且每个状态都有未隐藏、带“进入：”文案的直接入口。它不等于真实用户理解度通过。

## 观察结果

### 本地单元测试

在仓库根目录实际运行：

```bash
python -m unittest discover -s spikes/spike-14-ux-validation-kit/tests -v
```

最终结果为 `Ran 32 tests in 0.746s`、`OK`。其中新增三项 smoke check 分别通过：

1. `test_index_topic_link_is_local_and_resolves`：相对链接解析到现有 Topic 01 文件。
2. `test_index_and_linked_page_are_reachable_over_loopback`：索引和链接页面均通过临时回环 HTTP 服务返回 200；服务在测试结束后关闭。
3. `test_index_and_model_expose_recognizable_state_copy`：索引、状态模型和直接入口均覆盖相同七态，标题符合固定预期，模型说明非空。

既有 29 项测试也全部通过。测试没有访问外部模型、付费 API 或公网服务。

### Firefox 实际页面操作

2026-12-04 使用本机 headless Firefox 161.0 和 GeckoDriver，通过仅绑定回环地址的临时静态服务执行页面操作：

- 索引标题显示为“Spike 14：本地 UX 原型索引”，Topic 01 链接及七个静态状态条目均实际可见。
- 点击索引链接后，浏览器地址变为临时服务下的 `/topic-01.html`，页面成功加载。
- 依次点击七个状态直接入口后，`data-state`、当前步骤和可见标题依次为 `entry / 流程入口`、`empty / 空状态：尚无 Idea 草稿`、`editing / 编辑草稿`、`invalid / 校验失败`、`valid / 校验通过：仅限结构有效`、`yaml / 合成 YAML 预览`、`cancelled / 已取消并暂停`；每次说明均非空，状态位置从“状态 1 / 7”更新到“状态 7 / 7”。
- 索引与 Topic 01 页面的浏览器资源条目均为空，未加载子资源。测试环境的 HTTP/HTTPS 代理指向本机不可用端口，仅回环地址绕过代理；未安装依赖，未调用外部模型、付费 API 或公网服务。
- 实测结束后关闭了浏览器会话、GeckoDriver 和临时 HTTP 服务；没有把临时浏览器脚本作为验收产物。

以上是代码与脚本化浏览器观察，不是真实用户研究结果。

## 限制

- smoke check 只覆盖当前一个索引链接和七个固定状态；没有检查其他主题、未来页面、任意 URL、深层链接或公网可达性。
- 回环 HTTP 200 证明本次本地服务能返回文件，不证明部署环境、不同端口、其他静态服务器或文件权限配置可用。
- 状态文案检查是固定字符串、非空说明和可见入口断言；它不检查语义质量，也不证明屏幕阅读器播报、辅助功能树或可访问性体验。
- 浏览器实测仅覆盖本机 headless Firefox 161.0 的默认环境；未覆盖 Chromium、其他浏览器、移动设备、不同 viewport、缩放、键盘路径或辅助技术。
- 没有执行真实用户研究，没有完成率、发现率、理解度、耗时或满意度数据。索引与测试通过不表示“首次创建项目流程”已经获得产品批准。

## 未验证假设

- 当前七个状态名称是否能让首次使用者准确区分流程入口、结构校验通过、YAML 预览和取消暂停，尚未验证。
- 在索引中同时展示状态标识与中文标题是否有助于真实审阅者定位问题，尚未验证；它不构成长期信息架构或路由决策。
- 七个固定状态是否足以覆盖真实首次创建项目的空、失败和取消场景，仍需后续独立研究。
- 索引中的标题与状态模型保持一致是否能长期降低维护遗漏，只是当前测试可发现漂移的机制假设，未验证长期维护效果。

## 复现

重新运行标准命令：

```bash
python -m unittest discover -s spikes/spike-14-ux-validation-kit/tests -v
```

也可以直接用本地浏览器打开 `spikes/spike-14-ux-validation-kit/prototypes/index.html`，点击 Topic 01 链接并逐一进入七个状态。直接打开文件不依赖 HTTP 服务；回环服务只用于自动检查和本次浏览器实测。
