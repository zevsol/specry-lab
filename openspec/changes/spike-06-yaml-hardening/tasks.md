# Tasks

## 1. 重复 mapping key 的拒绝与定位

- [x] 1.1 在 docs/research/spike-06-yaml-hardening/topics/重复-mapping-key-的拒绝与定位.md 建立“重复 mapping key 的拒绝与定位”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [x] 1.2 为“重复 mapping key 的拒绝与定位”新增本地有效合成夹具 spikes/spike-06-yaml-hardening/fixtures/重复-mapping-key-的拒绝与定位-valid.json，并在 spikes/spike-06-yaml-hardening/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-06-yaml-hardening/fixtures/重复-mapping-key-的拒绝与定位-valid.json 可解析。
- [x] 1.3 在 spikes/spike-06-yaml-hardening/tests/test_重复_mapping_key_的拒绝与定位.py 写预期行为测试，并在 spikes/spike-06-yaml-hardening/src/重复_mapping_key_的拒绝与定位.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [x] 1.4 实现 spikes/spike-06-yaml-hardening/src/重复_mapping_key_的拒绝与定位.py 中处理“重复 mapping key 的拒绝与定位”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [x] 1.5 新增 spikes/spike-06-yaml-hardening/fixtures/重复-mapping-key-的拒绝与定位-invalid.json 表示“重复 mapping key 的拒绝与定位”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-06-yaml-hardening/fixtures/重复-mapping-key-的拒绝与定位-invalid.json 可解析且 README 指出无效字段。
- [x] 1.6 为“重复 mapping key 的拒绝与定位”定义稳定诊断码和可定位消息，并补充到 test_重复_mapping_key_的拒绝与定位.py；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [x] 1.7 增加“重复 mapping key 的拒绝与定位”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [x] 1.8 在 docs/research/spike-06-yaml-hardening/comparisons/重复-mapping-key-的拒绝与定位.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [x] 1.9 在 spikes/spike-06-yaml-hardening/benchmarks/bench_重复_mapping_key_的拒绝与定位.py 建立可重复规模阶梯并记录“重复 mapping key 的拒绝与定位”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [x] 1.10 在 docs/research/spike-06-yaml-hardening/findings/重复-mapping-key-的拒绝与定位.md 总结“重复 mapping key 的拒绝与定位”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

- [x] 1.11 为该主题加入可复现的 mutation corpus，固定随机种子并写入 spikes/spike-06-yaml-hardening/fixtures/mutations/topic-01.json；验收：同一命令连续两次生成内容完全相同。
- [x] 1.12 把该主题结果与同 Spike 的相邻投影/引用行为组合，新增独立回归测试；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：输入输出关系和诊断顺序明确断言。
- [x] 1.13 生成重复 key、alias 深度、悬空引用和错误类型的边界组合；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：每个变体被拒绝且诊断有限、稳定。
- [x] 1.14 在 docs/research/spike-06-yaml-hardening/comparisons/topic-01-compatibility.md 比较旧 fixture 与新规范化行为；验收：每行可追溯到实际夹具和重放命令。
- [x] 1.15 在 spikes/spike-06-yaml-hardening/benchmarks/topic-01-scale.py 对 10、100、1000 条记录测量投影计数；验收：命令产出机器可读结果，不设无证据门槛。
- [x] 1.16 为该主题添加恶意/超限输入的安全回归测试；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：不执行外部操作、不泄漏输入片段且返回稳定诊断。
- [x] 1.17 新增覆盖加载、校验、投影三阶段的本地纵向场景；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：所有输出均可从一个合成输入重复生成。
- [x] 1.18 在 docs/research/spike-06-yaml-hardening/findings/topic-01-closure.md 汇总 18 项任务中该主题产物与未验证限制；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：引用路径存在且完整 spike suite 通过。
## 2. alias 深度与展开上限

- [x] 2.1 在 docs/research/spike-06-yaml-hardening/topics/alias-深度与展开上限.md 建立“alias 深度与展开上限”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [x] 2.2 为“alias 深度与展开上限”新增本地有效合成夹具 spikes/spike-06-yaml-hardening/fixtures/alias-深度与展开上限-valid.json，并在 spikes/spike-06-yaml-hardening/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-06-yaml-hardening/fixtures/alias-深度与展开上限-valid.json 可解析。
- [x] 2.3 在 spikes/spike-06-yaml-hardening/tests/test_alias_深度与展开上限.py 写预期行为测试，并在 spikes/spike-06-yaml-hardening/src/alias_深度与展开上限.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [x] 2.4 实现 spikes/spike-06-yaml-hardening/src/alias_深度与展开上限.py 中处理“alias 深度与展开上限”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [x] 2.5 新增 spikes/spike-06-yaml-hardening/fixtures/alias-深度与展开上限-invalid.json 表示“alias 深度与展开上限”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-06-yaml-hardening/fixtures/alias-深度与展开上限-invalid.json 可解析且 README 指出无效字段。
- [x] 2.6 为“alias 深度与展开上限”定义稳定诊断码和可定位消息，并补充到 test_alias_深度与展开上限.py；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [x] 2.7 增加“alias 深度与展开上限”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [x] 2.8 在 docs/research/spike-06-yaml-hardening/comparisons/alias-深度与展开上限.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [x] 2.9 在 spikes/spike-06-yaml-hardening/benchmarks/bench_alias_深度与展开上限.py 建立可重复规模阶梯并记录“alias 深度与展开上限”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [x] 2.10 在 docs/research/spike-06-yaml-hardening/findings/alias-深度与展开上限.md 总结“alias 深度与展开上限”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

- [x] 2.11 为该主题加入可复现的 mutation corpus，固定随机种子并写入 spikes/spike-06-yaml-hardening/fixtures/mutations/topic-02.json；验收：同一命令连续两次生成内容完全相同。
- [x] 2.12 把该主题结果与同 Spike 的相邻投影/引用行为组合，新增独立回归测试；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：输入输出关系和诊断顺序明确断言。
- [x] 2.13 生成重复 key、alias 深度、悬空引用和错误类型的边界组合；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：每个变体被拒绝且诊断有限、稳定。
- [x] 2.14 在 docs/research/spike-06-yaml-hardening/comparisons/topic-02-compatibility.md 比较旧 fixture 与新规范化行为；验收：每行可追溯到实际夹具和重放命令。
- [x] 2.15 在 spikes/spike-06-yaml-hardening/benchmarks/topic-02-scale.py 对 10、100、1000 条记录测量投影计数；验收：命令产出机器可读结果，不设无证据门槛。
- [x] 2.16 为该主题添加恶意/超限输入的安全回归测试；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：不执行外部操作、不泄漏输入片段且返回稳定诊断。
- [x] 2.17 新增覆盖加载、校验、投影三阶段的本地纵向场景；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：所有输出均可从一个合成输入重复生成。
- [ ] 2.18 在 docs/research/spike-06-yaml-hardening/findings/topic-02-closure.md 汇总 18 项任务中该主题产物与未验证限制；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：引用路径存在且完整 spike suite 通过。
## 3. 多文档分隔符语义

- [ ] 3.1 在 docs/research/spike-06-yaml-hardening/topics/多文档分隔符语义.md 建立“多文档分隔符语义”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [ ] 3.2 为“多文档分隔符语义”新增本地有效合成夹具 spikes/spike-06-yaml-hardening/fixtures/多文档分隔符语义-valid.json，并在 spikes/spike-06-yaml-hardening/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-06-yaml-hardening/fixtures/多文档分隔符语义-valid.json 可解析。
- [ ] 3.3 在 spikes/spike-06-yaml-hardening/tests/test_多文档分隔符语义.py 写预期行为测试，并在 spikes/spike-06-yaml-hardening/src/多文档分隔符语义.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [ ] 3.4 实现 spikes/spike-06-yaml-hardening/src/多文档分隔符语义.py 中处理“多文档分隔符语义”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [ ] 3.5 新增 spikes/spike-06-yaml-hardening/fixtures/多文档分隔符语义-invalid.json 表示“多文档分隔符语义”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-06-yaml-hardening/fixtures/多文档分隔符语义-invalid.json 可解析且 README 指出无效字段。
- [ ] 3.6 为“多文档分隔符语义”定义稳定诊断码和可定位消息，并补充到 test_多文档分隔符语义.py；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 3.7 增加“多文档分隔符语义”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 3.8 在 docs/research/spike-06-yaml-hardening/comparisons/多文档分隔符语义.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 3.9 在 spikes/spike-06-yaml-hardening/benchmarks/bench_多文档分隔符语义.py 建立可重复规模阶梯并记录“多文档分隔符语义”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 3.10 在 docs/research/spike-06-yaml-hardening/findings/多文档分隔符语义.md 总结“多文档分隔符语义”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

