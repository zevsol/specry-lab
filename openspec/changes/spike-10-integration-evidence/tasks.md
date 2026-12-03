# Tasks

## 1. 能力与证据目录

- [x] 1.1 在 docs/research/spike-10-integration-evidence/topics/能力与证据目录.md 建立“能力与证据目录”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [x] 1.2 为“能力与证据目录”新增本地有效合成夹具 spikes/spike-10-integration-evidence/fixtures/能力与证据目录-valid.json，并在 spikes/spike-10-integration-evidence/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-10-integration-evidence/fixtures/能力与证据目录-valid.json 可解析。
- [x] 1.3 在 spikes/spike-10-integration-evidence/tests/test_能力与证据目录.py 写预期行为测试，并在 spikes/spike-10-integration-evidence/src/能力与证据目录.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-10-integration-evidence/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [x] 1.4 实现 spikes/spike-10-integration-evidence/src/能力与证据目录.py 中处理“能力与证据目录”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-10-integration-evidence/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [x] 1.5 新增 spikes/spike-10-integration-evidence/fixtures/能力与证据目录-invalid.json 表示“能力与证据目录”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-10-integration-evidence/fixtures/能力与证据目录-invalid.json 可解析且 README 指出无效字段。
- [x] 1.6 为“能力与证据目录”定义稳定诊断码和可定位消息，并补充到 test_能力与证据目录.py；运行 python -m unittest discover -s spikes/spike-10-integration-evidence/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [x] 1.7 增加“能力与证据目录”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-10-integration-evidence/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [x] 1.8 在 docs/research/spike-10-integration-evidence/comparisons/能力与证据目录.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [x] 1.9 在 spikes/spike-10-integration-evidence/benchmarks/bench_能力与证据目录.py 建立可重复规模阶梯并记录“能力与证据目录”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [x] 1.10 在 docs/research/spike-10-integration-evidence/findings/能力与证据目录.md 总结“能力与证据目录”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-10-integration-evidence/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

- [x] 1.11 为该主题建立有来源路径的 evidence ledger 增量并记录冲突项；验收：docs/research/spike-10-integration-evidence/topics/topic-01-ledger.md 区分事实、推断和未知。
- [x] 1.12 组合该主题与另一已合并 Spike 的契约，新增一条 cross-spike 纵向路径；验收：docs/research/spike-10-integration-evidence/scenarios/topic-01-handoff.md 列出输入、输出和失败边界。
- [x] 1.13 建立对该主题的反例/证据缺口清单；验收：每个缺口都标记为已知、假设或待验证且引用仓库路径。
- [x] 1.14 在 docs/research/spike-10-integration-evidence/comparisons/topic-01-options.md 比较至少两种交接方案；验收：用同一组真实仓库证据和合成案例评分，不宣称已批准决策。
- [x] 1.15 为该主题增加本地引用完整性检查脚本；运行脚本，验收：所有仓库相对路径存在，外部链接不作为事实依据。
- [x] 1.16 审查该主题是否隐含外部网络、凭据或用户数据需求；验收：在材料中逐项记录离线替代和剩余风险。
- [x] 1.17 新增一个覆盖至少两个 Spike 的 failure-recovery trace；验收：docs/research/spike-10-integration-evidence/scenarios/topic-01-recovery.md 含可重复步骤和责任边界。
- [x] 1.18 在 docs/research/spike-10-integration-evidence/findings/topic-01-closure.md 更新证据矩阵与决策顺序；验收：来源完整、未决问题仍明确且无架构批准暗示。
## 2. 数据格式选择矩阵

- [ ] 2.1 在 docs/research/spike-10-integration-evidence/topics/数据格式选择矩阵.md 建立“数据格式选择矩阵”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [ ] 2.2 为“数据格式选择矩阵”新增本地有效合成夹具 spikes/spike-10-integration-evidence/fixtures/数据格式选择矩阵-valid.json，并在 spikes/spike-10-integration-evidence/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-10-integration-evidence/fixtures/数据格式选择矩阵-valid.json 可解析。
- [ ] 2.3 在 spikes/spike-10-integration-evidence/tests/test_数据格式选择矩阵.py 写预期行为测试，并在 spikes/spike-10-integration-evidence/src/数据格式选择矩阵.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-10-integration-evidence/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [ ] 2.4 实现 spikes/spike-10-integration-evidence/src/数据格式选择矩阵.py 中处理“数据格式选择矩阵”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-10-integration-evidence/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [ ] 2.5 新增 spikes/spike-10-integration-evidence/fixtures/数据格式选择矩阵-invalid.json 表示“数据格式选择矩阵”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-10-integration-evidence/fixtures/数据格式选择矩阵-invalid.json 可解析且 README 指出无效字段。
- [ ] 2.6 为“数据格式选择矩阵”定义稳定诊断码和可定位消息，并补充到 test_数据格式选择矩阵.py；运行 python -m unittest discover -s spikes/spike-10-integration-evidence/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 2.7 增加“数据格式选择矩阵”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-10-integration-evidence/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 2.8 在 docs/research/spike-10-integration-evidence/comparisons/数据格式选择矩阵.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 2.9 在 spikes/spike-10-integration-evidence/benchmarks/bench_数据格式选择矩阵.py 建立可重复规模阶梯并记录“数据格式选择矩阵”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 2.10 在 docs/research/spike-10-integration-evidence/findings/数据格式选择矩阵.md 总结“数据格式选择矩阵”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-10-integration-evidence/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

- [ ] 2.11 为该主题建立有来源路径的 evidence ledger 增量并记录冲突项；验收：docs/research/spike-10-integration-evidence/topics/topic-02-ledger.md 区分事实、推断和未知。
- [ ] 2.12 组合该主题与另一已合并 Spike 的契约，新增一条 cross-spike 纵向路径；验收：docs/research/spike-10-integration-evidence/scenarios/topic-02-handoff.md 列出输入、输出和失败边界。
- [ ] 2.13 建立对该主题的反例/证据缺口清单；验收：每个缺口都标记为已知、假设或待验证且引用仓库路径。
- [ ] 2.14 在 docs/research/spike-10-integration-evidence/comparisons/topic-02-options.md 比较至少两种交接方案；验收：用同一组真实仓库证据和合成案例评分，不宣称已批准决策。
- [ ] 2.15 为该主题增加本地引用完整性检查脚本；运行脚本，验收：所有仓库相对路径存在，外部链接不作为事实依据。
- [ ] 2.16 审查该主题是否隐含外部网络、凭据或用户数据需求；验收：在材料中逐项记录离线替代和剩余风险。
- [ ] 2.17 新增一个覆盖至少两个 Spike 的 failure-recovery trace；验收：docs/research/spike-10-integration-evidence/scenarios/topic-02-recovery.md 含可重复步骤和责任边界。
- [ ] 2.18 在 docs/research/spike-10-integration-evidence/findings/topic-02-closure.md 更新证据矩阵与决策顺序；验收：来源完整、未决问题仍明确且无架构批准暗示。
## 3. 身份和引用键交接

- [ ] 3.1 在 docs/research/spike-10-integration-evidence/topics/身份和引用键交接.md 建立“身份和引用键交接”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [ ] 3.2 为“身份和引用键交接”新增本地有效合成夹具 spikes/spike-10-integration-evidence/fixtures/身份和引用键交接-valid.json，并在 spikes/spike-10-integration-evidence/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-10-integration-evidence/fixtures/身份和引用键交接-valid.json 可解析。
- [ ] 3.3 在 spikes/spike-10-integration-evidence/tests/test_身份和引用键交接.py 写预期行为测试，并在 spikes/spike-10-integration-evidence/src/身份和引用键交接.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-10-integration-evidence/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [ ] 3.4 实现 spikes/spike-10-integration-evidence/src/身份和引用键交接.py 中处理“身份和引用键交接”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-10-integration-evidence/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [ ] 3.5 新增 spikes/spike-10-integration-evidence/fixtures/身份和引用键交接-invalid.json 表示“身份和引用键交接”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-10-integration-evidence/fixtures/身份和引用键交接-invalid.json 可解析且 README 指出无效字段。
- [ ] 3.6 为“身份和引用键交接”定义稳定诊断码和可定位消息，并补充到 test_身份和引用键交接.py；运行 python -m unittest discover -s spikes/spike-10-integration-evidence/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 3.7 增加“身份和引用键交接”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-10-integration-evidence/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 3.8 在 docs/research/spike-10-integration-evidence/comparisons/身份和引用键交接.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 3.9 在 spikes/spike-10-integration-evidence/benchmarks/bench_身份和引用键交接.py 建立可重复规模阶梯并记录“身份和引用键交接”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 3.10 在 docs/research/spike-10-integration-evidence/findings/身份和引用键交接.md 总结“身份和引用键交接”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-10-integration-evidence/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

