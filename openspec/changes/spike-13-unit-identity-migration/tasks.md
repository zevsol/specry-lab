# Tasks

## 1. 稳定 ID 不变量

- [x] 1.1 在 docs/research/spike-13-unit-identity-migration/topics/稳定-id-不变量.md 建立“稳定 ID 不变量”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [x] 1.2 为“稳定 ID 不变量”新增本地有效合成夹具 spikes/spike-13-unit-identity-migration/fixtures/稳定-id-不变量-valid.json，并在 spikes/spike-13-unit-identity-migration/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-13-unit-identity-migration/fixtures/稳定-id-不变量-valid.json 可解析。
- [x] 1.3 在 spikes/spike-13-unit-identity-migration/tests/test_稳定_id_不变量.py 写预期行为测试，并在 spikes/spike-13-unit-identity-migration/src/稳定_id_不变量.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [x] 1.4 实现 spikes/spike-13-unit-identity-migration/src/稳定_id_不变量.py 中处理“稳定 ID 不变量”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [x] 1.5 新增 spikes/spike-13-unit-identity-migration/fixtures/稳定-id-不变量-invalid.json 表示“稳定 ID 不变量”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-13-unit-identity-migration/fixtures/稳定-id-不变量-invalid.json 可解析且 README 指出无效字段。
- [x] 1.6 为“稳定 ID 不变量”定义稳定诊断码和可定位消息，并补充到 test_稳定_id_不变量.py；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [x] 1.7 增加“稳定 ID 不变量”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [x] 1.8 在 docs/research/spike-13-unit-identity-migration/comparisons/稳定-id-不变量.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [x] 1.9 在 spikes/spike-13-unit-identity-migration/benchmarks/bench_稳定_id_不变量.py 建立可重复规模阶梯并记录“稳定 ID 不变量”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [x] 1.10 在 docs/research/spike-13-unit-identity-migration/findings/稳定-id-不变量.md 总结“稳定 ID 不变量”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

- [x] 1.11 为该身份场景生成固定种子的 rename/move/import 操作序列；验收：spikes/spike-13-unit-identity-migration/fixtures/mutations/topic-01.json 重复生成完全一致。
- [x] 1.12 组合该主题与 alias/reference 更新，新增身份连续性测试；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：重命名后引用目标仍唯一。
- [x] 1.13 加入 merge collision、tombstone restore 和历史 alias 冲突边界；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：冲突结果与设计表一致。
- [x] 1.14 在 docs/research/spike-13-unit-identity-migration/comparisons/topic-01-identity-matrix.md 比较 ID、路径和 alias 策略；验收：每项取舍有合成用例支持。
- [x] 1.15 在 spikes/spike-13-unit-identity-migration/benchmarks/topic-01-scale.py 对 10、100、1000 个 unit 测查找和迁移；验收：输出机器可读计数。
- [!] 1.16 加入 Unicode、NFC/NFD 和大小写折叠组合安全测试；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：不同平台碰撞结果明确且可重复。 <!-- FAILED: inspect the matching Actions run -->
- [x] 1.17 新增导入、迁移、引用更新、撤销的端到端 sequence；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：undo 后身份与引用回到预期状态。
- [ ] 1.18 在 docs/research/spike-13-unit-identity-migration/findings/topic-01-closure.md 汇总身份稳定性证据与迁移限制；验收：fixture 可定位且全套测试通过。
## 2. 相同 display name 的区分

- [ ] 2.1 在 docs/research/spike-13-unit-identity-migration/topics/相同-display-name-的区分.md 建立“相同 display name 的区分”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [ ] 2.2 为“相同 display name 的区分”新增本地有效合成夹具 spikes/spike-13-unit-identity-migration/fixtures/相同-display-name-的区分-valid.json，并在 spikes/spike-13-unit-identity-migration/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-13-unit-identity-migration/fixtures/相同-display-name-的区分-valid.json 可解析。
- [ ] 2.3 在 spikes/spike-13-unit-identity-migration/tests/test_相同_display_name_的区分.py 写预期行为测试，并在 spikes/spike-13-unit-identity-migration/src/相同_display_name_的区分.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [ ] 2.4 实现 spikes/spike-13-unit-identity-migration/src/相同_display_name_的区分.py 中处理“相同 display name 的区分”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [ ] 2.5 新增 spikes/spike-13-unit-identity-migration/fixtures/相同-display-name-的区分-invalid.json 表示“相同 display name 的区分”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-13-unit-identity-migration/fixtures/相同-display-name-的区分-invalid.json 可解析且 README 指出无效字段。
- [ ] 2.6 为“相同 display name 的区分”定义稳定诊断码和可定位消息，并补充到 test_相同_display_name_的区分.py；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 2.7 增加“相同 display name 的区分”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 2.8 在 docs/research/spike-13-unit-identity-migration/comparisons/相同-display-name-的区分.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 2.9 在 spikes/spike-13-unit-identity-migration/benchmarks/bench_相同_display_name_的区分.py 建立可重复规模阶梯并记录“相同 display name 的区分”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 2.10 在 docs/research/spike-13-unit-identity-migration/findings/相同-display-name-的区分.md 总结“相同 display name 的区分”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

- [ ] 2.11 为该身份场景生成固定种子的 rename/move/import 操作序列；验收：spikes/spike-13-unit-identity-migration/fixtures/mutations/topic-02.json 重复生成完全一致。
- [ ] 2.12 组合该主题与 alias/reference 更新，新增身份连续性测试；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：重命名后引用目标仍唯一。
- [ ] 2.13 加入 merge collision、tombstone restore 和历史 alias 冲突边界；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：冲突结果与设计表一致。
- [ ] 2.14 在 docs/research/spike-13-unit-identity-migration/comparisons/topic-02-identity-matrix.md 比较 ID、路径和 alias 策略；验收：每项取舍有合成用例支持。
- [ ] 2.15 在 spikes/spike-13-unit-identity-migration/benchmarks/topic-02-scale.py 对 10、100、1000 个 unit 测查找和迁移；验收：输出机器可读计数。
- [ ] 2.16 加入 Unicode、NFC/NFD 和大小写折叠组合安全测试；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：不同平台碰撞结果明确且可重复。
- [ ] 2.17 新增导入、迁移、引用更新、撤销的端到端 sequence；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：undo 后身份与引用回到预期状态。
- [ ] 2.18 在 docs/research/spike-13-unit-identity-migration/findings/topic-02-closure.md 汇总身份稳定性证据与迁移限制；验收：fixture 可定位且全套测试通过。
## 3. 源文件路径移动

- [ ] 3.1 在 docs/research/spike-13-unit-identity-migration/topics/源文件路径移动.md 建立“源文件路径移动”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [ ] 3.2 为“源文件路径移动”新增本地有效合成夹具 spikes/spike-13-unit-identity-migration/fixtures/源文件路径移动-valid.json，并在 spikes/spike-13-unit-identity-migration/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-13-unit-identity-migration/fixtures/源文件路径移动-valid.json 可解析。
- [ ] 3.3 在 spikes/spike-13-unit-identity-migration/tests/test_源文件路径移动.py 写预期行为测试，并在 spikes/spike-13-unit-identity-migration/src/源文件路径移动.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [ ] 3.4 实现 spikes/spike-13-unit-identity-migration/src/源文件路径移动.py 中处理“源文件路径移动”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [ ] 3.5 新增 spikes/spike-13-unit-identity-migration/fixtures/源文件路径移动-invalid.json 表示“源文件路径移动”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-13-unit-identity-migration/fixtures/源文件路径移动-invalid.json 可解析且 README 指出无效字段。
- [ ] 3.6 为“源文件路径移动”定义稳定诊断码和可定位消息，并补充到 test_源文件路径移动.py；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 3.7 增加“源文件路径移动”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 3.8 在 docs/research/spike-13-unit-identity-migration/comparisons/源文件路径移动.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 3.9 在 spikes/spike-13-unit-identity-migration/benchmarks/bench_源文件路径移动.py 建立可重复规模阶梯并记录“源文件路径移动”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 3.10 在 docs/research/spike-13-unit-identity-migration/findings/源文件路径移动.md 总结“源文件路径移动”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

