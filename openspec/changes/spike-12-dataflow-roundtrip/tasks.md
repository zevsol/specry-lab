# Tasks

## 1. YAML canonicalization

- [x] 1.1 在 docs/research/spike-12-dataflow-roundtrip/topics/yaml-canonicalization.md 建立“YAML canonicalization”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [x] 1.2 为“YAML canonicalization”新增本地有效合成夹具 spikes/spike-12-dataflow-roundtrip/fixtures/yaml-canonicalization-valid.json，并在 spikes/spike-12-dataflow-roundtrip/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-12-dataflow-roundtrip/fixtures/yaml-canonicalization-valid.json 可解析。
- [x] 1.3 在 spikes/spike-12-dataflow-roundtrip/tests/test_yaml_canonicalization.py 写预期行为测试，并在 spikes/spike-12-dataflow-roundtrip/src/yaml_canonicalization.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [x] 1.4 实现 spikes/spike-12-dataflow-roundtrip/src/yaml_canonicalization.py 中处理“YAML canonicalization”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [x] 1.5 新增 spikes/spike-12-dataflow-roundtrip/fixtures/yaml-canonicalization-invalid.json 表示“YAML canonicalization”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-12-dataflow-roundtrip/fixtures/yaml-canonicalization-invalid.json 可解析且 README 指出无效字段。
- [x] 1.6 为“YAML canonicalization”定义稳定诊断码和可定位消息，并补充到 test_yaml_canonicalization.py；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [x] 1.7 增加“YAML canonicalization”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [x] 1.8 在 docs/research/spike-12-dataflow-roundtrip/comparisons/yaml-canonicalization.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [x] 1.9 在 spikes/spike-12-dataflow-roundtrip/benchmarks/bench_yaml_canonicalization.py 建立可重复规模阶梯并记录“YAML canonicalization”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [x] 1.10 在 docs/research/spike-12-dataflow-roundtrip/findings/yaml-canonicalization.md 总结“YAML canonicalization”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

- [x] 1.11 生成该主题的固定种子格式变体，覆盖缩进、顺序、CRLF 和 Unicode；验收：spikes/spike-12-dataflow-roundtrip/fixtures/mutations/topic-01.json 可重复生成。
- [x] 1.12 组合该格式与注释/未知字段/多行字符串行为，新增 round-trip 测试；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：保留项和丢失项被精确断言。
- [x] 1.13 加入多格式转换链 A→B→C→A 的边界案例；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：语义差异被归类而非静默丢弃。
- [x] 1.14 在 docs/research/spike-12-dataflow-roundtrip/comparisons/topic-01-loss-matrix.md 比较格式转换损失；验收：每种格式有可执行 fixture 和明确损失栏。
- [x] 1.15 在 spikes/spike-12-dataflow-roundtrip/benchmarks/topic-01-scale.py 测量 10、100、1000 个节点的往返过程；验收：报告行数和损失计数。
- [x] 1.16 加入损坏编码、重复 key 和错误链接的恢复测试；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：诊断带稳定分类且输入保持本地。
- [x] 1.17 新增跨格式引用一致性的纵向用例；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：unit ID、node ID 与 source link 可互相追溯。
- [x] 1.18 在 docs/research/spike-12-dataflow-roundtrip/findings/topic-01-closure.md 归纳该主题的 round-trip 保证和边界；验收：所有结论链接 fixture 且完整 suite 通过。
## 2. JSON canonicalization

- [x] 2.1 在 docs/research/spike-12-dataflow-roundtrip/topics/json-canonicalization.md 建立“JSON canonicalization”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [x] 2.2 为“JSON canonicalization”新增本地有效合成夹具 spikes/spike-12-dataflow-roundtrip/fixtures/json-canonicalization-valid.json，并在 spikes/spike-12-dataflow-roundtrip/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-12-dataflow-roundtrip/fixtures/json-canonicalization-valid.json 可解析。
- [x] 2.3 在 spikes/spike-12-dataflow-roundtrip/tests/test_json_canonicalization.py 写预期行为测试，并在 spikes/spike-12-dataflow-roundtrip/src/json_canonicalization.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [x] 2.4 实现 spikes/spike-12-dataflow-roundtrip/src/json_canonicalization.py 中处理“JSON canonicalization”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [x] 2.5 新增 spikes/spike-12-dataflow-roundtrip/fixtures/json-canonicalization-invalid.json 表示“JSON canonicalization”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-12-dataflow-roundtrip/fixtures/json-canonicalization-invalid.json 可解析且 README 指出无效字段。
- [x] 2.6 为“JSON canonicalization”定义稳定诊断码和可定位消息，并补充到 test_json_canonicalization.py；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [x] 2.7 增加“JSON canonicalization”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [x] 2.8 在 docs/research/spike-12-dataflow-roundtrip/comparisons/json-canonicalization.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [x] 2.9 在 spikes/spike-12-dataflow-roundtrip/benchmarks/bench_json_canonicalization.py 建立可重复规模阶梯并记录“JSON canonicalization”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [x] 2.10 在 docs/research/spike-12-dataflow-roundtrip/findings/json-canonicalization.md 总结“JSON canonicalization”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

- [x] 2.11 生成该主题的固定种子格式变体，覆盖缩进、顺序、CRLF 和 Unicode；验收：spikes/spike-12-dataflow-roundtrip/fixtures/mutations/topic-02.json 可重复生成。
- [x] 2.12 组合该格式与注释/未知字段/多行字符串行为，新增 round-trip 测试；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：保留项和丢失项被精确断言。
- [!] 2.13 加入多格式转换链 A→B→C→A 的边界案例；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：语义差异被归类而非静默丢弃。 <!-- FAILED: inspect the matching Actions run -->
- [!] 2.14 在 docs/research/spike-12-dataflow-roundtrip/comparisons/topic-02-loss-matrix.md 比较格式转换损失；验收：每种格式有可执行 fixture 和明确损失栏。 <!-- FAILED: inspect the matching Actions run -->
- [ ] 2.15 在 spikes/spike-12-dataflow-roundtrip/benchmarks/topic-02-scale.py 测量 10、100、1000 个节点的往返过程；验收：报告行数和损失计数。
- [ ] 2.16 加入损坏编码、重复 key 和错误链接的恢复测试；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：诊断带稳定分类且输入保持本地。
- [ ] 2.17 新增跨格式引用一致性的纵向用例；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：unit ID、node ID 与 source link 可互相追溯。
- [ ] 2.18 在 docs/research/spike-12-dataflow-roundtrip/findings/topic-02-closure.md 归纳该主题的 round-trip 保证和边界；验收：所有结论链接 fixture 且完整 suite 通过。
## 3. Markdown fenced block 提取

- [ ] 3.1 在 docs/research/spike-12-dataflow-roundtrip/topics/markdown-fenced-block-提取.md 建立“Markdown fenced block 提取”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [ ] 3.2 为“Markdown fenced block 提取”新增本地有效合成夹具 spikes/spike-12-dataflow-roundtrip/fixtures/markdown-fenced-block-提取-valid.json，并在 spikes/spike-12-dataflow-roundtrip/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-12-dataflow-roundtrip/fixtures/markdown-fenced-block-提取-valid.json 可解析。
- [ ] 3.3 在 spikes/spike-12-dataflow-roundtrip/tests/test_markdown_fenced_block_提取.py 写预期行为测试，并在 spikes/spike-12-dataflow-roundtrip/src/markdown_fenced_block_提取.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [ ] 3.4 实现 spikes/spike-12-dataflow-roundtrip/src/markdown_fenced_block_提取.py 中处理“Markdown fenced block 提取”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [ ] 3.5 新增 spikes/spike-12-dataflow-roundtrip/fixtures/markdown-fenced-block-提取-invalid.json 表示“Markdown fenced block 提取”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-12-dataflow-roundtrip/fixtures/markdown-fenced-block-提取-invalid.json 可解析且 README 指出无效字段。
- [ ] 3.6 为“Markdown fenced block 提取”定义稳定诊断码和可定位消息，并补充到 test_markdown_fenced_block_提取.py；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 3.7 增加“Markdown fenced block 提取”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 3.8 在 docs/research/spike-12-dataflow-roundtrip/comparisons/markdown-fenced-block-提取.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 3.9 在 spikes/spike-12-dataflow-roundtrip/benchmarks/bench_markdown_fenced_block_提取.py 建立可重复规模阶梯并记录“Markdown fenced block 提取”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 3.10 在 docs/research/spike-12-dataflow-roundtrip/findings/markdown-fenced-block-提取.md 总结“Markdown fenced block 提取”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