- [ ] 3.11 为该主题建立有来源路径的 evidence ledger 增量并记录冲突项；验收：docs/research/spike-10-integration-evidence/topics/topic-03-ledger.md 区分事实、推断和未知。
- [ ] 3.12 组合该主题与另一已合并 Spike 的契约，新增一条 cross-spike 纵向路径；验收：docs/research/spike-10-integration-evidence/scenarios/topic-03-handoff.md 列出输入、输出和失败边界。
- [ ] 3.13 建立对该主题的反例/证据缺口清单；验收：每个缺口都标记为已知、假设或待验证且引用仓库路径。
- [ ] 3.14 在 docs/research/spike-10-integration-evidence/comparisons/topic-03-options.md 比较至少两种交接方案；验收：用同一组真实仓库证据和合成案例评分，不宣称已批准决策。
- [ ] 3.15 为该主题增加本地引用完整性检查脚本；运行脚本，验收：所有仓库相对路径存在，外部链接不作为事实依据。
- [ ] 3.16 审查该主题是否隐含外部网络、凭据或用户数据需求；验收：在材料中逐项记录离线替代和剩余风险。
- [ ] 3.17 新增一个覆盖至少两个 Spike 的 failure-recovery trace；验收：docs/research/spike-10-integration-evidence/scenarios/topic-03-recovery.md 含可重复步骤和责任边界。
- [ ] 3.18 在 docs/research/spike-10-integration-evidence/findings/topic-03-closure.md 更新证据矩阵与决策顺序；验收：来源完整、未决问题仍明确且无架构批准暗示。
## 4. 校验与路径检查流水线

- [ ] 4.1 在 docs/research/spike-10-integration-evidence/topics/校验与路径检查流水线.md 建立“校验与路径检查流水线”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [ ] 4.2 为“校验与路径检查流水线”新增本地有效合成夹具 spikes/spike-10-integration-evidence/fixtures/校验与路径检查流水线-valid.json，并在 spikes/spike-10-integration-evidence/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-10-integration-evidence/fixtures/校验与路径检查流水线-valid.json 可解析。
- [ ] 4.3 在 spikes/spike-10-integration-evidence/tests/test_校验与路径检查流水线.py 写预期行为测试，并在 spikes/spike-10-integration-evidence/src/校验与路径检查流水线.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-10-integration-evidence/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [ ] 4.4 实现 spikes/spike-10-integration-evidence/src/校验与路径检查流水线.py 中处理“校验与路径检查流水线”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-10-integration-evidence/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [ ] 4.5 新增 spikes/spike-10-integration-evidence/fixtures/校验与路径检查流水线-invalid.json 表示“校验与路径检查流水线”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-10-integration-evidence/fixtures/校验与路径检查流水线-invalid.json 可解析且 README 指出无效字段。
- [ ] 4.6 为“校验与路径检查流水线”定义稳定诊断码和可定位消息，并补充到 test_校验与路径检查流水线.py；运行 python -m unittest discover -s spikes/spike-10-integration-evidence/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 4.7 增加“校验与路径检查流水线”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-10-integration-evidence/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 4.8 在 docs/research/spike-10-integration-evidence/comparisons/校验与路径检查流水线.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 4.9 在 spikes/spike-10-integration-evidence/benchmarks/bench_校验与路径检查流水线.py 建立可重复规模阶梯并记录“校验与路径检查流水线”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 4.10 在 docs/research/spike-10-integration-evidence/findings/校验与路径检查流水线.md 总结“校验与路径检查流水线”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-10-integration-evidence/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

- [ ] 4.11 为该主题建立有来源路径的 evidence ledger 增量并记录冲突项；验收：docs/research/spike-10-integration-evidence/topics/topic-04-ledger.md 区分事实、推断和未知。
- [ ] 4.12 组合该主题与另一已合并 Spike 的契约，新增一条 cross-spike 纵向路径；验收：docs/research/spike-10-integration-evidence/scenarios/topic-04-handoff.md 列出输入、输出和失败边界。
- [ ] 4.13 建立对该主题的反例/证据缺口清单；验收：每个缺口都标记为已知、假设或待验证且引用仓库路径。
- [ ] 4.14 在 docs/research/spike-10-integration-evidence/comparisons/topic-04-options.md 比较至少两种交接方案；验收：用同一组真实仓库证据和合成案例评分，不宣称已批准决策。
- [ ] 4.15 为该主题增加本地引用完整性检查脚本；运行脚本，验收：所有仓库相对路径存在，外部链接不作为事实依据。
- [ ] 4.16 审查该主题是否隐含外部网络、凭据或用户数据需求；验收：在材料中逐项记录离线替代和剩余风险。
- [ ] 4.17 新增一个覆盖至少两个 Spike 的 failure-recovery trace；验收：docs/research/spike-10-integration-evidence/scenarios/topic-04-recovery.md 含可重复步骤和责任边界。
- [ ] 4.18 在 docs/research/spike-10-integration-evidence/findings/topic-04-closure.md 更新证据矩阵与决策顺序；验收：来源完整、未决问题仍明确且无架构批准暗示。
## 5. runner 请求响应 envelope

- [ ] 5.1 在 docs/research/spike-10-integration-evidence/topics/runner-请求响应-envelope.md 建立“runner 请求响应 envelope”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [ ] 5.2 为“runner 请求响应 envelope”新增本地有效合成夹具 spikes/spike-10-integration-evidence/fixtures/runner-请求响应-envelope-valid.json，并在 spikes/spike-10-integration-evidence/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-10-integration-evidence/fixtures/runner-请求响应-envelope-valid.json 可解析。
- [ ] 5.3 在 spikes/spike-10-integration-evidence/tests/test_runner_请求响应_envelope.py 写预期行为测试，并在 spikes/spike-10-integration-evidence/src/runner_请求响应_envelope.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-10-integration-evidence/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [ ] 5.4 实现 spikes/spike-10-integration-evidence/src/runner_请求响应_envelope.py 中处理“runner 请求响应 envelope”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-10-integration-evidence/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [ ] 5.5 新增 spikes/spike-10-integration-evidence/fixtures/runner-请求响应-envelope-invalid.json 表示“runner 请求响应 envelope”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-10-integration-evidence/fixtures/runner-请求响应-envelope-invalid.json 可解析且 README 指出无效字段。
- [ ] 5.6 为“runner 请求响应 envelope”定义稳定诊断码和可定位消息，并补充到 test_runner_请求响应_envelope.py；运行 python -m unittest discover -s spikes/spike-10-integration-evidence/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 5.7 增加“runner 请求响应 envelope”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-10-integration-evidence/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 5.8 在 docs/research/spike-10-integration-evidence/comparisons/runner-请求响应-envelope.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 5.9 在 spikes/spike-10-integration-evidence/benchmarks/bench_runner_请求响应_envelope.py 建立可重复规模阶梯并记录“runner 请求响应 envelope”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 5.10 在 docs/research/spike-10-integration-evidence/findings/runner-请求响应-envelope.md 总结“runner 请求响应 envelope”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-10-integration-evidence/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

- [ ] 5.11 为该主题建立有来源路径的 evidence ledger 增量并记录冲突项；验收：docs/research/spike-10-integration-evidence/topics/topic-05-ledger.md 区分事实、推断和未知。
- [ ] 5.12 组合该主题与另一已合并 Spike 的契约，新增一条 cross-spike 纵向路径；验收：docs/research/spike-10-integration-evidence/scenarios/topic-05-handoff.md 列出输入、输出和失败边界。
- [ ] 5.13 建立对该主题的反例/证据缺口清单；验收：每个缺口都标记为已知、假设或待验证且引用仓库路径。
- [ ] 5.14 在 docs/research/spike-10-integration-evidence/comparisons/topic-05-options.md 比较至少两种交接方案；验收：用同一组真实仓库证据和合成案例评分，不宣称已批准决策。
- [ ] 5.15 为该主题增加本地引用完整性检查脚本；运行脚本，验收：所有仓库相对路径存在，外部链接不作为事实依据。
- [ ] 5.16 审查该主题是否隐含外部网络、凭据或用户数据需求；验收：在材料中逐项记录离线替代和剩余风险。
- [ ] 5.17 新增一个覆盖至少两个 Spike 的 failure-recovery trace；验收：docs/research/spike-10-integration-evidence/scenarios/topic-05-recovery.md 含可重复步骤和责任边界。
- [ ] 5.18 在 docs/research/spike-10-integration-evidence/findings/topic-05-closure.md 更新证据矩阵与决策顺序；验收：来源完整、未决问题仍明确且无架构批准暗示。
## 6. 策略与安全信任边界