- [ ] 3.11 为该主题加入可复现的 mutation corpus，固定随机种子并写入 spikes/spike-06-yaml-hardening/fixtures/mutations/topic-03.json；验收：同一命令连续两次生成内容完全相同。
- [ ] 3.12 把该主题结果与同 Spike 的相邻投影/引用行为组合，新增独立回归测试；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：输入输出关系和诊断顺序明确断言。
- [ ] 3.13 生成重复 key、alias 深度、悬空引用和错误类型的边界组合；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：每个变体被拒绝且诊断有限、稳定。
- [ ] 3.14 在 docs/research/spike-06-yaml-hardening/comparisons/topic-03-compatibility.md 比较旧 fixture 与新规范化行为；验收：每行可追溯到实际夹具和重放命令。
- [ ] 3.15 在 spikes/spike-06-yaml-hardening/benchmarks/topic-03-scale.py 对 10、100、1000 条记录测量投影计数；验收：命令产出机器可读结果，不设无证据门槛。
- [ ] 3.16 为该主题添加恶意/超限输入的安全回归测试；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：不执行外部操作、不泄漏输入片段且返回稳定诊断。
- [ ] 3.17 新增覆盖加载、校验、投影三阶段的本地纵向场景；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：所有输出均可从一个合成输入重复生成。
- [ ] 3.18 在 docs/research/spike-06-yaml-hardening/findings/topic-03-closure.md 汇总 18 项任务中该主题产物与未验证限制；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：引用路径存在且完整 spike suite 通过。
## 4. UTF-8 与异常编码处理

- [ ] 4.1 在 docs/research/spike-06-yaml-hardening/topics/utf-8-与异常编码处理.md 建立“UTF-8 与异常编码处理”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [ ] 4.2 为“UTF-8 与异常编码处理”新增本地有效合成夹具 spikes/spike-06-yaml-hardening/fixtures/utf-8-与异常编码处理-valid.json，并在 spikes/spike-06-yaml-hardening/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-06-yaml-hardening/fixtures/utf-8-与异常编码处理-valid.json 可解析。
- [ ] 4.3 在 spikes/spike-06-yaml-hardening/tests/test_utf_8_与异常编码处理.py 写预期行为测试，并在 spikes/spike-06-yaml-hardening/src/utf_8_与异常编码处理.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [ ] 4.4 实现 spikes/spike-06-yaml-hardening/src/utf_8_与异常编码处理.py 中处理“UTF-8 与异常编码处理”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [ ] 4.5 新增 spikes/spike-06-yaml-hardening/fixtures/utf-8-与异常编码处理-invalid.json 表示“UTF-8 与异常编码处理”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-06-yaml-hardening/fixtures/utf-8-与异常编码处理-invalid.json 可解析且 README 指出无效字段。
- [ ] 4.6 为“UTF-8 与异常编码处理”定义稳定诊断码和可定位消息，并补充到 test_utf_8_与异常编码处理.py；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 4.7 增加“UTF-8 与异常编码处理”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 4.8 在 docs/research/spike-06-yaml-hardening/comparisons/utf-8-与异常编码处理.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 4.9 在 spikes/spike-06-yaml-hardening/benchmarks/bench_utf_8_与异常编码处理.py 建立可重复规模阶梯并记录“UTF-8 与异常编码处理”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 4.10 在 docs/research/spike-06-yaml-hardening/findings/utf-8-与异常编码处理.md 总结“UTF-8 与异常编码处理”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

- [ ] 4.11 为该主题加入可复现的 mutation corpus，固定随机种子并写入 spikes/spike-06-yaml-hardening/fixtures/mutations/topic-04.json；验收：同一命令连续两次生成内容完全相同。
- [ ] 4.12 把该主题结果与同 Spike 的相邻投影/引用行为组合，新增独立回归测试；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：输入输出关系和诊断顺序明确断言。
- [ ] 4.13 生成重复 key、alias 深度、悬空引用和错误类型的边界组合；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：每个变体被拒绝且诊断有限、稳定。
- [ ] 4.14 在 docs/research/spike-06-yaml-hardening/comparisons/topic-04-compatibility.md 比较旧 fixture 与新规范化行为；验收：每行可追溯到实际夹具和重放命令。
- [ ] 4.15 在 spikes/spike-06-yaml-hardening/benchmarks/topic-04-scale.py 对 10、100、1000 条记录测量投影计数；验收：命令产出机器可读结果，不设无证据门槛。
- [ ] 4.16 为该主题添加恶意/超限输入的安全回归测试；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：不执行外部操作、不泄漏输入片段且返回稳定诊断。
- [ ] 4.17 新增覆盖加载、校验、投影三阶段的本地纵向场景；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：所有输出均可从一个合成输入重复生成。
- [ ] 4.18 在 docs/research/spike-06-yaml-hardening/findings/topic-04-closure.md 汇总 18 项任务中该主题产物与未验证限制；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：引用路径存在且完整 spike suite 通过。
## 5. schema 版本及未知字段策略

- [ ] 5.1 在 docs/research/spike-06-yaml-hardening/topics/schema-版本及未知字段策略.md 建立“schema 版本及未知字段策略”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [ ] 5.2 为“schema 版本及未知字段策略”新增本地有效合成夹具 spikes/spike-06-yaml-hardening/fixtures/schema-版本及未知字段策略-valid.json，并在 spikes/spike-06-yaml-hardening/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-06-yaml-hardening/fixtures/schema-版本及未知字段策略-valid.json 可解析。
- [ ] 5.3 在 spikes/spike-06-yaml-hardening/tests/test_schema_版本及未知字段策略.py 写预期行为测试，并在 spikes/spike-06-yaml-hardening/src/schema_版本及未知字段策略.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [ ] 5.4 实现 spikes/spike-06-yaml-hardening/src/schema_版本及未知字段策略.py 中处理“schema 版本及未知字段策略”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [ ] 5.5 新增 spikes/spike-06-yaml-hardening/fixtures/schema-版本及未知字段策略-invalid.json 表示“schema 版本及未知字段策略”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-06-yaml-hardening/fixtures/schema-版本及未知字段策略-invalid.json 可解析且 README 指出无效字段。
- [ ] 5.6 为“schema 版本及未知字段策略”定义稳定诊断码和可定位消息，并补充到 test_schema_版本及未知字段策略.py；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 5.7 增加“schema 版本及未知字段策略”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 5.8 在 docs/research/spike-06-yaml-hardening/comparisons/schema-版本及未知字段策略.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 5.9 在 spikes/spike-06-yaml-hardening/benchmarks/bench_schema_版本及未知字段策略.py 建立可重复规模阶梯并记录“schema 版本及未知字段策略”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 5.10 在 docs/research/spike-06-yaml-hardening/findings/schema-版本及未知字段策略.md 总结“schema 版本及未知字段策略”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

