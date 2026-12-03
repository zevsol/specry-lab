# Tasks

## 1. 能力与证据目录

- [ ] 1.1 在 docs/research/spike-10-integration-evidence/topics/能力与证据目录.md 建立“能力与证据目录”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [ ] 1.2 为“能力与证据目录”新增本地有效合成夹具 spikes/spike-10-integration-evidence/fixtures/能力与证据目录-valid.json，并在 spikes/spike-10-integration-evidence/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-10-integration-evidence/fixtures/能力与证据目录-valid.json 可解析。
- [ ] 1.3 在 spikes/spike-10-integration-evidence/tests/test_能力与证据目录.py 写预期行为测试，并在 spikes/spike-10-integration-evidence/src/能力与证据目录.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-10-integration-evidence/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [ ] 1.4 实现 spikes/spike-10-integration-evidence/src/能力与证据目录.py 中处理“能力与证据目录”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-10-integration-evidence/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [ ] 1.5 新增 spikes/spike-10-integration-evidence/fixtures/能力与证据目录-invalid.json 表示“能力与证据目录”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-10-integration-evidence/fixtures/能力与证据目录-invalid.json 可解析且 README 指出无效字段。
- [ ] 1.6 为“能力与证据目录”定义稳定诊断码和可定位消息，并补充到 test_能力与证据目录.py；运行 python -m unittest discover -s spikes/spike-10-integration-evidence/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 1.7 增加“能力与证据目录”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-10-integration-evidence/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 1.8 在 docs/research/spike-10-integration-evidence/comparisons/能力与证据目录.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 1.9 在 spikes/spike-10-integration-evidence/benchmarks/bench_能力与证据目录.py 建立可重复规模阶梯并记录“能力与证据目录”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 1.10 在 docs/research/spike-10-integration-evidence/findings/能力与证据目录.md 总结“能力与证据目录”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-10-integration-evidence/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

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

## Workflow follow-up

- Review the research and prototype outputs before archiving the change.