- [ ] 6.1 在 docs/research/spike-10-integration-evidence/topics/策略与安全信任边界.md 建立“策略与安全信任边界”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [ ] 6.2 为“策略与安全信任边界”新增本地有效合成夹具 spikes/spike-10-integration-evidence/fixtures/策略与安全信任边界-valid.json，并在 spikes/spike-10-integration-evidence/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-10-integration-evidence/fixtures/策略与安全信任边界-valid.json 可解析。
- [ ] 6.3 在 spikes/spike-10-integration-evidence/tests/test_策略与安全信任边界.py 写预期行为测试，并在 spikes/spike-10-integration-evidence/src/策略与安全信任边界.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-10-integration-evidence/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [ ] 6.4 实现 spikes/spike-10-integration-evidence/src/策略与安全信任边界.py 中处理“策略与安全信任边界”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-10-integration-evidence/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [ ] 6.5 新增 spikes/spike-10-integration-evidence/fixtures/策略与安全信任边界-invalid.json 表示“策略与安全信任边界”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-10-integration-evidence/fixtures/策略与安全信任边界-invalid.json 可解析且 README 指出无效字段。
- [ ] 6.6 为“策略与安全信任边界”定义稳定诊断码和可定位消息，并补充到 test_策略与安全信任边界.py；运行 python -m unittest discover -s spikes/spike-10-integration-evidence/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 6.7 增加“策略与安全信任边界”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-10-integration-evidence/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 6.8 在 docs/research/spike-10-integration-evidence/comparisons/策略与安全信任边界.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 6.9 在 spikes/spike-10-integration-evidence/benchmarks/bench_策略与安全信任边界.py 建立可重复规模阶梯并记录“策略与安全信任边界”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 6.10 在 docs/research/spike-10-integration-evidence/findings/策略与安全信任边界.md 总结“策略与安全信任边界”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-10-integration-evidence/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

- [ ] 6.11 为该主题建立有来源路径的 evidence ledger 增量并记录冲突项；验收：docs/research/spike-10-integration-evidence/topics/topic-06-ledger.md 区分事实、推断和未知。
- [ ] 6.12 组合该主题与另一已合并 Spike 的契约，新增一条 cross-spike 纵向路径；验收：docs/research/spike-10-integration-evidence/scenarios/topic-06-handoff.md 列出输入、输出和失败边界。
- [ ] 6.13 建立对该主题的反例/证据缺口清单；验收：每个缺口都标记为已知、假设或待验证且引用仓库路径。
- [ ] 6.14 在 docs/research/spike-10-integration-evidence/comparisons/topic-06-options.md 比较至少两种交接方案；验收：用同一组真实仓库证据和合成案例评分，不宣称已批准决策。
- [ ] 6.15 为该主题增加本地引用完整性检查脚本；运行脚本，验收：所有仓库相对路径存在，外部链接不作为事实依据。
- [ ] 6.16 审查该主题是否隐含外部网络、凭据或用户数据需求；验收：在材料中逐项记录离线替代和剩余风险。
- [ ] 6.17 新增一个覆盖至少两个 Spike 的 failure-recovery trace；验收：docs/research/spike-10-integration-evidence/scenarios/topic-06-recovery.md 含可重复步骤和责任边界。
- [ ] 6.18 在 docs/research/spike-10-integration-evidence/findings/topic-06-closure.md 更新证据矩阵与决策顺序；验收：来源完整、未决问题仍明确且无架构批准暗示。
## 7. 跨 Spike 错误 taxonomy

- [ ] 7.1 在 docs/research/spike-10-integration-evidence/topics/跨-spike-错误-taxonomy.md 建立“跨 Spike 错误 taxonomy”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [ ] 7.2 为“跨 Spike 错误 taxonomy”新增本地有效合成夹具 spikes/spike-10-integration-evidence/fixtures/跨-spike-错误-taxonomy-valid.json，并在 spikes/spike-10-integration-evidence/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-10-integration-evidence/fixtures/跨-spike-错误-taxonomy-valid.json 可解析。
- [ ] 7.3 在 spikes/spike-10-integration-evidence/tests/test_跨_spike_错误_taxonomy.py 写预期行为测试，并在 spikes/spike-10-integration-evidence/src/跨_spike_错误_taxonomy.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-10-integration-evidence/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [ ] 7.4 实现 spikes/spike-10-integration-evidence/src/跨_spike_错误_taxonomy.py 中处理“跨 Spike 错误 taxonomy”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-10-integration-evidence/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [ ] 7.5 新增 spikes/spike-10-integration-evidence/fixtures/跨-spike-错误-taxonomy-invalid.json 表示“跨 Spike 错误 taxonomy”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-10-integration-evidence/fixtures/跨-spike-错误-taxonomy-invalid.json 可解析且 README 指出无效字段。
- [ ] 7.6 为“跨 Spike 错误 taxonomy”定义稳定诊断码和可定位消息，并补充到 test_跨_spike_错误_taxonomy.py；运行 python -m unittest discover -s spikes/spike-10-integration-evidence/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 7.7 增加“跨 Spike 错误 taxonomy”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-10-integration-evidence/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 7.8 在 docs/research/spike-10-integration-evidence/comparisons/跨-spike-错误-taxonomy.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 7.9 在 spikes/spike-10-integration-evidence/benchmarks/bench_跨_spike_错误_taxonomy.py 建立可重复规模阶梯并记录“跨 Spike 错误 taxonomy”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 7.10 在 docs/research/spike-10-integration-evidence/findings/跨-spike-错误-taxonomy.md 总结“跨 Spike 错误 taxonomy”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-10-integration-evidence/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

- [ ] 7.11 为该主题建立有来源路径的 evidence ledger 增量并记录冲突项；验收：docs/research/spike-10-integration-evidence/topics/topic-07-ledger.md 区分事实、推断和未知。
- [ ] 7.12 组合该主题与另一已合并 Spike 的契约，新增一条 cross-spike 纵向路径；验收：docs/research/spike-10-integration-evidence/scenarios/topic-07-handoff.md 列出输入、输出和失败边界。
- [ ] 7.13 建立对该主题的反例/证据缺口清单；验收：每个缺口都标记为已知、假设或待验证且引用仓库路径。
- [ ] 7.14 在 docs/research/spike-10-integration-evidence/comparisons/topic-07-options.md 比较至少两种交接方案；验收：用同一组真实仓库证据和合成案例评分，不宣称已批准决策。
- [ ] 7.15 为该主题增加本地引用完整性检查脚本；运行脚本，验收：所有仓库相对路径存在，外部链接不作为事实依据。
- [ ] 7.16 审查该主题是否隐含外部网络、凭据或用户数据需求；验收：在材料中逐项记录离线替代和剩余风险。
- [ ] 7.17 新增一个覆盖至少两个 Spike 的 failure-recovery trace；验收：docs/research/spike-10-integration-evidence/scenarios/topic-07-recovery.md 含可重复步骤和责任边界。
- [ ] 7.18 在 docs/research/spike-10-integration-evidence/findings/topic-07-closure.md 更新证据矩阵与决策顺序；验收：来源完整、未决问题仍明确且无架构批准暗示。
## 8. 从局部模型到统一模型的迁移