- [ ] 5.11 为该主题加入可复现的 mutation corpus，固定随机种子并写入 spikes/spike-06-yaml-hardening/fixtures/mutations/topic-05.json；验收：同一命令连续两次生成内容完全相同。
- [ ] 5.12 把该主题结果与同 Spike 的相邻投影/引用行为组合，新增独立回归测试；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：输入输出关系和诊断顺序明确断言。
- [ ] 5.13 生成重复 key、alias 深度、悬空引用和错误类型的边界组合；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：每个变体被拒绝且诊断有限、稳定。
- [ ] 5.14 在 docs/research/spike-06-yaml-hardening/comparisons/topic-05-compatibility.md 比较旧 fixture 与新规范化行为；验收：每行可追溯到实际夹具和重放命令。
- [ ] 5.15 在 spikes/spike-06-yaml-hardening/benchmarks/topic-05-scale.py 对 10、100、1000 条记录测量投影计数；验收：命令产出机器可读结果，不设无证据门槛。
- [ ] 5.16 为该主题添加恶意/超限输入的安全回归测试；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：不执行外部操作、不泄漏输入片段且返回稳定诊断。
- [ ] 5.17 新增覆盖加载、校验、投影三阶段的本地纵向场景；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：所有输出均可从一个合成输入重复生成。
- [ ] 5.18 在 docs/research/spike-06-yaml-hardening/findings/topic-05-closure.md 汇总 18 项任务中该主题产物与未验证限制；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：引用路径存在且完整 spike suite 通过。
## 6. 标量、列表、映射的类型边界

- [ ] 6.1 在 docs/research/spike-06-yaml-hardening/topics/标量列表映射的类型边界.md 建立“标量、列表、映射的类型边界”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [ ] 6.2 为“标量、列表、映射的类型边界”新增本地有效合成夹具 spikes/spike-06-yaml-hardening/fixtures/标量列表映射的类型边界-valid.json，并在 spikes/spike-06-yaml-hardening/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-06-yaml-hardening/fixtures/标量列表映射的类型边界-valid.json 可解析。
- [ ] 6.3 在 spikes/spike-06-yaml-hardening/tests/test_标量列表映射的类型边界.py 写预期行为测试，并在 spikes/spike-06-yaml-hardening/src/标量列表映射的类型边界.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [ ] 6.4 实现 spikes/spike-06-yaml-hardening/src/标量列表映射的类型边界.py 中处理“标量、列表、映射的类型边界”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [ ] 6.5 新增 spikes/spike-06-yaml-hardening/fixtures/标量列表映射的类型边界-invalid.json 表示“标量、列表、映射的类型边界”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-06-yaml-hardening/fixtures/标量列表映射的类型边界-invalid.json 可解析且 README 指出无效字段。
- [ ] 6.6 为“标量、列表、映射的类型边界”定义稳定诊断码和可定位消息，并补充到 test_标量列表映射的类型边界.py；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 6.7 增加“标量、列表、映射的类型边界”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 6.8 在 docs/research/spike-06-yaml-hardening/comparisons/标量列表映射的类型边界.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 6.9 在 spikes/spike-06-yaml-hardening/benchmarks/bench_标量列表映射的类型边界.py 建立可重复规模阶梯并记录“标量、列表、映射的类型边界”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 6.10 在 docs/research/spike-06-yaml-hardening/findings/标量列表映射的类型边界.md 总结“标量、列表、映射的类型边界”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

- [ ] 6.11 为该主题加入可复现的 mutation corpus，固定随机种子并写入 spikes/spike-06-yaml-hardening/fixtures/mutations/topic-06.json；验收：同一命令连续两次生成内容完全相同。
- [ ] 6.12 把该主题结果与同 Spike 的相邻投影/引用行为组合，新增独立回归测试；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：输入输出关系和诊断顺序明确断言。
- [ ] 6.13 生成重复 key、alias 深度、悬空引用和错误类型的边界组合；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：每个变体被拒绝且诊断有限、稳定。
- [ ] 6.14 在 docs/research/spike-06-yaml-hardening/comparisons/topic-06-compatibility.md 比较旧 fixture 与新规范化行为；验收：每行可追溯到实际夹具和重放命令。
- [ ] 6.15 在 spikes/spike-06-yaml-hardening/benchmarks/topic-06-scale.py 对 10、100、1000 条记录测量投影计数；验收：命令产出机器可读结果，不设无证据门槛。
- [ ] 6.16 为该主题添加恶意/超限输入的安全回归测试；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：不执行外部操作、不泄漏输入片段且返回稳定诊断。
- [ ] 6.17 新增覆盖加载、校验、投影三阶段的本地纵向场景；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：所有输出均可从一个合成输入重复生成。
- [ ] 6.18 在 docs/research/spike-06-yaml-hardening/findings/topic-06-closure.md 汇总 18 项任务中该主题产物与未验证限制；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：引用路径存在且完整 spike suite 通过。
## 7. 重复 unit ID 与重名区分

- [ ] 7.1 在 docs/research/spike-06-yaml-hardening/topics/重复-unit-id-与重名区分.md 建立“重复 unit ID 与重名区分”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [ ] 7.2 为“重复 unit ID 与重名区分”新增本地有效合成夹具 spikes/spike-06-yaml-hardening/fixtures/重复-unit-id-与重名区分-valid.json，并在 spikes/spike-06-yaml-hardening/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-06-yaml-hardening/fixtures/重复-unit-id-与重名区分-valid.json 可解析。
- [ ] 7.3 在 spikes/spike-06-yaml-hardening/tests/test_重复_unit_id_与重名区分.py 写预期行为测试，并在 spikes/spike-06-yaml-hardening/src/重复_unit_id_与重名区分.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [ ] 7.4 实现 spikes/spike-06-yaml-hardening/src/重复_unit_id_与重名区分.py 中处理“重复 unit ID 与重名区分”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [ ] 7.5 新增 spikes/spike-06-yaml-hardening/fixtures/重复-unit-id-与重名区分-invalid.json 表示“重复 unit ID 与重名区分”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-06-yaml-hardening/fixtures/重复-unit-id-与重名区分-invalid.json 可解析且 README 指出无效字段。
- [ ] 7.6 为“重复 unit ID 与重名区分”定义稳定诊断码和可定位消息，并补充到 test_重复_unit_id_与重名区分.py；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 7.7 增加“重复 unit ID 与重名区分”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 7.8 在 docs/research/spike-06-yaml-hardening/comparisons/重复-unit-id-与重名区分.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 7.9 在 spikes/spike-06-yaml-hardening/benchmarks/bench_重复_unit_id_与重名区分.py 建立可重复规模阶梯并记录“重复 unit ID 与重名区分”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 7.10 在 docs/research/spike-06-yaml-hardening/findings/重复-unit-id-与重名区分.md 总结“重复 unit ID 与重名区分”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

- [ ] 7.11 为该主题加入可复现的 mutation corpus，固定随机种子并写入 spikes/spike-06-yaml-hardening/fixtures/mutations/topic-07.json；验收：同一命令连续两次生成内容完全相同。
- [ ] 7.12 把该主题结果与同 Spike 的相邻投影/引用行为组合，新增独立回归测试；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：输入输出关系和诊断顺序明确断言。
- [ ] 7.13 生成重复 key、alias 深度、悬空引用和错误类型的边界组合；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：每个变体被拒绝且诊断有限、稳定。
- [ ] 7.14 在 docs/research/spike-06-yaml-hardening/comparisons/topic-07-compatibility.md 比较旧 fixture 与新规范化行为；验收：每行可追溯到实际夹具和重放命令。
- [ ] 7.15 在 spikes/spike-06-yaml-hardening/benchmarks/topic-07-scale.py 对 10、100、1000 条记录测量投影计数；验收：命令产出机器可读结果，不设无证据门槛。
- [ ] 7.16 为该主题添加恶意/超限输入的安全回归测试；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：不执行外部操作、不泄漏输入片段且返回稳定诊断。
- [ ] 7.17 新增覆盖加载、校验、投影三阶段的本地纵向场景；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：所有输出均可从一个合成输入重复生成。
- [ ] 7.18 在 docs/research/spike-06-yaml-hardening/findings/topic-07-closure.md 汇总 18 项任务中该主题产物与未验证限制；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：引用路径存在且完整 spike suite 通过。
## 8. 前向引用和悬空引用

