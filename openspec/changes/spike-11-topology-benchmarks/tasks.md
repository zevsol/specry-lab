# Tasks

## 1. 线性 pipeline

- [ ] 1.1 在 docs/research/spike-11-topology-benchmarks/topics/线性-pipeline.md 建立“线性 pipeline”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [ ] 1.2 为“线性 pipeline”新增本地有效合成夹具 spikes/spike-11-topology-benchmarks/fixtures/线性-pipeline-valid.json，并在 spikes/spike-11-topology-benchmarks/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-11-topology-benchmarks/fixtures/线性-pipeline-valid.json 可解析。
- [ ] 1.3 在 spikes/spike-11-topology-benchmarks/tests/test_线性_pipeline.py 写预期行为测试，并在 spikes/spike-11-topology-benchmarks/src/线性_pipeline.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-11-topology-benchmarks/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [ ] 1.4 实现 spikes/spike-11-topology-benchmarks/src/线性_pipeline.py 中处理“线性 pipeline”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-11-topology-benchmarks/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [ ] 1.5 新增 spikes/spike-11-topology-benchmarks/fixtures/线性-pipeline-invalid.json 表示“线性 pipeline”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-11-topology-benchmarks/fixtures/线性-pipeline-invalid.json 可解析且 README 指出无效字段。
- [ ] 1.6 为“线性 pipeline”定义稳定诊断码和可定位消息，并补充到 test_线性_pipeline.py；运行 python -m unittest discover -s spikes/spike-11-topology-benchmarks/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 1.7 增加“线性 pipeline”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-11-topology-benchmarks/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 1.8 在 docs/research/spike-11-topology-benchmarks/comparisons/线性-pipeline.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 1.9 在 spikes/spike-11-topology-benchmarks/benchmarks/bench_线性_pipeline.py 建立可重复规模阶梯并记录“线性 pipeline”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 1.10 在 docs/research/spike-11-topology-benchmarks/findings/线性-pipeline.md 总结“线性 pipeline”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-11-topology-benchmarks/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

## 2. fan-out 与 fan-in

- [ ] 2.1 在 docs/research/spike-11-topology-benchmarks/topics/fan-out-与-fan-in.md 建立“fan-out 与 fan-in”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [ ] 2.2 为“fan-out 与 fan-in”新增本地有效合成夹具 spikes/spike-11-topology-benchmarks/fixtures/fan-out-与-fan-in-valid.json，并在 spikes/spike-11-topology-benchmarks/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-11-topology-benchmarks/fixtures/fan-out-与-fan-in-valid.json 可解析。
- [ ] 2.3 在 spikes/spike-11-topology-benchmarks/tests/test_fan_out_与_fan_in.py 写预期行为测试，并在 spikes/spike-11-topology-benchmarks/src/fan_out_与_fan_in.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-11-topology-benchmarks/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [ ] 2.4 实现 spikes/spike-11-topology-benchmarks/src/fan_out_与_fan_in.py 中处理“fan-out 与 fan-in”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-11-topology-benchmarks/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [ ] 2.5 新增 spikes/spike-11-topology-benchmarks/fixtures/fan-out-与-fan-in-invalid.json 表示“fan-out 与 fan-in”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-11-topology-benchmarks/fixtures/fan-out-与-fan-in-invalid.json 可解析且 README 指出无效字段。
- [ ] 2.6 为“fan-out 与 fan-in”定义稳定诊断码和可定位消息，并补充到 test_fan_out_与_fan_in.py；运行 python -m unittest discover -s spikes/spike-11-topology-benchmarks/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 2.7 增加“fan-out 与 fan-in”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-11-topology-benchmarks/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 2.8 在 docs/research/spike-11-topology-benchmarks/comparisons/fan-out-与-fan-in.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 2.9 在 spikes/spike-11-topology-benchmarks/benchmarks/bench_fan_out_与_fan_in.py 建立可重复规模阶梯并记录“fan-out 与 fan-in”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 2.10 在 docs/research/spike-11-topology-benchmarks/findings/fan-out-与-fan-in.md 总结“fan-out 与 fan-in”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-11-topology-benchmarks/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

## 3. 嵌套 subflow