- [ ] 3.11 为该身份场景生成固定种子的 rename/move/import 操作序列；验收：spikes/spike-13-unit-identity-migration/fixtures/mutations/topic-03.json 重复生成完全一致。
- [ ] 3.12 组合该主题与 alias/reference 更新，新增身份连续性测试；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：重命名后引用目标仍唯一。
- [ ] 3.13 加入 merge collision、tombstone restore 和历史 alias 冲突边界；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：冲突结果与设计表一致。
- [ ] 3.14 在 docs/research/spike-13-unit-identity-migration/comparisons/topic-03-identity-matrix.md 比较 ID、路径和 alias 策略；验收：每项取舍有合成用例支持。
- [ ] 3.15 在 spikes/spike-13-unit-identity-migration/benchmarks/topic-03-scale.py 对 10、100、1000 个 unit 测查找和迁移；验收：输出机器可读计数。
- [ ] 3.16 加入 Unicode、NFC/NFD 和大小写折叠组合安全测试；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：不同平台碰撞结果明确且可重复。
- [ ] 3.17 新增导入、迁移、引用更新、撤销的端到端 sequence；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：undo 后身份与引用回到预期状态。
- [ ] 3.18 在 docs/research/spike-13-unit-identity-migration/findings/topic-03-closure.md 汇总身份稳定性证据与迁移限制；验收：fixture 可定位且全套测试通过。
## 4. 重命名识别规则

- [ ] 4.1 在 docs/research/spike-13-unit-identity-migration/topics/重命名识别规则.md 建立“重命名识别规则”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [ ] 4.2 为“重命名识别规则”新增本地有效合成夹具 spikes/spike-13-unit-identity-migration/fixtures/重命名识别规则-valid.json，并在 spikes/spike-13-unit-identity-migration/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-13-unit-identity-migration/fixtures/重命名识别规则-valid.json 可解析。
- [ ] 4.3 在 spikes/spike-13-unit-identity-migration/tests/test_重命名识别规则.py 写预期行为测试，并在 spikes/spike-13-unit-identity-migration/src/重命名识别规则.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [ ] 4.4 实现 spikes/spike-13-unit-identity-migration/src/重命名识别规则.py 中处理“重命名识别规则”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [ ] 4.5 新增 spikes/spike-13-unit-identity-migration/fixtures/重命名识别规则-invalid.json 表示“重命名识别规则”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-13-unit-identity-migration/fixtures/重命名识别规则-invalid.json 可解析且 README 指出无效字段。
- [ ] 4.6 为“重命名识别规则”定义稳定诊断码和可定位消息，并补充到 test_重命名识别规则.py；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 4.7 增加“重命名识别规则”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 4.8 在 docs/research/spike-13-unit-identity-migration/comparisons/重命名识别规则.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 4.9 在 spikes/spike-13-unit-identity-migration/benchmarks/bench_重命名识别规则.py 建立可重复规模阶梯并记录“重命名识别规则”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 4.10 在 docs/research/spike-13-unit-identity-migration/findings/重命名识别规则.md 总结“重命名识别规则”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

- [ ] 4.11 为该身份场景生成固定种子的 rename/move/import 操作序列；验收：spikes/spike-13-unit-identity-migration/fixtures/mutations/topic-04.json 重复生成完全一致。
- [ ] 4.12 组合该主题与 alias/reference 更新，新增身份连续性测试；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：重命名后引用目标仍唯一。
- [ ] 4.13 加入 merge collision、tombstone restore 和历史 alias 冲突边界；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：冲突结果与设计表一致。
- [ ] 4.14 在 docs/research/spike-13-unit-identity-migration/comparisons/topic-04-identity-matrix.md 比较 ID、路径和 alias 策略；验收：每项取舍有合成用例支持。
- [ ] 4.15 在 spikes/spike-13-unit-identity-migration/benchmarks/topic-04-scale.py 对 10、100、1000 个 unit 测查找和迁移；验收：输出机器可读计数。
- [ ] 4.16 加入 Unicode、NFC/NFD 和大小写折叠组合安全测试；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：不同平台碰撞结果明确且可重复。
- [ ] 4.17 新增导入、迁移、引用更新、撤销的端到端 sequence；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：undo 后身份与引用回到预期状态。
- [ ] 4.18 在 docs/research/spike-13-unit-identity-migration/findings/topic-04-closure.md 汇总身份稳定性证据与迁移限制；验收：fixture 可定位且全套测试通过。
## 5. 重命名后的引用更新

- [ ] 5.1 在 docs/research/spike-13-unit-identity-migration/topics/重命名后的引用更新.md 建立“重命名后的引用更新”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [ ] 5.2 为“重命名后的引用更新”新增本地有效合成夹具 spikes/spike-13-unit-identity-migration/fixtures/重命名后的引用更新-valid.json，并在 spikes/spike-13-unit-identity-migration/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-13-unit-identity-migration/fixtures/重命名后的引用更新-valid.json 可解析。
- [ ] 5.3 在 spikes/spike-13-unit-identity-migration/tests/test_重命名后的引用更新.py 写预期行为测试，并在 spikes/spike-13-unit-identity-migration/src/重命名后的引用更新.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [ ] 5.4 实现 spikes/spike-13-unit-identity-migration/src/重命名后的引用更新.py 中处理“重命名后的引用更新”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [ ] 5.5 新增 spikes/spike-13-unit-identity-migration/fixtures/重命名后的引用更新-invalid.json 表示“重命名后的引用更新”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-13-unit-identity-migration/fixtures/重命名后的引用更新-invalid.json 可解析且 README 指出无效字段。
- [ ] 5.6 为“重命名后的引用更新”定义稳定诊断码和可定位消息，并补充到 test_重命名后的引用更新.py；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 5.7 增加“重命名后的引用更新”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 5.8 在 docs/research/spike-13-unit-identity-migration/comparisons/重命名后的引用更新.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 5.9 在 spikes/spike-13-unit-identity-migration/benchmarks/bench_重命名后的引用更新.py 建立可重复规模阶梯并记录“重命名后的引用更新”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 5.10 在 docs/research/spike-13-unit-identity-migration/findings/重命名后的引用更新.md 总结“重命名后的引用更新”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

- [ ] 5.11 为该身份场景生成固定种子的 rename/move/import 操作序列；验收：spikes/spike-13-unit-identity-migration/fixtures/mutations/topic-05.json 重复生成完全一致。
- [ ] 5.12 组合该主题与 alias/reference 更新，新增身份连续性测试；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：重命名后引用目标仍唯一。
- [ ] 5.13 加入 merge collision、tombstone restore 和历史 alias 冲突边界；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：冲突结果与设计表一致。
- [ ] 5.14 在 docs/research/spike-13-unit-identity-migration/comparisons/topic-05-identity-matrix.md 比较 ID、路径和 alias 策略；验收：每项取舍有合成用例支持。
- [ ] 5.15 在 spikes/spike-13-unit-identity-migration/benchmarks/topic-05-scale.py 对 10、100、1000 个 unit 测查找和迁移；验收：输出机器可读计数。
- [ ] 5.16 加入 Unicode、NFC/NFD 和大小写折叠组合安全测试；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：不同平台碰撞结果明确且可重复。
- [ ] 5.17 新增导入、迁移、引用更新、撤销的端到端 sequence；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：undo 后身份与引用回到预期状态。
- [ ] 5.18 在 docs/research/spike-13-unit-identity-migration/findings/topic-05-closure.md 汇总身份稳定性证据与迁移限制；验收：fixture 可定位且全套测试通过。
## 6. 跨项目导入 ID 冲突