- [ ] 3.11 生成该主题的固定种子格式变体，覆盖缩进、顺序、CRLF 和 Unicode；验收：spikes/spike-12-dataflow-roundtrip/fixtures/mutations/topic-03.json 可重复生成。
- [ ] 3.12 组合该格式与注释/未知字段/多行字符串行为，新增 round-trip 测试；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：保留项和丢失项被精确断言。
- [ ] 3.13 加入多格式转换链 A→B→C→A 的边界案例；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：语义差异被归类而非静默丢弃。
- [ ] 3.14 在 docs/research/spike-12-dataflow-roundtrip/comparisons/topic-03-loss-matrix.md 比较格式转换损失；验收：每种格式有可执行 fixture 和明确损失栏。
- [ ] 3.15 在 spikes/spike-12-dataflow-roundtrip/benchmarks/topic-03-scale.py 测量 10、100、1000 个节点的往返过程；验收：报告行数和损失计数。
- [ ] 3.16 加入损坏编码、重复 key 和错误链接的恢复测试；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：诊断带稳定分类且输入保持本地。
- [ ] 3.17 新增跨格式引用一致性的纵向用例；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：unit ID、node ID 与 source link 可互相追溯。
- [ ] 3.18 在 docs/research/spike-12-dataflow-roundtrip/findings/topic-03-closure.md 归纳该主题的 round-trip 保证和边界；验收：所有结论链接 fixture 且完整 suite 通过。
## 4. 注释和人工标注保留

- [ ] 4.1 在 docs/research/spike-12-dataflow-roundtrip/topics/注释和人工标注保留.md 建立“注释和人工标注保留”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [ ] 4.2 为“注释和人工标注保留”新增本地有效合成夹具 spikes/spike-12-dataflow-roundtrip/fixtures/注释和人工标注保留-valid.json，并在 spikes/spike-12-dataflow-roundtrip/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-12-dataflow-roundtrip/fixtures/注释和人工标注保留-valid.json 可解析。
- [ ] 4.3 在 spikes/spike-12-dataflow-roundtrip/tests/test_注释和人工标注保留.py 写预期行为测试，并在 spikes/spike-12-dataflow-roundtrip/src/注释和人工标注保留.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [ ] 4.4 实现 spikes/spike-12-dataflow-roundtrip/src/注释和人工标注保留.py 中处理“注释和人工标注保留”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [ ] 4.5 新增 spikes/spike-12-dataflow-roundtrip/fixtures/注释和人工标注保留-invalid.json 表示“注释和人工标注保留”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-12-dataflow-roundtrip/fixtures/注释和人工标注保留-invalid.json 可解析且 README 指出无效字段。
- [ ] 4.6 为“注释和人工标注保留”定义稳定诊断码和可定位消息，并补充到 test_注释和人工标注保留.py；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 4.7 增加“注释和人工标注保留”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 4.8 在 docs/research/spike-12-dataflow-roundtrip/comparisons/注释和人工标注保留.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 4.9 在 spikes/spike-12-dataflow-roundtrip/benchmarks/bench_注释和人工标注保留.py 建立可重复规模阶梯并记录“注释和人工标注保留”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 4.10 在 docs/research/spike-12-dataflow-roundtrip/findings/注释和人工标注保留.md 总结“注释和人工标注保留”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

- [ ] 4.11 生成该主题的固定种子格式变体，覆盖缩进、顺序、CRLF 和 Unicode；验收：spikes/spike-12-dataflow-roundtrip/fixtures/mutations/topic-04.json 可重复生成。
- [ ] 4.12 组合该格式与注释/未知字段/多行字符串行为，新增 round-trip 测试；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：保留项和丢失项被精确断言。
- [ ] 4.13 加入多格式转换链 A→B→C→A 的边界案例；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：语义差异被归类而非静默丢弃。
- [ ] 4.14 在 docs/research/spike-12-dataflow-roundtrip/comparisons/topic-04-loss-matrix.md 比较格式转换损失；验收：每种格式有可执行 fixture 和明确损失栏。
- [ ] 4.15 在 spikes/spike-12-dataflow-roundtrip/benchmarks/topic-04-scale.py 测量 10、100、1000 个节点的往返过程；验收：报告行数和损失计数。
- [ ] 4.16 加入损坏编码、重复 key 和错误链接的恢复测试；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：诊断带稳定分类且输入保持本地。
- [ ] 4.17 新增跨格式引用一致性的纵向用例；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：unit ID、node ID 与 source link 可互相追溯。
- [ ] 4.18 在 docs/research/spike-12-dataflow-roundtrip/findings/topic-04-closure.md 归纳该主题的 round-trip 保证和边界；验收：所有结论链接 fixture 且完整 suite 通过。
## 5. 节点和边顺序保持

- [ ] 5.1 在 docs/research/spike-12-dataflow-roundtrip/topics/节点和边顺序保持.md 建立“节点和边顺序保持”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [ ] 5.2 为“节点和边顺序保持”新增本地有效合成夹具 spikes/spike-12-dataflow-roundtrip/fixtures/节点和边顺序保持-valid.json，并在 spikes/spike-12-dataflow-roundtrip/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-12-dataflow-roundtrip/fixtures/节点和边顺序保持-valid.json 可解析。
- [ ] 5.3 在 spikes/spike-12-dataflow-roundtrip/tests/test_节点和边顺序保持.py 写预期行为测试，并在 spikes/spike-12-dataflow-roundtrip/src/节点和边顺序保持.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [ ] 5.4 实现 spikes/spike-12-dataflow-roundtrip/src/节点和边顺序保持.py 中处理“节点和边顺序保持”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [ ] 5.5 新增 spikes/spike-12-dataflow-roundtrip/fixtures/节点和边顺序保持-invalid.json 表示“节点和边顺序保持”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-12-dataflow-roundtrip/fixtures/节点和边顺序保持-invalid.json 可解析且 README 指出无效字段。
- [ ] 5.6 为“节点和边顺序保持”定义稳定诊断码和可定位消息，并补充到 test_节点和边顺序保持.py；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 5.7 增加“节点和边顺序保持”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 5.8 在 docs/research/spike-12-dataflow-roundtrip/comparisons/节点和边顺序保持.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 5.9 在 spikes/spike-12-dataflow-roundtrip/benchmarks/bench_节点和边顺序保持.py 建立可重复规模阶梯并记录“节点和边顺序保持”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 5.10 在 docs/research/spike-12-dataflow-roundtrip/findings/节点和边顺序保持.md 总结“节点和边顺序保持”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

