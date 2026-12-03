# Tasks

## 1. root object 与 additional properties

- [x] 1.1 在 docs/research/spike-08-decomposer-validator/topics/root-object-与-additional-properties.md 建立“root object 与 additional properties”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [x] 1.2 为“root object 与 additional properties”新增本地有效合成夹具 spikes/spike-08-decomposer-validator/fixtures/root-object-与-additional-properties-valid.json，并在 spikes/spike-08-decomposer-validator/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-08-decomposer-validator/fixtures/root-object-与-additional-properties-valid.json 可解析。
- [x] 1.3 在 spikes/spike-08-decomposer-validator/tests/test_root_object_与_additional_properties.py 写预期行为测试，并在 spikes/spike-08-decomposer-validator/src/root_object_与_additional_properties.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [x] 1.4 实现 spikes/spike-08-decomposer-validator/src/root_object_与_additional_properties.py 中处理“root object 与 additional properties”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [x] 1.5 新增 spikes/spike-08-decomposer-validator/fixtures/root-object-与-additional-properties-invalid.json 表示“root object 与 additional properties”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-08-decomposer-validator/fixtures/root-object-与-additional-properties-invalid.json 可解析且 README 指出无效字段。
- [ ] 1.6 为“root object 与 additional properties”定义稳定诊断码和可定位消息，并补充到 test_root_object_与_additional_properties.py；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 1.7 增加“root object 与 additional properties”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 1.8 在 docs/research/spike-08-decomposer-validator/comparisons/root-object-与-additional-properties.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 1.9 在 spikes/spike-08-decomposer-validator/benchmarks/bench_root_object_与_additional_properties.py 建立可重复规模阶梯并记录“root object 与 additional properties”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 1.10 在 docs/research/spike-08-decomposer-validator/findings/root-object-与-additional-properties.md 总结“root object 与 additional properties”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

- [ ] 1.11 为该主题生成固定种子的 JSON mutation corpus，覆盖字段缺失/额外字段/类型改变；验收：spikes/spike-08-decomposer-validator/fixtures/mutations/topic-01.json 可重复生成。
- [ ] 1.12 组合该主题与引用/依赖图约束，新增 cross-field 回归测试；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：错误路径能指向触发字段。
- [ ] 1.13 加入深度、数组长度和多错误聚合的边界组合；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：无递归崩溃且诊断顺序稳定。
- [ ] 1.14 在 docs/research/spike-08-decomposer-validator/comparisons/topic-01-schema-parity.md 比较 JSON Schema 与手写 validator；验收：有效和无效样例逐项对应。
- [ ] 1.15 在 spikes/spike-08-decomposer-validator/benchmarks/topic-01-scale.py 对 10、100、1000 个 unit 执行校验；验收：记录耗时和诊断数量，不虚构 SLA。
- [ ] 1.16 加入错误码、行列定位及 CLI exit code 的联合回归；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：相同错误在 JSON 与文本输出保持同一分类。
- [ ] 1.17 新增包含 schema、图检查和迁移步骤的本地纵向 fixture；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：迁移前后关键 ID 与边关系一致。
- [ ] 1.18 在 docs/research/spike-08-decomposer-validator/findings/topic-01-closure.md 记录 schema/validator 差异关闭情况；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：每条结论有 fixture 证据且全 suite 通过。
## 2. 嵌套必填字段

- [ ] 2.1 在 docs/research/spike-08-decomposer-validator/topics/嵌套必填字段.md 建立“嵌套必填字段”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [ ] 2.2 为“嵌套必填字段”新增本地有效合成夹具 spikes/spike-08-decomposer-validator/fixtures/嵌套必填字段-valid.json，并在 spikes/spike-08-decomposer-validator/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-08-decomposer-validator/fixtures/嵌套必填字段-valid.json 可解析。
- [ ] 2.3 在 spikes/spike-08-decomposer-validator/tests/test_嵌套必填字段.py 写预期行为测试，并在 spikes/spike-08-decomposer-validator/src/嵌套必填字段.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [ ] 2.4 实现 spikes/spike-08-decomposer-validator/src/嵌套必填字段.py 中处理“嵌套必填字段”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [ ] 2.5 新增 spikes/spike-08-decomposer-validator/fixtures/嵌套必填字段-invalid.json 表示“嵌套必填字段”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-08-decomposer-validator/fixtures/嵌套必填字段-invalid.json 可解析且 README 指出无效字段。
- [ ] 2.6 为“嵌套必填字段”定义稳定诊断码和可定位消息，并补充到 test_嵌套必填字段.py；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 2.7 增加“嵌套必填字段”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 2.8 在 docs/research/spike-08-decomposer-validator/comparisons/嵌套必填字段.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 2.9 在 spikes/spike-08-decomposer-validator/benchmarks/bench_嵌套必填字段.py 建立可重复规模阶梯并记录“嵌套必填字段”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 2.10 在 docs/research/spike-08-decomposer-validator/findings/嵌套必填字段.md 总结“嵌套必填字段”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

- [ ] 2.11 为该主题生成固定种子的 JSON mutation corpus，覆盖字段缺失/额外字段/类型改变；验收：spikes/spike-08-decomposer-validator/fixtures/mutations/topic-02.json 可重复生成。
- [ ] 2.12 组合该主题与引用/依赖图约束，新增 cross-field 回归测试；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：错误路径能指向触发字段。
- [ ] 2.13 加入深度、数组长度和多错误聚合的边界组合；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：无递归崩溃且诊断顺序稳定。
- [ ] 2.14 在 docs/research/spike-08-decomposer-validator/comparisons/topic-02-schema-parity.md 比较 JSON Schema 与手写 validator；验收：有效和无效样例逐项对应。
- [ ] 2.15 在 spikes/spike-08-decomposer-validator/benchmarks/topic-02-scale.py 对 10、100、1000 个 unit 执行校验；验收：记录耗时和诊断数量，不虚构 SLA。
- [ ] 2.16 加入错误码、行列定位及 CLI exit code 的联合回归；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：相同错误在 JSON 与文本输出保持同一分类。
- [ ] 2.17 新增包含 schema、图检查和迁移步骤的本地纵向 fixture；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：迁移前后关键 ID 与边关系一致。
- [ ] 2.18 在 docs/research/spike-08-decomposer-validator/findings/topic-02-closure.md 记录 schema/validator 差异关闭情况；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：每条结论有 fixture 证据且全 suite 通过。
## 3. unit ID 全局唯一性

- [ ] 3.1 在 docs/research/spike-08-decomposer-validator/topics/unit-id-全局唯一性.md 建立“unit ID 全局唯一性”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [ ] 3.2 为“unit ID 全局唯一性”新增本地有效合成夹具 spikes/spike-08-decomposer-validator/fixtures/unit-id-全局唯一性-valid.json，并在 spikes/spike-08-decomposer-validator/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-08-decomposer-validator/fixtures/unit-id-全局唯一性-valid.json 可解析。
- [ ] 3.3 在 spikes/spike-08-decomposer-validator/tests/test_unit_id_全局唯一性.py 写预期行为测试，并在 spikes/spike-08-decomposer-validator/src/unit_id_全局唯一性.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [ ] 3.4 实现 spikes/spike-08-decomposer-validator/src/unit_id_全局唯一性.py 中处理“unit ID 全局唯一性”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [ ] 3.5 新增 spikes/spike-08-decomposer-validator/fixtures/unit-id-全局唯一性-invalid.json 表示“unit ID 全局唯一性”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-08-decomposer-validator/fixtures/unit-id-全局唯一性-invalid.json 可解析且 README 指出无效字段。
- [ ] 3.6 为“unit ID 全局唯一性”定义稳定诊断码和可定位消息，并补充到 test_unit_id_全局唯一性.py；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 3.7 增加“unit ID 全局唯一性”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 3.8 在 docs/research/spike-08-decomposer-validator/comparisons/unit-id-全局唯一性.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 3.9 在 spikes/spike-08-decomposer-validator/benchmarks/bench_unit_id_全局唯一性.py 建立可重复规模阶梯并记录“unit ID 全局唯一性”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 3.10 在 docs/research/spike-08-decomposer-validator/findings/unit-id-全局唯一性.md 总结“unit ID 全局唯一性”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