- [ ] 3.1 在 docs/research/spike-11-topology-benchmarks/topics/嵌套-subflow.md 建立“嵌套 subflow”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [ ] 3.2 为“嵌套 subflow”新增本地有效合成夹具 spikes/spike-11-topology-benchmarks/fixtures/嵌套-subflow-valid.json，并在 spikes/spike-11-topology-benchmarks/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-11-topology-benchmarks/fixtures/嵌套-subflow-valid.json 可解析。
- [ ] 3.3 在 spikes/spike-11-topology-benchmarks/tests/test_嵌套_subflow.py 写预期行为测试，并在 spikes/spike-11-topology-benchmarks/src/嵌套_subflow.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-11-topology-benchmarks/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [ ] 3.4 实现 spikes/spike-11-topology-benchmarks/src/嵌套_subflow.py 中处理“嵌套 subflow”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-11-topology-benchmarks/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [ ] 3.5 新增 spikes/spike-11-topology-benchmarks/fixtures/嵌套-subflow-invalid.json 表示“嵌套 subflow”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-11-topology-benchmarks/fixtures/嵌套-subflow-invalid.json 可解析且 README 指出无效字段。
- [ ] 3.6 为“嵌套 subflow”定义稳定诊断码和可定位消息，并补充到 test_嵌套_subflow.py；运行 python -m unittest discover -s spikes/spike-11-topology-benchmarks/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 3.7 增加“嵌套 subflow”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-11-topology-benchmarks/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 3.8 在 docs/research/spike-11-topology-benchmarks/comparisons/嵌套-subflow.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 3.9 在 spikes/spike-11-topology-benchmarks/benchmarks/bench_嵌套_subflow.py 建立可重复规模阶梯并记录“嵌套 subflow”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 3.10 在 docs/research/spike-11-topology-benchmarks/findings/嵌套-subflow.md 总结“嵌套 subflow”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-11-topology-benchmarks/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

## 4. 共享依赖节点

- [ ] 4.1 在 docs/research/spike-11-topology-benchmarks/topics/共享依赖节点.md 建立“共享依赖节点”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [ ] 4.2 为“共享依赖节点”新增本地有效合成夹具 spikes/spike-11-topology-benchmarks/fixtures/共享依赖节点-valid.json，并在 spikes/spike-11-topology-benchmarks/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-11-topology-benchmarks/fixtures/共享依赖节点-valid.json 可解析。
- [ ] 4.3 在 spikes/spike-11-topology-benchmarks/tests/test_共享依赖节点.py 写预期行为测试，并在 spikes/spike-11-topology-benchmarks/src/共享依赖节点.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-11-topology-benchmarks/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [ ] 4.4 实现 spikes/spike-11-topology-benchmarks/src/共享依赖节点.py 中处理“共享依赖节点”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-11-topology-benchmarks/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [ ] 4.5 新增 spikes/spike-11-topology-benchmarks/fixtures/共享依赖节点-invalid.json 表示“共享依赖节点”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-11-topology-benchmarks/fixtures/共享依赖节点-invalid.json 可解析且 README 指出无效字段。
- [ ] 4.6 为“共享依赖节点”定义稳定诊断码和可定位消息，并补充到 test_共享依赖节点.py；运行 python -m unittest discover -s spikes/spike-11-topology-benchmarks/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 4.7 增加“共享依赖节点”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-11-topology-benchmarks/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 4.8 在 docs/research/spike-11-topology-benchmarks/comparisons/共享依赖节点.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 4.9 在 spikes/spike-11-topology-benchmarks/benchmarks/bench_共享依赖节点.py 建立可重复规模阶梯并记录“共享依赖节点”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 4.10 在 docs/research/spike-11-topology-benchmarks/findings/共享依赖节点.md 总结“共享依赖节点”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-11-topology-benchmarks/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

## 5. critical path 优先策略

- [ ] 5.1 在 docs/research/spike-11-topology-benchmarks/topics/critical-path-优先策略.md 建立“critical path 优先策略”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [ ] 5.2 为“critical path 优先策略”新增本地有效合成夹具 spikes/spike-11-topology-benchmarks/fixtures/critical-path-优先策略-valid.json，并在 spikes/spike-11-topology-benchmarks/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-11-topology-benchmarks/fixtures/critical-path-优先策略-valid.json 可解析。
- [ ] 5.3 在 spikes/spike-11-topology-benchmarks/tests/test_critical_path_优先策略.py 写预期行为测试，并在 spikes/spike-11-topology-benchmarks/src/critical_path_优先策略.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-11-topology-benchmarks/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [ ] 5.4 实现 spikes/spike-11-topology-benchmarks/src/critical_path_优先策略.py 中处理“critical path 优先策略”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-11-topology-benchmarks/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [ ] 5.5 新增 spikes/spike-11-topology-benchmarks/fixtures/critical-path-优先策略-invalid.json 表示“critical path 优先策略”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-11-topology-benchmarks/fixtures/critical-path-优先策略-invalid.json 可解析且 README 指出无效字段。
- [ ] 5.6 为“critical path 优先策略”定义稳定诊断码和可定位消息，并补充到 test_critical_path_优先策略.py；运行 python -m unittest discover -s spikes/spike-11-topology-benchmarks/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 5.7 增加“critical path 优先策略”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-11-topology-benchmarks/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 5.8 在 docs/research/spike-11-topology-benchmarks/comparisons/critical-path-优先策略.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 5.9 在 spikes/spike-11-topology-benchmarks/benchmarks/bench_critical_path_优先策略.py 建立可重复规模阶梯并记录“critical path 优先策略”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 5.10 在 docs/research/spike-11-topology-benchmarks/findings/critical-path-优先策略.md 总结“critical path 优先策略”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-11-topology-benchmarks/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