- [ ] 5.11 生成该主题的固定种子格式变体，覆盖缩进、顺序、CRLF 和 Unicode；验收：spikes/spike-12-dataflow-roundtrip/fixtures/mutations/topic-05.json 可重复生成。
- [ ] 5.12 组合该格式与注释/未知字段/多行字符串行为，新增 round-trip 测试；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：保留项和丢失项被精确断言。
- [ ] 5.13 加入多格式转换链 A→B→C→A 的边界案例；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：语义差异被归类而非静默丢弃。
- [ ] 5.14 在 docs/research/spike-12-dataflow-roundtrip/comparisons/topic-05-loss-matrix.md 比较格式转换损失；验收：每种格式有可执行 fixture 和明确损失栏。
- [ ] 5.15 在 spikes/spike-12-dataflow-roundtrip/benchmarks/topic-05-scale.py 测量 10、100、1000 个节点的往返过程；验收：报告行数和损失计数。
- [ ] 5.16 加入损坏编码、重复 key 和错误链接的恢复测试；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：诊断带稳定分类且输入保持本地。
- [ ] 5.17 新增跨格式引用一致性的纵向用例；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：unit ID、node ID 与 source link 可互相追溯。
- [ ] 5.18 在 docs/research/spike-12-dataflow-roundtrip/findings/topic-05-closure.md 归纳该主题的 round-trip 保证和边界；验收：所有结论链接 fixture 且完整 suite 通过。
## 6. multiline scalar 表达

- [ ] 6.1 在 docs/research/spike-12-dataflow-roundtrip/topics/multiline-scalar-表达.md 建立“multiline scalar 表达”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [ ] 6.2 为“multiline scalar 表达”新增本地有效合成夹具 spikes/spike-12-dataflow-roundtrip/fixtures/multiline-scalar-表达-valid.json，并在 spikes/spike-12-dataflow-roundtrip/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-12-dataflow-roundtrip/fixtures/multiline-scalar-表达-valid.json 可解析。
- [ ] 6.3 在 spikes/spike-12-dataflow-roundtrip/tests/test_multiline_scalar_表达.py 写预期行为测试，并在 spikes/spike-12-dataflow-roundtrip/src/multiline_scalar_表达.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [ ] 6.4 实现 spikes/spike-12-dataflow-roundtrip/src/multiline_scalar_表达.py 中处理“multiline scalar 表达”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [ ] 6.5 新增 spikes/spike-12-dataflow-roundtrip/fixtures/multiline-scalar-表达-invalid.json 表示“multiline scalar 表达”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-12-dataflow-roundtrip/fixtures/multiline-scalar-表达-invalid.json 可解析且 README 指出无效字段。
- [ ] 6.6 为“multiline scalar 表达”定义稳定诊断码和可定位消息，并补充到 test_multiline_scalar_表达.py；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 6.7 增加“multiline scalar 表达”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 6.8 在 docs/research/spike-12-dataflow-roundtrip/comparisons/multiline-scalar-表达.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 6.9 在 spikes/spike-12-dataflow-roundtrip/benchmarks/bench_multiline_scalar_表达.py 建立可重复规模阶梯并记录“multiline scalar 表达”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 6.10 在 docs/research/spike-12-dataflow-roundtrip/findings/multiline-scalar-表达.md 总结“multiline scalar 表达”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

- [ ] 6.11 生成该主题的固定种子格式变体，覆盖缩进、顺序、CRLF 和 Unicode；验收：spikes/spike-12-dataflow-roundtrip/fixtures/mutations/topic-06.json 可重复生成。
- [ ] 6.12 组合该格式与注释/未知字段/多行字符串行为，新增 round-trip 测试；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：保留项和丢失项被精确断言。
- [ ] 6.13 加入多格式转换链 A→B→C→A 的边界案例；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：语义差异被归类而非静默丢弃。
- [ ] 6.14 在 docs/research/spike-12-dataflow-roundtrip/comparisons/topic-06-loss-matrix.md 比较格式转换损失；验收：每种格式有可执行 fixture 和明确损失栏。
- [ ] 6.15 在 spikes/spike-12-dataflow-roundtrip/benchmarks/topic-06-scale.py 测量 10、100、1000 个节点的往返过程；验收：报告行数和损失计数。
- [ ] 6.16 加入损坏编码、重复 key 和错误链接的恢复测试；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：诊断带稳定分类且输入保持本地。
- [ ] 6.17 新增跨格式引用一致性的纵向用例；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：unit ID、node ID 与 source link 可互相追溯。
- [ ] 6.18 在 docs/research/spike-12-dataflow-roundtrip/findings/topic-06-closure.md 归纳该主题的 round-trip 保证和边界；验收：所有结论链接 fixture 且完整 suite 通过。
## 7. Unicode 与 CRLF 规范

- [ ] 7.1 在 docs/research/spike-12-dataflow-roundtrip/topics/unicode-与-crlf-规范.md 建立“Unicode 与 CRLF 规范”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [ ] 7.2 为“Unicode 与 CRLF 规范”新增本地有效合成夹具 spikes/spike-12-dataflow-roundtrip/fixtures/unicode-与-crlf-规范-valid.json，并在 spikes/spike-12-dataflow-roundtrip/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-12-dataflow-roundtrip/fixtures/unicode-与-crlf-规范-valid.json 可解析。
- [ ] 7.3 在 spikes/spike-12-dataflow-roundtrip/tests/test_unicode_与_crlf_规范.py 写预期行为测试，并在 spikes/spike-12-dataflow-roundtrip/src/unicode_与_crlf_规范.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [ ] 7.4 实现 spikes/spike-12-dataflow-roundtrip/src/unicode_与_crlf_规范.py 中处理“Unicode 与 CRLF 规范”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [ ] 7.5 新增 spikes/spike-12-dataflow-roundtrip/fixtures/unicode-与-crlf-规范-invalid.json 表示“Unicode 与 CRLF 规范”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-12-dataflow-roundtrip/fixtures/unicode-与-crlf-规范-invalid.json 可解析且 README 指出无效字段。
- [ ] 7.6 为“Unicode 与 CRLF 规范”定义稳定诊断码和可定位消息，并补充到 test_unicode_与_crlf_规范.py；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 7.7 增加“Unicode 与 CRLF 规范”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 7.8 在 docs/research/spike-12-dataflow-roundtrip/comparisons/unicode-与-crlf-规范.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 7.9 在 spikes/spike-12-dataflow-roundtrip/benchmarks/bench_unicode_与_crlf_规范.py 建立可重复规模阶梯并记录“Unicode 与 CRLF 规范”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 7.10 在 docs/research/spike-12-dataflow-roundtrip/findings/unicode-与-crlf-规范.md 总结“Unicode 与 CRLF 规范”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

- [ ] 7.11 生成该主题的固定种子格式变体，覆盖缩进、顺序、CRLF 和 Unicode；验收：spikes/spike-12-dataflow-roundtrip/fixtures/mutations/topic-07.json 可重复生成。
- [ ] 7.12 组合该格式与注释/未知字段/多行字符串行为，新增 round-trip 测试；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：保留项和丢失项被精确断言。
- [ ] 7.13 加入多格式转换链 A→B→C→A 的边界案例；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：语义差异被归类而非静默丢弃。
- [ ] 7.14 在 docs/research/spike-12-dataflow-roundtrip/comparisons/topic-07-loss-matrix.md 比较格式转换损失；验收：每种格式有可执行 fixture 和明确损失栏。
- [ ] 7.15 在 spikes/spike-12-dataflow-roundtrip/benchmarks/topic-07-scale.py 测量 10、100、1000 个节点的往返过程；验收：报告行数和损失计数。
- [ ] 7.16 加入损坏编码、重复 key 和错误链接的恢复测试；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：诊断带稳定分类且输入保持本地。
- [ ] 7.17 新增跨格式引用一致性的纵向用例；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：unit ID、node ID 与 source link 可互相追溯。
- [ ] 7.18 在 docs/research/spike-12-dataflow-roundtrip/findings/topic-07-closure.md 归纳该主题的 round-trip 保证和边界；验收：所有结论链接 fixture 且完整 suite 通过。
## 8. 重复 key 错误语义