- [ ] 3.11 为该主题生成固定种子的 JSON mutation corpus，覆盖字段缺失/额外字段/类型改变；验收：spikes/spike-08-decomposer-validator/fixtures/mutations/topic-03.json 可重复生成。
- [ ] 3.12 组合该主题与引用/依赖图约束，新增 cross-field 回归测试；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：错误路径能指向触发字段。
- [ ] 3.13 加入深度、数组长度和多错误聚合的边界组合；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：无递归崩溃且诊断顺序稳定。
- [ ] 3.14 在 docs/research/spike-08-decomposer-validator/comparisons/topic-03-schema-parity.md 比较 JSON Schema 与手写 validator；验收：有效和无效样例逐项对应。
- [ ] 3.15 在 spikes/spike-08-decomposer-validator/benchmarks/topic-03-scale.py 对 10、100、1000 个 unit 执行校验；验收：记录耗时和诊断数量，不虚构 SLA。
- [ ] 3.16 加入错误码、行列定位及 CLI exit code 的联合回归；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：相同错误在 JSON 与文本输出保持同一分类。
- [ ] 3.17 新增包含 schema、图检查和迁移步骤的本地纵向 fixture；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：迁移前后关键 ID 与边关系一致。
- [ ] 3.18 在 docs/research/spike-08-decomposer-validator/findings/topic-03-closure.md 记录 schema/validator 差异关闭情况；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：每条结论有 fixture 证据且全 suite 通过。
## 4. 引用目标存在性

- [ ] 4.1 在 docs/research/spike-08-decomposer-validator/topics/引用目标存在性.md 建立“引用目标存在性”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [ ] 4.2 为“引用目标存在性”新增本地有效合成夹具 spikes/spike-08-decomposer-validator/fixtures/引用目标存在性-valid.json，并在 spikes/spike-08-decomposer-validator/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-08-decomposer-validator/fixtures/引用目标存在性-valid.json 可解析。
- [ ] 4.3 在 spikes/spike-08-decomposer-validator/tests/test_引用目标存在性.py 写预期行为测试，并在 spikes/spike-08-decomposer-validator/src/引用目标存在性.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [ ] 4.4 实现 spikes/spike-08-decomposer-validator/src/引用目标存在性.py 中处理“引用目标存在性”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [ ] 4.5 新增 spikes/spike-08-decomposer-validator/fixtures/引用目标存在性-invalid.json 表示“引用目标存在性”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-08-decomposer-validator/fixtures/引用目标存在性-invalid.json 可解析且 README 指出无效字段。
- [ ] 4.6 为“引用目标存在性”定义稳定诊断码和可定位消息，并补充到 test_引用目标存在性.py；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 4.7 增加“引用目标存在性”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 4.8 在 docs/research/spike-08-decomposer-validator/comparisons/引用目标存在性.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 4.9 在 spikes/spike-08-decomposer-validator/benchmarks/bench_引用目标存在性.py 建立可重复规模阶梯并记录“引用目标存在性”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 4.10 在 docs/research/spike-08-decomposer-validator/findings/引用目标存在性.md 总结“引用目标存在性”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

- [ ] 4.11 为该主题生成固定种子的 JSON mutation corpus，覆盖字段缺失/额外字段/类型改变；验收：spikes/spike-08-decomposer-validator/fixtures/mutations/topic-04.json 可重复生成。
- [ ] 4.12 组合该主题与引用/依赖图约束，新增 cross-field 回归测试；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：错误路径能指向触发字段。
- [ ] 4.13 加入深度、数组长度和多错误聚合的边界组合；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：无递归崩溃且诊断顺序稳定。
- [ ] 4.14 在 docs/research/spike-08-decomposer-validator/comparisons/topic-04-schema-parity.md 比较 JSON Schema 与手写 validator；验收：有效和无效样例逐项对应。
- [ ] 4.15 在 spikes/spike-08-decomposer-validator/benchmarks/topic-04-scale.py 对 10、100、1000 个 unit 执行校验；验收：记录耗时和诊断数量，不虚构 SLA。
- [ ] 4.16 加入错误码、行列定位及 CLI exit code 的联合回归；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：相同错误在 JSON 与文本输出保持同一分类。
- [ ] 4.17 新增包含 schema、图检查和迁移步骤的本地纵向 fixture；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：迁移前后关键 ID 与边关系一致。
- [ ] 4.18 在 docs/research/spike-08-decomposer-validator/findings/topic-04-closure.md 记录 schema/validator 差异关闭情况；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：每条结论有 fixture 证据且全 suite 通过。
## 5. 依赖 DAG 环路

- [ ] 5.1 在 docs/research/spike-08-decomposer-validator/topics/依赖-dag-环路.md 建立“依赖 DAG 环路”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [ ] 5.2 为“依赖 DAG 环路”新增本地有效合成夹具 spikes/spike-08-decomposer-validator/fixtures/依赖-dag-环路-valid.json，并在 spikes/spike-08-decomposer-validator/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-08-decomposer-validator/fixtures/依赖-dag-环路-valid.json 可解析。
- [ ] 5.3 在 spikes/spike-08-decomposer-validator/tests/test_依赖_dag_环路.py 写预期行为测试，并在 spikes/spike-08-decomposer-validator/src/依赖_dag_环路.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [ ] 5.4 实现 spikes/spike-08-decomposer-validator/src/依赖_dag_环路.py 中处理“依赖 DAG 环路”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [ ] 5.5 新增 spikes/spike-08-decomposer-validator/fixtures/依赖-dag-环路-invalid.json 表示“依赖 DAG 环路”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-08-decomposer-validator/fixtures/依赖-dag-环路-invalid.json 可解析且 README 指出无效字段。
- [ ] 5.6 为“依赖 DAG 环路”定义稳定诊断码和可定位消息，并补充到 test_依赖_dag_环路.py；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 5.7 增加“依赖 DAG 环路”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 5.8 在 docs/research/spike-08-decomposer-validator/comparisons/依赖-dag-环路.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 5.9 在 spikes/spike-08-decomposer-validator/benchmarks/bench_依赖_dag_环路.py 建立可重复规模阶梯并记录“依赖 DAG 环路”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 5.10 在 docs/research/spike-08-decomposer-validator/findings/依赖-dag-环路.md 总结“依赖 DAG 环路”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

- [ ] 5.11 为该主题生成固定种子的 JSON mutation corpus，覆盖字段缺失/额外字段/类型改变；验收：spikes/spike-08-decomposer-validator/fixtures/mutations/topic-05.json 可重复生成。
- [ ] 5.12 组合该主题与引用/依赖图约束，新增 cross-field 回归测试；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：错误路径能指向触发字段。
- [ ] 5.13 加入深度、数组长度和多错误聚合的边界组合；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：无递归崩溃且诊断顺序稳定。
- [ ] 5.14 在 docs/research/spike-08-decomposer-validator/comparisons/topic-05-schema-parity.md 比较 JSON Schema 与手写 validator；验收：有效和无效样例逐项对应。
- [ ] 5.15 在 spikes/spike-08-decomposer-validator/benchmarks/topic-05-scale.py 对 10、100、1000 个 unit 执行校验；验收：记录耗时和诊断数量，不虚构 SLA。
- [ ] 5.16 加入错误码、行列定位及 CLI exit code 的联合回归；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：相同错误在 JSON 与文本输出保持同一分类。
- [ ] 5.17 新增包含 schema、图检查和迁移步骤的本地纵向 fixture；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：迁移前后关键 ID 与边关系一致。
- [ ] 5.18 在 docs/research/spike-08-decomposer-validator/findings/topic-05-closure.md 记录 schema/validator 差异关闭情况；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：每条结论有 fixture 证据且全 suite 通过。
## 6. 未知依赖引用