- [ ] 8.1 在 docs/research/spike-10-integration-evidence/topics/从局部模型到统一模型的迁移.md 建立“从局部模型到统一模型的迁移”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [ ] 8.2 为“从局部模型到统一模型的迁移”新增本地有效合成夹具 spikes/spike-10-integration-evidence/fixtures/从局部模型到统一模型的迁移-valid.json，并在 spikes/spike-10-integration-evidence/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-10-integration-evidence/fixtures/从局部模型到统一模型的迁移-valid.json 可解析。
- [ ] 8.3 在 spikes/spike-10-integration-evidence/tests/test_从局部模型到统一模型的迁移.py 写预期行为测试，并在 spikes/spike-10-integration-evidence/src/从局部模型到统一模型的迁移.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-10-integration-evidence/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [ ] 8.4 实现 spikes/spike-10-integration-evidence/src/从局部模型到统一模型的迁移.py 中处理“从局部模型到统一模型的迁移”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-10-integration-evidence/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [ ] 8.5 新增 spikes/spike-10-integration-evidence/fixtures/从局部模型到统一模型的迁移-invalid.json 表示“从局部模型到统一模型的迁移”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-10-integration-evidence/fixtures/从局部模型到统一模型的迁移-invalid.json 可解析且 README 指出无效字段。
- [ ] 8.6 为“从局部模型到统一模型的迁移”定义稳定诊断码和可定位消息，并补充到 test_从局部模型到统一模型的迁移.py；运行 python -m unittest discover -s spikes/spike-10-integration-evidence/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 8.7 增加“从局部模型到统一模型的迁移”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-10-integration-evidence/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 8.8 在 docs/research/spike-10-integration-evidence/comparisons/从局部模型到统一模型的迁移.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 8.9 在 spikes/spike-10-integration-evidence/benchmarks/bench_从局部模型到统一模型的迁移.py 建立可重复规模阶梯并记录“从局部模型到统一模型的迁移”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 8.10 在 docs/research/spike-10-integration-evidence/findings/从局部模型到统一模型的迁移.md 总结“从局部模型到统一模型的迁移”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-10-integration-evidence/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

- [ ] 8.11 为该主题建立有来源路径的 evidence ledger 增量并记录冲突项；验收：docs/research/spike-10-integration-evidence/topics/topic-08-ledger.md 区分事实、推断和未知。
- [ ] 8.12 组合该主题与另一已合并 Spike 的契约，新增一条 cross-spike 纵向路径；验收：docs/research/spike-10-integration-evidence/scenarios/topic-08-handoff.md 列出输入、输出和失败边界。
- [ ] 8.13 建立对该主题的反例/证据缺口清单；验收：每个缺口都标记为已知、假设或待验证且引用仓库路径。
- [ ] 8.14 在 docs/research/spike-10-integration-evidence/comparisons/topic-08-options.md 比较至少两种交接方案；验收：用同一组真实仓库证据和合成案例评分，不宣称已批准决策。
- [ ] 8.15 为该主题增加本地引用完整性检查脚本；运行脚本，验收：所有仓库相对路径存在，外部链接不作为事实依据。
- [ ] 8.16 审查该主题是否隐含外部网络、凭据或用户数据需求；验收：在材料中逐项记录离线替代和剩余风险。
- [ ] 8.17 新增一个覆盖至少两个 Spike 的 failure-recovery trace；验收：docs/research/spike-10-integration-evidence/scenarios/topic-08-recovery.md 含可重复步骤和责任边界。
- [ ] 8.18 在 docs/research/spike-10-integration-evidence/findings/topic-08-closure.md 更新证据矩阵与决策顺序；验收：来源完整、未决问题仍明确且无架构批准暗示。
## 9. 路径与来源 provenance

- [ ] 9.1 在 docs/research/spike-10-integration-evidence/topics/路径与来源-provenance.md 建立“路径与来源 provenance”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [ ] 9.2 为“路径与来源 provenance”新增本地有效合成夹具 spikes/spike-10-integration-evidence/fixtures/路径与来源-provenance-valid.json，并在 spikes/spike-10-integration-evidence/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-10-integration-evidence/fixtures/路径与来源-provenance-valid.json 可解析。
- [ ] 9.3 在 spikes/spike-10-integration-evidence/tests/test_路径与来源_provenance.py 写预期行为测试，并在 spikes/spike-10-integration-evidence/src/路径与来源_provenance.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-10-integration-evidence/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [ ] 9.4 实现 spikes/spike-10-integration-evidence/src/路径与来源_provenance.py 中处理“路径与来源 provenance”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-10-integration-evidence/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [ ] 9.5 新增 spikes/spike-10-integration-evidence/fixtures/路径与来源-provenance-invalid.json 表示“路径与来源 provenance”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-10-integration-evidence/fixtures/路径与来源-provenance-invalid.json 可解析且 README 指出无效字段。
- [ ] 9.6 为“路径与来源 provenance”定义稳定诊断码和可定位消息，并补充到 test_路径与来源_provenance.py；运行 python -m unittest discover -s spikes/spike-10-integration-evidence/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 9.7 增加“路径与来源 provenance”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-10-integration-evidence/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 9.8 在 docs/research/spike-10-integration-evidence/comparisons/路径与来源-provenance.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 9.9 在 spikes/spike-10-integration-evidence/benchmarks/bench_路径与来源_provenance.py 建立可重复规模阶梯并记录“路径与来源 provenance”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 9.10 在 docs/research/spike-10-integration-evidence/findings/路径与来源-provenance.md 总结“路径与来源 provenance”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-10-integration-evidence/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

- [ ] 9.11 为该主题建立有来源路径的 evidence ledger 增量并记录冲突项；验收：docs/research/spike-10-integration-evidence/topics/topic-09-ledger.md 区分事实、推断和未知。
- [ ] 9.12 组合该主题与另一已合并 Spike 的契约，新增一条 cross-spike 纵向路径；验收：docs/research/spike-10-integration-evidence/scenarios/topic-09-handoff.md 列出输入、输出和失败边界。
- [ ] 9.13 建立对该主题的反例/证据缺口清单；验收：每个缺口都标记为已知、假设或待验证且引用仓库路径。
- [ ] 9.14 在 docs/research/spike-10-integration-evidence/comparisons/topic-09-options.md 比较至少两种交接方案；验收：用同一组真实仓库证据和合成案例评分，不宣称已批准决策。
- [ ] 9.15 为该主题增加本地引用完整性检查脚本；运行脚本，验收：所有仓库相对路径存在，外部链接不作为事实依据。
- [ ] 9.16 审查该主题是否隐含外部网络、凭据或用户数据需求；验收：在材料中逐项记录离线替代和剩余风险。
- [ ] 9.17 新增一个覆盖至少两个 Spike 的 failure-recovery trace；验收：docs/research/spike-10-integration-evidence/scenarios/topic-09-recovery.md 含可重复步骤和责任边界。
- [ ] 9.18 在 docs/research/spike-10-integration-evidence/findings/topic-09-closure.md 更新证据矩阵与决策顺序；验收：来源完整、未决问题仍明确且无架构批准暗示。
## 10. 最小纵向端到端切片

- [ ] 10.1 在 docs/research/spike-10-integration-evidence/topics/最小纵向端到端切片.md 建立“最小纵向端到端切片”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [ ] 10.2 为“最小纵向端到端切片”新增本地有效合成夹具 spikes/spike-10-integration-evidence/fixtures/最小纵向端到端切片-valid.json，并在 spikes/spike-10-integration-evidence/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-10-integration-evidence/fixtures/最小纵向端到端切片-valid.json 可解析。
- [ ] 10.3 在 spikes/spike-10-integration-evidence/tests/test_最小纵向端到端切片.py 写预期行为测试，并在 spikes/spike-10-integration-evidence/src/最小纵向端到端切片.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-10-integration-evidence/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [ ] 10.4 实现 spikes/spike-10-integration-evidence/src/最小纵向端到端切片.py 中处理“最小纵向端到端切片”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-10-integration-evidence/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [ ] 10.5 新增 spikes/spike-10-integration-evidence/fixtures/最小纵向端到端切片-invalid.json 表示“最小纵向端到端切片”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-10-integration-evidence/fixtures/最小纵向端到端切片-invalid.json 可解析且 README 指出无效字段。
- [ ] 10.6 为“最小纵向端到端切片”定义稳定诊断码和可定位消息，并补充到 test_最小纵向端到端切片.py；运行 python -m unittest discover -s spikes/spike-10-integration-evidence/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 10.7 增加“最小纵向端到端切片”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-10-integration-evidence/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 10.8 在 docs/research/spike-10-integration-evidence/comparisons/最小纵向端到端切片.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 10.9 在 spikes/spike-10-integration-evidence/benchmarks/bench_最小纵向端到端切片.py 建立可重复规模阶梯并记录“最小纵向端到端切片”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 10.10 在 docs/research/spike-10-integration-evidence/findings/最小纵向端到端切片.md 总结“最小纵向端到端切片”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-10-integration-evidence/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