- [ ] 8.1 在 docs/research/spike-12-dataflow-roundtrip/topics/重复-key-错误语义.md 建立“重复 key 错误语义”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [ ] 8.2 为“重复 key 错误语义”新增本地有效合成夹具 spikes/spike-12-dataflow-roundtrip/fixtures/重复-key-错误语义-valid.json，并在 spikes/spike-12-dataflow-roundtrip/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-12-dataflow-roundtrip/fixtures/重复-key-错误语义-valid.json 可解析。
- [ ] 8.3 在 spikes/spike-12-dataflow-roundtrip/tests/test_重复_key_错误语义.py 写预期行为测试，并在 spikes/spike-12-dataflow-roundtrip/src/重复_key_错误语义.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [ ] 8.4 实现 spikes/spike-12-dataflow-roundtrip/src/重复_key_错误语义.py 中处理“重复 key 错误语义”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [ ] 8.5 新增 spikes/spike-12-dataflow-roundtrip/fixtures/重复-key-错误语义-invalid.json 表示“重复 key 错误语义”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-12-dataflow-roundtrip/fixtures/重复-key-错误语义-invalid.json 可解析且 README 指出无效字段。
- [ ] 8.6 为“重复 key 错误语义”定义稳定诊断码和可定位消息，并补充到 test_重复_key_错误语义.py；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 8.7 增加“重复 key 错误语义”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 8.8 在 docs/research/spike-12-dataflow-roundtrip/comparisons/重复-key-错误语义.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 8.9 在 spikes/spike-12-dataflow-roundtrip/benchmarks/bench_重复_key_错误语义.py 建立可重复规模阶梯并记录“重复 key 错误语义”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 8.10 在 docs/research/spike-12-dataflow-roundtrip/findings/重复-key-错误语义.md 总结“重复 key 错误语义”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

- [ ] 8.11 生成该主题的固定种子格式变体，覆盖缩进、顺序、CRLF 和 Unicode；验收：spikes/spike-12-dataflow-roundtrip/fixtures/mutations/topic-08.json 可重复生成。
- [ ] 8.12 组合该格式与注释/未知字段/多行字符串行为，新增 round-trip 测试；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：保留项和丢失项被精确断言。
- [ ] 8.13 加入多格式转换链 A→B→C→A 的边界案例；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：语义差异被归类而非静默丢弃。
- [ ] 8.14 在 docs/research/spike-12-dataflow-roundtrip/comparisons/topic-08-loss-matrix.md 比较格式转换损失；验收：每种格式有可执行 fixture 和明确损失栏。
- [ ] 8.15 在 spikes/spike-12-dataflow-roundtrip/benchmarks/topic-08-scale.py 测量 10、100、1000 个节点的往返过程；验收：报告行数和损失计数。
- [ ] 8.16 加入损坏编码、重复 key 和错误链接的恢复测试；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：诊断带稳定分类且输入保持本地。
- [ ] 8.17 新增跨格式引用一致性的纵向用例；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：unit ID、node ID 与 source link 可互相追溯。
- [ ] 8.18 在 docs/research/spike-12-dataflow-roundtrip/findings/topic-08-closure.md 归纳该主题的 round-trip 保证和边界；验收：所有结论链接 fixture 且完整 suite 通过。
## 9. 未知字段前向兼容

- [ ] 9.1 在 docs/research/spike-12-dataflow-roundtrip/topics/未知字段前向兼容.md 建立“未知字段前向兼容”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [ ] 9.2 为“未知字段前向兼容”新增本地有效合成夹具 spikes/spike-12-dataflow-roundtrip/fixtures/未知字段前向兼容-valid.json，并在 spikes/spike-12-dataflow-roundtrip/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-12-dataflow-roundtrip/fixtures/未知字段前向兼容-valid.json 可解析。
- [ ] 9.3 在 spikes/spike-12-dataflow-roundtrip/tests/test_未知字段前向兼容.py 写预期行为测试，并在 spikes/spike-12-dataflow-roundtrip/src/未知字段前向兼容.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [ ] 9.4 实现 spikes/spike-12-dataflow-roundtrip/src/未知字段前向兼容.py 中处理“未知字段前向兼容”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [ ] 9.5 新增 spikes/spike-12-dataflow-roundtrip/fixtures/未知字段前向兼容-invalid.json 表示“未知字段前向兼容”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-12-dataflow-roundtrip/fixtures/未知字段前向兼容-invalid.json 可解析且 README 指出无效字段。
- [ ] 9.6 为“未知字段前向兼容”定义稳定诊断码和可定位消息，并补充到 test_未知字段前向兼容.py；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 9.7 增加“未知字段前向兼容”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 9.8 在 docs/research/spike-12-dataflow-roundtrip/comparisons/未知字段前向兼容.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 9.9 在 spikes/spike-12-dataflow-roundtrip/benchmarks/bench_未知字段前向兼容.py 建立可重复规模阶梯并记录“未知字段前向兼容”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 9.10 在 docs/research/spike-12-dataflow-roundtrip/findings/未知字段前向兼容.md 总结“未知字段前向兼容”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

- [ ] 9.11 生成该主题的固定种子格式变体，覆盖缩进、顺序、CRLF 和 Unicode；验收：spikes/spike-12-dataflow-roundtrip/fixtures/mutations/topic-09.json 可重复生成。
- [ ] 9.12 组合该格式与注释/未知字段/多行字符串行为，新增 round-trip 测试；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：保留项和丢失项被精确断言。
- [ ] 9.13 加入多格式转换链 A→B→C→A 的边界案例；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：语义差异被归类而非静默丢弃。
- [ ] 9.14 在 docs/research/spike-12-dataflow-roundtrip/comparisons/topic-09-loss-matrix.md 比较格式转换损失；验收：每种格式有可执行 fixture 和明确损失栏。
- [ ] 9.15 在 spikes/spike-12-dataflow-roundtrip/benchmarks/topic-09-scale.py 测量 10、100、1000 个节点的往返过程；验收：报告行数和损失计数。
- [ ] 9.16 加入损坏编码、重复 key 和错误链接的恢复测试；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：诊断带稳定分类且输入保持本地。
- [ ] 9.17 新增跨格式引用一致性的纵向用例；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：unit ID、node ID 与 source link 可互相追溯。
- [ ] 9.18 在 docs/research/spike-12-dataflow-roundtrip/findings/topic-09-closure.md 归纳该主题的 round-trip 保证和边界；验收：所有结论链接 fixture 且完整 suite 通过。
## 10. schema 版本升级

- [ ] 10.1 在 docs/research/spike-12-dataflow-roundtrip/topics/schema-版本升级.md 建立“schema 版本升级”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [ ] 10.2 为“schema 版本升级”新增本地有效合成夹具 spikes/spike-12-dataflow-roundtrip/fixtures/schema-版本升级-valid.json，并在 spikes/spike-12-dataflow-roundtrip/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-12-dataflow-roundtrip/fixtures/schema-版本升级-valid.json 可解析。
- [ ] 10.3 在 spikes/spike-12-dataflow-roundtrip/tests/test_schema_版本升级.py 写预期行为测试，并在 spikes/spike-12-dataflow-roundtrip/src/schema_版本升级.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [ ] 10.4 实现 spikes/spike-12-dataflow-roundtrip/src/schema_版本升级.py 中处理“schema 版本升级”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [ ] 10.5 新增 spikes/spike-12-dataflow-roundtrip/fixtures/schema-版本升级-invalid.json 表示“schema 版本升级”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-12-dataflow-roundtrip/fixtures/schema-版本升级-invalid.json 可解析且 README 指出无效字段。
- [ ] 10.6 为“schema 版本升级”定义稳定诊断码和可定位消息，并补充到 test_schema_版本升级.py；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 10.7 增加“schema 版本升级”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 10.8 在 docs/research/spike-12-dataflow-roundtrip/comparisons/schema-版本升级.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 10.9 在 spikes/spike-12-dataflow-roundtrip/benchmarks/bench_schema_版本升级.py 建立可重复规模阶梯并记录“schema 版本升级”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 10.10 在 docs/research/spike-12-dataflow-roundtrip/findings/schema-版本升级.md 总结“schema 版本升级”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