- [ ] 6.1 在 docs/research/spike-08-decomposer-validator/topics/未知依赖引用.md 建立“未知依赖引用”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [ ] 6.2 为“未知依赖引用”新增本地有效合成夹具 spikes/spike-08-decomposer-validator/fixtures/未知依赖引用-valid.json，并在 spikes/spike-08-decomposer-validator/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-08-decomposer-validator/fixtures/未知依赖引用-valid.json 可解析。
- [ ] 6.3 在 spikes/spike-08-decomposer-validator/tests/test_未知依赖引用.py 写预期行为测试，并在 spikes/spike-08-decomposer-validator/src/未知依赖引用.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [ ] 6.4 实现 spikes/spike-08-decomposer-validator/src/未知依赖引用.py 中处理“未知依赖引用”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [ ] 6.5 新增 spikes/spike-08-decomposer-validator/fixtures/未知依赖引用-invalid.json 表示“未知依赖引用”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-08-decomposer-validator/fixtures/未知依赖引用-invalid.json 可解析且 README 指出无效字段。
- [ ] 6.6 为“未知依赖引用”定义稳定诊断码和可定位消息，并补充到 test_未知依赖引用.py；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 6.7 增加“未知依赖引用”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 6.8 在 docs/research/spike-08-decomposer-validator/comparisons/未知依赖引用.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 6.9 在 spikes/spike-08-decomposer-validator/benchmarks/bench_未知依赖引用.py 建立可重复规模阶梯并记录“未知依赖引用”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 6.10 在 docs/research/spike-08-decomposer-validator/findings/未知依赖引用.md 总结“未知依赖引用”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

- [ ] 6.11 为该主题生成固定种子的 JSON mutation corpus，覆盖字段缺失/额外字段/类型改变；验收：spikes/spike-08-decomposer-validator/fixtures/mutations/topic-06.json 可重复生成。
- [ ] 6.12 组合该主题与引用/依赖图约束，新增 cross-field 回归测试；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：错误路径能指向触发字段。
- [ ] 6.13 加入深度、数组长度和多错误聚合的边界组合；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：无递归崩溃且诊断顺序稳定。
- [ ] 6.14 在 docs/research/spike-08-decomposer-validator/comparisons/topic-06-schema-parity.md 比较 JSON Schema 与手写 validator；验收：有效和无效样例逐项对应。
- [ ] 6.15 在 spikes/spike-08-decomposer-validator/benchmarks/topic-06-scale.py 对 10、100、1000 个 unit 执行校验；验收：记录耗时和诊断数量，不虚构 SLA。
- [ ] 6.16 加入错误码、行列定位及 CLI exit code 的联合回归；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：相同错误在 JSON 与文本输出保持同一分类。
- [ ] 6.17 新增包含 schema、图检查和迁移步骤的本地纵向 fixture；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：迁移前后关键 ID 与边关系一致。
- [ ] 6.18 在 docs/research/spike-08-decomposer-validator/findings/topic-06-closure.md 记录 schema/validator 差异关闭情况；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：每条结论有 fixture 证据且全 suite 通过。
## 7. 空数组与最小数量约束

- [ ] 7.1 在 docs/research/spike-08-decomposer-validator/topics/空数组与最小数量约束.md 建立“空数组与最小数量约束”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [ ] 7.2 为“空数组与最小数量约束”新增本地有效合成夹具 spikes/spike-08-decomposer-validator/fixtures/空数组与最小数量约束-valid.json，并在 spikes/spike-08-decomposer-validator/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-08-decomposer-validator/fixtures/空数组与最小数量约束-valid.json 可解析。
- [ ] 7.3 在 spikes/spike-08-decomposer-validator/tests/test_空数组与最小数量约束.py 写预期行为测试，并在 spikes/spike-08-decomposer-validator/src/空数组与最小数量约束.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [ ] 7.4 实现 spikes/spike-08-decomposer-validator/src/空数组与最小数量约束.py 中处理“空数组与最小数量约束”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [ ] 7.5 新增 spikes/spike-08-decomposer-validator/fixtures/空数组与最小数量约束-invalid.json 表示“空数组与最小数量约束”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-08-decomposer-validator/fixtures/空数组与最小数量约束-invalid.json 可解析且 README 指出无效字段。
- [ ] 7.6 为“空数组与最小数量约束”定义稳定诊断码和可定位消息，并补充到 test_空数组与最小数量约束.py；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 7.7 增加“空数组与最小数量约束”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 7.8 在 docs/research/spike-08-decomposer-validator/comparisons/空数组与最小数量约束.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 7.9 在 spikes/spike-08-decomposer-validator/benchmarks/bench_空数组与最小数量约束.py 建立可重复规模阶梯并记录“空数组与最小数量约束”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 7.10 在 docs/research/spike-08-decomposer-validator/findings/空数组与最小数量约束.md 总结“空数组与最小数量约束”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

- [ ] 7.11 为该主题生成固定种子的 JSON mutation corpus，覆盖字段缺失/额外字段/类型改变；验收：spikes/spike-08-decomposer-validator/fixtures/mutations/topic-07.json 可重复生成。
- [ ] 7.12 组合该主题与引用/依赖图约束，新增 cross-field 回归测试；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：错误路径能指向触发字段。
- [ ] 7.13 加入深度、数组长度和多错误聚合的边界组合；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：无递归崩溃且诊断顺序稳定。
- [ ] 7.14 在 docs/research/spike-08-decomposer-validator/comparisons/topic-07-schema-parity.md 比较 JSON Schema 与手写 validator；验收：有效和无效样例逐项对应。
- [ ] 7.15 在 spikes/spike-08-decomposer-validator/benchmarks/topic-07-scale.py 对 10、100、1000 个 unit 执行校验；验收：记录耗时和诊断数量，不虚构 SLA。
- [ ] 7.16 加入错误码、行列定位及 CLI exit code 的联合回归；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：相同错误在 JSON 与文本输出保持同一分类。
- [ ] 7.17 新增包含 schema、图检查和迁移步骤的本地纵向 fixture；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：迁移前后关键 ID 与边关系一致。
- [ ] 7.18 在 docs/research/spike-08-decomposer-validator/findings/topic-07-closure.md 记录 schema/validator 差异关闭情况；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：每条结论有 fixture 证据且全 suite 通过。
## 8. enum 与版本兼容策略