- [ ] 8.1 在 docs/research/spike-06-yaml-hardening/topics/前向引用和悬空引用.md 建立“前向引用和悬空引用”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [ ] 8.2 为“前向引用和悬空引用”新增本地有效合成夹具 spikes/spike-06-yaml-hardening/fixtures/前向引用和悬空引用-valid.json，并在 spikes/spike-06-yaml-hardening/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-06-yaml-hardening/fixtures/前向引用和悬空引用-valid.json 可解析。
- [ ] 8.3 在 spikes/spike-06-yaml-hardening/tests/test_前向引用和悬空引用.py 写预期行为测试，并在 spikes/spike-06-yaml-hardening/src/前向引用和悬空引用.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [ ] 8.4 实现 spikes/spike-06-yaml-hardening/src/前向引用和悬空引用.py 中处理“前向引用和悬空引用”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [ ] 8.5 新增 spikes/spike-06-yaml-hardening/fixtures/前向引用和悬空引用-invalid.json 表示“前向引用和悬空引用”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-06-yaml-hardening/fixtures/前向引用和悬空引用-invalid.json 可解析且 README 指出无效字段。
- [ ] 8.6 为“前向引用和悬空引用”定义稳定诊断码和可定位消息，并补充到 test_前向引用和悬空引用.py；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 8.7 增加“前向引用和悬空引用”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 8.8 在 docs/research/spike-06-yaml-hardening/comparisons/前向引用和悬空引用.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 8.9 在 spikes/spike-06-yaml-hardening/benchmarks/bench_前向引用和悬空引用.py 建立可重复规模阶梯并记录“前向引用和悬空引用”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 8.10 在 docs/research/spike-06-yaml-hardening/findings/前向引用和悬空引用.md 总结“前向引用和悬空引用”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

- [ ] 8.11 为该主题加入可复现的 mutation corpus，固定随机种子并写入 spikes/spike-06-yaml-hardening/fixtures/mutations/topic-08.json；验收：同一命令连续两次生成内容完全相同。
- [ ] 8.12 把该主题结果与同 Spike 的相邻投影/引用行为组合，新增独立回归测试；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：输入输出关系和诊断顺序明确断言。
- [ ] 8.13 生成重复 key、alias 深度、悬空引用和错误类型的边界组合；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：每个变体被拒绝且诊断有限、稳定。
- [ ] 8.14 在 docs/research/spike-06-yaml-hardening/comparisons/topic-08-compatibility.md 比较旧 fixture 与新规范化行为；验收：每行可追溯到实际夹具和重放命令。
- [ ] 8.15 在 spikes/spike-06-yaml-hardening/benchmarks/topic-08-scale.py 对 10、100、1000 条记录测量投影计数；验收：命令产出机器可读结果，不设无证据门槛。
- [ ] 8.16 为该主题添加恶意/超限输入的安全回归测试；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：不执行外部操作、不泄漏输入片段且返回稳定诊断。
- [ ] 8.17 新增覆盖加载、校验、投影三阶段的本地纵向场景；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：所有输出均可从一个合成输入重复生成。
- [ ] 8.18 在 docs/research/spike-06-yaml-hardening/findings/topic-08-closure.md 汇总 18 项任务中该主题产物与未验证限制；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：引用路径存在且完整 spike suite 通过。
## 9. 嵌套 unit ID 与路径解析

- [ ] 9.1 在 docs/research/spike-06-yaml-hardening/topics/嵌套-unit-id-与路径解析.md 建立“嵌套 unit ID 与路径解析”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [ ] 9.2 为“嵌套 unit ID 与路径解析”新增本地有效合成夹具 spikes/spike-06-yaml-hardening/fixtures/嵌套-unit-id-与路径解析-valid.json，并在 spikes/spike-06-yaml-hardening/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-06-yaml-hardening/fixtures/嵌套-unit-id-与路径解析-valid.json 可解析。
- [ ] 9.3 在 spikes/spike-06-yaml-hardening/tests/test_嵌套_unit_id_与路径解析.py 写预期行为测试，并在 spikes/spike-06-yaml-hardening/src/嵌套_unit_id_与路径解析.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [ ] 9.4 实现 spikes/spike-06-yaml-hardening/src/嵌套_unit_id_与路径解析.py 中处理“嵌套 unit ID 与路径解析”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [ ] 9.5 新增 spikes/spike-06-yaml-hardening/fixtures/嵌套-unit-id-与路径解析-invalid.json 表示“嵌套 unit ID 与路径解析”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-06-yaml-hardening/fixtures/嵌套-unit-id-与路径解析-invalid.json 可解析且 README 指出无效字段。
- [ ] 9.6 为“嵌套 unit ID 与路径解析”定义稳定诊断码和可定位消息，并补充到 test_嵌套_unit_id_与路径解析.py；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 9.7 增加“嵌套 unit ID 与路径解析”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 9.8 在 docs/research/spike-06-yaml-hardening/comparisons/嵌套-unit-id-与路径解析.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 9.9 在 spikes/spike-06-yaml-hardening/benchmarks/bench_嵌套_unit_id_与路径解析.py 建立可重复规模阶梯并记录“嵌套 unit ID 与路径解析”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 9.10 在 docs/research/spike-06-yaml-hardening/findings/嵌套-unit-id-与路径解析.md 总结“嵌套 unit ID 与路径解析”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

- [ ] 9.11 为该主题加入可复现的 mutation corpus，固定随机种子并写入 spikes/spike-06-yaml-hardening/fixtures/mutations/topic-09.json；验收：同一命令连续两次生成内容完全相同。
- [ ] 9.12 把该主题结果与同 Spike 的相邻投影/引用行为组合，新增独立回归测试；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：输入输出关系和诊断顺序明确断言。
- [ ] 9.13 生成重复 key、alias 深度、悬空引用和错误类型的边界组合；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：每个变体被拒绝且诊断有限、稳定。
- [ ] 9.14 在 docs/research/spike-06-yaml-hardening/comparisons/topic-09-compatibility.md 比较旧 fixture 与新规范化行为；验收：每行可追溯到实际夹具和重放命令。
- [ ] 9.15 在 spikes/spike-06-yaml-hardening/benchmarks/topic-09-scale.py 对 10、100、1000 条记录测量投影计数；验收：命令产出机器可读结果，不设无证据门槛。
- [ ] 9.16 为该主题添加恶意/超限输入的安全回归测试；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：不执行外部操作、不泄漏输入片段且返回稳定诊断。
- [ ] 9.17 新增覆盖加载、校验、投影三阶段的本地纵向场景；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：所有输出均可从一个合成输入重复生成。
- [ ] 9.18 在 docs/research/spike-06-yaml-hardening/findings/topic-09-closure.md 汇总 18 项任务中该主题产物与未验证限制；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：引用路径存在且完整 spike suite 通过。
## 10. 投影输出顺序确定性

- [ ] 10.1 在 docs/research/spike-06-yaml-hardening/topics/投影输出顺序确定性.md 建立“投影输出顺序确定性”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [ ] 10.2 为“投影输出顺序确定性”新增本地有效合成夹具 spikes/spike-06-yaml-hardening/fixtures/投影输出顺序确定性-valid.json，并在 spikes/spike-06-yaml-hardening/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-06-yaml-hardening/fixtures/投影输出顺序确定性-valid.json 可解析。
- [ ] 10.3 在 spikes/spike-06-yaml-hardening/tests/test_投影输出顺序确定性.py 写预期行为测试，并在 spikes/spike-06-yaml-hardening/src/投影输出顺序确定性.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [ ] 10.4 实现 spikes/spike-06-yaml-hardening/src/投影输出顺序确定性.py 中处理“投影输出顺序确定性”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [ ] 10.5 新增 spikes/spike-06-yaml-hardening/fixtures/投影输出顺序确定性-invalid.json 表示“投影输出顺序确定性”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-06-yaml-hardening/fixtures/投影输出顺序确定性-invalid.json 可解析且 README 指出无效字段。
- [ ] 10.6 为“投影输出顺序确定性”定义稳定诊断码和可定位消息，并补充到 test_投影输出顺序确定性.py；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 10.7 增加“投影输出顺序确定性”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 10.8 在 docs/research/spike-06-yaml-hardening/comparisons/投影输出顺序确定性.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 10.9 在 spikes/spike-06-yaml-hardening/benchmarks/bench_投影输出顺序确定性.py 建立可重复规模阶梯并记录“投影输出顺序确定性”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 10.10 在 docs/research/spike-06-yaml-hardening/findings/投影输出顺序确定性.md 总结“投影输出顺序确定性”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

