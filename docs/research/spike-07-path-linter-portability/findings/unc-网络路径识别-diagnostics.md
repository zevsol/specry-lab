# UNC 网络路径识别：稳定诊断实验

本文只记录 Spike-07 任务 3.6 的可替换 Phase-0 合成实验。诊断码、字段结构、位置和排序规则不是已批准的 Specry 架构、生产 API 或长期诊断协议。

## 实验契约与来源

- `spikes/spike-07-path-linter-portability/src/unc_网络路径识别.py` 新增 `diagnose_unc_path(path)`，与既有 `recognize_unc_path` 分离；诊断项固定包含 `code`、`path`、`offset` 和 `message`。
- `offset` 是从零开始的 Python 字符串偏移，`message` 以 `path[offset]` 开头。结果显式按 `(offset, code, message)` 升序排列。
- `empty_share` 指向 server 后产生空 share 的第二个反斜杠。由于此时无法确定后续 share/remainder 边界，报告该诊断后停止检查。
- 对具有非空 server/share 的输入，`empty_segment` 指向 remainder 中连续反斜杠的第二个反斜杠，`trailing_separator` 指向末尾反斜杠。
- 精确预期来自 `fixtures/unc-网络路径识别-invalid.json` 和 `tests/test_unc_网络路径识别.py`；所有路径均为本地合成字符串，不访问文件系统或网络。

## 观察结果

- 无效夹具 `\\server\\share` 实际产生一项 `empty_share`：`path = "path"`、`offset = 9`，完整消息为 `path[9]: ` 后接夹具中的 `expected_rejection_reason`。测试比较完整字典，而非只检查错误码或消息子串。
- 合成输入 `\\server\share\docs\\guide\` 实际依次产生 `empty_segment / offset = 20` 和 `trailing_separator / offset = 26`。实现先发现末尾分隔符、后扫描空段，最终排序仍按位置排列；测试精确比较两项的完整字典，并确认重复调用结果相同。
- 四个有效夹具案例的识别结果继续逐字段等于既有预期，且诊断列表均为空。
- 专项命令 `python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -p 'test_unc_网络路径识别.py' -v` 实际报告 `Ran 3 tests` 和 `OK`。
- 指定完整命令 `python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v` 实际报告 `Ran 49 tests in 0.681s` 和 `OK`；耗时仅是本次环境观察，不是验收门槛。
- 实验只使用 Python 标准库、本地源码和固定合成数据，没有调用外部模型、付费 API 或公网服务。

## 限制

- 证据只覆盖空 share、remainder 空段、remainder 末尾分隔符和四个有效案例，不证明完整 UNC 输入域、真实项目分布或其他词法缺陷均已得到诊断。
- 空 share 后的短路意味着同一输入中的后续缺陷不会继续报告；测试只验证该无效夹具的单一精确诊断，没有验证多缺陷 UNC 输入的完备性。
- 当前诊断不覆盖空串、长度上限、缺失 UNC 前缀、空 server、缺失 share、混合斜杠、device/extended UNC、dot segment、NUL、percent-encoding 或 Unicode normalization；这些属于后续边界或其他主题，不在本任务的已验证范围内。
- `recognize_unc_path` 仍只执行识别，不会自动依据这些诊断拒绝输入，也不给出仓库边界 allow/reject 结论。
- 偏移是 Python 字符串位置，不是 UTF-8 字节偏移、UTF-16 code unit、行列号或编辑器显示列。
- 当前 Linux 环境中的实验只做词法处理，不验证 Windows 实机、SMB 连接、共享资源存在性、权限、文件身份、符号链接或重解析点。
- 重复调用观察不包含独立进程、不同 Python 版本或不同平台间的字节一致性证明。

## 未验证假设

- 假设三个错误码、四字段结构和 `(offset, code, message)` 排序键足以为本 Spike 提供稳定合成诊断；其长期兼容性和真实调用方适用性尚未验证。
- 把空 share 定位于第二个反斜杠，以及空 share 后停止检查，都是本实验的候选定位与短路策略；是否符合编辑器或生产 linter 的需求尚未验证。
- 假设结构化诊断与识别函数分离适合本实验；未来应由识别入口直接拒绝、返回联合结果还是保持分离，仍未决定。
- 假设完整消息中的字段名和 Python 字符串偏移足以定位本地合成输入；其他编码坐标或真实工件 URI 是否需要独立字段尚未验证。

## 复现命令

从仓库根目录运行：

```sh
python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -p 'test_unc_网络路径识别.py' -v
python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v
```

本任务的验收观察是精确错误码、字段位置、完整可定位消息、稳定排序和完整测试套件通过；不要求固定耗时。