- [ ] 8.1 在 docs/research/spike-08-decomposer-validator/topics/enum-与版本兼容策略.md 建立“enum 与版本兼容策略”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [ ] 8.2 为“enum 与版本兼容策略”新增本地有效合成夹具 spikes/spike-08-decomposer-validator/fixtures/enum-与版本兼容策略-valid.json，并在 spikes/spike-08-decomposer-validator/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-08-decomposer-validator/fixtures/enum-与版本兼容策略-valid.json 可解析。
- [ ] 8.3 在 spikes/spike-08-decomposer-validator/tests/test_enum_与版本兼容策略.py 写预期行为测试，并在 spikes/spike-08-decomposer-validator/src/enum_与版本兼容策略.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [ ] 8.4 实现 spikes/spike-08-decomposer-validator/src/enum_与版本兼容策略.py 中处理“enum 与版本兼容策略”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [ ] 8.5 新增 spikes/spike-08-decomposer-validator/fixtures/enum-与版本兼容策略-invalid.json 表示“enum 与版本兼容策略”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-08-decomposer-validator/fixtures/enum-与版本兼容策略-invalid.json 可解析且 README 指出无效字段。
- [ ] 8.6 为“enum 与版本兼容策略”定义稳定诊断码和可定位消息，并补充到 test_enum_与版本兼容策略.py；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 8.7 增加“enum 与版本兼容策略”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 8.8 在 docs/research/spike-08-decomposer-validator/comparisons/enum-与版本兼容策略.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 8.9 在 spikes/spike-08-decomposer-validator/benchmarks/bench_enum_与版本兼容策略.py 建立可重复规模阶梯并记录“enum 与版本兼容策略”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 8.10 在 docs/research/spike-08-decomposer-validator/findings/enum-与版本兼容策略.md 总结“enum 与版本兼容策略”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

- [ ] 8.11 为该主题生成固定种子的 JSON mutation corpus，覆盖字段缺失/额外字段/类型改变；验收：spikes/spike-08-decomposer-validator/fixtures/mutations/topic-08.json 可重复生成。
- [ ] 8.12 组合该主题与引用/依赖图约束，新增 cross-field 回归测试；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：错误路径能指向触发字段。
- [ ] 8.13 加入深度、数组长度和多错误聚合的边界组合；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：无递归崩溃且诊断顺序稳定。
- [ ] 8.14 在 docs/research/spike-08-decomposer-validator/comparisons/topic-08-schema-parity.md 比较 JSON Schema 与手写 validator；验收：有效和无效样例逐项对应。
- [ ] 8.15 在 spikes/spike-08-decomposer-validator/benchmarks/topic-08-scale.py 对 10、100、1000 个 unit 执行校验；验收：记录耗时和诊断数量，不虚构 SLA。
- [ ] 8.16 加入错误码、行列定位及 CLI exit code 的联合回归；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：相同错误在 JSON 与文本输出保持同一分类。
- [ ] 8.17 新增包含 schema、图检查和迁移步骤的本地纵向 fixture；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：迁移前后关键 ID 与边关系一致。
- [ ] 8.18 在 docs/research/spike-08-decomposer-validator/findings/topic-08-closure.md 记录 schema/validator 差异关闭情况；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：每条结论有 fixture 证据且全 suite 通过。
## 9. null 与字段缺失差异

- [ ] 9.1 在 docs/research/spike-08-decomposer-validator/topics/null-与字段缺失差异.md 建立“null 与字段缺失差异”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [ ] 9.2 为“null 与字段缺失差异”新增本地有效合成夹具 spikes/spike-08-decomposer-validator/fixtures/null-与字段缺失差异-valid.json，并在 spikes/spike-08-decomposer-validator/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-08-decomposer-validator/fixtures/null-与字段缺失差异-valid.json 可解析。
- [ ] 9.3 在 spikes/spike-08-decomposer-validator/tests/test_null_与字段缺失差异.py 写预期行为测试，并在 spikes/spike-08-decomposer-validator/src/null_与字段缺失差异.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [ ] 9.4 实现 spikes/spike-08-decomposer-validator/src/null_与字段缺失差异.py 中处理“null 与字段缺失差异”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [ ] 9.5 新增 spikes/spike-08-decomposer-validator/fixtures/null-与字段缺失差异-invalid.json 表示“null 与字段缺失差异”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-08-decomposer-validator/fixtures/null-与字段缺失差异-invalid.json 可解析且 README 指出无效字段。
- [ ] 9.6 为“null 与字段缺失差异”定义稳定诊断码和可定位消息，并补充到 test_null_与字段缺失差异.py；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 9.7 增加“null 与字段缺失差异”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 9.8 在 docs/research/spike-08-decomposer-validator/comparisons/null-与字段缺失差异.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 9.9 在 spikes/spike-08-decomposer-validator/benchmarks/bench_null_与字段缺失差异.py 建立可重复规模阶梯并记录“null 与字段缺失差异”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 9.10 在 docs/research/spike-08-decomposer-validator/findings/null-与字段缺失差异.md 总结“null 与字段缺失差异”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

- [ ] 9.11 为该主题生成固定种子的 JSON mutation corpus，覆盖字段缺失/额外字段/类型改变；验收：spikes/spike-08-decomposer-validator/fixtures/mutations/topic-09.json 可重复生成。
- [ ] 9.12 组合该主题与引用/依赖图约束，新增 cross-field 回归测试；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：错误路径能指向触发字段。
- [ ] 9.13 加入深度、数组长度和多错误聚合的边界组合；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：无递归崩溃且诊断顺序稳定。
- [ ] 9.14 在 docs/research/spike-08-decomposer-validator/comparisons/topic-09-schema-parity.md 比较 JSON Schema 与手写 validator；验收：有效和无效样例逐项对应。
- [ ] 9.15 在 spikes/spike-08-decomposer-validator/benchmarks/topic-09-scale.py 对 10、100、1000 个 unit 执行校验；验收：记录耗时和诊断数量，不虚构 SLA。
- [ ] 9.16 加入错误码、行列定位及 CLI exit code 的联合回归；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：相同错误在 JSON 与文本输出保持同一分类。
- [ ] 9.17 新增包含 schema、图检查和迁移步骤的本地纵向 fixture；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：迁移前后关键 ID 与边关系一致。
- [ ] 9.18 在 docs/research/spike-08-decomposer-validator/findings/topic-09-closure.md 记录 schema/validator 差异关闭情况；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：每条结论有 fixture 证据且全 suite 通过。
## 10. 稳定错误码分类

- [ ] 10.1 在 docs/research/spike-08-decomposer-validator/topics/稳定错误码分类.md 建立“稳定错误码分类”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [ ] 10.2 为“稳定错误码分类”新增本地有效合成夹具 spikes/spike-08-decomposer-validator/fixtures/稳定错误码分类-valid.json，并在 spikes/spike-08-decomposer-validator/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-08-decomposer-validator/fixtures/稳定错误码分类-valid.json 可解析。
- [ ] 10.3 在 spikes/spike-08-decomposer-validator/tests/test_稳定错误码分类.py 写预期行为测试，并在 spikes/spike-08-decomposer-validator/src/稳定错误码分类.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [ ] 10.4 实现 spikes/spike-08-decomposer-validator/src/稳定错误码分类.py 中处理“稳定错误码分类”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [ ] 10.5 新增 spikes/spike-08-decomposer-validator/fixtures/稳定错误码分类-invalid.json 表示“稳定错误码分类”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-08-decomposer-validator/fixtures/稳定错误码分类-invalid.json 可解析且 README 指出无效字段。
- [ ] 10.6 为“稳定错误码分类”定义稳定诊断码和可定位消息，并补充到 test_稳定错误码分类.py；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 10.7 增加“稳定错误码分类”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 10.8 在 docs/research/spike-08-decomposer-validator/comparisons/稳定错误码分类.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 10.9 在 spikes/spike-08-decomposer-validator/benchmarks/bench_稳定错误码分类.py 建立可重复规模阶梯并记录“稳定错误码分类”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 10.10 在 docs/research/spike-08-decomposer-validator/findings/稳定错误码分类.md 总结“稳定错误码分类”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