- [ ] 10.11 为该主题加入可复现的 mutation corpus，固定随机种子并写入 spikes/spike-06-yaml-hardening/fixtures/mutations/topic-10.json；验收：同一命令连续两次生成内容完全相同。
- [ ] 10.12 把该主题结果与同 Spike 的相邻投影/引用行为组合，新增独立回归测试；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：输入输出关系和诊断顺序明确断言。
- [ ] 10.13 生成重复 key、alias 深度、悬空引用和错误类型的边界组合；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：每个变体被拒绝且诊断有限、稳定。
- [ ] 10.14 在 docs/research/spike-06-yaml-hardening/comparisons/topic-10-compatibility.md 比较旧 fixture 与新规范化行为；验收：每行可追溯到实际夹具和重放命令。
- [ ] 10.15 在 spikes/spike-06-yaml-hardening/benchmarks/topic-10-scale.py 对 10、100、1000 条记录测量投影计数；验收：命令产出机器可读结果，不设无证据门槛。
- [ ] 10.16 为该主题添加恶意/超限输入的安全回归测试；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：不执行外部操作、不泄漏输入片段且返回稳定诊断。
- [ ] 10.17 新增覆盖加载、校验、投影三阶段的本地纵向场景；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：所有输出均可从一个合成输入重复生成。
- [ ] 10.18 在 docs/research/spike-06-yaml-hardening/findings/topic-10-closure.md 汇总 18 项任务中该主题产物与未验证限制；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：引用路径存在且完整 spike suite 通过。
## 11. 直接与下游影响闭包

- [ ] 11.1 在 docs/research/spike-06-yaml-hardening/topics/直接与下游影响闭包.md 建立“直接与下游影响闭包”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [ ] 11.2 为“直接与下游影响闭包”新增本地有效合成夹具 spikes/spike-06-yaml-hardening/fixtures/直接与下游影响闭包-valid.json，并在 spikes/spike-06-yaml-hardening/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-06-yaml-hardening/fixtures/直接与下游影响闭包-valid.json 可解析。
- [ ] 11.3 在 spikes/spike-06-yaml-hardening/tests/test_直接与下游影响闭包.py 写预期行为测试，并在 spikes/spike-06-yaml-hardening/src/直接与下游影响闭包.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [ ] 11.4 实现 spikes/spike-06-yaml-hardening/src/直接与下游影响闭包.py 中处理“直接与下游影响闭包”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [ ] 11.5 新增 spikes/spike-06-yaml-hardening/fixtures/直接与下游影响闭包-invalid.json 表示“直接与下游影响闭包”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-06-yaml-hardening/fixtures/直接与下游影响闭包-invalid.json 可解析且 README 指出无效字段。
- [ ] 11.6 为“直接与下游影响闭包”定义稳定诊断码和可定位消息，并补充到 test_直接与下游影响闭包.py；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 11.7 增加“直接与下游影响闭包”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 11.8 在 docs/research/spike-06-yaml-hardening/comparisons/直接与下游影响闭包.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 11.9 在 spikes/spike-06-yaml-hardening/benchmarks/bench_直接与下游影响闭包.py 建立可重复规模阶梯并记录“直接与下游影响闭包”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 11.10 在 docs/research/spike-06-yaml-hardening/findings/直接与下游影响闭包.md 总结“直接与下游影响闭包”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

- [ ] 11.11 为该主题加入可复现的 mutation corpus，固定随机种子并写入 spikes/spike-06-yaml-hardening/fixtures/mutations/topic-11.json；验收：同一命令连续两次生成内容完全相同。
- [ ] 11.12 把该主题结果与同 Spike 的相邻投影/引用行为组合，新增独立回归测试；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：输入输出关系和诊断顺序明确断言。
- [ ] 11.13 生成重复 key、alias 深度、悬空引用和错误类型的边界组合；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：每个变体被拒绝且诊断有限、稳定。
- [ ] 11.14 在 docs/research/spike-06-yaml-hardening/comparisons/topic-11-compatibility.md 比较旧 fixture 与新规范化行为；验收：每行可追溯到实际夹具和重放命令。
- [ ] 11.15 在 spikes/spike-06-yaml-hardening/benchmarks/topic-11-scale.py 对 10、100、1000 条记录测量投影计数；验收：命令产出机器可读结果，不设无证据门槛。
- [ ] 11.16 为该主题添加恶意/超限输入的安全回归测试；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：不执行外部操作、不泄漏输入片段且返回稳定诊断。
- [ ] 11.17 新增覆盖加载、校验、投影三阶段的本地纵向场景；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：所有输出均可从一个合成输入重复生成。
- [ ] 11.18 在 docs/research/spike-06-yaml-hardening/findings/topic-11-closure.md 汇总 18 项任务中该主题产物与未验证限制；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：引用路径存在且完整 spike suite 通过。
## 12. 数据关系环路检测

- [ ] 12.1 在 docs/research/spike-06-yaml-hardening/topics/数据关系环路检测.md 建立“数据关系环路检测”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [ ] 12.2 为“数据关系环路检测”新增本地有效合成夹具 spikes/spike-06-yaml-hardening/fixtures/数据关系环路检测-valid.json，并在 spikes/spike-06-yaml-hardening/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-06-yaml-hardening/fixtures/数据关系环路检测-valid.json 可解析。
- [ ] 12.3 在 spikes/spike-06-yaml-hardening/tests/test_数据关系环路检测.py 写预期行为测试，并在 spikes/spike-06-yaml-hardening/src/数据关系环路检测.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [ ] 12.4 实现 spikes/spike-06-yaml-hardening/src/数据关系环路检测.py 中处理“数据关系环路检测”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [ ] 12.5 新增 spikes/spike-06-yaml-hardening/fixtures/数据关系环路检测-invalid.json 表示“数据关系环路检测”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-06-yaml-hardening/fixtures/数据关系环路检测-invalid.json 可解析且 README 指出无效字段。
- [ ] 12.6 为“数据关系环路检测”定义稳定诊断码和可定位消息，并补充到 test_数据关系环路检测.py；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 12.7 增加“数据关系环路检测”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 12.8 在 docs/research/spike-06-yaml-hardening/comparisons/数据关系环路检测.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 12.9 在 spikes/spike-06-yaml-hardening/benchmarks/bench_数据关系环路检测.py 建立可重复规模阶梯并记录“数据关系环路检测”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 12.10 在 docs/research/spike-06-yaml-hardening/findings/数据关系环路检测.md 总结“数据关系环路检测”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

- [ ] 12.11 为该主题加入可复现的 mutation corpus，固定随机种子并写入 spikes/spike-06-yaml-hardening/fixtures/mutations/topic-12.json；验收：同一命令连续两次生成内容完全相同。
- [ ] 12.12 把该主题结果与同 Spike 的相邻投影/引用行为组合，新增独立回归测试；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：输入输出关系和诊断顺序明确断言。
- [ ] 12.13 生成重复 key、alias 深度、悬空引用和错误类型的边界组合；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：每个变体被拒绝且诊断有限、稳定。
- [ ] 12.14 在 docs/research/spike-06-yaml-hardening/comparisons/topic-12-compatibility.md 比较旧 fixture 与新规范化行为；验收：每行可追溯到实际夹具和重放命令。
- [ ] 12.15 在 spikes/spike-06-yaml-hardening/benchmarks/topic-12-scale.py 对 10、100、1000 条记录测量投影计数；验收：命令产出机器可读结果，不设无证据门槛。
- [ ] 12.16 为该主题添加恶意/超限输入的安全回归测试；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：不执行外部操作、不泄漏输入片段且返回稳定诊断。
- [ ] 12.17 新增覆盖加载、校验、投影三阶段的本地纵向场景；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：所有输出均可从一个合成输入重复生成。
- [ ] 12.18 在 docs/research/spike-06-yaml-hardening/findings/topic-12-closure.md 汇总 18 项任务中该主题产物与未验证限制；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：引用路径存在且完整 spike suite 通过。
## 13. 切片行数阈值边界