## 6. reconvergent graph

- [ ] 6.1 在 docs/research/spike-11-topology-benchmarks/topics/reconvergent-graph.md 建立“reconvergent graph”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [ ] 6.2 为“reconvergent graph”新增本地有效合成夹具 spikes/spike-11-topology-benchmarks/fixtures/reconvergent-graph-valid.json，并在 spikes/spike-11-topology-benchmarks/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-11-topology-benchmarks/fixtures/reconvergent-graph-valid.json 可解析。
- [ ] 6.3 在 spikes/spike-11-topology-benchmarks/tests/test_reconvergent_graph.py 写预期行为测试，并在 spikes/spike-11-topology-benchmarks/src/reconvergent_graph.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-11-topology-benchmarks/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [ ] 6.4 实现 spikes/spike-11-topology-benchmarks/src/reconvergent_graph.py 中处理“reconvergent graph”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-11-topology-benchmarks/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [ ] 6.5 新增 spikes/spike-11-topology-benchmarks/fixtures/reconvergent-graph-invalid.json 表示“reconvergent graph”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-11-topology-benchmarks/fixtures/reconvergent-graph-invalid.json 可解析且 README 指出无效字段。
- [ ] 6.6 为“reconvergent graph”定义稳定诊断码和可定位消息，并补充到 test_reconvergent_graph.py；运行 python -m unittest discover -s spikes/spike-11-topology-benchmarks/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 6.7 增加“reconvergent graph”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-11-topology-benchmarks/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 6.8 在 docs/research/spike-11-topology-benchmarks/comparisons/reconvergent-graph.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 6.9 在 spikes/spike-11-topology-benchmarks/benchmarks/bench_reconvergent_graph.py 建立可重复规模阶梯并记录“reconvergent graph”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 6.10 在 docs/research/spike-11-topology-benchmarks/findings/reconvergent-graph.md 总结“reconvergent graph”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-11-topology-benchmarks/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

## 7. 单节点失败传播

- [ ] 7.1 在 docs/research/spike-11-topology-benchmarks/topics/单节点失败传播.md 建立“单节点失败传播”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [ ] 7.2 为“单节点失败传播”新增本地有效合成夹具 spikes/spike-11-topology-benchmarks/fixtures/单节点失败传播-valid.json，并在 spikes/spike-11-topology-benchmarks/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-11-topology-benchmarks/fixtures/单节点失败传播-valid.json 可解析。
- [ ] 7.3 在 spikes/spike-11-topology-benchmarks/tests/test_单节点失败传播.py 写预期行为测试，并在 spikes/spike-11-topology-benchmarks/src/单节点失败传播.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-11-topology-benchmarks/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [ ] 7.4 实现 spikes/spike-11-topology-benchmarks/src/单节点失败传播.py 中处理“单节点失败传播”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-11-topology-benchmarks/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [ ] 7.5 新增 spikes/spike-11-topology-benchmarks/fixtures/单节点失败传播-invalid.json 表示“单节点失败传播”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-11-topology-benchmarks/fixtures/单节点失败传播-invalid.json 可解析且 README 指出无效字段。
- [ ] 7.6 为“单节点失败传播”定义稳定诊断码和可定位消息，并补充到 test_单节点失败传播.py；运行 python -m unittest discover -s spikes/spike-11-topology-benchmarks/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 7.7 增加“单节点失败传播”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-11-topology-benchmarks/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 7.8 在 docs/research/spike-11-topology-benchmarks/comparisons/单节点失败传播.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 7.9 在 spikes/spike-11-topology-benchmarks/benchmarks/bench_单节点失败传播.py 建立可重复规模阶梯并记录“单节点失败传播”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 7.10 在 docs/research/spike-11-topology-benchmarks/findings/单节点失败传播.md 总结“单节点失败传播”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-11-topology-benchmarks/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

## 8. retry、skip 与 abort