- [ ] 10.11 为该主题生成固定种子的 JSON mutation corpus，覆盖字段缺失/额外字段/类型改变；验收：spikes/spike-08-decomposer-validator/fixtures/mutations/topic-10.json 可重复生成。
- [ ] 10.12 组合该主题与引用/依赖图约束，新增 cross-field 回归测试；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：错误路径能指向触发字段。
- [ ] 10.13 加入深度、数组长度和多错误聚合的边界组合；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：无递归崩溃且诊断顺序稳定。
- [ ] 10.14 在 docs/research/spike-08-decomposer-validator/comparisons/topic-10-schema-parity.md 比较 JSON Schema 与手写 validator；验收：有效和无效样例逐项对应。
- [ ] 10.15 在 spikes/spike-08-decomposer-validator/benchmarks/topic-10-scale.py 对 10、100、1000 个 unit 执行校验；验收：记录耗时和诊断数量，不虚构 SLA。
- [ ] 10.16 加入错误码、行列定位及 CLI exit code 的联合回归；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：相同错误在 JSON 与文本输出保持同一分类。
- [ ] 10.17 新增包含 schema、图检查和迁移步骤的本地纵向 fixture；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：迁移前后关键 ID 与边关系一致。
- [ ] 10.18 在 docs/research/spike-08-decomposer-validator/findings/topic-10-closure.md 记录 schema/validator 差异关闭情况；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：每条结论有 fixture 证据且全 suite 通过。
## 11. 聚合诊断排序

- [ ] 11.1 在 docs/research/spike-08-decomposer-validator/topics/聚合诊断排序.md 建立“聚合诊断排序”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [ ] 11.2 为“聚合诊断排序”新增本地有效合成夹具 spikes/spike-08-decomposer-validator/fixtures/聚合诊断排序-valid.json，并在 spikes/spike-08-decomposer-validator/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-08-decomposer-validator/fixtures/聚合诊断排序-valid.json 可解析。
- [ ] 11.3 在 spikes/spike-08-decomposer-validator/tests/test_聚合诊断排序.py 写预期行为测试，并在 spikes/spike-08-decomposer-validator/src/聚合诊断排序.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [ ] 11.4 实现 spikes/spike-08-decomposer-validator/src/聚合诊断排序.py 中处理“聚合诊断排序”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [ ] 11.5 新增 spikes/spike-08-decomposer-validator/fixtures/聚合诊断排序-invalid.json 表示“聚合诊断排序”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-08-decomposer-validator/fixtures/聚合诊断排序-invalid.json 可解析且 README 指出无效字段。
- [ ] 11.6 为“聚合诊断排序”定义稳定诊断码和可定位消息，并补充到 test_聚合诊断排序.py；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 11.7 增加“聚合诊断排序”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 11.8 在 docs/research/spike-08-decomposer-validator/comparisons/聚合诊断排序.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 11.9 在 spikes/spike-08-decomposer-validator/benchmarks/bench_聚合诊断排序.py 建立可重复规模阶梯并记录“聚合诊断排序”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 11.10 在 docs/research/spike-08-decomposer-validator/findings/聚合诊断排序.md 总结“聚合诊断排序”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

- [ ] 11.11 为该主题生成固定种子的 JSON mutation corpus，覆盖字段缺失/额外字段/类型改变；验收：spikes/spike-08-decomposer-validator/fixtures/mutations/topic-11.json 可重复生成。
- [ ] 11.12 组合该主题与引用/依赖图约束，新增 cross-field 回归测试；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：错误路径能指向触发字段。
- [ ] 11.13 加入深度、数组长度和多错误聚合的边界组合；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：无递归崩溃且诊断顺序稳定。
- [ ] 11.14 在 docs/research/spike-08-decomposer-validator/comparisons/topic-11-schema-parity.md 比较 JSON Schema 与手写 validator；验收：有效和无效样例逐项对应。
- [ ] 11.15 在 spikes/spike-08-decomposer-validator/benchmarks/topic-11-scale.py 对 10、100、1000 个 unit 执行校验；验收：记录耗时和诊断数量，不虚构 SLA。
- [ ] 11.16 加入错误码、行列定位及 CLI exit code 的联合回归；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：相同错误在 JSON 与文本输出保持同一分类。
- [ ] 11.17 新增包含 schema、图检查和迁移步骤的本地纵向 fixture；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：迁移前后关键 ID 与边关系一致。
- [ ] 11.18 在 docs/research/spike-08-decomposer-validator/findings/topic-11-closure.md 记录 schema/validator 差异关闭情况；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：每条结论有 fixture 证据且全 suite 通过。
## 12. 源位置行列信息

- [ ] 12.1 在 docs/research/spike-08-decomposer-validator/topics/源位置行列信息.md 建立“源位置行列信息”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [ ] 12.2 为“源位置行列信息”新增本地有效合成夹具 spikes/spike-08-decomposer-validator/fixtures/源位置行列信息-valid.json，并在 spikes/spike-08-decomposer-validator/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-08-decomposer-validator/fixtures/源位置行列信息-valid.json 可解析。
- [ ] 12.3 在 spikes/spike-08-decomposer-validator/tests/test_源位置行列信息.py 写预期行为测试，并在 spikes/spike-08-decomposer-validator/src/源位置行列信息.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [ ] 12.4 实现 spikes/spike-08-decomposer-validator/src/源位置行列信息.py 中处理“源位置行列信息”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [ ] 12.5 新增 spikes/spike-08-decomposer-validator/fixtures/源位置行列信息-invalid.json 表示“源位置行列信息”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-08-decomposer-validator/fixtures/源位置行列信息-invalid.json 可解析且 README 指出无效字段。
- [ ] 12.6 为“源位置行列信息”定义稳定诊断码和可定位消息，并补充到 test_源位置行列信息.py；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 12.7 增加“源位置行列信息”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 12.8 在 docs/research/spike-08-decomposer-validator/comparisons/源位置行列信息.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 12.9 在 spikes/spike-08-decomposer-validator/benchmarks/bench_源位置行列信息.py 建立可重复规模阶梯并记录“源位置行列信息”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 12.10 在 docs/research/spike-08-decomposer-validator/findings/源位置行列信息.md 总结“源位置行列信息”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

- [ ] 12.11 为该主题生成固定种子的 JSON mutation corpus，覆盖字段缺失/额外字段/类型改变；验收：spikes/spike-08-decomposer-validator/fixtures/mutations/topic-12.json 可重复生成。
- [ ] 12.12 组合该主题与引用/依赖图约束，新增 cross-field 回归测试；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：错误路径能指向触发字段。
- [ ] 12.13 加入深度、数组长度和多错误聚合的边界组合；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：无递归崩溃且诊断顺序稳定。
- [ ] 12.14 在 docs/research/spike-08-decomposer-validator/comparisons/topic-12-schema-parity.md 比较 JSON Schema 与手写 validator；验收：有效和无效样例逐项对应。
- [ ] 12.15 在 spikes/spike-08-decomposer-validator/benchmarks/topic-12-scale.py 对 10、100、1000 个 unit 执行校验；验收：记录耗时和诊断数量，不虚构 SLA。
- [ ] 12.16 加入错误码、行列定位及 CLI exit code 的联合回归；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：相同错误在 JSON 与文本输出保持同一分类。
- [ ] 12.17 新增包含 schema、图检查和迁移步骤的本地纵向 fixture；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：迁移前后关键 ID 与边关系一致。
- [ ] 12.18 在 docs/research/spike-08-decomposer-validator/findings/topic-12-closure.md 记录 schema/validator 差异关闭情况；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：每条结论有 fixture 证据且全 suite 通过。
## 13. JSON Schema 与 validator 一致性