- [ ] 10.11 为该主题建立有来源路径的 evidence ledger 增量并记录冲突项；验收：docs/research/spike-10-integration-evidence/topics/topic-10-ledger.md 区分事实、推断和未知。
- [ ] 10.12 组合该主题与另一已合并 Spike 的契约，新增一条 cross-spike 纵向路径；验收：docs/research/spike-10-integration-evidence/scenarios/topic-10-handoff.md 列出输入、输出和失败边界。
- [ ] 10.13 建立对该主题的反例/证据缺口清单；验收：每个缺口都标记为已知、假设或待验证且引用仓库路径。
- [ ] 10.14 在 docs/research/spike-10-integration-evidence/comparisons/topic-10-options.md 比较至少两种交接方案；验收：用同一组真实仓库证据和合成案例评分，不宣称已批准决策。
- [ ] 10.15 为该主题增加本地引用完整性检查脚本；运行脚本，验收：所有仓库相对路径存在，外部链接不作为事实依据。
- [ ] 10.16 审查该主题是否隐含外部网络、凭据或用户数据需求；验收：在材料中逐项记录离线替代和剩余风险。
- [ ] 10.17 新增一个覆盖至少两个 Spike 的 failure-recovery trace；验收：docs/research/spike-10-integration-evidence/scenarios/topic-10-recovery.md 含可重复步骤和责任边界。
- [ ] 10.18 在 docs/research/spike-10-integration-evidence/findings/topic-10-closure.md 更新证据矩阵与决策顺序；验收：来源完整、未决问题仍明确且无架构批准暗示。
## 11. 依赖先后顺序与阻塞项

- [ ] 11.1 在 docs/research/spike-10-integration-evidence/topics/依赖先后顺序与阻塞项.md 建立“依赖先后顺序与阻塞项”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [ ] 11.2 为“依赖先后顺序与阻塞项”新增本地有效合成夹具 spikes/spike-10-integration-evidence/fixtures/依赖先后顺序与阻塞项-valid.json，并在 spikes/spike-10-integration-evidence/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-10-integration-evidence/fixtures/依赖先后顺序与阻塞项-valid.json 可解析。
- [ ] 11.3 在 spikes/spike-10-integration-evidence/tests/test_依赖先后顺序与阻塞项.py 写预期行为测试，并在 spikes/spike-10-integration-evidence/src/依赖先后顺序与阻塞项.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-10-integration-evidence/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [ ] 11.4 实现 spikes/spike-10-integration-evidence/src/依赖先后顺序与阻塞项.py 中处理“依赖先后顺序与阻塞项”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-10-integration-evidence/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [ ] 11.5 新增 spikes/spike-10-integration-evidence/fixtures/依赖先后顺序与阻塞项-invalid.json 表示“依赖先后顺序与阻塞项”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-10-integration-evidence/fixtures/依赖先后顺序与阻塞项-invalid.json 可解析且 README 指出无效字段。
- [ ] 11.6 为“依赖先后顺序与阻塞项”定义稳定诊断码和可定位消息，并补充到 test_依赖先后顺序与阻塞项.py；运行 python -m unittest discover -s spikes/spike-10-integration-evidence/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 11.7 增加“依赖先后顺序与阻塞项”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-10-integration-evidence/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 11.8 在 docs/research/spike-10-integration-evidence/comparisons/依赖先后顺序与阻塞项.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 11.9 在 spikes/spike-10-integration-evidence/benchmarks/bench_依赖先后顺序与阻塞项.py 建立可重复规模阶梯并记录“依赖先后顺序与阻塞项”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 11.10 在 docs/research/spike-10-integration-evidence/findings/依赖先后顺序与阻塞项.md 总结“依赖先后顺序与阻塞项”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-10-integration-evidence/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

- [ ] 11.11 为该主题建立有来源路径的 evidence ledger 增量并记录冲突项；验收：docs/research/spike-10-integration-evidence/topics/topic-11-ledger.md 区分事实、推断和未知。
- [ ] 11.12 组合该主题与另一已合并 Spike 的契约，新增一条 cross-spike 纵向路径；验收：docs/research/spike-10-integration-evidence/scenarios/topic-11-handoff.md 列出输入、输出和失败边界。
- [ ] 11.13 建立对该主题的反例/证据缺口清单；验收：每个缺口都标记为已知、假设或待验证且引用仓库路径。
- [ ] 11.14 在 docs/research/spike-10-integration-evidence/comparisons/topic-11-options.md 比较至少两种交接方案；验收：用同一组真实仓库证据和合成案例评分，不宣称已批准决策。
- [ ] 11.15 为该主题增加本地引用完整性检查脚本；运行脚本，验收：所有仓库相对路径存在，外部链接不作为事实依据。
- [ ] 11.16 审查该主题是否隐含外部网络、凭据或用户数据需求；验收：在材料中逐项记录离线替代和剩余风险。
- [ ] 11.17 新增一个覆盖至少两个 Spike 的 failure-recovery trace；验收：docs/research/spike-10-integration-evidence/scenarios/topic-11-recovery.md 含可重复步骤和责任边界。
- [ ] 11.18 在 docs/research/spike-10-integration-evidence/findings/topic-11-closure.md 更新证据矩阵与决策顺序；验收：来源完整、未决问题仍明确且无架构批准暗示。
## 12. 故障恢复和降级边界

- [ ] 12.1 在 docs/research/spike-10-integration-evidence/topics/故障恢复和降级边界.md 建立“故障恢复和降级边界”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [ ] 12.2 为“故障恢复和降级边界”新增本地有效合成夹具 spikes/spike-10-integration-evidence/fixtures/故障恢复和降级边界-valid.json，并在 spikes/spike-10-integration-evidence/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-10-integration-evidence/fixtures/故障恢复和降级边界-valid.json 可解析。
- [ ] 12.3 在 spikes/spike-10-integration-evidence/tests/test_故障恢复和降级边界.py 写预期行为测试，并在 spikes/spike-10-integration-evidence/src/故障恢复和降级边界.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-10-integration-evidence/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [ ] 12.4 实现 spikes/spike-10-integration-evidence/src/故障恢复和降级边界.py 中处理“故障恢复和降级边界”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-10-integration-evidence/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [ ] 12.5 新增 spikes/spike-10-integration-evidence/fixtures/故障恢复和降级边界-invalid.json 表示“故障恢复和降级边界”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-10-integration-evidence/fixtures/故障恢复和降级边界-invalid.json 可解析且 README 指出无效字段。
- [ ] 12.6 为“故障恢复和降级边界”定义稳定诊断码和可定位消息，并补充到 test_故障恢复和降级边界.py；运行 python -m unittest discover -s spikes/spike-10-integration-evidence/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 12.7 增加“故障恢复和降级边界”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-10-integration-evidence/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 12.8 在 docs/research/spike-10-integration-evidence/comparisons/故障恢复和降级边界.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 12.9 在 spikes/spike-10-integration-evidence/benchmarks/bench_故障恢复和降级边界.py 建立可重复规模阶梯并记录“故障恢复和降级边界”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 12.10 在 docs/research/spike-10-integration-evidence/findings/故障恢复和降级边界.md 总结“故障恢复和降级边界”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-10-integration-evidence/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

- [ ] 12.11 为该主题建立有来源路径的 evidence ledger 增量并记录冲突项；验收：docs/research/spike-10-integration-evidence/topics/topic-12-ledger.md 区分事实、推断和未知。
- [ ] 12.12 组合该主题与另一已合并 Spike 的契约，新增一条 cross-spike 纵向路径；验收：docs/research/spike-10-integration-evidence/scenarios/topic-12-handoff.md 列出输入、输出和失败边界。
- [ ] 12.13 建立对该主题的反例/证据缺口清单；验收：每个缺口都标记为已知、假设或待验证且引用仓库路径。
- [ ] 12.14 在 docs/research/spike-10-integration-evidence/comparisons/topic-12-options.md 比较至少两种交接方案；验收：用同一组真实仓库证据和合成案例评分，不宣称已批准决策。
- [ ] 12.15 为该主题增加本地引用完整性检查脚本；运行脚本，验收：所有仓库相对路径存在，外部链接不作为事实依据。
- [ ] 12.16 审查该主题是否隐含外部网络、凭据或用户数据需求；验收：在材料中逐项记录离线替代和剩余风险。
- [ ] 12.17 新增一个覆盖至少两个 Spike 的 failure-recovery trace；验收：docs/research/spike-10-integration-evidence/scenarios/topic-12-recovery.md 含可重复步骤和责任边界。
- [ ] 12.18 在 docs/research/spike-10-integration-evidence/findings/topic-12-closure.md 更新证据矩阵与决策顺序；验收：来源完整、未决问题仍明确且无架构批准暗示。
## 13. 本地离线运行边界