- [ ] 8.1 在 docs/research/spike-11-topology-benchmarks/topics/retryskip-与-abort.md 建立“retry、skip 与 abort”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [ ] 8.2 为“retry、skip 与 abort”新增本地有效合成夹具 spikes/spike-11-topology-benchmarks/fixtures/retryskip-与-abort-valid.json，并在 spikes/spike-11-topology-benchmarks/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-11-topology-benchmarks/fixtures/retryskip-与-abort-valid.json 可解析。
- [ ] 8.3 在 spikes/spike-11-topology-benchmarks/tests/test_retryskip_与_abort.py 写预期行为测试，并在 spikes/spike-11-topology-benchmarks/src/retryskip_与_abort.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-11-topology-benchmarks/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [ ] 8.4 实现 spikes/spike-11-topology-benchmarks/src/retryskip_与_abort.py 中处理“retry、skip 与 abort”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-11-topology-benchmarks/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [ ] 8.5 新增 spikes/spike-11-topology-benchmarks/fixtures/retryskip-与-abort-invalid.json 表示“retry、skip 与 abort”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-11-topology-benchmarks/fixtures/retryskip-与-abort-invalid.json 可解析且 README 指出无效字段。
- [ ] 8.6 为“retry、skip 与 abort”定义稳定诊断码和可定位消息，并补充到 test_retryskip_与_abort.py；运行 python -m unittest discover -s spikes/spike-11-topology-benchmarks/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 8.7 增加“retry、skip 与 abort”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-11-topology-benchmarks/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 8.8 在 docs/research/spike-11-topology-benchmarks/comparisons/retryskip-与-abort.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 8.9 在 spikes/spike-11-topology-benchmarks/benchmarks/bench_retryskip_与_abort.py 建立可重复规模阶梯并记录“retry、skip 与 abort”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 8.10 在 docs/research/spike-11-topology-benchmarks/findings/retryskip-与-abort.md 总结“retry、skip 与 abort”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-11-topology-benchmarks/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

## 9. 取消信号传播

- [ ] 9.1 在 docs/research/spike-11-topology-benchmarks/topics/取消信号传播.md 建立“取消信号传播”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [ ] 9.2 为“取消信号传播”新增本地有效合成夹具 spikes/spike-11-topology-benchmarks/fixtures/取消信号传播-valid.json，并在 spikes/spike-11-topology-benchmarks/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-11-topology-benchmarks/fixtures/取消信号传播-valid.json 可解析。
- [ ] 9.3 在 spikes/spike-11-topology-benchmarks/tests/test_取消信号传播.py 写预期行为测试，并在 spikes/spike-11-topology-benchmarks/src/取消信号传播.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-11-topology-benchmarks/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [ ] 9.4 实现 spikes/spike-11-topology-benchmarks/src/取消信号传播.py 中处理“取消信号传播”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-11-topology-benchmarks/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [ ] 9.5 新增 spikes/spike-11-topology-benchmarks/fixtures/取消信号传播-invalid.json 表示“取消信号传播”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-11-topology-benchmarks/fixtures/取消信号传播-invalid.json 可解析且 README 指出无效字段。
- [ ] 9.6 为“取消信号传播”定义稳定诊断码和可定位消息，并补充到 test_取消信号传播.py；运行 python -m unittest discover -s spikes/spike-11-topology-benchmarks/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 9.7 增加“取消信号传播”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-11-topology-benchmarks/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 9.8 在 docs/research/spike-11-topology-benchmarks/comparisons/取消信号传播.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 9.9 在 spikes/spike-11-topology-benchmarks/benchmarks/bench_取消信号传播.py 建立可重复规模阶梯并记录“取消信号传播”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 9.10 在 docs/research/spike-11-topology-benchmarks/findings/取消信号传播.md 总结“取消信号传播”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-11-topology-benchmarks/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

## 10. 有界并行度

- [ ] 10.1 在 docs/research/spike-11-topology-benchmarks/topics/有界并行度.md 建立“有界并行度”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [ ] 10.2 为“有界并行度”新增本地有效合成夹具 spikes/spike-11-topology-benchmarks/fixtures/有界并行度-valid.json，并在 spikes/spike-11-topology-benchmarks/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-11-topology-benchmarks/fixtures/有界并行度-valid.json 可解析。
- [ ] 10.3 在 spikes/spike-11-topology-benchmarks/tests/test_有界并行度.py 写预期行为测试，并在 spikes/spike-11-topology-benchmarks/src/有界并行度.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-11-topology-benchmarks/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [ ] 10.4 实现 spikes/spike-11-topology-benchmarks/src/有界并行度.py 中处理“有界并行度”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-11-topology-benchmarks/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [ ] 10.5 新增 spikes/spike-11-topology-benchmarks/fixtures/有界并行度-invalid.json 表示“有界并行度”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-11-topology-benchmarks/fixtures/有界并行度-invalid.json 可解析且 README 指出无效字段。
- [ ] 10.6 为“有界并行度”定义稳定诊断码和可定位消息，并补充到 test_有界并行度.py；运行 python -m unittest discover -s spikes/spike-11-topology-benchmarks/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 10.7 增加“有界并行度”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-11-topology-benchmarks/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 10.8 在 docs/research/spike-11-topology-benchmarks/comparisons/有界并行度.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 10.9 在 spikes/spike-11-topology-benchmarks/benchmarks/bench_有界并行度.py 建立可重复规模阶梯并记录“有界并行度”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 10.10 在 docs/research/spike-11-topology-benchmarks/findings/有界并行度.md 总结“有界并行度”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-11-topology-benchmarks/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