- [ ] 13.1 在 docs/research/spike-08-decomposer-validator/topics/json-schema-与-validator-一致性.md 建立“JSON Schema 与 validator 一致性”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [ ] 13.2 为“JSON Schema 与 validator 一致性”新增本地有效合成夹具 spikes/spike-08-decomposer-validator/fixtures/json-schema-与-validator-一致性-valid.json，并在 spikes/spike-08-decomposer-validator/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-08-decomposer-validator/fixtures/json-schema-与-validator-一致性-valid.json 可解析。
- [ ] 13.3 在 spikes/spike-08-decomposer-validator/tests/test_json_schema_与_validator_一致性.py 写预期行为测试，并在 spikes/spike-08-decomposer-validator/src/json_schema_与_validator_一致性.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [ ] 13.4 实现 spikes/spike-08-decomposer-validator/src/json_schema_与_validator_一致性.py 中处理“JSON Schema 与 validator 一致性”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [ ] 13.5 新增 spikes/spike-08-decomposer-validator/fixtures/json-schema-与-validator-一致性-invalid.json 表示“JSON Schema 与 validator 一致性”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-08-decomposer-validator/fixtures/json-schema-与-validator-一致性-invalid.json 可解析且 README 指出无效字段。
- [ ] 13.6 为“JSON Schema 与 validator 一致性”定义稳定诊断码和可定位消息，并补充到 test_json_schema_与_validator_一致性.py；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 13.7 增加“JSON Schema 与 validator 一致性”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 13.8 在 docs/research/spike-08-decomposer-validator/comparisons/json-schema-与-validator-一致性.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 13.9 在 spikes/spike-08-decomposer-validator/benchmarks/bench_json_schema_与_validator_一致性.py 建立可重复规模阶梯并记录“JSON Schema 与 validator 一致性”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 13.10 在 docs/research/spike-08-decomposer-validator/findings/json-schema-与-validator-一致性.md 总结“JSON Schema 与 validator 一致性”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

- [ ] 13.11 为该主题生成固定种子的 JSON mutation corpus，覆盖字段缺失/额外字段/类型改变；验收：spikes/spike-08-decomposer-validator/fixtures/mutations/topic-13.json 可重复生成。
- [ ] 13.12 组合该主题与引用/依赖图约束，新增 cross-field 回归测试；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：错误路径能指向触发字段。
- [ ] 13.13 加入深度、数组长度和多错误聚合的边界组合；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：无递归崩溃且诊断顺序稳定。
- [ ] 13.14 在 docs/research/spike-08-decomposer-validator/comparisons/topic-13-schema-parity.md 比较 JSON Schema 与手写 validator；验收：有效和无效样例逐项对应。
- [ ] 13.15 在 spikes/spike-08-decomposer-validator/benchmarks/topic-13-scale.py 对 10、100、1000 个 unit 执行校验；验收：记录耗时和诊断数量，不虚构 SLA。
- [ ] 13.16 加入错误码、行列定位及 CLI exit code 的联合回归；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：相同错误在 JSON 与文本输出保持同一分类。
- [ ] 13.17 新增包含 schema、图检查和迁移步骤的本地纵向 fixture；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：迁移前后关键 ID 与边关系一致。
- [ ] 13.18 在 docs/research/spike-08-decomposer-validator/findings/topic-13-closure.md 记录 schema/validator 差异关闭情况；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：每条结论有 fixture 证据且全 suite 通过。
## 14. CLI exit code 分类

- [ ] 14.1 在 docs/research/spike-08-decomposer-validator/topics/cli-exit-code-分类.md 建立“CLI exit code 分类”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [ ] 14.2 为“CLI exit code 分类”新增本地有效合成夹具 spikes/spike-08-decomposer-validator/fixtures/cli-exit-code-分类-valid.json，并在 spikes/spike-08-decomposer-validator/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-08-decomposer-validator/fixtures/cli-exit-code-分类-valid.json 可解析。
- [ ] 14.3 在 spikes/spike-08-decomposer-validator/tests/test_cli_exit_code_分类.py 写预期行为测试，并在 spikes/spike-08-decomposer-validator/src/cli_exit_code_分类.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [ ] 14.4 实现 spikes/spike-08-decomposer-validator/src/cli_exit_code_分类.py 中处理“CLI exit code 分类”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [ ] 14.5 新增 spikes/spike-08-decomposer-validator/fixtures/cli-exit-code-分类-invalid.json 表示“CLI exit code 分类”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-08-decomposer-validator/fixtures/cli-exit-code-分类-invalid.json 可解析且 README 指出无效字段。
- [ ] 14.6 为“CLI exit code 分类”定义稳定诊断码和可定位消息，并补充到 test_cli_exit_code_分类.py；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 14.7 增加“CLI exit code 分类”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 14.8 在 docs/research/spike-08-decomposer-validator/comparisons/cli-exit-code-分类.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 14.9 在 spikes/spike-08-decomposer-validator/benchmarks/bench_cli_exit_code_分类.py 建立可重复规模阶梯并记录“CLI exit code 分类”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 14.10 在 docs/research/spike-08-decomposer-validator/findings/cli-exit-code-分类.md 总结“CLI exit code 分类”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

- [ ] 14.11 为该主题生成固定种子的 JSON mutation corpus，覆盖字段缺失/额外字段/类型改变；验收：spikes/spike-08-decomposer-validator/fixtures/mutations/topic-14.json 可重复生成。
- [ ] 14.12 组合该主题与引用/依赖图约束，新增 cross-field 回归测试；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：错误路径能指向触发字段。
- [ ] 14.13 加入深度、数组长度和多错误聚合的边界组合；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：无递归崩溃且诊断顺序稳定。
- [ ] 14.14 在 docs/research/spike-08-decomposer-validator/comparisons/topic-14-schema-parity.md 比较 JSON Schema 与手写 validator；验收：有效和无效样例逐项对应。
- [ ] 14.15 在 spikes/spike-08-decomposer-validator/benchmarks/topic-14-scale.py 对 10、100、1000 个 unit 执行校验；验收：记录耗时和诊断数量，不虚构 SLA。
- [ ] 14.16 加入错误码、行列定位及 CLI exit code 的联合回归；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：相同错误在 JSON 与文本输出保持同一分类。
- [ ] 14.17 新增包含 schema、图检查和迁移步骤的本地纵向 fixture；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：迁移前后关键 ID 与边关系一致。
- [ ] 14.18 在 docs/research/spike-08-decomposer-validator/findings/topic-14-closure.md 记录 schema/validator 差异关闭情况；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：每条结论有 fixture 证据且全 suite 通过。
## 15. 稳定 JSON 输出契约

- [ ] 15.1 在 docs/research/spike-08-decomposer-validator/topics/稳定-json-输出契约.md 建立“稳定 JSON 输出契约”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [ ] 15.2 为“稳定 JSON 输出契约”新增本地有效合成夹具 spikes/spike-08-decomposer-validator/fixtures/稳定-json-输出契约-valid.json，并在 spikes/spike-08-decomposer-validator/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-08-decomposer-validator/fixtures/稳定-json-输出契约-valid.json 可解析。
- [ ] 15.3 在 spikes/spike-08-decomposer-validator/tests/test_稳定_json_输出契约.py 写预期行为测试，并在 spikes/spike-08-decomposer-validator/src/稳定_json_输出契约.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [ ] 15.4 实现 spikes/spike-08-decomposer-validator/src/稳定_json_输出契约.py 中处理“稳定 JSON 输出契约”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [ ] 15.5 新增 spikes/spike-08-decomposer-validator/fixtures/稳定-json-输出契约-invalid.json 表示“稳定 JSON 输出契约”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-08-decomposer-validator/fixtures/稳定-json-输出契约-invalid.json 可解析且 README 指出无效字段。
- [ ] 15.6 为“稳定 JSON 输出契约”定义稳定诊断码和可定位消息，并补充到 test_稳定_json_输出契约.py；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 15.7 增加“稳定 JSON 输出契约”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 15.8 在 docs/research/spike-08-decomposer-validator/comparisons/稳定-json-输出契约.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 15.9 在 spikes/spike-08-decomposer-validator/benchmarks/bench_稳定_json_输出契约.py 建立可重复规模阶梯并记录“稳定 JSON 输出契约”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 15.10 在 docs/research/spike-08-decomposer-validator/findings/稳定-json-输出契约.md 总结“稳定 JSON 输出契约”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