- [ ] 13.1 在 docs/research/spike-06-yaml-hardening/topics/切片行数阈值边界.md 建立“切片行数阈值边界”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [ ] 13.2 为“切片行数阈值边界”新增本地有效合成夹具 spikes/spike-06-yaml-hardening/fixtures/切片行数阈值边界-valid.json，并在 spikes/spike-06-yaml-hardening/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-06-yaml-hardening/fixtures/切片行数阈值边界-valid.json 可解析。
- [ ] 13.3 在 spikes/spike-06-yaml-hardening/tests/test_切片行数阈值边界.py 写预期行为测试，并在 spikes/spike-06-yaml-hardening/src/切片行数阈值边界.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [ ] 13.4 实现 spikes/spike-06-yaml-hardening/src/切片行数阈值边界.py 中处理“切片行数阈值边界”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [ ] 13.5 新增 spikes/spike-06-yaml-hardening/fixtures/切片行数阈值边界-invalid.json 表示“切片行数阈值边界”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-06-yaml-hardening/fixtures/切片行数阈值边界-invalid.json 可解析且 README 指出无效字段。
- [ ] 13.6 为“切片行数阈值边界”定义稳定诊断码和可定位消息，并补充到 test_切片行数阈值边界.py；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 13.7 增加“切片行数阈值边界”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 13.8 在 docs/research/spike-06-yaml-hardening/comparisons/切片行数阈值边界.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 13.9 在 spikes/spike-06-yaml-hardening/benchmarks/bench_切片行数阈值边界.py 建立可重复规模阶梯并记录“切片行数阈值边界”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 13.10 在 docs/research/spike-06-yaml-hardening/findings/切片行数阈值边界.md 总结“切片行数阈值边界”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

- [ ] 13.11 为该主题加入可复现的 mutation corpus，固定随机种子并写入 spikes/spike-06-yaml-hardening/fixtures/mutations/topic-13.json；验收：同一命令连续两次生成内容完全相同。
- [ ] 13.12 把该主题结果与同 Spike 的相邻投影/引用行为组合，新增独立回归测试；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：输入输出关系和诊断顺序明确断言。
- [ ] 13.13 生成重复 key、alias 深度、悬空引用和错误类型的边界组合；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：每个变体被拒绝且诊断有限、稳定。
- [ ] 13.14 在 docs/research/spike-06-yaml-hardening/comparisons/topic-13-compatibility.md 比较旧 fixture 与新规范化行为；验收：每行可追溯到实际夹具和重放命令。
- [ ] 13.15 在 spikes/spike-06-yaml-hardening/benchmarks/topic-13-scale.py 对 10、100、1000 条记录测量投影计数；验收：命令产出机器可读结果，不设无证据门槛。
- [ ] 13.16 为该主题添加恶意/超限输入的安全回归测试；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：不执行外部操作、不泄漏输入片段且返回稳定诊断。
- [ ] 13.17 新增覆盖加载、校验、投影三阶段的本地纵向场景；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：所有输出均可从一个合成输入重复生成。
- [ ] 13.18 在 docs/research/spike-06-yaml-hardening/findings/topic-13-closure.md 汇总 18 项任务中该主题产物与未验证限制；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：引用路径存在且完整 spike suite 通过。
## 14. 源文件行列诊断定位

- [ ] 14.1 在 docs/research/spike-06-yaml-hardening/topics/源文件行列诊断定位.md 建立“源文件行列诊断定位”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [ ] 14.2 为“源文件行列诊断定位”新增本地有效合成夹具 spikes/spike-06-yaml-hardening/fixtures/源文件行列诊断定位-valid.json，并在 spikes/spike-06-yaml-hardening/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-06-yaml-hardening/fixtures/源文件行列诊断定位-valid.json 可解析。
- [ ] 14.3 在 spikes/spike-06-yaml-hardening/tests/test_源文件行列诊断定位.py 写预期行为测试，并在 spikes/spike-06-yaml-hardening/src/源文件行列诊断定位.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [ ] 14.4 实现 spikes/spike-06-yaml-hardening/src/源文件行列诊断定位.py 中处理“源文件行列诊断定位”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [ ] 14.5 新增 spikes/spike-06-yaml-hardening/fixtures/源文件行列诊断定位-invalid.json 表示“源文件行列诊断定位”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-06-yaml-hardening/fixtures/源文件行列诊断定位-invalid.json 可解析且 README 指出无效字段。
- [ ] 14.6 为“源文件行列诊断定位”定义稳定诊断码和可定位消息，并补充到 test_源文件行列诊断定位.py；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 14.7 增加“源文件行列诊断定位”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 14.8 在 docs/research/spike-06-yaml-hardening/comparisons/源文件行列诊断定位.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 14.9 在 spikes/spike-06-yaml-hardening/benchmarks/bench_源文件行列诊断定位.py 建立可重复规模阶梯并记录“源文件行列诊断定位”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 14.10 在 docs/research/spike-06-yaml-hardening/findings/源文件行列诊断定位.md 总结“源文件行列诊断定位”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

- [ ] 14.11 为该主题加入可复现的 mutation corpus，固定随机种子并写入 spikes/spike-06-yaml-hardening/fixtures/mutations/topic-14.json；验收：同一命令连续两次生成内容完全相同。
- [ ] 14.12 把该主题结果与同 Spike 的相邻投影/引用行为组合，新增独立回归测试；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：输入输出关系和诊断顺序明确断言。
- [ ] 14.13 生成重复 key、alias 深度、悬空引用和错误类型的边界组合；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：每个变体被拒绝且诊断有限、稳定。
- [ ] 14.14 在 docs/research/spike-06-yaml-hardening/comparisons/topic-14-compatibility.md 比较旧 fixture 与新规范化行为；验收：每行可追溯到实际夹具和重放命令。
- [ ] 14.15 在 spikes/spike-06-yaml-hardening/benchmarks/topic-14-scale.py 对 10、100、1000 条记录测量投影计数；验收：命令产出机器可读结果，不设无证据门槛。
- [ ] 14.16 为该主题添加恶意/超限输入的安全回归测试；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：不执行外部操作、不泄漏输入片段且返回稳定诊断。
- [ ] 14.17 新增覆盖加载、校验、投影三阶段的本地纵向场景；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：所有输出均可从一个合成输入重复生成。
- [ ] 14.18 在 docs/research/spike-06-yaml-hardening/findings/topic-14-closure.md 汇总 18 项任务中该主题产物与未验证限制；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：引用路径存在且完整 spike suite 通过。
## 15. 多错误收集与局部恢复

- [ ] 15.1 在 docs/research/spike-06-yaml-hardening/topics/多错误收集与局部恢复.md 建立“多错误收集与局部恢复”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [ ] 15.2 为“多错误收集与局部恢复”新增本地有效合成夹具 spikes/spike-06-yaml-hardening/fixtures/多错误收集与局部恢复-valid.json，并在 spikes/spike-06-yaml-hardening/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-06-yaml-hardening/fixtures/多错误收集与局部恢复-valid.json 可解析。
- [ ] 15.3 在 spikes/spike-06-yaml-hardening/tests/test_多错误收集与局部恢复.py 写预期行为测试，并在 spikes/spike-06-yaml-hardening/src/多错误收集与局部恢复.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [ ] 15.4 实现 spikes/spike-06-yaml-hardening/src/多错误收集与局部恢复.py 中处理“多错误收集与局部恢复”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [ ] 15.5 新增 spikes/spike-06-yaml-hardening/fixtures/多错误收集与局部恢复-invalid.json 表示“多错误收集与局部恢复”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-06-yaml-hardening/fixtures/多错误收集与局部恢复-invalid.json 可解析且 README 指出无效字段。
- [ ] 15.6 为“多错误收集与局部恢复”定义稳定诊断码和可定位消息，并补充到 test_多错误收集与局部恢复.py；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 15.7 增加“多错误收集与局部恢复”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 15.8 在 docs/research/spike-06-yaml-hardening/comparisons/多错误收集与局部恢复.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 15.9 在 spikes/spike-06-yaml-hardening/benchmarks/bench_多错误收集与局部恢复.py 建立可重复规模阶梯并记录“多错误收集与局部恢复”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 15.10 在 docs/research/spike-06-yaml-hardening/findings/多错误收集与局部恢复.md 总结“多错误收集与局部恢复”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