## 11. 公平调度和 starvation

- [ ] 11.1 在 docs/research/spike-11-topology-benchmarks/topics/公平调度和-starvation.md 建立“公平调度和 starvation”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [ ] 11.2 为“公平调度和 starvation”新增本地有效合成夹具 spikes/spike-11-topology-benchmarks/fixtures/公平调度和-starvation-valid.json，并在 spikes/spike-11-topology-benchmarks/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-11-topology-benchmarks/fixtures/公平调度和-starvation-valid.json 可解析。
- [ ] 11.3 在 spikes/spike-11-topology-benchmarks/tests/test_公平调度和_starvation.py 写预期行为测试，并在 spikes/spike-11-topology-benchmarks/src/公平调度和_starvation.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-11-topology-benchmarks/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [ ] 11.4 实现 spikes/spike-11-topology-benchmarks/src/公平调度和_starvation.py 中处理“公平调度和 starvation”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-11-topology-benchmarks/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [ ] 11.5 新增 spikes/spike-11-topology-benchmarks/fixtures/公平调度和-starvation-invalid.json 表示“公平调度和 starvation”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-11-topology-benchmarks/fixtures/公平调度和-starvation-invalid.json 可解析且 README 指出无效字段。
- [ ] 11.6 为“公平调度和 starvation”定义稳定诊断码和可定位消息，并补充到 test_公平调度和_starvation.py；运行 python -m unittest discover -s spikes/spike-11-topology-benchmarks/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 11.7 增加“公平调度和 starvation”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-11-topology-benchmarks/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 11.8 在 docs/research/spike-11-topology-benchmarks/comparisons/公平调度和-starvation.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 11.9 在 spikes/spike-11-topology-benchmarks/benchmarks/bench_公平调度和_starvation.py 建立可重复规模阶梯并记录“公平调度和 starvation”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 11.10 在 docs/research/spike-11-topology-benchmarks/findings/公平调度和-starvation.md 总结“公平调度和 starvation”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-11-topology-benchmarks/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

## 12. 背压与排队延迟

- [ ] 12.1 在 docs/research/spike-11-topology-benchmarks/topics/背压与排队延迟.md 建立“背压与排队延迟”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [ ] 12.2 为“背压与排队延迟”新增本地有效合成夹具 spikes/spike-11-topology-benchmarks/fixtures/背压与排队延迟-valid.json，并在 spikes/spike-11-topology-benchmarks/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-11-topology-benchmarks/fixtures/背压与排队延迟-valid.json 可解析。
- [ ] 12.3 在 spikes/spike-11-topology-benchmarks/tests/test_背压与排队延迟.py 写预期行为测试，并在 spikes/spike-11-topology-benchmarks/src/背压与排队延迟.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-11-topology-benchmarks/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [ ] 12.4 实现 spikes/spike-11-topology-benchmarks/src/背压与排队延迟.py 中处理“背压与排队延迟”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-11-topology-benchmarks/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [ ] 12.5 新增 spikes/spike-11-topology-benchmarks/fixtures/背压与排队延迟-invalid.json 表示“背压与排队延迟”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-11-topology-benchmarks/fixtures/背压与排队延迟-invalid.json 可解析且 README 指出无效字段。
- [ ] 12.6 为“背压与排队延迟”定义稳定诊断码和可定位消息，并补充到 test_背压与排队延迟.py；运行 python -m unittest discover -s spikes/spike-11-topology-benchmarks/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 12.7 增加“背压与排队延迟”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-11-topology-benchmarks/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 12.8 在 docs/research/spike-11-topology-benchmarks/comparisons/背压与排队延迟.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 12.9 在 spikes/spike-11-topology-benchmarks/benchmarks/bench_背压与排队延迟.py 建立可重复规模阶梯并记录“背压与排队延迟”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 12.10 在 docs/research/spike-11-topology-benchmarks/findings/背压与排队延迟.md 总结“背压与排队延迟”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-11-topology-benchmarks/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