- [ ] 15.11 为该主题生成固定种子的 JSON mutation corpus，覆盖字段缺失/额外字段/类型改变；验收：spikes/spike-08-decomposer-validator/fixtures/mutations/topic-15.json 可重复生成。
- [ ] 15.12 组合该主题与引用/依赖图约束，新增 cross-field 回归测试；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：错误路径能指向触发字段。
- [ ] 15.13 加入深度、数组长度和多错误聚合的边界组合；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：无递归崩溃且诊断顺序稳定。
- [ ] 15.14 在 docs/research/spike-08-decomposer-validator/comparisons/topic-15-schema-parity.md 比较 JSON Schema 与手写 validator；验收：有效和无效样例逐项对应。
- [ ] 15.15 在 spikes/spike-08-decomposer-validator/benchmarks/topic-15-scale.py 对 10、100、1000 个 unit 执行校验；验收：记录耗时和诊断数量，不虚构 SLA。
- [ ] 15.16 加入错误码、行列定位及 CLI exit code 的联合回归；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：相同错误在 JSON 与文本输出保持同一分类。
- [ ] 15.17 新增包含 schema、图检查和迁移步骤的本地纵向 fixture；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：迁移前后关键 ID 与边关系一致。
- [ ] 15.18 在 docs/research/spike-08-decomposer-validator/findings/topic-15-closure.md 记录 schema/validator 差异关闭情况；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：每条结论有 fixture 证据且全 suite 通过。
## 16. 深层嵌套保护

- [ ] 16.1 在 docs/research/spike-08-decomposer-validator/topics/深层嵌套保护.md 建立“深层嵌套保护”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [ ] 16.2 为“深层嵌套保护”新增本地有效合成夹具 spikes/spike-08-decomposer-validator/fixtures/深层嵌套保护-valid.json，并在 spikes/spike-08-decomposer-validator/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-08-decomposer-validator/fixtures/深层嵌套保护-valid.json 可解析。
- [ ] 16.3 在 spikes/spike-08-decomposer-validator/tests/test_深层嵌套保护.py 写预期行为测试，并在 spikes/spike-08-decomposer-validator/src/深层嵌套保护.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [ ] 16.4 实现 spikes/spike-08-decomposer-validator/src/深层嵌套保护.py 中处理“深层嵌套保护”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [ ] 16.5 新增 spikes/spike-08-decomposer-validator/fixtures/深层嵌套保护-invalid.json 表示“深层嵌套保护”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-08-decomposer-validator/fixtures/深层嵌套保护-invalid.json 可解析且 README 指出无效字段。
- [ ] 16.6 为“深层嵌套保护”定义稳定诊断码和可定位消息，并补充到 test_深层嵌套保护.py；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 16.7 增加“深层嵌套保护”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 16.8 在 docs/research/spike-08-decomposer-validator/comparisons/深层嵌套保护.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 16.9 在 spikes/spike-08-decomposer-validator/benchmarks/bench_深层嵌套保护.py 建立可重复规模阶梯并记录“深层嵌套保护”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 16.10 在 docs/research/spike-08-decomposer-validator/findings/深层嵌套保护.md 总结“深层嵌套保护”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

- [ ] 16.11 为该主题生成固定种子的 JSON mutation corpus，覆盖字段缺失/额外字段/类型改变；验收：spikes/spike-08-decomposer-validator/fixtures/mutations/topic-16.json 可重复生成。
- [ ] 16.12 组合该主题与引用/依赖图约束，新增 cross-field 回归测试；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：错误路径能指向触发字段。
- [ ] 16.13 加入深度、数组长度和多错误聚合的边界组合；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：无递归崩溃且诊断顺序稳定。
- [ ] 16.14 在 docs/research/spike-08-decomposer-validator/comparisons/topic-16-schema-parity.md 比较 JSON Schema 与手写 validator；验收：有效和无效样例逐项对应。
- [ ] 16.15 在 spikes/spike-08-decomposer-validator/benchmarks/topic-16-scale.py 对 10、100、1000 个 unit 执行校验；验收：记录耗时和诊断数量，不虚构 SLA。
- [ ] 16.16 加入错误码、行列定位及 CLI exit code 的联合回归；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：相同错误在 JSON 与文本输出保持同一分类。
- [ ] 16.17 新增包含 schema、图检查和迁移步骤的本地纵向 fixture；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：迁移前后关键 ID 与边关系一致。
- [ ] 16.18 在 docs/research/spike-08-decomposer-validator/findings/topic-16-closure.md 记录 schema/validator 差异关闭情况；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：每条结论有 fixture 证据且全 suite 通过。
## 17. display name 重名合法性

- [ ] 17.1 在 docs/research/spike-08-decomposer-validator/topics/display-name-重名合法性.md 建立“display name 重名合法性”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [ ] 17.2 为“display name 重名合法性”新增本地有效合成夹具 spikes/spike-08-decomposer-validator/fixtures/display-name-重名合法性-valid.json，并在 spikes/spike-08-decomposer-validator/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-08-decomposer-validator/fixtures/display-name-重名合法性-valid.json 可解析。
- [ ] 17.3 在 spikes/spike-08-decomposer-validator/tests/test_display_name_重名合法性.py 写预期行为测试，并在 spikes/spike-08-decomposer-validator/src/display_name_重名合法性.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [ ] 17.4 实现 spikes/spike-08-decomposer-validator/src/display_name_重名合法性.py 中处理“display name 重名合法性”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [ ] 17.5 新增 spikes/spike-08-decomposer-validator/fixtures/display-name-重名合法性-invalid.json 表示“display name 重名合法性”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-08-decomposer-validator/fixtures/display-name-重名合法性-invalid.json 可解析且 README 指出无效字段。
- [ ] 17.6 为“display name 重名合法性”定义稳定诊断码和可定位消息，并补充到 test_display_name_重名合法性.py；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 17.7 增加“display name 重名合法性”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 17.8 在 docs/research/spike-08-decomposer-validator/comparisons/display-name-重名合法性.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 17.9 在 spikes/spike-08-decomposer-validator/benchmarks/bench_display_name_重名合法性.py 建立可重复规模阶梯并记录“display name 重名合法性”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 17.10 在 docs/research/spike-08-decomposer-validator/findings/display-name-重名合法性.md 总结“display name 重名合法性”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