- [ ] 15.11 为该主题加入可复现的 mutation corpus，固定随机种子并写入 spikes/spike-06-yaml-hardening/fixtures/mutations/topic-15.json；验收：同一命令连续两次生成内容完全相同。
- [ ] 15.12 把该主题结果与同 Spike 的相邻投影/引用行为组合，新增独立回归测试；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：输入输出关系和诊断顺序明确断言。
- [ ] 15.13 生成重复 key、alias 深度、悬空引用和错误类型的边界组合；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：每个变体被拒绝且诊断有限、稳定。
- [ ] 15.14 在 docs/research/spike-06-yaml-hardening/comparisons/topic-15-compatibility.md 比较旧 fixture 与新规范化行为；验收：每行可追溯到实际夹具和重放命令。
- [ ] 15.15 在 spikes/spike-06-yaml-hardening/benchmarks/topic-15-scale.py 对 10、100、1000 条记录测量投影计数；验收：命令产出机器可读结果，不设无证据门槛。
- [ ] 15.16 为该主题添加恶意/超限输入的安全回归测试；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：不执行外部操作、不泄漏输入片段且返回稳定诊断。
- [ ] 15.17 新增覆盖加载、校验、投影三阶段的本地纵向场景；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：所有输出均可从一个合成输入重复生成。
- [ ] 15.18 在 docs/research/spike-06-yaml-hardening/findings/topic-15-closure.md 汇总 18 项任务中该主题产物与未验证限制；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：引用路径存在且完整 spike suite 通过。
## 16. 特殊标量的安全序列化

- [ ] 16.1 在 docs/research/spike-06-yaml-hardening/topics/特殊标量的安全序列化.md 建立“特殊标量的安全序列化”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [ ] 16.2 为“特殊标量的安全序列化”新增本地有效合成夹具 spikes/spike-06-yaml-hardening/fixtures/特殊标量的安全序列化-valid.json，并在 spikes/spike-06-yaml-hardening/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-06-yaml-hardening/fixtures/特殊标量的安全序列化-valid.json 可解析。
- [ ] 16.3 在 spikes/spike-06-yaml-hardening/tests/test_特殊标量的安全序列化.py 写预期行为测试，并在 spikes/spike-06-yaml-hardening/src/特殊标量的安全序列化.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [ ] 16.4 实现 spikes/spike-06-yaml-hardening/src/特殊标量的安全序列化.py 中处理“特殊标量的安全序列化”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [ ] 16.5 新增 spikes/spike-06-yaml-hardening/fixtures/特殊标量的安全序列化-invalid.json 表示“特殊标量的安全序列化”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-06-yaml-hardening/fixtures/特殊标量的安全序列化-invalid.json 可解析且 README 指出无效字段。
- [ ] 16.6 为“特殊标量的安全序列化”定义稳定诊断码和可定位消息，并补充到 test_特殊标量的安全序列化.py；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 16.7 增加“特殊标量的安全序列化”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 16.8 在 docs/research/spike-06-yaml-hardening/comparisons/特殊标量的安全序列化.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 16.9 在 spikes/spike-06-yaml-hardening/benchmarks/bench_特殊标量的安全序列化.py 建立可重复规模阶梯并记录“特殊标量的安全序列化”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 16.10 在 docs/research/spike-06-yaml-hardening/findings/特殊标量的安全序列化.md 总结“特殊标量的安全序列化”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

- [ ] 16.11 为该主题加入可复现的 mutation corpus，固定随机种子并写入 spikes/spike-06-yaml-hardening/fixtures/mutations/topic-16.json；验收：同一命令连续两次生成内容完全相同。
- [ ] 16.12 把该主题结果与同 Spike 的相邻投影/引用行为组合，新增独立回归测试；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：输入输出关系和诊断顺序明确断言。
- [ ] 16.13 生成重复 key、alias 深度、悬空引用和错误类型的边界组合；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：每个变体被拒绝且诊断有限、稳定。
- [ ] 16.14 在 docs/research/spike-06-yaml-hardening/comparisons/topic-16-compatibility.md 比较旧 fixture 与新规范化行为；验收：每行可追溯到实际夹具和重放命令。
- [ ] 16.15 在 spikes/spike-06-yaml-hardening/benchmarks/topic-16-scale.py 对 10、100、1000 条记录测量投影计数；验收：命令产出机器可读结果，不设无证据门槛。
- [ ] 16.16 为该主题添加恶意/超限输入的安全回归测试；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：不执行外部操作、不泄漏输入片段且返回稳定诊断。
- [ ] 16.17 新增覆盖加载、校验、投影三阶段的本地纵向场景；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：所有输出均可从一个合成输入重复生成。
- [ ] 16.18 在 docs/research/spike-06-yaml-hardening/findings/topic-16-closure.md 汇总 18 项任务中该主题产物与未验证限制；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：引用路径存在且完整 spike suite 通过。
## 17. 导入导出 round-trip 不变量

- [ ] 17.1 在 docs/research/spike-06-yaml-hardening/topics/导入导出-round-trip-不变量.md 建立“导入导出 round-trip 不变量”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [ ] 17.2 为“导入导出 round-trip 不变量”新增本地有效合成夹具 spikes/spike-06-yaml-hardening/fixtures/导入导出-round-trip-不变量-valid.json，并在 spikes/spike-06-yaml-hardening/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-06-yaml-hardening/fixtures/导入导出-round-trip-不变量-valid.json 可解析。
- [ ] 17.3 在 spikes/spike-06-yaml-hardening/tests/test_导入导出_round_trip_不变量.py 写预期行为测试，并在 spikes/spike-06-yaml-hardening/src/导入导出_round_trip_不变量.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [ ] 17.4 实现 spikes/spike-06-yaml-hardening/src/导入导出_round_trip_不变量.py 中处理“导入导出 round-trip 不变量”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [ ] 17.5 新增 spikes/spike-06-yaml-hardening/fixtures/导入导出-round-trip-不变量-invalid.json 表示“导入导出 round-trip 不变量”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-06-yaml-hardening/fixtures/导入导出-round-trip-不变量-invalid.json 可解析且 README 指出无效字段。
- [ ] 17.6 为“导入导出 round-trip 不变量”定义稳定诊断码和可定位消息，并补充到 test_导入导出_round_trip_不变量.py；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 17.7 增加“导入导出 round-trip 不变量”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 17.8 在 docs/research/spike-06-yaml-hardening/comparisons/导入导出-round-trip-不变量.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 17.9 在 spikes/spike-06-yaml-hardening/benchmarks/bench_导入导出_round_trip_不变量.py 建立可重复规模阶梯并记录“导入导出 round-trip 不变量”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 17.10 在 docs/research/spike-06-yaml-hardening/findings/导入导出-round-trip-不变量.md 总结“导入导出 round-trip 不变量”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