## 13. 增量重算边界

- [ ] 13.1 在 docs/research/spike-11-topology-benchmarks/topics/增量重算边界.md 建立“增量重算边界”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [ ] 13.2 为“增量重算边界”新增本地有效合成夹具 spikes/spike-11-topology-benchmarks/fixtures/增量重算边界-valid.json，并在 spikes/spike-11-topology-benchmarks/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-11-topology-benchmarks/fixtures/增量重算边界-valid.json 可解析。
- [ ] 13.3 在 spikes/spike-11-topology-benchmarks/tests/test_增量重算边界.py 写预期行为测试，并在 spikes/spike-11-topology-benchmarks/src/增量重算边界.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-11-topology-benchmarks/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [ ] 13.4 实现 spikes/spike-11-topology-benchmarks/src/增量重算边界.py 中处理“增量重算边界”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-11-topology-benchmarks/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [ ] 13.5 新增 spikes/spike-11-topology-benchmarks/fixtures/增量重算边界-invalid.json 表示“增量重算边界”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-11-topology-benchmarks/fixtures/增量重算边界-invalid.json 可解析且 README 指出无效字段。
- [ ] 13.6 为“增量重算边界”定义稳定诊断码和可定位消息，并补充到 test_增量重算边界.py；运行 python -m unittest discover -s spikes/spike-11-topology-benchmarks/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 13.7 增加“增量重算边界”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-11-topology-benchmarks/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 13.8 在 docs/research/spike-11-topology-benchmarks/comparisons/增量重算边界.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 13.9 在 spikes/spike-11-topology-benchmarks/benchmarks/bench_增量重算边界.py 建立可重复规模阶梯并记录“增量重算边界”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 13.10 在 docs/research/spike-11-topology-benchmarks/findings/增量重算边界.md 总结“增量重算边界”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-11-topology-benchmarks/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

## 14. checkpoint 持久化

- [ ] 14.1 在 docs/research/spike-11-topology-benchmarks/topics/checkpoint-持久化.md 建立“checkpoint 持久化”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [ ] 14.2 为“checkpoint 持久化”新增本地有效合成夹具 spikes/spike-11-topology-benchmarks/fixtures/checkpoint-持久化-valid.json，并在 spikes/spike-11-topology-benchmarks/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-11-topology-benchmarks/fixtures/checkpoint-持久化-valid.json 可解析。
- [ ] 14.3 在 spikes/spike-11-topology-benchmarks/tests/test_checkpoint_持久化.py 写预期行为测试，并在 spikes/spike-11-topology-benchmarks/src/checkpoint_持久化.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-11-topology-benchmarks/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [ ] 14.4 实现 spikes/spike-11-topology-benchmarks/src/checkpoint_持久化.py 中处理“checkpoint 持久化”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-11-topology-benchmarks/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [ ] 14.5 新增 spikes/spike-11-topology-benchmarks/fixtures/checkpoint-持久化-invalid.json 表示“checkpoint 持久化”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-11-topology-benchmarks/fixtures/checkpoint-持久化-invalid.json 可解析且 README 指出无效字段。
- [ ] 14.6 为“checkpoint 持久化”定义稳定诊断码和可定位消息，并补充到 test_checkpoint_持久化.py；运行 python -m unittest discover -s spikes/spike-11-topology-benchmarks/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 14.7 增加“checkpoint 持久化”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-11-topology-benchmarks/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 14.8 在 docs/research/spike-11-topology-benchmarks/comparisons/checkpoint-持久化.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 14.9 在 spikes/spike-11-topology-benchmarks/benchmarks/bench_checkpoint_持久化.py 建立可重复规模阶梯并记录“checkpoint 持久化”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 14.10 在 docs/research/spike-11-topology-benchmarks/findings/checkpoint-持久化.md 总结“checkpoint 持久化”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-11-topology-benchmarks/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

## 15. 环路诊断