- [ ] 6.1 在 docs/research/spike-13-unit-identity-migration/topics/跨项目导入-id-冲突.md 建立“跨项目导入 ID 冲突”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [ ] 6.2 为“跨项目导入 ID 冲突”新增本地有效合成夹具 spikes/spike-13-unit-identity-migration/fixtures/跨项目导入-id-冲突-valid.json，并在 spikes/spike-13-unit-identity-migration/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-13-unit-identity-migration/fixtures/跨项目导入-id-冲突-valid.json 可解析。
- [ ] 6.3 在 spikes/spike-13-unit-identity-migration/tests/test_跨项目导入_id_冲突.py 写预期行为测试，并在 spikes/spike-13-unit-identity-migration/src/跨项目导入_id_冲突.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [ ] 6.4 实现 spikes/spike-13-unit-identity-migration/src/跨项目导入_id_冲突.py 中处理“跨项目导入 ID 冲突”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [ ] 6.5 新增 spikes/spike-13-unit-identity-migration/fixtures/跨项目导入-id-冲突-invalid.json 表示“跨项目导入 ID 冲突”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-13-unit-identity-migration/fixtures/跨项目导入-id-冲突-invalid.json 可解析且 README 指出无效字段。
- [ ] 6.6 为“跨项目导入 ID 冲突”定义稳定诊断码和可定位消息，并补充到 test_跨项目导入_id_冲突.py；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 6.7 增加“跨项目导入 ID 冲突”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 6.8 在 docs/research/spike-13-unit-identity-migration/comparisons/跨项目导入-id-冲突.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 6.9 在 spikes/spike-13-unit-identity-migration/benchmarks/bench_跨项目导入_id_冲突.py 建立可重复规模阶梯并记录“跨项目导入 ID 冲突”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 6.10 在 docs/research/spike-13-unit-identity-migration/findings/跨项目导入-id-冲突.md 总结“跨项目导入 ID 冲突”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

- [ ] 6.11 为该身份场景生成固定种子的 rename/move/import 操作序列；验收：spikes/spike-13-unit-identity-migration/fixtures/mutations/topic-06.json 重复生成完全一致。
- [ ] 6.12 组合该主题与 alias/reference 更新，新增身份连续性测试；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：重命名后引用目标仍唯一。
- [ ] 6.13 加入 merge collision、tombstone restore 和历史 alias 冲突边界；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：冲突结果与设计表一致。
- [ ] 6.14 在 docs/research/spike-13-unit-identity-migration/comparisons/topic-06-identity-matrix.md 比较 ID、路径和 alias 策略；验收：每项取舍有合成用例支持。
- [ ] 6.15 在 spikes/spike-13-unit-identity-migration/benchmarks/topic-06-scale.py 对 10、100、1000 个 unit 测查找和迁移；验收：输出机器可读计数。
- [ ] 6.16 加入 Unicode、NFC/NFD 和大小写折叠组合安全测试；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：不同平台碰撞结果明确且可重复。
- [ ] 6.17 新增导入、迁移、引用更新、撤销的端到端 sequence；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：undo 后身份与引用回到预期状态。
- [ ] 6.18 在 docs/research/spike-13-unit-identity-migration/findings/topic-06-closure.md 汇总身份稳定性证据与迁移限制；验收：fixture 可定位且全套测试通过。
## 7. Unicode 名称与 slug 生成

- [ ] 7.1 在 docs/research/spike-13-unit-identity-migration/topics/unicode-名称与-slug-生成.md 建立“Unicode 名称与 slug 生成”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [ ] 7.2 为“Unicode 名称与 slug 生成”新增本地有效合成夹具 spikes/spike-13-unit-identity-migration/fixtures/unicode-名称与-slug-生成-valid.json，并在 spikes/spike-13-unit-identity-migration/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-13-unit-identity-migration/fixtures/unicode-名称与-slug-生成-valid.json 可解析。
- [ ] 7.3 在 spikes/spike-13-unit-identity-migration/tests/test_unicode_名称与_slug_生成.py 写预期行为测试，并在 spikes/spike-13-unit-identity-migration/src/unicode_名称与_slug_生成.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [ ] 7.4 实现 spikes/spike-13-unit-identity-migration/src/unicode_名称与_slug_生成.py 中处理“Unicode 名称与 slug 生成”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [ ] 7.5 新增 spikes/spike-13-unit-identity-migration/fixtures/unicode-名称与-slug-生成-invalid.json 表示“Unicode 名称与 slug 生成”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-13-unit-identity-migration/fixtures/unicode-名称与-slug-生成-invalid.json 可解析且 README 指出无效字段。
- [ ] 7.6 为“Unicode 名称与 slug 生成”定义稳定诊断码和可定位消息，并补充到 test_unicode_名称与_slug_生成.py；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 7.7 增加“Unicode 名称与 slug 生成”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 7.8 在 docs/research/spike-13-unit-identity-migration/comparisons/unicode-名称与-slug-生成.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 7.9 在 spikes/spike-13-unit-identity-migration/benchmarks/bench_unicode_名称与_slug_生成.py 建立可重复规模阶梯并记录“Unicode 名称与 slug 生成”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 7.10 在 docs/research/spike-13-unit-identity-migration/findings/unicode-名称与-slug-生成.md 总结“Unicode 名称与 slug 生成”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

- [ ] 7.11 为该身份场景生成固定种子的 rename/move/import 操作序列；验收：spikes/spike-13-unit-identity-migration/fixtures/mutations/topic-07.json 重复生成完全一致。
- [ ] 7.12 组合该主题与 alias/reference 更新，新增身份连续性测试；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：重命名后引用目标仍唯一。
- [ ] 7.13 加入 merge collision、tombstone restore 和历史 alias 冲突边界；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：冲突结果与设计表一致。
- [ ] 7.14 在 docs/research/spike-13-unit-identity-migration/comparisons/topic-07-identity-matrix.md 比较 ID、路径和 alias 策略；验收：每项取舍有合成用例支持。
- [ ] 7.15 在 spikes/spike-13-unit-identity-migration/benchmarks/topic-07-scale.py 对 10、100、1000 个 unit 测查找和迁移；验收：输出机器可读计数。
- [ ] 7.16 加入 Unicode、NFC/NFD 和大小写折叠组合安全测试；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：不同平台碰撞结果明确且可重复。
- [ ] 7.17 新增导入、迁移、引用更新、撤销的端到端 sequence；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：undo 后身份与引用回到预期状态。
- [ ] 7.18 在 docs/research/spike-13-unit-identity-migration/findings/topic-07-closure.md 汇总身份稳定性证据与迁移限制；验收：fixture 可定位且全套测试通过。
## 8. 旧 ID alias 历史