- [ ] 17.11 为该主题加入可复现的 mutation corpus，固定随机种子并写入 spikes/spike-06-yaml-hardening/fixtures/mutations/topic-17.json；验收：同一命令连续两次生成内容完全相同。
- [ ] 17.12 把该主题结果与同 Spike 的相邻投影/引用行为组合，新增独立回归测试；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：输入输出关系和诊断顺序明确断言。
- [ ] 17.13 生成重复 key、alias 深度、悬空引用和错误类型的边界组合；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：每个变体被拒绝且诊断有限、稳定。
- [ ] 17.14 在 docs/research/spike-06-yaml-hardening/comparisons/topic-17-compatibility.md 比较旧 fixture 与新规范化行为；验收：每行可追溯到实际夹具和重放命令。
- [ ] 17.15 在 spikes/spike-06-yaml-hardening/benchmarks/topic-17-scale.py 对 10、100、1000 条记录测量投影计数；验收：命令产出机器可读结果，不设无证据门槛。
- [ ] 17.16 为该主题添加恶意/超限输入的安全回归测试；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：不执行外部操作、不泄漏输入片段且返回稳定诊断。
- [ ] 17.17 新增覆盖加载、校验、投影三阶段的本地纵向场景；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：所有输出均可从一个合成输入重复生成。
- [ ] 17.18 在 docs/research/spike-06-yaml-hardening/findings/topic-17-closure.md 汇总 18 项任务中该主题产物与未验证限制；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：引用路径存在且完整 spike suite 通过。
## 18. 合成大型图的运行规模

- [ ] 18.1 在 docs/research/spike-06-yaml-hardening/topics/合成大型图的运行规模.md 建立“合成大型图的运行规模”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [ ] 18.2 为“合成大型图的运行规模”新增本地有效合成夹具 spikes/spike-06-yaml-hardening/fixtures/合成大型图的运行规模-valid.json，并在 spikes/spike-06-yaml-hardening/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-06-yaml-hardening/fixtures/合成大型图的运行规模-valid.json 可解析。
- [ ] 18.3 在 spikes/spike-06-yaml-hardening/tests/test_合成大型图的运行规模.py 写预期行为测试，并在 spikes/spike-06-yaml-hardening/src/合成大型图的运行规模.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [ ] 18.4 实现 spikes/spike-06-yaml-hardening/src/合成大型图的运行规模.py 中处理“合成大型图的运行规模”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [ ] 18.5 新增 spikes/spike-06-yaml-hardening/fixtures/合成大型图的运行规模-invalid.json 表示“合成大型图的运行规模”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-06-yaml-hardening/fixtures/合成大型图的运行规模-invalid.json 可解析且 README 指出无效字段。
- [ ] 18.6 为“合成大型图的运行规模”定义稳定诊断码和可定位消息，并补充到 test_合成大型图的运行规模.py；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 18.7 增加“合成大型图的运行规模”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 18.8 在 docs/research/spike-06-yaml-hardening/comparisons/合成大型图的运行规模.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 18.9 在 spikes/spike-06-yaml-hardening/benchmarks/bench_合成大型图的运行规模.py 建立可重复规模阶梯并记录“合成大型图的运行规模”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 18.10 在 docs/research/spike-06-yaml-hardening/findings/合成大型图的运行规模.md 总结“合成大型图的运行规模”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

- [ ] 18.11 为该主题加入可复现的 mutation corpus，固定随机种子并写入 spikes/spike-06-yaml-hardening/fixtures/mutations/topic-18.json；验收：同一命令连续两次生成内容完全相同。
- [ ] 18.12 把该主题结果与同 Spike 的相邻投影/引用行为组合，新增独立回归测试；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：输入输出关系和诊断顺序明确断言。
- [ ] 18.13 生成重复 key、alias 深度、悬空引用和错误类型的边界组合；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：每个变体被拒绝且诊断有限、稳定。
- [ ] 18.14 在 docs/research/spike-06-yaml-hardening/comparisons/topic-18-compatibility.md 比较旧 fixture 与新规范化行为；验收：每行可追溯到实际夹具和重放命令。
- [ ] 18.15 在 spikes/spike-06-yaml-hardening/benchmarks/topic-18-scale.py 对 10、100、1000 条记录测量投影计数；验收：命令产出机器可读结果，不设无证据门槛。
- [ ] 18.16 为该主题添加恶意/超限输入的安全回归测试；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：不执行外部操作、不泄漏输入片段且返回稳定诊断。
- [ ] 18.17 新增覆盖加载、校验、投影三阶段的本地纵向场景；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：所有输出均可从一个合成输入重复生成。
- [ ] 18.18 在 docs/research/spike-06-yaml-hardening/findings/topic-18-closure.md 汇总 18 项任务中该主题产物与未验证限制；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：引用路径存在且完整 spike suite 通过。
## 19. 既有 SPIKE-01 夹具的迁移兼容性

- [ ] 19.1 在 docs/research/spike-06-yaml-hardening/topics/既有-spike-01-夹具的迁移兼容性.md 建立“既有 SPIKE-01 夹具的迁移兼容性”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [ ] 19.2 为“既有 SPIKE-01 夹具的迁移兼容性”新增本地有效合成夹具 spikes/spike-06-yaml-hardening/fixtures/既有-spike-01-夹具的迁移兼容性-valid.json，并在 spikes/spike-06-yaml-hardening/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-06-yaml-hardening/fixtures/既有-spike-01-夹具的迁移兼容性-valid.json 可解析。
- [ ] 19.3 在 spikes/spike-06-yaml-hardening/tests/test_既有_spike_01_夹具的迁移兼容性.py 写预期行为测试，并在 spikes/spike-06-yaml-hardening/src/既有_spike_01_夹具的迁移兼容性.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [ ] 19.4 实现 spikes/spike-06-yaml-hardening/src/既有_spike_01_夹具的迁移兼容性.py 中处理“既有 SPIKE-01 夹具的迁移兼容性”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [ ] 19.5 新增 spikes/spike-06-yaml-hardening/fixtures/既有-spike-01-夹具的迁移兼容性-invalid.json 表示“既有 SPIKE-01 夹具的迁移兼容性”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-06-yaml-hardening/fixtures/既有-spike-01-夹具的迁移兼容性-invalid.json 可解析且 README 指出无效字段。
- [ ] 19.6 为“既有 SPIKE-01 夹具的迁移兼容性”定义稳定诊断码和可定位消息，并补充到 test_既有_spike_01_夹具的迁移兼容性.py；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 19.7 增加“既有 SPIKE-01 夹具的迁移兼容性”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 19.8 在 docs/research/spike-06-yaml-hardening/comparisons/既有-spike-01-夹具的迁移兼容性.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 19.9 在 spikes/spike-06-yaml-hardening/benchmarks/bench_既有_spike_01_夹具的迁移兼容性.py 建立可重复规模阶梯并记录“既有 SPIKE-01 夹具的迁移兼容性”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 19.10 在 docs/research/spike-06-yaml-hardening/findings/既有-spike-01-夹具的迁移兼容性.md 总结“既有 SPIKE-01 夹具的迁移兼容性”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

- [ ] 19.11 为该主题加入可复现的 mutation corpus，固定随机种子并写入 spikes/spike-06-yaml-hardening/fixtures/mutations/topic-19.json；验收：同一命令连续两次生成内容完全相同。
- [ ] 19.12 把该主题结果与同 Spike 的相邻投影/引用行为组合，新增独立回归测试；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：输入输出关系和诊断顺序明确断言。
- [ ] 19.13 生成重复 key、alias 深度、悬空引用和错误类型的边界组合；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：每个变体被拒绝且诊断有限、稳定。
- [ ] 19.14 在 docs/research/spike-06-yaml-hardening/comparisons/topic-19-compatibility.md 比较旧 fixture 与新规范化行为；验收：每行可追溯到实际夹具和重放命令。
- [ ] 19.15 在 spikes/spike-06-yaml-hardening/benchmarks/topic-19-scale.py 对 10、100、1000 条记录测量投影计数；验收：命令产出机器可读结果，不设无证据门槛。
- [ ] 19.16 为该主题添加恶意/超限输入的安全回归测试；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：不执行外部操作、不泄漏输入片段且返回稳定诊断。
- [ ] 19.17 新增覆盖加载、校验、投影三阶段的本地纵向场景；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：所有输出均可从一个合成输入重复生成。
- [ ] 19.18 在 docs/research/spike-06-yaml-hardening/findings/topic-19-closure.md 汇总 18 项任务中该主题产物与未验证限制；运行 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v，验收：引用路径存在且完整 spike suite 通过。
## Workflow follow-up

- Review the research and prototype outputs before archiving the change.