- [ ] 10.11 生成该主题的固定种子格式变体，覆盖缩进、顺序、CRLF 和 Unicode；验收：spikes/spike-12-dataflow-roundtrip/fixtures/mutations/topic-10.json 可重复生成。
- [ ] 10.12 组合该格式与注释/未知字段/多行字符串行为，新增 round-trip 测试；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：保留项和丢失项被精确断言。
- [ ] 10.13 加入多格式转换链 A→B→C→A 的边界案例；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：语义差异被归类而非静默丢弃。
- [ ] 10.14 在 docs/research/spike-12-dataflow-roundtrip/comparisons/topic-10-loss-matrix.md 比较格式转换损失；验收：每种格式有可执行 fixture 和明确损失栏。
- [ ] 10.15 在 spikes/spike-12-dataflow-roundtrip/benchmarks/topic-10-scale.py 测量 10、100、1000 个节点的往返过程；验收：报告行数和损失计数。
- [ ] 10.16 加入损坏编码、重复 key 和错误链接的恢复测试；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：诊断带稳定分类且输入保持本地。
- [ ] 10.17 新增跨格式引用一致性的纵向用例；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：unit ID、node ID 与 source link 可互相追溯。
- [ ] 10.18 在 docs/research/spike-12-dataflow-roundtrip/findings/topic-10-closure.md 归纳该主题的 round-trip 保证和边界；验收：所有结论链接 fixture 且完整 suite 通过。
## 11. 引用 ID 规范化

- [ ] 11.1 在 docs/research/spike-12-dataflow-roundtrip/topics/引用-id-规范化.md 建立“引用 ID 规范化”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [ ] 11.2 为“引用 ID 规范化”新增本地有效合成夹具 spikes/spike-12-dataflow-roundtrip/fixtures/引用-id-规范化-valid.json，并在 spikes/spike-12-dataflow-roundtrip/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-12-dataflow-roundtrip/fixtures/引用-id-规范化-valid.json 可解析。
- [ ] 11.3 在 spikes/spike-12-dataflow-roundtrip/tests/test_引用_id_规范化.py 写预期行为测试，并在 spikes/spike-12-dataflow-roundtrip/src/引用_id_规范化.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [ ] 11.4 实现 spikes/spike-12-dataflow-roundtrip/src/引用_id_规范化.py 中处理“引用 ID 规范化”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [ ] 11.5 新增 spikes/spike-12-dataflow-roundtrip/fixtures/引用-id-规范化-invalid.json 表示“引用 ID 规范化”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-12-dataflow-roundtrip/fixtures/引用-id-规范化-invalid.json 可解析且 README 指出无效字段。
- [ ] 11.6 为“引用 ID 规范化”定义稳定诊断码和可定位消息，并补充到 test_引用_id_规范化.py；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 11.7 增加“引用 ID 规范化”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 11.8 在 docs/research/spike-12-dataflow-roundtrip/comparisons/引用-id-规范化.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 11.9 在 spikes/spike-12-dataflow-roundtrip/benchmarks/bench_引用_id_规范化.py 建立可重复规模阶梯并记录“引用 ID 规范化”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 11.10 在 docs/research/spike-12-dataflow-roundtrip/findings/引用-id-规范化.md 总结“引用 ID 规范化”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

- [ ] 11.11 生成该主题的固定种子格式变体，覆盖缩进、顺序、CRLF 和 Unicode；验收：spikes/spike-12-dataflow-roundtrip/fixtures/mutations/topic-11.json 可重复生成。
- [ ] 11.12 组合该格式与注释/未知字段/多行字符串行为，新增 round-trip 测试；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：保留项和丢失项被精确断言。
- [ ] 11.13 加入多格式转换链 A→B→C→A 的边界案例；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：语义差异被归类而非静默丢弃。
- [ ] 11.14 在 docs/research/spike-12-dataflow-roundtrip/comparisons/topic-11-loss-matrix.md 比较格式转换损失；验收：每种格式有可执行 fixture 和明确损失栏。
- [ ] 11.15 在 spikes/spike-12-dataflow-roundtrip/benchmarks/topic-11-scale.py 测量 10、100、1000 个节点的往返过程；验收：报告行数和损失计数。
- [ ] 11.16 加入损坏编码、重复 key 和错误链接的恢复测试；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：诊断带稳定分类且输入保持本地。
- [ ] 11.17 新增跨格式引用一致性的纵向用例；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：unit ID、node ID 与 source link 可互相追溯。
- [ ] 11.18 在 docs/research/spike-12-dataflow-roundtrip/findings/topic-11-closure.md 归纳该主题的 round-trip 保证和边界；验收：所有结论链接 fixture 且完整 suite 通过。
## 12. Markdown 相对链接可移植性

- [ ] 12.1 在 docs/research/spike-12-dataflow-roundtrip/topics/markdown-相对链接可移植性.md 建立“Markdown 相对链接可移植性”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [ ] 12.2 为“Markdown 相对链接可移植性”新增本地有效合成夹具 spikes/spike-12-dataflow-roundtrip/fixtures/markdown-相对链接可移植性-valid.json，并在 spikes/spike-12-dataflow-roundtrip/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-12-dataflow-roundtrip/fixtures/markdown-相对链接可移植性-valid.json 可解析。
- [ ] 12.3 在 spikes/spike-12-dataflow-roundtrip/tests/test_markdown_相对链接可移植性.py 写预期行为测试，并在 spikes/spike-12-dataflow-roundtrip/src/markdown_相对链接可移植性.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [ ] 12.4 实现 spikes/spike-12-dataflow-roundtrip/src/markdown_相对链接可移植性.py 中处理“Markdown 相对链接可移植性”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [ ] 12.5 新增 spikes/spike-12-dataflow-roundtrip/fixtures/markdown-相对链接可移植性-invalid.json 表示“Markdown 相对链接可移植性”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-12-dataflow-roundtrip/fixtures/markdown-相对链接可移植性-invalid.json 可解析且 README 指出无效字段。
- [ ] 12.6 为“Markdown 相对链接可移植性”定义稳定诊断码和可定位消息，并补充到 test_markdown_相对链接可移植性.py；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 12.7 增加“Markdown 相对链接可移植性”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 12.8 在 docs/research/spike-12-dataflow-roundtrip/comparisons/markdown-相对链接可移植性.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 12.9 在 spikes/spike-12-dataflow-roundtrip/benchmarks/bench_markdown_相对链接可移植性.py 建立可重复规模阶梯并记录“Markdown 相对链接可移植性”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 12.10 在 docs/research/spike-12-dataflow-roundtrip/findings/markdown-相对链接可移植性.md 总结“Markdown 相对链接可移植性”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

- [ ] 12.11 生成该主题的固定种子格式变体，覆盖缩进、顺序、CRLF 和 Unicode；验收：spikes/spike-12-dataflow-roundtrip/fixtures/mutations/topic-12.json 可重复生成。
- [ ] 12.12 组合该格式与注释/未知字段/多行字符串行为，新增 round-trip 测试；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：保留项和丢失项被精确断言。
- [ ] 12.13 加入多格式转换链 A→B→C→A 的边界案例；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：语义差异被归类而非静默丢弃。
- [ ] 12.14 在 docs/research/spike-12-dataflow-roundtrip/comparisons/topic-12-loss-matrix.md 比较格式转换损失；验收：每种格式有可执行 fixture 和明确损失栏。
- [ ] 12.15 在 spikes/spike-12-dataflow-roundtrip/benchmarks/topic-12-scale.py 测量 10、100、1000 个节点的往返过程；验收：报告行数和损失计数。
- [ ] 12.16 加入损坏编码、重复 key 和错误链接的恢复测试；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：诊断带稳定分类且输入保持本地。
- [ ] 12.17 新增跨格式引用一致性的纵向用例；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：unit ID、node ID 与 source link 可互相追溯。
- [ ] 12.18 在 docs/research/spike-12-dataflow-roundtrip/findings/topic-12-closure.md 归纳该主题的 round-trip 保证和边界；验收：所有结论链接 fixture 且完整 suite 通过。
## 13. 格式错误的定位诊断