- [ ] 8.1 在 docs/research/spike-13-unit-identity-migration/topics/旧-id-alias-历史.md 建立“旧 ID alias 历史”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [ ] 8.2 为“旧 ID alias 历史”新增本地有效合成夹具 spikes/spike-13-unit-identity-migration/fixtures/旧-id-alias-历史-valid.json，并在 spikes/spike-13-unit-identity-migration/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-13-unit-identity-migration/fixtures/旧-id-alias-历史-valid.json 可解析。
- [ ] 8.3 在 spikes/spike-13-unit-identity-migration/tests/test_旧_id_alias_历史.py 写预期行为测试，并在 spikes/spike-13-unit-identity-migration/src/旧_id_alias_历史.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [ ] 8.4 实现 spikes/spike-13-unit-identity-migration/src/旧_id_alias_历史.py 中处理“旧 ID alias 历史”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [ ] 8.5 新增 spikes/spike-13-unit-identity-migration/fixtures/旧-id-alias-历史-invalid.json 表示“旧 ID alias 历史”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-13-unit-identity-migration/fixtures/旧-id-alias-历史-invalid.json 可解析且 README 指出无效字段。
- [ ] 8.6 为“旧 ID alias 历史”定义稳定诊断码和可定位消息，并补充到 test_旧_id_alias_历史.py；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 8.7 增加“旧 ID alias 历史”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 8.8 在 docs/research/spike-13-unit-identity-migration/comparisons/旧-id-alias-历史.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 8.9 在 spikes/spike-13-unit-identity-migration/benchmarks/bench_旧_id_alias_历史.py 建立可重复规模阶梯并记录“旧 ID alias 历史”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 8.10 在 docs/research/spike-13-unit-identity-migration/findings/旧-id-alias-历史.md 总结“旧 ID alias 历史”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

- [ ] 8.11 为该身份场景生成固定种子的 rename/move/import 操作序列；验收：spikes/spike-13-unit-identity-migration/fixtures/mutations/topic-08.json 重复生成完全一致。
- [ ] 8.12 组合该主题与 alias/reference 更新，新增身份连续性测试；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：重命名后引用目标仍唯一。
- [ ] 8.13 加入 merge collision、tombstone restore 和历史 alias 冲突边界；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：冲突结果与设计表一致。
- [ ] 8.14 在 docs/research/spike-13-unit-identity-migration/comparisons/topic-08-identity-matrix.md 比较 ID、路径和 alias 策略；验收：每项取舍有合成用例支持。
- [ ] 8.15 在 spikes/spike-13-unit-identity-migration/benchmarks/topic-08-scale.py 对 10、100、1000 个 unit 测查找和迁移；验收：输出机器可读计数。
- [ ] 8.16 加入 Unicode、NFC/NFD 和大小写折叠组合安全测试；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：不同平台碰撞结果明确且可重复。
- [ ] 8.17 新增导入、迁移、引用更新、撤销的端到端 sequence；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：undo 后身份与引用回到预期状态。
- [ ] 8.18 在 docs/research/spike-13-unit-identity-migration/findings/topic-08-closure.md 汇总身份稳定性证据与迁移限制；验收：fixture 可定位且全套测试通过。
## 9. 删除条目的 tombstone

- [ ] 9.1 在 docs/research/spike-13-unit-identity-migration/topics/删除条目的-tombstone.md 建立“删除条目的 tombstone”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [ ] 9.2 为“删除条目的 tombstone”新增本地有效合成夹具 spikes/spike-13-unit-identity-migration/fixtures/删除条目的-tombstone-valid.json，并在 spikes/spike-13-unit-identity-migration/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-13-unit-identity-migration/fixtures/删除条目的-tombstone-valid.json 可解析。
- [ ] 9.3 在 spikes/spike-13-unit-identity-migration/tests/test_删除条目的_tombstone.py 写预期行为测试，并在 spikes/spike-13-unit-identity-migration/src/删除条目的_tombstone.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [ ] 9.4 实现 spikes/spike-13-unit-identity-migration/src/删除条目的_tombstone.py 中处理“删除条目的 tombstone”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [ ] 9.5 新增 spikes/spike-13-unit-identity-migration/fixtures/删除条目的-tombstone-invalid.json 表示“删除条目的 tombstone”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-13-unit-identity-migration/fixtures/删除条目的-tombstone-invalid.json 可解析且 README 指出无效字段。
- [ ] 9.6 为“删除条目的 tombstone”定义稳定诊断码和可定位消息，并补充到 test_删除条目的_tombstone.py；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 9.7 增加“删除条目的 tombstone”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 9.8 在 docs/research/spike-13-unit-identity-migration/comparisons/删除条目的-tombstone.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 9.9 在 spikes/spike-13-unit-identity-migration/benchmarks/bench_删除条目的_tombstone.py 建立可重复规模阶梯并记录“删除条目的 tombstone”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 9.10 在 docs/research/spike-13-unit-identity-migration/findings/删除条目的-tombstone.md 总结“删除条目的 tombstone”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

- [ ] 9.11 为该身份场景生成固定种子的 rename/move/import 操作序列；验收：spikes/spike-13-unit-identity-migration/fixtures/mutations/topic-09.json 重复生成完全一致。
- [ ] 9.12 组合该主题与 alias/reference 更新，新增身份连续性测试；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：重命名后引用目标仍唯一。
- [ ] 9.13 加入 merge collision、tombstone restore 和历史 alias 冲突边界；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：冲突结果与设计表一致。
- [ ] 9.14 在 docs/research/spike-13-unit-identity-migration/comparisons/topic-09-identity-matrix.md 比较 ID、路径和 alias 策略；验收：每项取舍有合成用例支持。
- [ ] 9.15 在 spikes/spike-13-unit-identity-migration/benchmarks/topic-09-scale.py 对 10、100、1000 个 unit 测查找和迁移；验收：输出机器可读计数。
- [ ] 9.16 加入 Unicode、NFC/NFD 和大小写折叠组合安全测试；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：不同平台碰撞结果明确且可重复。
- [ ] 9.17 新增导入、迁移、引用更新、撤销的端到端 sequence；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：undo 后身份与引用回到预期状态。
- [ ] 9.18 在 docs/research/spike-13-unit-identity-migration/findings/topic-09-closure.md 汇总身份稳定性证据与迁移限制；验收：fixture 可定位且全套测试通过。
## 10. 撤销和恢复语义

- [ ] 10.1 在 docs/research/spike-13-unit-identity-migration/topics/撤销和恢复语义.md 建立“撤销和恢复语义”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [ ] 10.2 为“撤销和恢复语义”新增本地有效合成夹具 spikes/spike-13-unit-identity-migration/fixtures/撤销和恢复语义-valid.json，并在 spikes/spike-13-unit-identity-migration/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-13-unit-identity-migration/fixtures/撤销和恢复语义-valid.json 可解析。
- [ ] 10.3 在 spikes/spike-13-unit-identity-migration/tests/test_撤销和恢复语义.py 写预期行为测试，并在 spikes/spike-13-unit-identity-migration/src/撤销和恢复语义.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [ ] 10.4 实现 spikes/spike-13-unit-identity-migration/src/撤销和恢复语义.py 中处理“撤销和恢复语义”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [ ] 10.5 新增 spikes/spike-13-unit-identity-migration/fixtures/撤销和恢复语义-invalid.json 表示“撤销和恢复语义”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-13-unit-identity-migration/fixtures/撤销和恢复语义-invalid.json 可解析且 README 指出无效字段。
- [ ] 10.6 为“撤销和恢复语义”定义稳定诊断码和可定位消息，并补充到 test_撤销和恢复语义.py；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 10.7 增加“撤销和恢复语义”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 10.8 在 docs/research/spike-13-unit-identity-migration/comparisons/撤销和恢复语义.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 10.9 在 spikes/spike-13-unit-identity-migration/benchmarks/bench_撤销和恢复语义.py 建立可重复规模阶梯并记录“撤销和恢复语义”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 10.10 在 docs/research/spike-13-unit-identity-migration/findings/撤销和恢复语义.md 总结“撤销和恢复语义”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