- [ ] 13.1 在 docs/research/spike-10-integration-evidence/topics/本地离线运行边界.md 建立“本地离线运行边界”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [ ] 13.2 为“本地离线运行边界”新增本地有效合成夹具 spikes/spike-10-integration-evidence/fixtures/本地离线运行边界-valid.json，并在 spikes/spike-10-integration-evidence/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-10-integration-evidence/fixtures/本地离线运行边界-valid.json 可解析。
- [ ] 13.3 在 spikes/spike-10-integration-evidence/tests/test_本地离线运行边界.py 写预期行为测试，并在 spikes/spike-10-integration-evidence/src/本地离线运行边界.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-10-integration-evidence/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [ ] 13.4 实现 spikes/spike-10-integration-evidence/src/本地离线运行边界.py 中处理“本地离线运行边界”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-10-integration-evidence/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [ ] 13.5 新增 spikes/spike-10-integration-evidence/fixtures/本地离线运行边界-invalid.json 表示“本地离线运行边界”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-10-integration-evidence/fixtures/本地离线运行边界-invalid.json 可解析且 README 指出无效字段。
- [ ] 13.6 为“本地离线运行边界”定义稳定诊断码和可定位消息，并补充到 test_本地离线运行边界.py；运行 python -m unittest discover -s spikes/spike-10-integration-evidence/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 13.7 增加“本地离线运行边界”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-10-integration-evidence/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 13.8 在 docs/research/spike-10-integration-evidence/comparisons/本地离线运行边界.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 13.9 在 spikes/spike-10-integration-evidence/benchmarks/bench_本地离线运行边界.py 建立可重复规模阶梯并记录“本地离线运行边界”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 13.10 在 docs/research/spike-10-integration-evidence/findings/本地离线运行边界.md 总结“本地离线运行边界”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-10-integration-evidence/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

- [ ] 13.11 为该主题建立有来源路径的 evidence ledger 增量并记录冲突项；验收：docs/research/spike-10-integration-evidence/topics/topic-13-ledger.md 区分事实、推断和未知。
- [ ] 13.12 组合该主题与另一已合并 Spike 的契约，新增一条 cross-spike 纵向路径；验收：docs/research/spike-10-integration-evidence/scenarios/topic-13-handoff.md 列出输入、输出和失败边界。
- [ ] 13.13 建立对该主题的反例/证据缺口清单；验收：每个缺口都标记为已知、假设或待验证且引用仓库路径。
- [ ] 13.14 在 docs/research/spike-10-integration-evidence/comparisons/topic-13-options.md 比较至少两种交接方案；验收：用同一组真实仓库证据和合成案例评分，不宣称已批准决策。
- [ ] 13.15 为该主题增加本地引用完整性检查脚本；运行脚本，验收：所有仓库相对路径存在，外部链接不作为事实依据。
- [ ] 13.16 审查该主题是否隐含外部网络、凭据或用户数据需求；验收：在材料中逐项记录离线替代和剩余风险。
- [ ] 13.17 新增一个覆盖至少两个 Spike 的 failure-recovery trace；验收：docs/research/spike-10-integration-evidence/scenarios/topic-13-recovery.md 含可重复步骤和责任边界。
- [ ] 13.18 在 docs/research/spike-10-integration-evidence/findings/topic-13-closure.md 更新证据矩阵与决策顺序；验收：来源完整、未决问题仍明确且无架构批准暗示。
## 14. 性能假设与待测指标

- [ ] 14.1 在 docs/research/spike-10-integration-evidence/topics/性能假设与待测指标.md 建立“性能假设与待测指标”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [ ] 14.2 为“性能假设与待测指标”新增本地有效合成夹具 spikes/spike-10-integration-evidence/fixtures/性能假设与待测指标-valid.json，并在 spikes/spike-10-integration-evidence/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-10-integration-evidence/fixtures/性能假设与待测指标-valid.json 可解析。
- [ ] 14.3 在 spikes/spike-10-integration-evidence/tests/test_性能假设与待测指标.py 写预期行为测试，并在 spikes/spike-10-integration-evidence/src/性能假设与待测指标.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-10-integration-evidence/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [ ] 14.4 实现 spikes/spike-10-integration-evidence/src/性能假设与待测指标.py 中处理“性能假设与待测指标”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-10-integration-evidence/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [ ] 14.5 新增 spikes/spike-10-integration-evidence/fixtures/性能假设与待测指标-invalid.json 表示“性能假设与待测指标”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-10-integration-evidence/fixtures/性能假设与待测指标-invalid.json 可解析且 README 指出无效字段。
- [ ] 14.6 为“性能假设与待测指标”定义稳定诊断码和可定位消息，并补充到 test_性能假设与待测指标.py；运行 python -m unittest discover -s spikes/spike-10-integration-evidence/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 14.7 增加“性能假设与待测指标”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-10-integration-evidence/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 14.8 在 docs/research/spike-10-integration-evidence/comparisons/性能假设与待测指标.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 14.9 在 spikes/spike-10-integration-evidence/benchmarks/bench_性能假设与待测指标.py 建立可重复规模阶梯并记录“性能假设与待测指标”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 14.10 在 docs/research/spike-10-integration-evidence/findings/性能假设与待测指标.md 总结“性能假设与待测指标”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-10-integration-evidence/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

- [ ] 14.11 为该主题建立有来源路径的 evidence ledger 增量并记录冲突项；验收：docs/research/spike-10-integration-evidence/topics/topic-14-ledger.md 区分事实、推断和未知。
- [ ] 14.12 组合该主题与另一已合并 Spike 的契约，新增一条 cross-spike 纵向路径；验收：docs/research/spike-10-integration-evidence/scenarios/topic-14-handoff.md 列出输入、输出和失败边界。
- [ ] 14.13 建立对该主题的反例/证据缺口清单；验收：每个缺口都标记为已知、假设或待验证且引用仓库路径。
- [ ] 14.14 在 docs/research/spike-10-integration-evidence/comparisons/topic-14-options.md 比较至少两种交接方案；验收：用同一组真实仓库证据和合成案例评分，不宣称已批准决策。
- [ ] 14.15 为该主题增加本地引用完整性检查脚本；运行脚本，验收：所有仓库相对路径存在，外部链接不作为事实依据。
- [ ] 14.16 审查该主题是否隐含外部网络、凭据或用户数据需求；验收：在材料中逐项记录离线替代和剩余风险。
- [ ] 14.17 新增一个覆盖至少两个 Spike 的 failure-recovery trace；验收：docs/research/spike-10-integration-evidence/scenarios/topic-14-recovery.md 含可重复步骤和责任边界。
- [ ] 14.18 在 docs/research/spike-10-integration-evidence/findings/topic-14-closure.md 更新证据矩阵与决策顺序；验收：来源完整、未决问题仍明确且无架构批准暗示。
## 15. 观测性字段和诊断入口

- [ ] 15.1 在 docs/research/spike-10-integration-evidence/topics/观测性字段和诊断入口.md 建立“观测性字段和诊断入口”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [ ] 15.2 为“观测性字段和诊断入口”新增本地有效合成夹具 spikes/spike-10-integration-evidence/fixtures/观测性字段和诊断入口-valid.json，并在 spikes/spike-10-integration-evidence/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-10-integration-evidence/fixtures/观测性字段和诊断入口-valid.json 可解析。
- [ ] 15.3 在 spikes/spike-10-integration-evidence/tests/test_观测性字段和诊断入口.py 写预期行为测试，并在 spikes/spike-10-integration-evidence/src/观测性字段和诊断入口.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-10-integration-evidence/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [ ] 15.4 实现 spikes/spike-10-integration-evidence/src/观测性字段和诊断入口.py 中处理“观测性字段和诊断入口”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-10-integration-evidence/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [ ] 15.5 新增 spikes/spike-10-integration-evidence/fixtures/观测性字段和诊断入口-invalid.json 表示“观测性字段和诊断入口”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-10-integration-evidence/fixtures/观测性字段和诊断入口-invalid.json 可解析且 README 指出无效字段。
- [ ] 15.6 为“观测性字段和诊断入口”定义稳定诊断码和可定位消息，并补充到 test_观测性字段和诊断入口.py；运行 python -m unittest discover -s spikes/spike-10-integration-evidence/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 15.7 增加“观测性字段和诊断入口”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-10-integration-evidence/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 15.8 在 docs/research/spike-10-integration-evidence/comparisons/观测性字段和诊断入口.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 15.9 在 spikes/spike-10-integration-evidence/benchmarks/bench_观测性字段和诊断入口.py 建立可重复规模阶梯并记录“观测性字段和诊断入口”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 15.10 在 docs/research/spike-10-integration-evidence/findings/观测性字段和诊断入口.md 总结“观测性字段和诊断入口”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-10-integration-evidence/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