- [ ] 13.1 在 docs/research/spike-12-dataflow-roundtrip/topics/格式错误的定位诊断.md 建立“格式错误的定位诊断”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [ ] 13.2 为“格式错误的定位诊断”新增本地有效合成夹具 spikes/spike-12-dataflow-roundtrip/fixtures/格式错误的定位诊断-valid.json，并在 spikes/spike-12-dataflow-roundtrip/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-12-dataflow-roundtrip/fixtures/格式错误的定位诊断-valid.json 可解析。
- [ ] 13.3 在 spikes/spike-12-dataflow-roundtrip/tests/test_格式错误的定位诊断.py 写预期行为测试，并在 spikes/spike-12-dataflow-roundtrip/src/格式错误的定位诊断.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [ ] 13.4 实现 spikes/spike-12-dataflow-roundtrip/src/格式错误的定位诊断.py 中处理“格式错误的定位诊断”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [ ] 13.5 新增 spikes/spike-12-dataflow-roundtrip/fixtures/格式错误的定位诊断-invalid.json 表示“格式错误的定位诊断”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-12-dataflow-roundtrip/fixtures/格式错误的定位诊断-invalid.json 可解析且 README 指出无效字段。
- [ ] 13.6 为“格式错误的定位诊断”定义稳定诊断码和可定位消息，并补充到 test_格式错误的定位诊断.py；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 13.7 增加“格式错误的定位诊断”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 13.8 在 docs/research/spike-12-dataflow-roundtrip/comparisons/格式错误的定位诊断.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 13.9 在 spikes/spike-12-dataflow-roundtrip/benchmarks/bench_格式错误的定位诊断.py 建立可重复规模阶梯并记录“格式错误的定位诊断”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 13.10 在 docs/research/spike-12-dataflow-roundtrip/findings/格式错误的定位诊断.md 总结“格式错误的定位诊断”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

- [ ] 13.11 生成该主题的固定种子格式变体，覆盖缩进、顺序、CRLF 和 Unicode；验收：spikes/spike-12-dataflow-roundtrip/fixtures/mutations/topic-13.json 可重复生成。
- [ ] 13.12 组合该格式与注释/未知字段/多行字符串行为，新增 round-trip 测试；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：保留项和丢失项被精确断言。
- [ ] 13.13 加入多格式转换链 A→B→C→A 的边界案例；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：语义差异被归类而非静默丢弃。
- [ ] 13.14 在 docs/research/spike-12-dataflow-roundtrip/comparisons/topic-13-loss-matrix.md 比较格式转换损失；验收：每种格式有可执行 fixture 和明确损失栏。
- [ ] 13.15 在 spikes/spike-12-dataflow-roundtrip/benchmarks/topic-13-scale.py 测量 10、100、1000 个节点的往返过程；验收：报告行数和损失计数。
- [ ] 13.16 加入损坏编码、重复 key 和错误链接的恢复测试；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：诊断带稳定分类且输入保持本地。
- [ ] 13.17 新增跨格式引用一致性的纵向用例；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：unit ID、node ID 与 source link 可互相追溯。
- [ ] 13.18 在 docs/research/spike-12-dataflow-roundtrip/findings/topic-13-closure.md 归纳该主题的 round-trip 保证和边界；验收：所有结论链接 fixture 且完整 suite 通过。
## 14. 双向转换损失边界

- [ ] 14.1 在 docs/research/spike-12-dataflow-roundtrip/topics/双向转换损失边界.md 建立“双向转换损失边界”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [ ] 14.2 为“双向转换损失边界”新增本地有效合成夹具 spikes/spike-12-dataflow-roundtrip/fixtures/双向转换损失边界-valid.json，并在 spikes/spike-12-dataflow-roundtrip/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-12-dataflow-roundtrip/fixtures/双向转换损失边界-valid.json 可解析。
- [ ] 14.3 在 spikes/spike-12-dataflow-roundtrip/tests/test_双向转换损失边界.py 写预期行为测试，并在 spikes/spike-12-dataflow-roundtrip/src/双向转换损失边界.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [ ] 14.4 实现 spikes/spike-12-dataflow-roundtrip/src/双向转换损失边界.py 中处理“双向转换损失边界”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [ ] 14.5 新增 spikes/spike-12-dataflow-roundtrip/fixtures/双向转换损失边界-invalid.json 表示“双向转换损失边界”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-12-dataflow-roundtrip/fixtures/双向转换损失边界-invalid.json 可解析且 README 指出无效字段。
- [ ] 14.6 为“双向转换损失边界”定义稳定诊断码和可定位消息，并补充到 test_双向转换损失边界.py；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 14.7 增加“双向转换损失边界”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 14.8 在 docs/research/spike-12-dataflow-roundtrip/comparisons/双向转换损失边界.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 14.9 在 spikes/spike-12-dataflow-roundtrip/benchmarks/bench_双向转换损失边界.py 建立可重复规模阶梯并记录“双向转换损失边界”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 14.10 在 docs/research/spike-12-dataflow-roundtrip/findings/双向转换损失边界.md 总结“双向转换损失边界”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

- [ ] 14.11 生成该主题的固定种子格式变体，覆盖缩进、顺序、CRLF 和 Unicode；验收：spikes/spike-12-dataflow-roundtrip/fixtures/mutations/topic-14.json 可重复生成。
- [ ] 14.12 组合该格式与注释/未知字段/多行字符串行为，新增 round-trip 测试；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：保留项和丢失项被精确断言。
- [ ] 14.13 加入多格式转换链 A→B→C→A 的边界案例；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：语义差异被归类而非静默丢弃。
- [ ] 14.14 在 docs/research/spike-12-dataflow-roundtrip/comparisons/topic-14-loss-matrix.md 比较格式转换损失；验收：每种格式有可执行 fixture 和明确损失栏。
- [ ] 14.15 在 spikes/spike-12-dataflow-roundtrip/benchmarks/topic-14-scale.py 测量 10、100、1000 个节点的往返过程；验收：报告行数和损失计数。
- [ ] 14.16 加入损坏编码、重复 key 和错误链接的恢复测试；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：诊断带稳定分类且输入保持本地。
- [ ] 14.17 新增跨格式引用一致性的纵向用例；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：unit ID、node ID 与 source link 可互相追溯。
- [ ] 14.18 在 docs/research/spike-12-dataflow-roundtrip/findings/topic-14-closure.md 归纳该主题的 round-trip 保证和边界；验收：所有结论链接 fixture 且完整 suite 通过。
## 15. 并发编辑冲突处理