- [ ] 10.11 为该身份场景生成固定种子的 rename/move/import 操作序列；验收：spikes/spike-13-unit-identity-migration/fixtures/mutations/topic-10.json 重复生成完全一致。
- [ ] 10.12 组合该主题与 alias/reference 更新，新增身份连续性测试；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：重命名后引用目标仍唯一。
- [ ] 10.13 加入 merge collision、tombstone restore 和历史 alias 冲突边界；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：冲突结果与设计表一致。
- [ ] 10.14 在 docs/research/spike-13-unit-identity-migration/comparisons/topic-10-identity-matrix.md 比较 ID、路径和 alias 策略；验收：每项取舍有合成用例支持。
- [ ] 10.15 在 spikes/spike-13-unit-identity-migration/benchmarks/topic-10-scale.py 对 10、100、1000 个 unit 测查找和迁移；验收：输出机器可读计数。
- [ ] 10.16 加入 Unicode、NFC/NFD 和大小写折叠组合安全测试；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：不同平台碰撞结果明确且可重复。
- [ ] 10.17 新增导入、迁移、引用更新、撤销的端到端 sequence；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：undo 后身份与引用回到预期状态。
- [ ] 10.18 在 docs/research/spike-13-unit-identity-migration/findings/topic-10-closure.md 汇总身份稳定性证据与迁移限制；验收：fixture 可定位且全套测试通过。
## 11. ID schema 版本迁移

- [ ] 11.1 在 docs/research/spike-13-unit-identity-migration/topics/id-schema-版本迁移.md 建立“ID schema 版本迁移”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [ ] 11.2 为“ID schema 版本迁移”新增本地有效合成夹具 spikes/spike-13-unit-identity-migration/fixtures/id-schema-版本迁移-valid.json，并在 spikes/spike-13-unit-identity-migration/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-13-unit-identity-migration/fixtures/id-schema-版本迁移-valid.json 可解析。
- [ ] 11.3 在 spikes/spike-13-unit-identity-migration/tests/test_id_schema_版本迁移.py 写预期行为测试，并在 spikes/spike-13-unit-identity-migration/src/id_schema_版本迁移.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [ ] 11.4 实现 spikes/spike-13-unit-identity-migration/src/id_schema_版本迁移.py 中处理“ID schema 版本迁移”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [ ] 11.5 新增 spikes/spike-13-unit-identity-migration/fixtures/id-schema-版本迁移-invalid.json 表示“ID schema 版本迁移”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-13-unit-identity-migration/fixtures/id-schema-版本迁移-invalid.json 可解析且 README 指出无效字段。
- [ ] 11.6 为“ID schema 版本迁移”定义稳定诊断码和可定位消息，并补充到 test_id_schema_版本迁移.py；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 11.7 增加“ID schema 版本迁移”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 11.8 在 docs/research/spike-13-unit-identity-migration/comparisons/id-schema-版本迁移.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 11.9 在 spikes/spike-13-unit-identity-migration/benchmarks/bench_id_schema_版本迁移.py 建立可重复规模阶梯并记录“ID schema 版本迁移”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 11.10 在 docs/research/spike-13-unit-identity-migration/findings/id-schema-版本迁移.md 总结“ID schema 版本迁移”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

- [ ] 11.11 为该身份场景生成固定种子的 rename/move/import 操作序列；验收：spikes/spike-13-unit-identity-migration/fixtures/mutations/topic-11.json 重复生成完全一致。
- [ ] 11.12 组合该主题与 alias/reference 更新，新增身份连续性测试；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：重命名后引用目标仍唯一。
- [ ] 11.13 加入 merge collision、tombstone restore 和历史 alias 冲突边界；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：冲突结果与设计表一致。
- [ ] 11.14 在 docs/research/spike-13-unit-identity-migration/comparisons/topic-11-identity-matrix.md 比较 ID、路径和 alias 策略；验收：每项取舍有合成用例支持。
- [ ] 11.15 在 spikes/spike-13-unit-identity-migration/benchmarks/topic-11-scale.py 对 10、100、1000 个 unit 测查找和迁移；验收：输出机器可读计数。
- [ ] 11.16 加入 Unicode、NFC/NFD 和大小写折叠组合安全测试；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：不同平台碰撞结果明确且可重复。
- [ ] 11.17 新增导入、迁移、引用更新、撤销的端到端 sequence；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：undo 后身份与引用回到预期状态。
- [ ] 11.18 在 docs/research/spike-13-unit-identity-migration/findings/topic-11-closure.md 汇总身份稳定性证据与迁移限制；验收：fixture 可定位且全套测试通过。
## 12. 合并冲突优先级

- [ ] 12.1 在 docs/research/spike-13-unit-identity-migration/topics/合并冲突优先级.md 建立“合并冲突优先级”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [ ] 12.2 为“合并冲突优先级”新增本地有效合成夹具 spikes/spike-13-unit-identity-migration/fixtures/合并冲突优先级-valid.json，并在 spikes/spike-13-unit-identity-migration/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-13-unit-identity-migration/fixtures/合并冲突优先级-valid.json 可解析。
- [ ] 12.3 在 spikes/spike-13-unit-identity-migration/tests/test_合并冲突优先级.py 写预期行为测试，并在 spikes/spike-13-unit-identity-migration/src/合并冲突优先级.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [ ] 12.4 实现 spikes/spike-13-unit-identity-migration/src/合并冲突优先级.py 中处理“合并冲突优先级”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [ ] 12.5 新增 spikes/spike-13-unit-identity-migration/fixtures/合并冲突优先级-invalid.json 表示“合并冲突优先级”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-13-unit-identity-migration/fixtures/合并冲突优先级-invalid.json 可解析且 README 指出无效字段。
- [ ] 12.6 为“合并冲突优先级”定义稳定诊断码和可定位消息，并补充到 test_合并冲突优先级.py；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 12.7 增加“合并冲突优先级”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 12.8 在 docs/research/spike-13-unit-identity-migration/comparisons/合并冲突优先级.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 12.9 在 spikes/spike-13-unit-identity-migration/benchmarks/bench_合并冲突优先级.py 建立可重复规模阶梯并记录“合并冲突优先级”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 12.10 在 docs/research/spike-13-unit-identity-migration/findings/合并冲突优先级.md 总结“合并冲突优先级”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

- [ ] 12.11 为该身份场景生成固定种子的 rename/move/import 操作序列；验收：spikes/spike-13-unit-identity-migration/fixtures/mutations/topic-12.json 重复生成完全一致。
- [ ] 12.12 组合该主题与 alias/reference 更新，新增身份连续性测试；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：重命名后引用目标仍唯一。
- [ ] 12.13 加入 merge collision、tombstone restore 和历史 alias 冲突边界；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：冲突结果与设计表一致。
- [ ] 12.14 在 docs/research/spike-13-unit-identity-migration/comparisons/topic-12-identity-matrix.md 比较 ID、路径和 alias 策略；验收：每项取舍有合成用例支持。
- [ ] 12.15 在 spikes/spike-13-unit-identity-migration/benchmarks/topic-12-scale.py 对 10、100、1000 个 unit 测查找和迁移；验收：输出机器可读计数。
- [ ] 12.16 加入 Unicode、NFC/NFD 和大小写折叠组合安全测试；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：不同平台碰撞结果明确且可重复。
- [ ] 12.17 新增导入、迁移、引用更新、撤销的端到端 sequence；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：undo 后身份与引用回到预期状态。
- [ ] 12.18 在 docs/research/spike-13-unit-identity-migration/findings/topic-12-closure.md 汇总身份稳定性证据与迁移限制；验收：fixture 可定位且全套测试通过。
## 13. 多操作系统大小写敏感性