- [ ] 15.1 在 docs/research/spike-11-topology-benchmarks/topics/环路诊断.md 建立“环路诊断”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [ ] 15.2 为“环路诊断”新增本地有效合成夹具 spikes/spike-11-topology-benchmarks/fixtures/环路诊断-valid.json，并在 spikes/spike-11-topology-benchmarks/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-11-topology-benchmarks/fixtures/环路诊断-valid.json 可解析。
- [ ] 15.3 在 spikes/spike-11-topology-benchmarks/tests/test_环路诊断.py 写预期行为测试，并在 spikes/spike-11-topology-benchmarks/src/环路诊断.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-11-topology-benchmarks/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [ ] 15.4 实现 spikes/spike-11-topology-benchmarks/src/环路诊断.py 中处理“环路诊断”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-11-topology-benchmarks/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [ ] 15.5 新增 spikes/spike-11-topology-benchmarks/fixtures/环路诊断-invalid.json 表示“环路诊断”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-11-topology-benchmarks/fixtures/环路诊断-invalid.json 可解析且 README 指出无效字段。
- [ ] 15.6 为“环路诊断”定义稳定诊断码和可定位消息，并补充到 test_环路诊断.py；运行 python -m unittest discover -s spikes/spike-11-topology-benchmarks/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 15.7 增加“环路诊断”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-11-topology-benchmarks/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 15.8 在 docs/research/spike-11-topology-benchmarks/comparisons/环路诊断.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 15.9 在 spikes/spike-11-topology-benchmarks/benchmarks/bench_环路诊断.py 建立可重复规模阶梯并记录“环路诊断”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 15.10 在 docs/research/spike-11-topology-benchmarks/findings/环路诊断.md 总结“环路诊断”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-11-topology-benchmarks/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

## 16. 确定性 scheduler 顺序

- [ ] 16.1 在 docs/research/spike-11-topology-benchmarks/topics/确定性-scheduler-顺序.md 建立“确定性 scheduler 顺序”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [ ] 16.2 为“确定性 scheduler 顺序”新增本地有效合成夹具 spikes/spike-11-topology-benchmarks/fixtures/确定性-scheduler-顺序-valid.json，并在 spikes/spike-11-topology-benchmarks/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-11-topology-benchmarks/fixtures/确定性-scheduler-顺序-valid.json 可解析。
- [ ] 16.3 在 spikes/spike-11-topology-benchmarks/tests/test_确定性_scheduler_顺序.py 写预期行为测试，并在 spikes/spike-11-topology-benchmarks/src/确定性_scheduler_顺序.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-11-topology-benchmarks/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [ ] 16.4 实现 spikes/spike-11-topology-benchmarks/src/确定性_scheduler_顺序.py 中处理“确定性 scheduler 顺序”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-11-topology-benchmarks/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [ ] 16.5 新增 spikes/spike-11-topology-benchmarks/fixtures/确定性-scheduler-顺序-invalid.json 表示“确定性 scheduler 顺序”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-11-topology-benchmarks/fixtures/确定性-scheduler-顺序-invalid.json 可解析且 README 指出无效字段。
- [ ] 16.6 为“确定性 scheduler 顺序”定义稳定诊断码和可定位消息，并补充到 test_确定性_scheduler_顺序.py；运行 python -m unittest discover -s spikes/spike-11-topology-benchmarks/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 16.7 增加“确定性 scheduler 顺序”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-11-topology-benchmarks/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 16.8 在 docs/research/spike-11-topology-benchmarks/comparisons/确定性-scheduler-顺序.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 16.9 在 spikes/spike-11-topology-benchmarks/benchmarks/bench_确定性_scheduler_顺序.py 建立可重复规模阶梯并记录“确定性 scheduler 顺序”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 16.10 在 docs/research/spike-11-topology-benchmarks/findings/确定性-scheduler-顺序.md 总结“确定性 scheduler 顺序”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-11-topology-benchmarks/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

## 17. 吞吐与失败指标

- [ ] 17.1 在 docs/research/spike-11-topology-benchmarks/topics/吞吐与失败指标.md 建立“吞吐与失败指标”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [ ] 17.2 为“吞吐与失败指标”新增本地有效合成夹具 spikes/spike-11-topology-benchmarks/fixtures/吞吐与失败指标-valid.json，并在 spikes/spike-11-topology-benchmarks/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-11-topology-benchmarks/fixtures/吞吐与失败指标-valid.json 可解析。
- [ ] 17.3 在 spikes/spike-11-topology-benchmarks/tests/test_吞吐与失败指标.py 写预期行为测试，并在 spikes/spike-11-topology-benchmarks/src/吞吐与失败指标.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-11-topology-benchmarks/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [ ] 17.4 实现 spikes/spike-11-topology-benchmarks/src/吞吐与失败指标.py 中处理“吞吐与失败指标”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-11-topology-benchmarks/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [ ] 17.5 新增 spikes/spike-11-topology-benchmarks/fixtures/吞吐与失败指标-invalid.json 表示“吞吐与失败指标”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-11-topology-benchmarks/fixtures/吞吐与失败指标-invalid.json 可解析且 README 指出无效字段。
- [ ] 17.6 为“吞吐与失败指标”定义稳定诊断码和可定位消息，并补充到 test_吞吐与失败指标.py；运行 python -m unittest discover -s spikes/spike-11-topology-benchmarks/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 17.7 增加“吞吐与失败指标”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-11-topology-benchmarks/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 17.8 在 docs/research/spike-11-topology-benchmarks/comparisons/吞吐与失败指标.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 17.9 在 spikes/spike-11-topology-benchmarks/benchmarks/bench_吞吐与失败指标.py 建立可重复规模阶梯并记录“吞吐与失败指标”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 17.10 在 docs/research/spike-11-topology-benchmarks/findings/吞吐与失败指标.md 总结“吞吐与失败指标”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-11-topology-benchmarks/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