- [ ] 15.1 在 docs/research/spike-12-dataflow-roundtrip/topics/并发编辑冲突处理.md 建立“并发编辑冲突处理”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [ ] 15.2 为“并发编辑冲突处理”新增本地有效合成夹具 spikes/spike-12-dataflow-roundtrip/fixtures/并发编辑冲突处理-valid.json，并在 spikes/spike-12-dataflow-roundtrip/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-12-dataflow-roundtrip/fixtures/并发编辑冲突处理-valid.json 可解析。
- [ ] 15.3 在 spikes/spike-12-dataflow-roundtrip/tests/test_并发编辑冲突处理.py 写预期行为测试，并在 spikes/spike-12-dataflow-roundtrip/src/并发编辑冲突处理.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [ ] 15.4 实现 spikes/spike-12-dataflow-roundtrip/src/并发编辑冲突处理.py 中处理“并发编辑冲突处理”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [ ] 15.5 新增 spikes/spike-12-dataflow-roundtrip/fixtures/并发编辑冲突处理-invalid.json 表示“并发编辑冲突处理”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-12-dataflow-roundtrip/fixtures/并发编辑冲突处理-invalid.json 可解析且 README 指出无效字段。
- [ ] 15.6 为“并发编辑冲突处理”定义稳定诊断码和可定位消息，并补充到 test_并发编辑冲突处理.py；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 15.7 增加“并发编辑冲突处理”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 15.8 在 docs/research/spike-12-dataflow-roundtrip/comparisons/并发编辑冲突处理.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 15.9 在 spikes/spike-12-dataflow-roundtrip/benchmarks/bench_并发编辑冲突处理.py 建立可重复规模阶梯并记录“并发编辑冲突处理”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 15.10 在 docs/research/spike-12-dataflow-roundtrip/findings/并发编辑冲突处理.md 总结“并发编辑冲突处理”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

- [ ] 15.11 生成该主题的固定种子格式变体，覆盖缩进、顺序、CRLF 和 Unicode；验收：spikes/spike-12-dataflow-roundtrip/fixtures/mutations/topic-15.json 可重复生成。
- [ ] 15.12 组合该格式与注释/未知字段/多行字符串行为，新增 round-trip 测试；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：保留项和丢失项被精确断言。
- [ ] 15.13 加入多格式转换链 A→B→C→A 的边界案例；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：语义差异被归类而非静默丢弃。
- [ ] 15.14 在 docs/research/spike-12-dataflow-roundtrip/comparisons/topic-15-loss-matrix.md 比较格式转换损失；验收：每种格式有可执行 fixture 和明确损失栏。
- [ ] 15.15 在 spikes/spike-12-dataflow-roundtrip/benchmarks/topic-15-scale.py 测量 10、100、1000 个节点的往返过程；验收：报告行数和损失计数。
- [ ] 15.16 加入损坏编码、重复 key 和错误链接的恢复测试；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：诊断带稳定分类且输入保持本地。
- [ ] 15.17 新增跨格式引用一致性的纵向用例；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：unit ID、node ID 与 source link 可互相追溯。
- [ ] 15.18 在 docs/research/spike-12-dataflow-roundtrip/findings/topic-15-closure.md 归纳该主题的 round-trip 保证和边界；验收：所有结论链接 fixture 且完整 suite 通过。
## 16. 大文档解析规模

- [ ] 16.1 在 docs/research/spike-12-dataflow-roundtrip/topics/大文档解析规模.md 建立“大文档解析规模”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [ ] 16.2 为“大文档解析规模”新增本地有效合成夹具 spikes/spike-12-dataflow-roundtrip/fixtures/大文档解析规模-valid.json，并在 spikes/spike-12-dataflow-roundtrip/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-12-dataflow-roundtrip/fixtures/大文档解析规模-valid.json 可解析。
- [ ] 16.3 在 spikes/spike-12-dataflow-roundtrip/tests/test_大文档解析规模.py 写预期行为测试，并在 spikes/spike-12-dataflow-roundtrip/src/大文档解析规模.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [ ] 16.4 实现 spikes/spike-12-dataflow-roundtrip/src/大文档解析规模.py 中处理“大文档解析规模”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [ ] 16.5 新增 spikes/spike-12-dataflow-roundtrip/fixtures/大文档解析规模-invalid.json 表示“大文档解析规模”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-12-dataflow-roundtrip/fixtures/大文档解析规模-invalid.json 可解析且 README 指出无效字段。
- [ ] 16.6 为“大文档解析规模”定义稳定诊断码和可定位消息，并补充到 test_大文档解析规模.py；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 16.7 增加“大文档解析规模”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 16.8 在 docs/research/spike-12-dataflow-roundtrip/comparisons/大文档解析规模.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 16.9 在 spikes/spike-12-dataflow-roundtrip/benchmarks/bench_大文档解析规模.py 建立可重复规模阶梯并记录“大文档解析规模”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 16.10 在 docs/research/spike-12-dataflow-roundtrip/findings/大文档解析规模.md 总结“大文档解析规模”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

- [ ] 16.11 生成该主题的固定种子格式变体，覆盖缩进、顺序、CRLF 和 Unicode；验收：spikes/spike-12-dataflow-roundtrip/fixtures/mutations/topic-16.json 可重复生成。
- [ ] 16.12 组合该格式与注释/未知字段/多行字符串行为，新增 round-trip 测试；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：保留项和丢失项被精确断言。
- [ ] 16.13 加入多格式转换链 A→B→C→A 的边界案例；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：语义差异被归类而非静默丢弃。
- [ ] 16.14 在 docs/research/spike-12-dataflow-roundtrip/comparisons/topic-16-loss-matrix.md 比较格式转换损失；验收：每种格式有可执行 fixture 和明确损失栏。
- [ ] 16.15 在 spikes/spike-12-dataflow-roundtrip/benchmarks/topic-16-scale.py 测量 10、100、1000 个节点的往返过程；验收：报告行数和损失计数。
- [ ] 16.16 加入损坏编码、重复 key 和错误链接的恢复测试；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：诊断带稳定分类且输入保持本地。
- [ ] 16.17 新增跨格式引用一致性的纵向用例；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：unit ID、node ID 与 source link 可互相追溯。
- [ ] 16.18 在 docs/research/spike-12-dataflow-roundtrip/findings/topic-16-closure.md 归纳该主题的 round-trip 保证和边界；验收：所有结论链接 fixture 且完整 suite 通过。
## 17. 确定性序列化

- [ ] 17.1 在 docs/research/spike-12-dataflow-roundtrip/topics/确定性序列化.md 建立“确定性序列化”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [ ] 17.2 为“确定性序列化”新增本地有效合成夹具 spikes/spike-12-dataflow-roundtrip/fixtures/确定性序列化-valid.json，并在 spikes/spike-12-dataflow-roundtrip/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-12-dataflow-roundtrip/fixtures/确定性序列化-valid.json 可解析。
- [ ] 17.3 在 spikes/spike-12-dataflow-roundtrip/tests/test_确定性序列化.py 写预期行为测试，并在 spikes/spike-12-dataflow-roundtrip/src/确定性序列化.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [ ] 17.4 实现 spikes/spike-12-dataflow-roundtrip/src/确定性序列化.py 中处理“确定性序列化”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [ ] 17.5 新增 spikes/spike-12-dataflow-roundtrip/fixtures/确定性序列化-invalid.json 表示“确定性序列化”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-12-dataflow-roundtrip/fixtures/确定性序列化-invalid.json 可解析且 README 指出无效字段。
- [ ] 17.6 为“确定性序列化”定义稳定诊断码和可定位消息，并补充到 test_确定性序列化.py；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 17.7 增加“确定性序列化”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 17.8 在 docs/research/spike-12-dataflow-roundtrip/comparisons/确定性序列化.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 17.9 在 spikes/spike-12-dataflow-roundtrip/benchmarks/bench_确定性序列化.py 建立可重复规模阶梯并记录“确定性序列化”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 17.10 在 docs/research/spike-12-dataflow-roundtrip/findings/确定性序列化.md 总结“确定性序列化”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