- [ ] 13.1 在 docs/research/spike-13-unit-identity-migration/topics/多操作系统大小写敏感性.md 建立“多操作系统大小写敏感性”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [ ] 13.2 为“多操作系统大小写敏感性”新增本地有效合成夹具 spikes/spike-13-unit-identity-migration/fixtures/多操作系统大小写敏感性-valid.json，并在 spikes/spike-13-unit-identity-migration/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-13-unit-identity-migration/fixtures/多操作系统大小写敏感性-valid.json 可解析。
- [ ] 13.3 在 spikes/spike-13-unit-identity-migration/tests/test_多操作系统大小写敏感性.py 写预期行为测试，并在 spikes/spike-13-unit-identity-migration/src/多操作系统大小写敏感性.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [ ] 13.4 实现 spikes/spike-13-unit-identity-migration/src/多操作系统大小写敏感性.py 中处理“多操作系统大小写敏感性”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [ ] 13.5 新增 spikes/spike-13-unit-identity-migration/fixtures/多操作系统大小写敏感性-invalid.json 表示“多操作系统大小写敏感性”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-13-unit-identity-migration/fixtures/多操作系统大小写敏感性-invalid.json 可解析且 README 指出无效字段。
- [ ] 13.6 为“多操作系统大小写敏感性”定义稳定诊断码和可定位消息，并补充到 test_多操作系统大小写敏感性.py；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 13.7 增加“多操作系统大小写敏感性”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 13.8 在 docs/research/spike-13-unit-identity-migration/comparisons/多操作系统大小写敏感性.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 13.9 在 spikes/spike-13-unit-identity-migration/benchmarks/bench_多操作系统大小写敏感性.py 建立可重复规模阶梯并记录“多操作系统大小写敏感性”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 13.10 在 docs/research/spike-13-unit-identity-migration/findings/多操作系统大小写敏感性.md 总结“多操作系统大小写敏感性”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

- [ ] 13.11 为该身份场景生成固定种子的 rename/move/import 操作序列；验收：spikes/spike-13-unit-identity-migration/fixtures/mutations/topic-13.json 重复生成完全一致。
- [ ] 13.12 组合该主题与 alias/reference 更新，新增身份连续性测试；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：重命名后引用目标仍唯一。
- [ ] 13.13 加入 merge collision、tombstone restore 和历史 alias 冲突边界；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：冲突结果与设计表一致。
- [ ] 13.14 在 docs/research/spike-13-unit-identity-migration/comparisons/topic-13-identity-matrix.md 比较 ID、路径和 alias 策略；验收：每项取舍有合成用例支持。
- [ ] 13.15 在 spikes/spike-13-unit-identity-migration/benchmarks/topic-13-scale.py 对 10、100、1000 个 unit 测查找和迁移；验收：输出机器可读计数。
- [ ] 13.16 加入 Unicode、NFC/NFD 和大小写折叠组合安全测试；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：不同平台碰撞结果明确且可重复。
- [ ] 13.17 新增导入、迁移、引用更新、撤销的端到端 sequence；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：undo 后身份与引用回到预期状态。
- [ ] 13.18 在 docs/research/spike-13-unit-identity-migration/findings/topic-13-closure.md 汇总身份稳定性证据与迁移限制；验收：fixture 可定位且全套测试通过。
## 14. 旧路径派生 ID 兼容

- [ ] 14.1 在 docs/research/spike-13-unit-identity-migration/topics/旧路径派生-id-兼容.md 建立“旧路径派生 ID 兼容”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [ ] 14.2 为“旧路径派生 ID 兼容”新增本地有效合成夹具 spikes/spike-13-unit-identity-migration/fixtures/旧路径派生-id-兼容-valid.json，并在 spikes/spike-13-unit-identity-migration/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-13-unit-identity-migration/fixtures/旧路径派生-id-兼容-valid.json 可解析。
- [ ] 14.3 在 spikes/spike-13-unit-identity-migration/tests/test_旧路径派生_id_兼容.py 写预期行为测试，并在 spikes/spike-13-unit-identity-migration/src/旧路径派生_id_兼容.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [ ] 14.4 实现 spikes/spike-13-unit-identity-migration/src/旧路径派生_id_兼容.py 中处理“旧路径派生 ID 兼容”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [ ] 14.5 新增 spikes/spike-13-unit-identity-migration/fixtures/旧路径派生-id-兼容-invalid.json 表示“旧路径派生 ID 兼容”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-13-unit-identity-migration/fixtures/旧路径派生-id-兼容-invalid.json 可解析且 README 指出无效字段。
- [ ] 14.6 为“旧路径派生 ID 兼容”定义稳定诊断码和可定位消息，并补充到 test_旧路径派生_id_兼容.py；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 14.7 增加“旧路径派生 ID 兼容”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 14.8 在 docs/research/spike-13-unit-identity-migration/comparisons/旧路径派生-id-兼容.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 14.9 在 spikes/spike-13-unit-identity-migration/benchmarks/bench_旧路径派生_id_兼容.py 建立可重复规模阶梯并记录“旧路径派生 ID 兼容”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 14.10 在 docs/research/spike-13-unit-identity-migration/findings/旧路径派生-id-兼容.md 总结“旧路径派生 ID 兼容”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

- [ ] 14.11 为该身份场景生成固定种子的 rename/move/import 操作序列；验收：spikes/spike-13-unit-identity-migration/fixtures/mutations/topic-14.json 重复生成完全一致。
- [ ] 14.12 组合该主题与 alias/reference 更新，新增身份连续性测试；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：重命名后引用目标仍唯一。
- [ ] 14.13 加入 merge collision、tombstone restore 和历史 alias 冲突边界；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：冲突结果与设计表一致。
- [ ] 14.14 在 docs/research/spike-13-unit-identity-migration/comparisons/topic-14-identity-matrix.md 比较 ID、路径和 alias 策略；验收：每项取舍有合成用例支持。
- [ ] 14.15 在 spikes/spike-13-unit-identity-migration/benchmarks/topic-14-scale.py 对 10、100、1000 个 unit 测查找和迁移；验收：输出机器可读计数。
- [ ] 14.16 加入 Unicode、NFC/NFD 和大小写折叠组合安全测试；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：不同平台碰撞结果明确且可重复。
- [ ] 14.17 新增导入、迁移、引用更新、撤销的端到端 sequence；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：undo 后身份与引用回到预期状态。
- [ ] 14.18 在 docs/research/spike-13-unit-identity-migration/findings/topic-14-closure.md 汇总身份稳定性证据与迁移限制；验收：fixture 可定位且全套测试通过。
## 15. 外部系统 ID 保留策略

- [ ] 15.1 在 docs/research/spike-13-unit-identity-migration/topics/外部系统-id-保留策略.md 建立“外部系统 ID 保留策略”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [ ] 15.2 为“外部系统 ID 保留策略”新增本地有效合成夹具 spikes/spike-13-unit-identity-migration/fixtures/外部系统-id-保留策略-valid.json，并在 spikes/spike-13-unit-identity-migration/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-13-unit-identity-migration/fixtures/外部系统-id-保留策略-valid.json 可解析。
- [ ] 15.3 在 spikes/spike-13-unit-identity-migration/tests/test_外部系统_id_保留策略.py 写预期行为测试，并在 spikes/spike-13-unit-identity-migration/src/外部系统_id_保留策略.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [ ] 15.4 实现 spikes/spike-13-unit-identity-migration/src/外部系统_id_保留策略.py 中处理“外部系统 ID 保留策略”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [ ] 15.5 新增 spikes/spike-13-unit-identity-migration/fixtures/外部系统-id-保留策略-invalid.json 表示“外部系统 ID 保留策略”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-13-unit-identity-migration/fixtures/外部系统-id-保留策略-invalid.json 可解析且 README 指出无效字段。
- [ ] 15.6 为“外部系统 ID 保留策略”定义稳定诊断码和可定位消息，并补充到 test_外部系统_id_保留策略.py；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 15.7 增加“外部系统 ID 保留策略”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 15.8 在 docs/research/spike-13-unit-identity-migration/comparisons/外部系统-id-保留策略.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 15.9 在 spikes/spike-13-unit-identity-migration/benchmarks/bench_外部系统_id_保留策略.py 建立可重复规模阶梯并记录“外部系统 ID 保留策略”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 15.10 在 docs/research/spike-13-unit-identity-migration/findings/外部系统-id-保留策略.md 总结“外部系统 ID 保留策略”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