- [ ] 15.11 为该主题建立有来源路径的 evidence ledger 增量并记录冲突项；验收：docs/research/spike-10-integration-evidence/topics/topic-15-ledger.md 区分事实、推断和未知。
- [ ] 15.12 组合该主题与另一已合并 Spike 的契约，新增一条 cross-spike 纵向路径；验收：docs/research/spike-10-integration-evidence/scenarios/topic-15-handoff.md 列出输入、输出和失败边界。
- [ ] 15.13 建立对该主题的反例/证据缺口清单；验收：每个缺口都标记为已知、假设或待验证且引用仓库路径。
- [ ] 15.14 在 docs/research/spike-10-integration-evidence/comparisons/topic-15-options.md 比较至少两种交接方案；验收：用同一组真实仓库证据和合成案例评分，不宣称已批准决策。
- [ ] 15.15 为该主题增加本地引用完整性检查脚本；运行脚本，验收：所有仓库相对路径存在，外部链接不作为事实依据。
- [ ] 15.16 审查该主题是否隐含外部网络、凭据或用户数据需求；验收：在材料中逐项记录离线替代和剩余风险。
- [ ] 15.17 新增一个覆盖至少两个 Spike 的 failure-recovery trace；验收：docs/research/spike-10-integration-evidence/scenarios/topic-15-recovery.md 含可重复步骤和责任边界。
- [ ] 15.18 在 docs/research/spike-10-integration-evidence/findings/topic-15-closure.md 更新证据矩阵与决策顺序；验收：来源完整、未决问题仍明确且无架构批准暗示。
## 16. 版本所有权和兼容承诺

- [ ] 16.1 在 docs/research/spike-10-integration-evidence/topics/版本所有权和兼容承诺.md 建立“版本所有权和兼容承诺”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [ ] 16.2 为“版本所有权和兼容承诺”新增本地有效合成夹具 spikes/spike-10-integration-evidence/fixtures/版本所有权和兼容承诺-valid.json，并在 spikes/spike-10-integration-evidence/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-10-integration-evidence/fixtures/版本所有权和兼容承诺-valid.json 可解析。
- [ ] 16.3 在 spikes/spike-10-integration-evidence/tests/test_版本所有权和兼容承诺.py 写预期行为测试，并在 spikes/spike-10-integration-evidence/src/版本所有权和兼容承诺.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-10-integration-evidence/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [ ] 16.4 实现 spikes/spike-10-integration-evidence/src/版本所有权和兼容承诺.py 中处理“版本所有权和兼容承诺”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-10-integration-evidence/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [ ] 16.5 新增 spikes/spike-10-integration-evidence/fixtures/版本所有权和兼容承诺-invalid.json 表示“版本所有权和兼容承诺”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-10-integration-evidence/fixtures/版本所有权和兼容承诺-invalid.json 可解析且 README 指出无效字段。
- [ ] 16.6 为“版本所有权和兼容承诺”定义稳定诊断码和可定位消息，并补充到 test_版本所有权和兼容承诺.py；运行 python -m unittest discover -s spikes/spike-10-integration-evidence/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 16.7 增加“版本所有权和兼容承诺”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-10-integration-evidence/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 16.8 在 docs/research/spike-10-integration-evidence/comparisons/版本所有权和兼容承诺.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 16.9 在 spikes/spike-10-integration-evidence/benchmarks/bench_版本所有权和兼容承诺.py 建立可重复规模阶梯并记录“版本所有权和兼容承诺”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 16.10 在 docs/research/spike-10-integration-evidence/findings/版本所有权和兼容承诺.md 总结“版本所有权和兼容承诺”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-10-integration-evidence/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

- [ ] 16.11 为该主题建立有来源路径的 evidence ledger 增量并记录冲突项；验收：docs/research/spike-10-integration-evidence/topics/topic-16-ledger.md 区分事实、推断和未知。
- [ ] 16.12 组合该主题与另一已合并 Spike 的契约，新增一条 cross-spike 纵向路径；验收：docs/research/spike-10-integration-evidence/scenarios/topic-16-handoff.md 列出输入、输出和失败边界。
- [ ] 16.13 建立对该主题的反例/证据缺口清单；验收：每个缺口都标记为已知、假设或待验证且引用仓库路径。
- [ ] 16.14 在 docs/research/spike-10-integration-evidence/comparisons/topic-16-options.md 比较至少两种交接方案；验收：用同一组真实仓库证据和合成案例评分，不宣称已批准决策。
- [ ] 16.15 为该主题增加本地引用完整性检查脚本；运行脚本，验收：所有仓库相对路径存在，外部链接不作为事实依据。
- [ ] 16.16 审查该主题是否隐含外部网络、凭据或用户数据需求；验收：在材料中逐项记录离线替代和剩余风险。
- [ ] 16.17 新增一个覆盖至少两个 Spike 的 failure-recovery trace；验收：docs/research/spike-10-integration-evidence/scenarios/topic-16-recovery.md 含可重复步骤和责任边界。
- [ ] 16.18 在 docs/research/spike-10-integration-evidence/findings/topic-16-closure.md 更新证据矩阵与决策顺序；验收：来源完整、未决问题仍明确且无架构批准暗示。
## 17. 外部集成决策门槛

- [ ] 17.1 在 docs/research/spike-10-integration-evidence/topics/外部集成决策门槛.md 建立“外部集成决策门槛”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [ ] 17.2 为“外部集成决策门槛”新增本地有效合成夹具 spikes/spike-10-integration-evidence/fixtures/外部集成决策门槛-valid.json，并在 spikes/spike-10-integration-evidence/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-10-integration-evidence/fixtures/外部集成决策门槛-valid.json 可解析。
- [ ] 17.3 在 spikes/spike-10-integration-evidence/tests/test_外部集成决策门槛.py 写预期行为测试，并在 spikes/spike-10-integration-evidence/src/外部集成决策门槛.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-10-integration-evidence/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [ ] 17.4 实现 spikes/spike-10-integration-evidence/src/外部集成决策门槛.py 中处理“外部集成决策门槛”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-10-integration-evidence/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [ ] 17.5 新增 spikes/spike-10-integration-evidence/fixtures/外部集成决策门槛-invalid.json 表示“外部集成决策门槛”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-10-integration-evidence/fixtures/外部集成决策门槛-invalid.json 可解析且 README 指出无效字段。
- [ ] 17.6 为“外部集成决策门槛”定义稳定诊断码和可定位消息，并补充到 test_外部集成决策门槛.py；运行 python -m unittest discover -s spikes/spike-10-integration-evidence/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 17.7 增加“外部集成决策门槛”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-10-integration-evidence/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 17.8 在 docs/research/spike-10-integration-evidence/comparisons/外部集成决策门槛.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 17.9 在 spikes/spike-10-integration-evidence/benchmarks/bench_外部集成决策门槛.py 建立可重复规模阶梯并记录“外部集成决策门槛”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 17.10 在 docs/research/spike-10-integration-evidence/findings/外部集成决策门槛.md 总结“外部集成决策门槛”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-10-integration-evidence/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