- [ ] 17.11 生成该主题的固定种子格式变体，覆盖缩进、顺序、CRLF 和 Unicode；验收：spikes/spike-12-dataflow-roundtrip/fixtures/mutations/topic-17.json 可重复生成。
- [ ] 17.12 组合该格式与注释/未知字段/多行字符串行为，新增 round-trip 测试；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：保留项和丢失项被精确断言。
- [ ] 17.13 加入多格式转换链 A→B→C→A 的边界案例；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：语义差异被归类而非静默丢弃。
- [ ] 17.14 在 docs/research/spike-12-dataflow-roundtrip/comparisons/topic-17-loss-matrix.md 比较格式转换损失；验收：每种格式有可执行 fixture 和明确损失栏。
- [ ] 17.15 在 spikes/spike-12-dataflow-roundtrip/benchmarks/topic-17-scale.py 测量 10、100、1000 个节点的往返过程；验收：报告行数和损失计数。
- [ ] 17.16 加入损坏编码、重复 key 和错误链接的恢复测试；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：诊断带稳定分类且输入保持本地。
- [ ] 17.17 新增跨格式引用一致性的纵向用例；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：unit ID、node ID 与 source link 可互相追溯。
- [ ] 17.18 在 docs/research/spike-12-dataflow-roundtrip/findings/topic-17-closure.md 归纳该主题的 round-trip 保证和边界；验收：所有结论链接 fixture 且完整 suite 通过。
## 18. 多格式 round-trip 测试矩阵

- [ ] 18.1 在 docs/research/spike-12-dataflow-roundtrip/topics/多格式-round-trip-测试矩阵.md 建立“多格式 round-trip 测试矩阵”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [ ] 18.2 为“多格式 round-trip 测试矩阵”新增本地有效合成夹具 spikes/spike-12-dataflow-roundtrip/fixtures/多格式-round-trip-测试矩阵-valid.json，并在 spikes/spike-12-dataflow-roundtrip/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-12-dataflow-roundtrip/fixtures/多格式-round-trip-测试矩阵-valid.json 可解析。
- [ ] 18.3 在 spikes/spike-12-dataflow-roundtrip/tests/test_多格式_round_trip_测试矩阵.py 写预期行为测试，并在 spikes/spike-12-dataflow-roundtrip/src/多格式_round_trip_测试矩阵.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [ ] 18.4 实现 spikes/spike-12-dataflow-roundtrip/src/多格式_round_trip_测试矩阵.py 中处理“多格式 round-trip 测试矩阵”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [ ] 18.5 新增 spikes/spike-12-dataflow-roundtrip/fixtures/多格式-round-trip-测试矩阵-invalid.json 表示“多格式 round-trip 测试矩阵”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-12-dataflow-roundtrip/fixtures/多格式-round-trip-测试矩阵-invalid.json 可解析且 README 指出无效字段。
- [ ] 18.6 为“多格式 round-trip 测试矩阵”定义稳定诊断码和可定位消息，并补充到 test_多格式_round_trip_测试矩阵.py；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 18.7 增加“多格式 round-trip 测试矩阵”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 18.8 在 docs/research/spike-12-dataflow-roundtrip/comparisons/多格式-round-trip-测试矩阵.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 18.9 在 spikes/spike-12-dataflow-roundtrip/benchmarks/bench_多格式_round_trip_测试矩阵.py 建立可重复规模阶梯并记录“多格式 round-trip 测试矩阵”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 18.10 在 docs/research/spike-12-dataflow-roundtrip/findings/多格式-round-trip-测试矩阵.md 总结“多格式 round-trip 测试矩阵”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

- [ ] 18.11 生成该主题的固定种子格式变体，覆盖缩进、顺序、CRLF 和 Unicode；验收：spikes/spike-12-dataflow-roundtrip/fixtures/mutations/topic-18.json 可重复生成。
- [ ] 18.12 组合该格式与注释/未知字段/多行字符串行为，新增 round-trip 测试；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：保留项和丢失项被精确断言。
- [ ] 18.13 加入多格式转换链 A→B→C→A 的边界案例；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：语义差异被归类而非静默丢弃。
- [ ] 18.14 在 docs/research/spike-12-dataflow-roundtrip/comparisons/topic-18-loss-matrix.md 比较格式转换损失；验收：每种格式有可执行 fixture 和明确损失栏。
- [ ] 18.15 在 spikes/spike-12-dataflow-roundtrip/benchmarks/topic-18-scale.py 测量 10、100、1000 个节点的往返过程；验收：报告行数和损失计数。
- [ ] 18.16 加入损坏编码、重复 key 和错误链接的恢复测试；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：诊断带稳定分类且输入保持本地。
- [ ] 18.17 新增跨格式引用一致性的纵向用例；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：unit ID、node ID 与 source link 可互相追溯。
- [ ] 18.18 在 docs/research/spike-12-dataflow-roundtrip/findings/topic-18-closure.md 归纳该主题的 round-trip 保证和边界；验收：所有结论链接 fixture 且完整 suite 通过。
## 19. 格式导出损失清单

- [ ] 19.1 在 docs/research/spike-12-dataflow-roundtrip/topics/格式导出损失清单.md 建立“格式导出损失清单”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [ ] 19.2 为“格式导出损失清单”新增本地有效合成夹具 spikes/spike-12-dataflow-roundtrip/fixtures/格式导出损失清单-valid.json，并在 spikes/spike-12-dataflow-roundtrip/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-12-dataflow-roundtrip/fixtures/格式导出损失清单-valid.json 可解析。
- [ ] 19.3 在 spikes/spike-12-dataflow-roundtrip/tests/test_格式导出损失清单.py 写预期行为测试，并在 spikes/spike-12-dataflow-roundtrip/src/格式导出损失清单.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [ ] 19.4 实现 spikes/spike-12-dataflow-roundtrip/src/格式导出损失清单.py 中处理“格式导出损失清单”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [ ] 19.5 新增 spikes/spike-12-dataflow-roundtrip/fixtures/格式导出损失清单-invalid.json 表示“格式导出损失清单”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-12-dataflow-roundtrip/fixtures/格式导出损失清单-invalid.json 可解析且 README 指出无效字段。
- [ ] 19.6 为“格式导出损失清单”定义稳定诊断码和可定位消息，并补充到 test_格式导出损失清单.py；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 19.7 增加“格式导出损失清单”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 19.8 在 docs/research/spike-12-dataflow-roundtrip/comparisons/格式导出损失清单.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 19.9 在 spikes/spike-12-dataflow-roundtrip/benchmarks/bench_格式导出损失清单.py 建立可重复规模阶梯并记录“格式导出损失清单”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 19.10 在 docs/research/spike-12-dataflow-roundtrip/findings/格式导出损失清单.md 总结“格式导出损失清单”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

- [ ] 19.11 生成该主题的固定种子格式变体，覆盖缩进、顺序、CRLF 和 Unicode；验收：spikes/spike-12-dataflow-roundtrip/fixtures/mutations/topic-19.json 可重复生成。
- [ ] 19.12 组合该格式与注释/未知字段/多行字符串行为，新增 round-trip 测试；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：保留项和丢失项被精确断言。
- [ ] 19.13 加入多格式转换链 A→B→C→A 的边界案例；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：语义差异被归类而非静默丢弃。
- [ ] 19.14 在 docs/research/spike-12-dataflow-roundtrip/comparisons/topic-19-loss-matrix.md 比较格式转换损失；验收：每种格式有可执行 fixture 和明确损失栏。
- [ ] 19.15 在 spikes/spike-12-dataflow-roundtrip/benchmarks/topic-19-scale.py 测量 10、100、1000 个节点的往返过程；验收：报告行数和损失计数。
- [ ] 19.16 加入损坏编码、重复 key 和错误链接的恢复测试；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：诊断带稳定分类且输入保持本地。
- [ ] 19.17 新增跨格式引用一致性的纵向用例；运行 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v，验收：unit ID、node ID 与 source link 可互相追溯。
- [ ] 19.18 在 docs/research/spike-12-dataflow-roundtrip/findings/topic-19-closure.md 归纳该主题的 round-trip 保证和边界；验收：所有结论链接 fixture 且完整 suite 通过。
## Workflow follow-up

- Review the research and prototype outputs before archiving the change.