- [ ] 15.11 为该身份场景生成固定种子的 rename/move/import 操作序列；验收：spikes/spike-13-unit-identity-migration/fixtures/mutations/topic-15.json 重复生成完全一致。
- [ ] 15.12 组合该主题与 alias/reference 更新，新增身份连续性测试；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：重命名后引用目标仍唯一。
- [ ] 15.13 加入 merge collision、tombstone restore 和历史 alias 冲突边界；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：冲突结果与设计表一致。
- [ ] 15.14 在 docs/research/spike-13-unit-identity-migration/comparisons/topic-15-identity-matrix.md 比较 ID、路径和 alias 策略；验收：每项取舍有合成用例支持。
- [ ] 15.15 在 spikes/spike-13-unit-identity-migration/benchmarks/topic-15-scale.py 对 10、100、1000 个 unit 测查找和迁移；验收：输出机器可读计数。
- [ ] 15.16 加入 Unicode、NFC/NFD 和大小写折叠组合安全测试；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：不同平台碰撞结果明确且可重复。
- [ ] 15.17 新增导入、迁移、引用更新、撤销的端到端 sequence；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：undo 后身份与引用回到预期状态。
- [ ] 15.18 在 docs/research/spike-13-unit-identity-migration/findings/topic-15-closure.md 汇总身份稳定性证据与迁移限制；验收：fixture 可定位且全套测试通过。
## 16. graph node 与 unit 所属关系

- [ ] 16.1 在 docs/research/spike-13-unit-identity-migration/topics/graph-node-与-unit-所属关系.md 建立“graph node 与 unit 所属关系”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [ ] 16.2 为“graph node 与 unit 所属关系”新增本地有效合成夹具 spikes/spike-13-unit-identity-migration/fixtures/graph-node-与-unit-所属关系-valid.json，并在 spikes/spike-13-unit-identity-migration/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-13-unit-identity-migration/fixtures/graph-node-与-unit-所属关系-valid.json 可解析。
- [ ] 16.3 在 spikes/spike-13-unit-identity-migration/tests/test_graph_node_与_unit_所属关系.py 写预期行为测试，并在 spikes/spike-13-unit-identity-migration/src/graph_node_与_unit_所属关系.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [ ] 16.4 实现 spikes/spike-13-unit-identity-migration/src/graph_node_与_unit_所属关系.py 中处理“graph node 与 unit 所属关系”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [ ] 16.5 新增 spikes/spike-13-unit-identity-migration/fixtures/graph-node-与-unit-所属关系-invalid.json 表示“graph node 与 unit 所属关系”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-13-unit-identity-migration/fixtures/graph-node-与-unit-所属关系-invalid.json 可解析且 README 指出无效字段。
- [ ] 16.6 为“graph node 与 unit 所属关系”定义稳定诊断码和可定位消息，并补充到 test_graph_node_与_unit_所属关系.py；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 16.7 增加“graph node 与 unit 所属关系”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 16.8 在 docs/research/spike-13-unit-identity-migration/comparisons/graph-node-与-unit-所属关系.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 16.9 在 spikes/spike-13-unit-identity-migration/benchmarks/bench_graph_node_与_unit_所属关系.py 建立可重复规模阶梯并记录“graph node 与 unit 所属关系”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 16.10 在 docs/research/spike-13-unit-identity-migration/findings/graph-node-与-unit-所属关系.md 总结“graph node 与 unit 所属关系”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

- [ ] 16.11 为该身份场景生成固定种子的 rename/move/import 操作序列；验收：spikes/spike-13-unit-identity-migration/fixtures/mutations/topic-16.json 重复生成完全一致。
- [ ] 16.12 组合该主题与 alias/reference 更新，新增身份连续性测试；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：重命名后引用目标仍唯一。
- [ ] 16.13 加入 merge collision、tombstone restore 和历史 alias 冲突边界；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：冲突结果与设计表一致。
- [ ] 16.14 在 docs/research/spike-13-unit-identity-migration/comparisons/topic-16-identity-matrix.md 比较 ID、路径和 alias 策略；验收：每项取舍有合成用例支持。
- [ ] 16.15 在 spikes/spike-13-unit-identity-migration/benchmarks/topic-16-scale.py 对 10、100、1000 个 unit 测查找和迁移；验收：输出机器可读计数。
- [ ] 16.16 加入 Unicode、NFC/NFD 和大小写折叠组合安全测试；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：不同平台碰撞结果明确且可重复。
- [ ] 16.17 新增导入、迁移、引用更新、撤销的端到端 sequence；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：undo 后身份与引用回到预期状态。
- [ ] 16.18 在 docs/research/spike-13-unit-identity-migration/findings/topic-16-closure.md 汇总身份稳定性证据与迁移限制；验收：fixture 可定位且全套测试通过。
## 17. rename-aware diff

- [ ] 17.1 在 docs/research/spike-13-unit-identity-migration/topics/rename-aware-diff.md 建立“rename-aware diff”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [ ] 17.2 为“rename-aware diff”新增本地有效合成夹具 spikes/spike-13-unit-identity-migration/fixtures/rename-aware-diff-valid.json，并在 spikes/spike-13-unit-identity-migration/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-13-unit-identity-migration/fixtures/rename-aware-diff-valid.json 可解析。
- [ ] 17.3 在 spikes/spike-13-unit-identity-migration/tests/test_rename_aware_diff.py 写预期行为测试，并在 spikes/spike-13-unit-identity-migration/src/rename_aware_diff.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [ ] 17.4 实现 spikes/spike-13-unit-identity-migration/src/rename_aware_diff.py 中处理“rename-aware diff”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [ ] 17.5 新增 spikes/spike-13-unit-identity-migration/fixtures/rename-aware-diff-invalid.json 表示“rename-aware diff”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-13-unit-identity-migration/fixtures/rename-aware-diff-invalid.json 可解析且 README 指出无效字段。
- [ ] 17.6 为“rename-aware diff”定义稳定诊断码和可定位消息，并补充到 test_rename_aware_diff.py；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 17.7 增加“rename-aware diff”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 17.8 在 docs/research/spike-13-unit-identity-migration/comparisons/rename-aware-diff.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 17.9 在 spikes/spike-13-unit-identity-migration/benchmarks/bench_rename_aware_diff.py 建立可重复规模阶梯并记录“rename-aware diff”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 17.10 在 docs/research/spike-13-unit-identity-migration/findings/rename-aware-diff.md 总结“rename-aware diff”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