- [ ] 17.11 为该主题生成固定种子的 JSON mutation corpus，覆盖字段缺失/额外字段/类型改变；验收：spikes/spike-08-decomposer-validator/fixtures/mutations/topic-17.json 可重复生成。
- [ ] 17.12 组合该主题与引用/依赖图约束，新增 cross-field 回归测试；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：错误路径能指向触发字段。
- [ ] 17.13 加入深度、数组长度和多错误聚合的边界组合；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：无递归崩溃且诊断顺序稳定。
- [ ] 17.14 在 docs/research/spike-08-decomposer-validator/comparisons/topic-17-schema-parity.md 比较 JSON Schema 与手写 validator；验收：有效和无效样例逐项对应。
- [ ] 17.15 在 spikes/spike-08-decomposer-validator/benchmarks/topic-17-scale.py 对 10、100、1000 个 unit 执行校验；验收：记录耗时和诊断数量，不虚构 SLA。
- [ ] 17.16 加入错误码、行列定位及 CLI exit code 的联合回归；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：相同错误在 JSON 与文本输出保持同一分类。
- [ ] 17.17 新增包含 schema、图检查和迁移步骤的本地纵向 fixture；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：迁移前后关键 ID 与边关系一致。
- [ ] 17.18 在 docs/research/spike-08-decomposer-validator/findings/topic-17-closure.md 记录 schema/validator 差异关闭情况；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：每条结论有 fixture 证据且全 suite 通过。
## 18. 条件字段组合约束

- [ ] 18.1 在 docs/research/spike-08-decomposer-validator/topics/条件字段组合约束.md 建立“条件字段组合约束”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [ ] 18.2 为“条件字段组合约束”新增本地有效合成夹具 spikes/spike-08-decomposer-validator/fixtures/条件字段组合约束-valid.json，并在 spikes/spike-08-decomposer-validator/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-08-decomposer-validator/fixtures/条件字段组合约束-valid.json 可解析。
- [ ] 18.3 在 spikes/spike-08-decomposer-validator/tests/test_条件字段组合约束.py 写预期行为测试，并在 spikes/spike-08-decomposer-validator/src/条件字段组合约束.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [ ] 18.4 实现 spikes/spike-08-decomposer-validator/src/条件字段组合约束.py 中处理“条件字段组合约束”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [ ] 18.5 新增 spikes/spike-08-decomposer-validator/fixtures/条件字段组合约束-invalid.json 表示“条件字段组合约束”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-08-decomposer-validator/fixtures/条件字段组合约束-invalid.json 可解析且 README 指出无效字段。
- [ ] 18.6 为“条件字段组合约束”定义稳定诊断码和可定位消息，并补充到 test_条件字段组合约束.py；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 18.7 增加“条件字段组合约束”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 18.8 在 docs/research/spike-08-decomposer-validator/comparisons/条件字段组合约束.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 18.9 在 spikes/spike-08-decomposer-validator/benchmarks/bench_条件字段组合约束.py 建立可重复规模阶梯并记录“条件字段组合约束”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 18.10 在 docs/research/spike-08-decomposer-validator/findings/条件字段组合约束.md 总结“条件字段组合约束”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

- [ ] 18.11 为该主题生成固定种子的 JSON mutation corpus，覆盖字段缺失/额外字段/类型改变；验收：spikes/spike-08-decomposer-validator/fixtures/mutations/topic-18.json 可重复生成。
- [ ] 18.12 组合该主题与引用/依赖图约束，新增 cross-field 回归测试；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：错误路径能指向触发字段。
- [ ] 18.13 加入深度、数组长度和多错误聚合的边界组合；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：无递归崩溃且诊断顺序稳定。
- [ ] 18.14 在 docs/research/spike-08-decomposer-validator/comparisons/topic-18-schema-parity.md 比较 JSON Schema 与手写 validator；验收：有效和无效样例逐项对应。
- [ ] 18.15 在 spikes/spike-08-decomposer-validator/benchmarks/topic-18-scale.py 对 10、100、1000 个 unit 执行校验；验收：记录耗时和诊断数量，不虚构 SLA。
- [ ] 18.16 加入错误码、行列定位及 CLI exit code 的联合回归；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：相同错误在 JSON 与文本输出保持同一分类。
- [ ] 18.17 新增包含 schema、图检查和迁移步骤的本地纵向 fixture；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：迁移前后关键 ID 与边关系一致。
- [ ] 18.18 在 docs/research/spike-08-decomposer-validator/findings/topic-18-closure.md 记录 schema/validator 差异关闭情况；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：每条结论有 fixture 证据且全 suite 通过。
## 19. 旧版 fixture 到新版的迁移

- [ ] 19.1 在 docs/research/spike-08-decomposer-validator/topics/旧版-fixture-到新版的迁移.md 建立“旧版 fixture 到新版的迁移”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [ ] 19.2 为“旧版 fixture 到新版的迁移”新增本地有效合成夹具 spikes/spike-08-decomposer-validator/fixtures/旧版-fixture-到新版的迁移-valid.json，并在 spikes/spike-08-decomposer-validator/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-08-decomposer-validator/fixtures/旧版-fixture-到新版的迁移-valid.json 可解析。
- [ ] 19.3 在 spikes/spike-08-decomposer-validator/tests/test_旧版_fixture_到新版的迁移.py 写预期行为测试，并在 spikes/spike-08-decomposer-validator/src/旧版_fixture_到新版的迁移.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [ ] 19.4 实现 spikes/spike-08-decomposer-validator/src/旧版_fixture_到新版的迁移.py 中处理“旧版 fixture 到新版的迁移”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [ ] 19.5 新增 spikes/spike-08-decomposer-validator/fixtures/旧版-fixture-到新版的迁移-invalid.json 表示“旧版 fixture 到新版的迁移”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-08-decomposer-validator/fixtures/旧版-fixture-到新版的迁移-invalid.json 可解析且 README 指出无效字段。
- [ ] 19.6 为“旧版 fixture 到新版的迁移”定义稳定诊断码和可定位消息，并补充到 test_旧版_fixture_到新版的迁移.py；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 19.7 增加“旧版 fixture 到新版的迁移”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 19.8 在 docs/research/spike-08-decomposer-validator/comparisons/旧版-fixture-到新版的迁移.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 19.9 在 spikes/spike-08-decomposer-validator/benchmarks/bench_旧版_fixture_到新版的迁移.py 建立可重复规模阶梯并记录“旧版 fixture 到新版的迁移”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 19.10 在 docs/research/spike-08-decomposer-validator/findings/旧版-fixture-到新版的迁移.md 总结“旧版 fixture 到新版的迁移”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

- [ ] 19.11 为该主题生成固定种子的 JSON mutation corpus，覆盖字段缺失/额外字段/类型改变；验收：spikes/spike-08-decomposer-validator/fixtures/mutations/topic-19.json 可重复生成。
- [ ] 19.12 组合该主题与引用/依赖图约束，新增 cross-field 回归测试；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：错误路径能指向触发字段。
- [ ] 19.13 加入深度、数组长度和多错误聚合的边界组合；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：无递归崩溃且诊断顺序稳定。
- [ ] 19.14 在 docs/research/spike-08-decomposer-validator/comparisons/topic-19-schema-parity.md 比较 JSON Schema 与手写 validator；验收：有效和无效样例逐项对应。
- [ ] 19.15 在 spikes/spike-08-decomposer-validator/benchmarks/topic-19-scale.py 对 10、100、1000 个 unit 执行校验；验收：记录耗时和诊断数量，不虚构 SLA。
- [ ] 19.16 加入错误码、行列定位及 CLI exit code 的联合回归；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：相同错误在 JSON 与文本输出保持同一分类。
- [ ] 19.17 新增包含 schema、图检查和迁移步骤的本地纵向 fixture；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：迁移前后关键 ID 与边关系一致。
- [ ] 19.18 在 docs/research/spike-08-decomposer-validator/findings/topic-19-closure.md 记录 schema/validator 差异关闭情况；运行 python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v，验收：每条结论有 fixture 证据且全 suite 通过。
## Workflow follow-up

- Review the research and prototype outputs before archiving the change.