- [ ] 17.11 为该主题建立有来源路径的 evidence ledger 增量并记录冲突项；验收：docs/research/spike-10-integration-evidence/topics/topic-17-ledger.md 区分事实、推断和未知。
- [ ] 17.12 组合该主题与另一已合并 Spike 的契约，新增一条 cross-spike 纵向路径；验收：docs/research/spike-10-integration-evidence/scenarios/topic-17-handoff.md 列出输入、输出和失败边界。
- [ ] 17.13 建立对该主题的反例/证据缺口清单；验收：每个缺口都标记为已知、假设或待验证且引用仓库路径。
- [ ] 17.14 在 docs/research/spike-10-integration-evidence/comparisons/topic-17-options.md 比较至少两种交接方案；验收：用同一组真实仓库证据和合成案例评分，不宣称已批准决策。
- [ ] 17.15 为该主题增加本地引用完整性检查脚本；运行脚本，验收：所有仓库相对路径存在，外部链接不作为事实依据。
- [ ] 17.16 审查该主题是否隐含外部网络、凭据或用户数据需求；验收：在材料中逐项记录离线替代和剩余风险。
- [ ] 17.17 新增一个覆盖至少两个 Spike 的 failure-recovery trace；验收：docs/research/spike-10-integration-evidence/scenarios/topic-17-recovery.md 含可重复步骤和责任边界。
- [ ] 17.18 在 docs/research/spike-10-integration-evidence/findings/topic-17-closure.md 更新证据矩阵与决策顺序；验收：来源完整、未决问题仍明确且无架构批准暗示。
## 18. 有证据支撑的开放问题台账

- [ ] 18.1 在 docs/research/spike-10-integration-evidence/topics/有证据支撑的开放问题台账.md 建立“有证据支撑的开放问题台账”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [ ] 18.2 为“有证据支撑的开放问题台账”新增本地有效合成夹具 spikes/spike-10-integration-evidence/fixtures/有证据支撑的开放问题台账-valid.json，并在 spikes/spike-10-integration-evidence/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-10-integration-evidence/fixtures/有证据支撑的开放问题台账-valid.json 可解析。
- [ ] 18.3 在 spikes/spike-10-integration-evidence/tests/test_有证据支撑的开放问题台账.py 写预期行为测试，并在 spikes/spike-10-integration-evidence/src/有证据支撑的开放问题台账.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-10-integration-evidence/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [ ] 18.4 实现 spikes/spike-10-integration-evidence/src/有证据支撑的开放问题台账.py 中处理“有证据支撑的开放问题台账”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-10-integration-evidence/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [ ] 18.5 新增 spikes/spike-10-integration-evidence/fixtures/有证据支撑的开放问题台账-invalid.json 表示“有证据支撑的开放问题台账”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-10-integration-evidence/fixtures/有证据支撑的开放问题台账-invalid.json 可解析且 README 指出无效字段。
- [ ] 18.6 为“有证据支撑的开放问题台账”定义稳定诊断码和可定位消息，并补充到 test_有证据支撑的开放问题台账.py；运行 python -m unittest discover -s spikes/spike-10-integration-evidence/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 18.7 增加“有证据支撑的开放问题台账”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-10-integration-evidence/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 18.8 在 docs/research/spike-10-integration-evidence/comparisons/有证据支撑的开放问题台账.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 18.9 在 spikes/spike-10-integration-evidence/benchmarks/bench_有证据支撑的开放问题台账.py 建立可重复规模阶梯并记录“有证据支撑的开放问题台账”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 18.10 在 docs/research/spike-10-integration-evidence/findings/有证据支撑的开放问题台账.md 总结“有证据支撑的开放问题台账”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-10-integration-evidence/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

- [ ] 18.11 为该主题建立有来源路径的 evidence ledger 增量并记录冲突项；验收：docs/research/spike-10-integration-evidence/topics/topic-18-ledger.md 区分事实、推断和未知。
- [ ] 18.12 组合该主题与另一已合并 Spike 的契约，新增一条 cross-spike 纵向路径；验收：docs/research/spike-10-integration-evidence/scenarios/topic-18-handoff.md 列出输入、输出和失败边界。
- [ ] 18.13 建立对该主题的反例/证据缺口清单；验收：每个缺口都标记为已知、假设或待验证且引用仓库路径。
- [ ] 18.14 在 docs/research/spike-10-integration-evidence/comparisons/topic-18-options.md 比较至少两种交接方案；验收：用同一组真实仓库证据和合成案例评分，不宣称已批准决策。
- [ ] 18.15 为该主题增加本地引用完整性检查脚本；运行脚本，验收：所有仓库相对路径存在，外部链接不作为事实依据。
- [ ] 18.16 审查该主题是否隐含外部网络、凭据或用户数据需求；验收：在材料中逐项记录离线替代和剩余风险。
- [ ] 18.17 新增一个覆盖至少两个 Spike 的 failure-recovery trace；验收：docs/research/spike-10-integration-evidence/scenarios/topic-18-recovery.md 含可重复步骤和责任边界。
- [ ] 18.18 在 docs/research/spike-10-integration-evidence/findings/topic-18-closure.md 更新证据矩阵与决策顺序；验收：来源完整、未决问题仍明确且无架构批准暗示。
## 19. ADR 候选项和后续决策顺序

- [ ] 19.1 在 docs/research/spike-10-integration-evidence/topics/adr-候选项和后续决策顺序.md 建立“ADR 候选项和后续决策顺序”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [ ] 19.2 为“ADR 候选项和后续决策顺序”新增本地有效合成夹具 spikes/spike-10-integration-evidence/fixtures/adr-候选项和后续决策顺序-valid.json，并在 spikes/spike-10-integration-evidence/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-10-integration-evidence/fixtures/adr-候选项和后续决策顺序-valid.json 可解析。
- [ ] 19.3 在 spikes/spike-10-integration-evidence/tests/test_adr_候选项和后续决策顺序.py 写预期行为测试，并在 spikes/spike-10-integration-evidence/src/adr_候选项和后续决策顺序.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-10-integration-evidence/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [ ] 19.4 实现 spikes/spike-10-integration-evidence/src/adr_候选项和后续决策顺序.py 中处理“ADR 候选项和后续决策顺序”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-10-integration-evidence/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [ ] 19.5 新增 spikes/spike-10-integration-evidence/fixtures/adr-候选项和后续决策顺序-invalid.json 表示“ADR 候选项和后续决策顺序”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-10-integration-evidence/fixtures/adr-候选项和后续决策顺序-invalid.json 可解析且 README 指出无效字段。
- [ ] 19.6 为“ADR 候选项和后续决策顺序”定义稳定诊断码和可定位消息，并补充到 test_adr_候选项和后续决策顺序.py；运行 python -m unittest discover -s spikes/spike-10-integration-evidence/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 19.7 增加“ADR 候选项和后续决策顺序”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-10-integration-evidence/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 19.8 在 docs/research/spike-10-integration-evidence/comparisons/adr-候选项和后续决策顺序.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 19.9 在 spikes/spike-10-integration-evidence/benchmarks/bench_adr_候选项和后续决策顺序.py 建立可重复规模阶梯并记录“ADR 候选项和后续决策顺序”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 19.10 在 docs/research/spike-10-integration-evidence/findings/adr-候选项和后续决策顺序.md 总结“ADR 候选项和后续决策顺序”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-10-integration-evidence/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

- [ ] 19.11 为该主题建立有来源路径的 evidence ledger 增量并记录冲突项；验收：docs/research/spike-10-integration-evidence/topics/topic-19-ledger.md 区分事实、推断和未知。
- [ ] 19.12 组合该主题与另一已合并 Spike 的契约，新增一条 cross-spike 纵向路径；验收：docs/research/spike-10-integration-evidence/scenarios/topic-19-handoff.md 列出输入、输出和失败边界。
- [ ] 19.13 建立对该主题的反例/证据缺口清单；验收：每个缺口都标记为已知、假设或待验证且引用仓库路径。
- [ ] 19.14 在 docs/research/spike-10-integration-evidence/comparisons/topic-19-options.md 比较至少两种交接方案；验收：用同一组真实仓库证据和合成案例评分，不宣称已批准决策。
- [ ] 19.15 为该主题增加本地引用完整性检查脚本；运行脚本，验收：所有仓库相对路径存在，外部链接不作为事实依据。
- [ ] 19.16 审查该主题是否隐含外部网络、凭据或用户数据需求；验收：在材料中逐项记录离线替代和剩余风险。
- [ ] 19.17 新增一个覆盖至少两个 Spike 的 failure-recovery trace；验收：docs/research/spike-10-integration-evidence/scenarios/topic-19-recovery.md 含可重复步骤和责任边界。
- [ ] 19.18 在 docs/research/spike-10-integration-evidence/findings/topic-19-closure.md 更新证据矩阵与决策顺序；验收：来源完整、未决问题仍明确且无架构批准暗示。
## Workflow follow-up

- Review the research and prototype outputs before archiving the change.