- [ ] 17.11 为该身份场景生成固定种子的 rename/move/import 操作序列；验收：spikes/spike-13-unit-identity-migration/fixtures/mutations/topic-17.json 重复生成完全一致。
- [ ] 17.12 组合该主题与 alias/reference 更新，新增身份连续性测试；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：重命名后引用目标仍唯一。
- [ ] 17.13 加入 merge collision、tombstone restore 和历史 alias 冲突边界；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：冲突结果与设计表一致。
- [ ] 17.14 在 docs/research/spike-13-unit-identity-migration/comparisons/topic-17-identity-matrix.md 比较 ID、路径和 alias 策略；验收：每项取舍有合成用例支持。
- [ ] 17.15 在 spikes/spike-13-unit-identity-migration/benchmarks/topic-17-scale.py 对 10、100、1000 个 unit 测查找和迁移；验收：输出机器可读计数。
- [ ] 17.16 加入 Unicode、NFC/NFD 和大小写折叠组合安全测试；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：不同平台碰撞结果明确且可重复。
- [ ] 17.17 新增导入、迁移、引用更新、撤销的端到端 sequence；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：undo 后身份与引用回到预期状态。
- [ ] 17.18 在 docs/research/spike-13-unit-identity-migration/findings/topic-17-closure.md 汇总身份稳定性证据与迁移限制；验收：fixture 可定位且全套测试通过。
## 18. 身份迁移合成 fixture

- [ ] 18.1 在 docs/research/spike-13-unit-identity-migration/topics/身份迁移合成-fixture.md 建立“身份迁移合成 fixture”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [ ] 18.2 为“身份迁移合成 fixture”新增本地有效合成夹具 spikes/spike-13-unit-identity-migration/fixtures/身份迁移合成-fixture-valid.json，并在 spikes/spike-13-unit-identity-migration/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-13-unit-identity-migration/fixtures/身份迁移合成-fixture-valid.json 可解析。
- [ ] 18.3 在 spikes/spike-13-unit-identity-migration/tests/test_身份迁移合成_fixture.py 写预期行为测试，并在 spikes/spike-13-unit-identity-migration/src/身份迁移合成_fixture.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [ ] 18.4 实现 spikes/spike-13-unit-identity-migration/src/身份迁移合成_fixture.py 中处理“身份迁移合成 fixture”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [ ] 18.5 新增 spikes/spike-13-unit-identity-migration/fixtures/身份迁移合成-fixture-invalid.json 表示“身份迁移合成 fixture”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-13-unit-identity-migration/fixtures/身份迁移合成-fixture-invalid.json 可解析且 README 指出无效字段。
- [ ] 18.6 为“身份迁移合成 fixture”定义稳定诊断码和可定位消息，并补充到 test_身份迁移合成_fixture.py；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 18.7 增加“身份迁移合成 fixture”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 18.8 在 docs/research/spike-13-unit-identity-migration/comparisons/身份迁移合成-fixture.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 18.9 在 spikes/spike-13-unit-identity-migration/benchmarks/bench_身份迁移合成_fixture.py 建立可重复规模阶梯并记录“身份迁移合成 fixture”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 18.10 在 docs/research/spike-13-unit-identity-migration/findings/身份迁移合成-fixture.md 总结“身份迁移合成 fixture”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

- [ ] 18.11 为该身份场景生成固定种子的 rename/move/import 操作序列；验收：spikes/spike-13-unit-identity-migration/fixtures/mutations/topic-18.json 重复生成完全一致。
- [ ] 18.12 组合该主题与 alias/reference 更新，新增身份连续性测试；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：重命名后引用目标仍唯一。
- [ ] 18.13 加入 merge collision、tombstone restore 和历史 alias 冲突边界；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：冲突结果与设计表一致。
- [ ] 18.14 在 docs/research/spike-13-unit-identity-migration/comparisons/topic-18-identity-matrix.md 比较 ID、路径和 alias 策略；验收：每项取舍有合成用例支持。
- [ ] 18.15 在 spikes/spike-13-unit-identity-migration/benchmarks/topic-18-scale.py 对 10、100、1000 个 unit 测查找和迁移；验收：输出机器可读计数。
- [ ] 18.16 加入 Unicode、NFC/NFD 和大小写折叠组合安全测试；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：不同平台碰撞结果明确且可重复。
- [ ] 18.17 新增导入、迁移、引用更新、撤销的端到端 sequence；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：undo 后身份与引用回到预期状态。
- [ ] 18.18 在 docs/research/spike-13-unit-identity-migration/findings/topic-18-closure.md 汇总身份稳定性证据与迁移限制；验收：fixture 可定位且全套测试通过。
## 19. 稳定性和查找规模测试

- [ ] 19.1 在 docs/research/spike-13-unit-identity-migration/topics/稳定性和查找规模测试.md 建立“稳定性和查找规模测试”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [ ] 19.2 为“稳定性和查找规模测试”新增本地有效合成夹具 spikes/spike-13-unit-identity-migration/fixtures/稳定性和查找规模测试-valid.json，并在 spikes/spike-13-unit-identity-migration/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-13-unit-identity-migration/fixtures/稳定性和查找规模测试-valid.json 可解析。
- [ ] 19.3 在 spikes/spike-13-unit-identity-migration/tests/test_稳定性和查找规模测试.py 写预期行为测试，并在 spikes/spike-13-unit-identity-migration/src/稳定性和查找规模测试.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [ ] 19.4 实现 spikes/spike-13-unit-identity-migration/src/稳定性和查找规模测试.py 中处理“稳定性和查找规模测试”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [ ] 19.5 新增 spikes/spike-13-unit-identity-migration/fixtures/稳定性和查找规模测试-invalid.json 表示“稳定性和查找规模测试”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-13-unit-identity-migration/fixtures/稳定性和查找规模测试-invalid.json 可解析且 README 指出无效字段。
- [ ] 19.6 为“稳定性和查找规模测试”定义稳定诊断码和可定位消息，并补充到 test_稳定性和查找规模测试.py；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 19.7 增加“稳定性和查找规模测试”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 19.8 在 docs/research/spike-13-unit-identity-migration/comparisons/稳定性和查找规模测试.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 19.9 在 spikes/spike-13-unit-identity-migration/benchmarks/bench_稳定性和查找规模测试.py 建立可重复规模阶梯并记录“稳定性和查找规模测试”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 19.10 在 docs/research/spike-13-unit-identity-migration/findings/稳定性和查找规模测试.md 总结“稳定性和查找规模测试”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

- [ ] 19.11 为该身份场景生成固定种子的 rename/move/import 操作序列；验收：spikes/spike-13-unit-identity-migration/fixtures/mutations/topic-19.json 重复生成完全一致。
- [ ] 19.12 组合该主题与 alias/reference 更新，新增身份连续性测试；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：重命名后引用目标仍唯一。
- [ ] 19.13 加入 merge collision、tombstone restore 和历史 alias 冲突边界；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：冲突结果与设计表一致。
- [ ] 19.14 在 docs/research/spike-13-unit-identity-migration/comparisons/topic-19-identity-matrix.md 比较 ID、路径和 alias 策略；验收：每项取舍有合成用例支持。
- [ ] 19.15 在 spikes/spike-13-unit-identity-migration/benchmarks/topic-19-scale.py 对 10、100、1000 个 unit 测查找和迁移；验收：输出机器可读计数。
- [ ] 19.16 加入 Unicode、NFC/NFD 和大小写折叠组合安全测试；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：不同平台碰撞结果明确且可重复。
- [ ] 19.17 新增导入、迁移、引用更新、撤销的端到端 sequence；运行 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v，验收：undo 后身份与引用回到预期状态。
- [ ] 19.18 在 docs/research/spike-13-unit-identity-migration/findings/topic-19-closure.md 汇总身份稳定性证据与迁移限制；验收：fixture 可定位且全套测试通过。
## Workflow follow-up

- Review the research and prototype outputs before archiving the change.