## 18. 小中大型图规模比较

- [ ] 18.1 在 docs/research/spike-11-topology-benchmarks/topics/小中大型图规模比较.md 建立“小中大型图规模比较”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [ ] 18.2 为“小中大型图规模比较”新增本地有效合成夹具 spikes/spike-11-topology-benchmarks/fixtures/小中大型图规模比较-valid.json，并在 spikes/spike-11-topology-benchmarks/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-11-topology-benchmarks/fixtures/小中大型图规模比较-valid.json 可解析。
- [ ] 18.3 在 spikes/spike-11-topology-benchmarks/tests/test_小中大型图规模比较.py 写预期行为测试，并在 spikes/spike-11-topology-benchmarks/src/小中大型图规模比较.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-11-topology-benchmarks/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [ ] 18.4 实现 spikes/spike-11-topology-benchmarks/src/小中大型图规模比较.py 中处理“小中大型图规模比较”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-11-topology-benchmarks/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [ ] 18.5 新增 spikes/spike-11-topology-benchmarks/fixtures/小中大型图规模比较-invalid.json 表示“小中大型图规模比较”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-11-topology-benchmarks/fixtures/小中大型图规模比较-invalid.json 可解析且 README 指出无效字段。
- [ ] 18.6 为“小中大型图规模比较”定义稳定诊断码和可定位消息，并补充到 test_小中大型图规模比较.py；运行 python -m unittest discover -s spikes/spike-11-topology-benchmarks/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 18.7 增加“小中大型图规模比较”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-11-topology-benchmarks/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 18.8 在 docs/research/spike-11-topology-benchmarks/comparisons/小中大型图规模比较.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 18.9 在 spikes/spike-11-topology-benchmarks/benchmarks/bench_小中大型图规模比较.py 建立可重复规模阶梯并记录“小中大型图规模比较”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 18.10 在 docs/research/spike-11-topology-benchmarks/findings/小中大型图规模比较.md 总结“小中大型图规模比较”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-11-topology-benchmarks/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

## 19. 实验复现和结果说明

- [ ] 19.1 在 docs/research/spike-11-topology-benchmarks/topics/实验复现和结果说明.md 建立“实验复现和结果说明”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [ ] 19.2 为“实验复现和结果说明”新增本地有效合成夹具 spikes/spike-11-topology-benchmarks/fixtures/实验复现和结果说明-valid.json，并在 spikes/spike-11-topology-benchmarks/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-11-topology-benchmarks/fixtures/实验复现和结果说明-valid.json 可解析。
- [ ] 19.3 在 spikes/spike-11-topology-benchmarks/tests/test_实验复现和结果说明.py 写预期行为测试，并在 spikes/spike-11-topology-benchmarks/src/实验复现和结果说明.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-11-topology-benchmarks/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [ ] 19.4 实现 spikes/spike-11-topology-benchmarks/src/实验复现和结果说明.py 中处理“实验复现和结果说明”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-11-topology-benchmarks/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [ ] 19.5 新增 spikes/spike-11-topology-benchmarks/fixtures/实验复现和结果说明-invalid.json 表示“实验复现和结果说明”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-11-topology-benchmarks/fixtures/实验复现和结果说明-invalid.json 可解析且 README 指出无效字段。
- [ ] 19.6 为“实验复现和结果说明”定义稳定诊断码和可定位消息，并补充到 test_实验复现和结果说明.py；运行 python -m unittest discover -s spikes/spike-11-topology-benchmarks/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 19.7 增加“实验复现和结果说明”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-11-topology-benchmarks/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 19.8 在 docs/research/spike-11-topology-benchmarks/comparisons/实验复现和结果说明.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 19.9 在 spikes/spike-11-topology-benchmarks/benchmarks/bench_实验复现和结果说明.py 建立可重复规模阶梯并记录“实验复现和结果说明”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 19.10 在 docs/research/spike-11-topology-benchmarks/findings/实验复现和结果说明.md 总结“实验复现和结果说明”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-11-topology-benchmarks/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

## Workflow follow-up

- Review the research and prototype outputs before archiving the change.
