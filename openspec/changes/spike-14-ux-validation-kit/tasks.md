# Tasks

## 1. 首次创建项目流程

- [x] 1.1 在 docs/research/spike-14-ux-validation-kit/topics/首次创建项目流程.md 建立“首次创建项目流程”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [x] 1.2 为“首次创建项目流程”新增本地有效合成夹具 spikes/spike-14-ux-validation-kit/fixtures/首次创建项目流程-valid.json，并在 spikes/spike-14-ux-validation-kit/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-14-ux-validation-kit/fixtures/首次创建项目流程-valid.json 可解析。
- [x] 1.3 在 spikes/spike-14-ux-validation-kit/tests/test_首次创建项目流程.py 写预期行为测试，并在 spikes/spike-14-ux-validation-kit/src/首次创建项目流程.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-14-ux-validation-kit/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [x] 1.4 实现 spikes/spike-14-ux-validation-kit/src/首次创建项目流程.py 中处理“首次创建项目流程”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-14-ux-validation-kit/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [x] 1.5 新增 spikes/spike-14-ux-validation-kit/fixtures/首次创建项目流程-invalid.json 表示“首次创建项目流程”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-14-ux-validation-kit/fixtures/首次创建项目流程-invalid.json 可解析且 README 指出无效字段。
- [x] 1.6 为“首次创建项目流程”定义稳定诊断码和可定位消息，并补充到 test_首次创建项目流程.py；运行 python -m unittest discover -s spikes/spike-14-ux-validation-kit/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [x] 1.7 增加“首次创建项目流程”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-14-ux-validation-kit/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [x] 1.8 在 docs/research/spike-14-ux-validation-kit/comparisons/首次创建项目流程.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 1.9 在 spikes/spike-14-ux-validation-kit/benchmarks/bench_首次创建项目流程.py 建立可重复规模阶梯并记录“首次创建项目流程”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 1.10 在 docs/research/spike-14-ux-validation-kit/findings/首次创建项目流程.md 总结“首次创建项目流程”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-14-ux-validation-kit/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

- [ ] 1.11 为该 UX 主题补充可执行任务卡和观察字段，不填写虚构用户结果；验收：docs/research/spike-14-ux-validation-kit/evaluation/topic-01-script.md 明确目标、步骤、观察点。
- [ ] 1.12 组合该主题与相邻关键流程，写出恢复/返回路径原型；验收：spikes/spike-14-ux-validation-kit/prototypes/topic-01.html 每个状态都有可见入口。
- [ ] 1.13 新增空状态、失败状态和取消流程检查；验收：原型每个状态都能回到可继续的主流程。
- [ ] 1.14 为该主题定义键盘路径和焦点顺序清单；验收：docs/research/spike-14-ux-validation-kit/accessibility/topic-01-keyboard.md 列出逐步按键和预期焦点。
- [ ] 1.15 建立两种交互方案的同任务比较表；验收：docs/research/spike-14-ux-validation-kit/comparisons/topic-01-variants.md 用相同任务和观察指标，不写未进行的用户研究结论。
- [ ] 1.16 检查语义标签、表单说明、状态播报和对比度；验收：逐项列出已检查项与尚未实测项。
- [ ] 1.17 把该主题接入本地 prototype index 和 smoke check；运行 python -m unittest discover -s spikes/spike-14-ux-validation-kit/tests -v，验收：页面链接可达、文案状态可识别。
- [ ] 1.18 在 docs/research/spike-14-ux-validation-kit/findings/topic-01-closure.md 汇总可观察证据与待用户验证问题；验收：测试材料完整且明确未执行真实用户研究。
## 2. 查看既有 YAML 的入口

- [ ] 2.1 在 docs/research/spike-14-ux-validation-kit/topics/查看既有-yaml-的入口.md 建立“查看既有 YAML 的入口”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [ ] 2.2 为“查看既有 YAML 的入口”新增本地有效合成夹具 spikes/spike-14-ux-validation-kit/fixtures/查看既有-yaml-的入口-valid.json，并在 spikes/spike-14-ux-validation-kit/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-14-ux-validation-kit/fixtures/查看既有-yaml-的入口-valid.json 可解析。
- [ ] 2.3 在 spikes/spike-14-ux-validation-kit/tests/test_查看既有_yaml_的入口.py 写预期行为测试，并在 spikes/spike-14-ux-validation-kit/src/查看既有_yaml_的入口.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-14-ux-validation-kit/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [ ] 2.4 实现 spikes/spike-14-ux-validation-kit/src/查看既有_yaml_的入口.py 中处理“查看既有 YAML 的入口”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-14-ux-validation-kit/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [ ] 2.5 新增 spikes/spike-14-ux-validation-kit/fixtures/查看既有-yaml-的入口-invalid.json 表示“查看既有 YAML 的入口”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-14-ux-validation-kit/fixtures/查看既有-yaml-的入口-invalid.json 可解析且 README 指出无效字段。
- [ ] 2.6 为“查看既有 YAML 的入口”定义稳定诊断码和可定位消息，并补充到 test_查看既有_yaml_的入口.py；运行 python -m unittest discover -s spikes/spike-14-ux-validation-kit/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 2.7 增加“查看既有 YAML 的入口”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-14-ux-validation-kit/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 2.8 在 docs/research/spike-14-ux-validation-kit/comparisons/查看既有-yaml-的入口.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 2.9 在 spikes/spike-14-ux-validation-kit/benchmarks/bench_查看既有_yaml_的入口.py 建立可重复规模阶梯并记录“查看既有 YAML 的入口”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 2.10 在 docs/research/spike-14-ux-validation-kit/findings/查看既有-yaml-的入口.md 总结“查看既有 YAML 的入口”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-14-ux-validation-kit/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

- [ ] 2.11 为该 UX 主题补充可执行任务卡和观察字段，不填写虚构用户结果；验收：docs/research/spike-14-ux-validation-kit/evaluation/topic-02-script.md 明确目标、步骤、观察点。
- [ ] 2.12 组合该主题与相邻关键流程，写出恢复/返回路径原型；验收：spikes/spike-14-ux-validation-kit/prototypes/topic-02.html 每个状态都有可见入口。
- [ ] 2.13 新增空状态、失败状态和取消流程检查；验收：原型每个状态都能回到可继续的主流程。
- [ ] 2.14 为该主题定义键盘路径和焦点顺序清单；验收：docs/research/spike-14-ux-validation-kit/accessibility/topic-02-keyboard.md 列出逐步按键和预期焦点。
- [ ] 2.15 建立两种交互方案的同任务比较表；验收：docs/research/spike-14-ux-validation-kit/comparisons/topic-02-variants.md 用相同任务和观察指标，不写未进行的用户研究结论。
- [ ] 2.16 检查语义标签、表单说明、状态播报和对比度；验收：逐项列出已检查项与尚未实测项。
- [ ] 2.17 把该主题接入本地 prototype index 和 smoke check；运行 python -m unittest discover -s spikes/spike-14-ux-validation-kit/tests -v，验收：页面链接可达、文案状态可识别。
- [ ] 2.18 在 docs/research/spike-14-ux-validation-kit/findings/topic-02-closure.md 汇总可观察证据与待用户验证问题；验收：测试材料完整且明确未执行真实用户研究。
## 3. 大型项目导航

- [ ] 3.1 在 docs/research/spike-14-ux-validation-kit/topics/大型项目导航.md 建立“大型项目导航”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [ ] 3.2 为“大型项目导航”新增本地有效合成夹具 spikes/spike-14-ux-validation-kit/fixtures/大型项目导航-valid.json，并在 spikes/spike-14-ux-validation-kit/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-14-ux-validation-kit/fixtures/大型项目导航-valid.json 可解析。
- [ ] 3.3 在 spikes/spike-14-ux-validation-kit/tests/test_大型项目导航.py 写预期行为测试，并在 spikes/spike-14-ux-validation-kit/src/大型项目导航.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-14-ux-validation-kit/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [ ] 3.4 实现 spikes/spike-14-ux-validation-kit/src/大型项目导航.py 中处理“大型项目导航”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-14-ux-validation-kit/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [ ] 3.5 新增 spikes/spike-14-ux-validation-kit/fixtures/大型项目导航-invalid.json 表示“大型项目导航”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-14-ux-validation-kit/fixtures/大型项目导航-invalid.json 可解析且 README 指出无效字段。
- [ ] 3.6 为“大型项目导航”定义稳定诊断码和可定位消息，并补充到 test_大型项目导航.py；运行 python -m unittest discover -s spikes/spike-14-ux-validation-kit/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 3.7 增加“大型项目导航”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-14-ux-validation-kit/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 3.8 在 docs/research/spike-14-ux-validation-kit/comparisons/大型项目导航.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 3.9 在 spikes/spike-14-ux-validation-kit/benchmarks/bench_大型项目导航.py 建立可重复规模阶梯并记录“大型项目导航”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 3.10 在 docs/research/spike-14-ux-validation-kit/findings/大型项目导航.md 总结“大型项目导航”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-14-ux-validation-kit/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

- [ ] 3.11 为该 UX 主题补充可执行任务卡和观察字段，不填写虚构用户结果；验收：docs/research/spike-14-ux-validation-kit/evaluation/topic-03-script.md 明确目标、步骤、观察点。
- [ ] 3.12 组合该主题与相邻关键流程，写出恢复/返回路径原型；验收：spikes/spike-14-ux-validation-kit/prototypes/topic-03.html 每个状态都有可见入口。
- [ ] 3.13 新增空状态、失败状态和取消流程检查；验收：原型每个状态都能回到可继续的主流程。
- [ ] 3.14 为该主题定义键盘路径和焦点顺序清单；验收：docs/research/spike-14-ux-validation-kit/accessibility/topic-03-keyboard.md 列出逐步按键和预期焦点。
- [ ] 3.15 建立两种交互方案的同任务比较表；验收：docs/research/spike-14-ux-validation-kit/comparisons/topic-03-variants.md 用相同任务和观察指标，不写未进行的用户研究结论。
- [ ] 3.16 检查语义标签、表单说明、状态播报和对比度；验收：逐项列出已检查项与尚未实测项。
- [ ] 3.17 把该主题接入本地 prototype index 和 smoke check；运行 python -m unittest discover -s spikes/spike-14-ux-validation-kit/tests -v，验收：页面链接可达、文案状态可识别。
- [ ] 3.18 在 docs/research/spike-14-ux-validation-kit/findings/topic-03-closure.md 汇总可观察证据与待用户验证问题；验收：测试材料完整且明确未执行真实用户研究。
## 4. 从概念追踪到代码

- [ ] 4.1 在 docs/research/spike-14-ux-validation-kit/topics/从概念追踪到代码.md 建立“从概念追踪到代码”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [ ] 4.2 为“从概念追踪到代码”新增本地有效合成夹具 spikes/spike-14-ux-validation-kit/fixtures/从概念追踪到代码-valid.json，并在 spikes/spike-14-ux-validation-kit/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-14-ux-validation-kit/fixtures/从概念追踪到代码-valid.json 可解析。
- [ ] 4.3 在 spikes/spike-14-ux-validation-kit/tests/test_从概念追踪到代码.py 写预期行为测试，并在 spikes/spike-14-ux-validation-kit/src/从概念追踪到代码.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-14-ux-validation-kit/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [ ] 4.4 实现 spikes/spike-14-ux-validation-kit/src/从概念追踪到代码.py 中处理“从概念追踪到代码”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-14-ux-validation-kit/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [ ] 4.5 新增 spikes/spike-14-ux-validation-kit/fixtures/从概念追踪到代码-invalid.json 表示“从概念追踪到代码”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-14-ux-validation-kit/fixtures/从概念追踪到代码-invalid.json 可解析且 README 指出无效字段。
- [ ] 4.6 为“从概念追踪到代码”定义稳定诊断码和可定位消息，并补充到 test_从概念追踪到代码.py；运行 python -m unittest discover -s spikes/spike-14-ux-validation-kit/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 4.7 增加“从概念追踪到代码”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-14-ux-validation-kit/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 4.8 在 docs/research/spike-14-ux-validation-kit/comparisons/从概念追踪到代码.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 4.9 在 spikes/spike-14-ux-validation-kit/benchmarks/bench_从概念追踪到代码.py 建立可重复规模阶梯并记录“从概念追踪到代码”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 4.10 在 docs/research/spike-14-ux-validation-kit/findings/从概念追踪到代码.md 总结“从概念追踪到代码”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-14-ux-validation-kit/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

- [ ] 4.11 为该 UX 主题补充可执行任务卡和观察字段，不填写虚构用户结果；验收：docs/research/spike-14-ux-validation-kit/evaluation/topic-04-script.md 明确目标、步骤、观察点。
- [ ] 4.12 组合该主题与相邻关键流程，写出恢复/返回路径原型；验收：spikes/spike-14-ux-validation-kit/prototypes/topic-04.html 每个状态都有可见入口。
- [ ] 4.13 新增空状态、失败状态和取消流程检查；验收：原型每个状态都能回到可继续的主流程。
- [ ] 4.14 为该主题定义键盘路径和焦点顺序清单；验收：docs/research/spike-14-ux-validation-kit/accessibility/topic-04-keyboard.md 列出逐步按键和预期焦点。
- [ ] 4.15 建立两种交互方案的同任务比较表；验收：docs/research/spike-14-ux-validation-kit/comparisons/topic-04-variants.md 用相同任务和观察指标，不写未进行的用户研究结论。
- [ ] 4.16 检查语义标签、表单说明、状态播报和对比度；验收：逐项列出已检查项与尚未实测项。
- [ ] 4.17 把该主题接入本地 prototype index 和 smoke check；运行 python -m unittest discover -s spikes/spike-14-ux-validation-kit/tests -v，验收：页面链接可达、文案状态可识别。
- [ ] 4.18 在 docs/research/spike-14-ux-validation-kit/findings/topic-04-closure.md 汇总可观察证据与待用户验证问题；验收：测试材料完整且明确未执行真实用户研究。
## 5. 错误诊断和修复引导

- [ ] 5.1 在 docs/research/spike-14-ux-validation-kit/topics/错误诊断和修复引导.md 建立“错误诊断和修复引导”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [ ] 5.2 为“错误诊断和修复引导”新增本地有效合成夹具 spikes/spike-14-ux-validation-kit/fixtures/错误诊断和修复引导-valid.json，并在 spikes/spike-14-ux-validation-kit/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-14-ux-validation-kit/fixtures/错误诊断和修复引导-valid.json 可解析。
- [ ] 5.3 在 spikes/spike-14-ux-validation-kit/tests/test_错误诊断和修复引导.py 写预期行为测试，并在 spikes/spike-14-ux-validation-kit/src/错误诊断和修复引导.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-14-ux-validation-kit/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [ ] 5.4 实现 spikes/spike-14-ux-validation-kit/src/错误诊断和修复引导.py 中处理“错误诊断和修复引导”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-14-ux-validation-kit/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [ ] 5.5 新增 spikes/spike-14-ux-validation-kit/fixtures/错误诊断和修复引导-invalid.json 表示“错误诊断和修复引导”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-14-ux-validation-kit/fixtures/错误诊断和修复引导-invalid.json 可解析且 README 指出无效字段。
- [ ] 5.6 为“错误诊断和修复引导”定义稳定诊断码和可定位消息，并补充到 test_错误诊断和修复引导.py；运行 python -m unittest discover -s spikes/spike-14-ux-validation-kit/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 5.7 增加“错误诊断和修复引导”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-14-ux-validation-kit/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 5.8 在 docs/research/spike-14-ux-validation-kit/comparisons/错误诊断和修复引导.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 5.9 在 spikes/spike-14-ux-validation-kit/benchmarks/bench_错误诊断和修复引导.py 建立可重复规模阶梯并记录“错误诊断和修复引导”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 5.10 在 docs/research/spike-14-ux-validation-kit/findings/错误诊断和修复引导.md 总结“错误诊断和修复引导”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-14-ux-validation-kit/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

- [ ] 5.11 为该 UX 主题补充可执行任务卡和观察字段，不填写虚构用户结果；验收：docs/research/spike-14-ux-validation-kit/evaluation/topic-05-script.md 明确目标、步骤、观察点。
- [ ] 5.12 组合该主题与相邻关键流程，写出恢复/返回路径原型；验收：spikes/spike-14-ux-validation-kit/prototypes/topic-05.html 每个状态都有可见入口。
- [ ] 5.13 新增空状态、失败状态和取消流程检查；验收：原型每个状态都能回到可继续的主流程。
- [ ] 5.14 为该主题定义键盘路径和焦点顺序清单；验收：docs/research/spike-14-ux-validation-kit/accessibility/topic-05-keyboard.md 列出逐步按键和预期焦点。
- [ ] 5.15 建立两种交互方案的同任务比较表；验收：docs/research/spike-14-ux-validation-kit/comparisons/topic-05-variants.md 用相同任务和观察指标，不写未进行的用户研究结论。
- [ ] 5.16 检查语义标签、表单说明、状态播报和对比度；验收：逐项列出已检查项与尚未实测项。
- [ ] 5.17 把该主题接入本地 prototype index 和 smoke check；运行 python -m unittest discover -s spikes/spike-14-ux-validation-kit/tests -v，验收：页面链接可达、文案状态可识别。
- [ ] 5.18 在 docs/research/spike-14-ux-validation-kit/findings/topic-05-closure.md 汇总可观察证据与待用户验证问题；验收：测试材料完整且明确未执行真实用户研究。
## 6. 分支差异审阅

- [ ] 6.1 在 docs/research/spike-14-ux-validation-kit/topics/分支差异审阅.md 建立“分支差异审阅”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [ ] 6.2 为“分支差异审阅”新增本地有效合成夹具 spikes/spike-14-ux-validation-kit/fixtures/分支差异审阅-valid.json，并在 spikes/spike-14-ux-validation-kit/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-14-ux-validation-kit/fixtures/分支差异审阅-valid.json 可解析。
- [ ] 6.3 在 spikes/spike-14-ux-validation-kit/tests/test_分支差异审阅.py 写预期行为测试，并在 spikes/spike-14-ux-validation-kit/src/分支差异审阅.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-14-ux-validation-kit/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [ ] 6.4 实现 spikes/spike-14-ux-validation-kit/src/分支差异审阅.py 中处理“分支差异审阅”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-14-ux-validation-kit/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [ ] 6.5 新增 spikes/spike-14-ux-validation-kit/fixtures/分支差异审阅-invalid.json 表示“分支差异审阅”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-14-ux-validation-kit/fixtures/分支差异审阅-invalid.json 可解析且 README 指出无效字段。
- [ ] 6.6 为“分支差异审阅”定义稳定诊断码和可定位消息，并补充到 test_分支差异审阅.py；运行 python -m unittest discover -s spikes/spike-14-ux-validation-kit/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 6.7 增加“分支差异审阅”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-14-ux-validation-kit/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 6.8 在 docs/research/spike-14-ux-validation-kit/comparisons/分支差异审阅.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 6.9 在 spikes/spike-14-ux-validation-kit/benchmarks/bench_分支差异审阅.py 建立可重复规模阶梯并记录“分支差异审阅”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 6.10 在 docs/research/spike-14-ux-validation-kit/findings/分支差异审阅.md 总结“分支差异审阅”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-14-ux-validation-kit/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

- [ ] 6.11 为该 UX 主题补充可执行任务卡和观察字段，不填写虚构用户结果；验收：docs/research/spike-14-ux-validation-kit/evaluation/topic-06-script.md 明确目标、步骤、观察点。
- [ ] 6.12 组合该主题与相邻关键流程，写出恢复/返回路径原型；验收：spikes/spike-14-ux-validation-kit/prototypes/topic-06.html 每个状态都有可见入口。
- [ ] 6.13 新增空状态、失败状态和取消流程检查；验收：原型每个状态都能回到可继续的主流程。
- [ ] 6.14 为该主题定义键盘路径和焦点顺序清单；验收：docs/research/spike-14-ux-validation-kit/accessibility/topic-06-keyboard.md 列出逐步按键和预期焦点。
- [ ] 6.15 建立两种交互方案的同任务比较表；验收：docs/research/spike-14-ux-validation-kit/comparisons/topic-06-variants.md 用相同任务和观察指标，不写未进行的用户研究结论。
- [ ] 6.16 检查语义标签、表单说明、状态播报和对比度；验收：逐项列出已检查项与尚未实测项。
- [ ] 6.17 把该主题接入本地 prototype index 和 smoke check；运行 python -m unittest discover -s spikes/spike-14-ux-validation-kit/tests -v，验收：页面链接可达、文案状态可识别。
- [ ] 6.18 在 docs/research/spike-14-ux-validation-kit/findings/topic-06-closure.md 汇总可观察证据与待用户验证问题；验收：测试材料完整且明确未执行真实用户研究。
## 7. 协作交接状态

- [ ] 7.1 在 docs/research/spike-14-ux-validation-kit/topics/协作交接状态.md 建立“协作交接状态”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [ ] 7.2 为“协作交接状态”新增本地有效合成夹具 spikes/spike-14-ux-validation-kit/fixtures/协作交接状态-valid.json，并在 spikes/spike-14-ux-validation-kit/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-14-ux-validation-kit/fixtures/协作交接状态-valid.json 可解析。
- [ ] 7.3 在 spikes/spike-14-ux-validation-kit/tests/test_协作交接状态.py 写预期行为测试，并在 spikes/spike-14-ux-validation-kit/src/协作交接状态.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-14-ux-validation-kit/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [ ] 7.4 实现 spikes/spike-14-ux-validation-kit/src/协作交接状态.py 中处理“协作交接状态”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-14-ux-validation-kit/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [ ] 7.5 新增 spikes/spike-14-ux-validation-kit/fixtures/协作交接状态-invalid.json 表示“协作交接状态”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-14-ux-validation-kit/fixtures/协作交接状态-invalid.json 可解析且 README 指出无效字段。
- [ ] 7.6 为“协作交接状态”定义稳定诊断码和可定位消息，并补充到 test_协作交接状态.py；运行 python -m unittest discover -s spikes/spike-14-ux-validation-kit/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 7.7 增加“协作交接状态”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-14-ux-validation-kit/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 7.8 在 docs/research/spike-14-ux-validation-kit/comparisons/协作交接状态.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 7.9 在 spikes/spike-14-ux-validation-kit/benchmarks/bench_协作交接状态.py 建立可重复规模阶梯并记录“协作交接状态”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 7.10 在 docs/research/spike-14-ux-validation-kit/findings/协作交接状态.md 总结“协作交接状态”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-14-ux-validation-kit/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

- [ ] 7.11 为该 UX 主题补充可执行任务卡和观察字段，不填写虚构用户结果；验收：docs/research/spike-14-ux-validation-kit/evaluation/topic-07-script.md 明确目标、步骤、观察点。
- [ ] 7.12 组合该主题与相邻关键流程，写出恢复/返回路径原型；验收：spikes/spike-14-ux-validation-kit/prototypes/topic-07.html 每个状态都有可见入口。
- [ ] 7.13 新增空状态、失败状态和取消流程检查；验收：原型每个状态都能回到可继续的主流程。
- [ ] 7.14 为该主题定义键盘路径和焦点顺序清单；验收：docs/research/spike-14-ux-validation-kit/accessibility/topic-07-keyboard.md 列出逐步按键和预期焦点。
- [ ] 7.15 建立两种交互方案的同任务比较表；验收：docs/research/spike-14-ux-validation-kit/comparisons/topic-07-variants.md 用相同任务和观察指标，不写未进行的用户研究结论。
- [ ] 7.16 检查语义标签、表单说明、状态播报和对比度；验收：逐项列出已检查项与尚未实测项。
- [ ] 7.17 把该主题接入本地 prototype index 和 smoke check；运行 python -m unittest discover -s spikes/spike-14-ux-validation-kit/tests -v，验收：页面链接可达、文案状态可识别。
- [ ] 7.18 在 docs/research/spike-14-ux-validation-kit/findings/topic-07-closure.md 汇总可观察证据与待用户验证问题；验收：测试材料完整且明确未执行真实用户研究。
## 8. 纯键盘操作路径

- [ ] 8.1 在 docs/research/spike-14-ux-validation-kit/topics/纯键盘操作路径.md 建立“纯键盘操作路径”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [ ] 8.2 为“纯键盘操作路径”新增本地有效合成夹具 spikes/spike-14-ux-validation-kit/fixtures/纯键盘操作路径-valid.json，并在 spikes/spike-14-ux-validation-kit/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-14-ux-validation-kit/fixtures/纯键盘操作路径-valid.json 可解析。
- [ ] 8.3 在 spikes/spike-14-ux-validation-kit/tests/test_纯键盘操作路径.py 写预期行为测试，并在 spikes/spike-14-ux-validation-kit/src/纯键盘操作路径.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-14-ux-validation-kit/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [ ] 8.4 实现 spikes/spike-14-ux-validation-kit/src/纯键盘操作路径.py 中处理“纯键盘操作路径”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-14-ux-validation-kit/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [ ] 8.5 新增 spikes/spike-14-ux-validation-kit/fixtures/纯键盘操作路径-invalid.json 表示“纯键盘操作路径”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-14-ux-validation-kit/fixtures/纯键盘操作路径-invalid.json 可解析且 README 指出无效字段。
- [ ] 8.6 为“纯键盘操作路径”定义稳定诊断码和可定位消息，并补充到 test_纯键盘操作路径.py；运行 python -m unittest discover -s spikes/spike-14-ux-validation-kit/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 8.7 增加“纯键盘操作路径”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-14-ux-validation-kit/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 8.8 在 docs/research/spike-14-ux-validation-kit/comparisons/纯键盘操作路径.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 8.9 在 spikes/spike-14-ux-validation-kit/benchmarks/bench_纯键盘操作路径.py 建立可重复规模阶梯并记录“纯键盘操作路径”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 8.10 在 docs/research/spike-14-ux-validation-kit/findings/纯键盘操作路径.md 总结“纯键盘操作路径”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-14-ux-validation-kit/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

- [ ] 8.11 为该 UX 主题补充可执行任务卡和观察字段，不填写虚构用户结果；验收：docs/research/spike-14-ux-validation-kit/evaluation/topic-08-script.md 明确目标、步骤、观察点。
- [ ] 8.12 组合该主题与相邻关键流程，写出恢复/返回路径原型；验收：spikes/spike-14-ux-validation-kit/prototypes/topic-08.html 每个状态都有可见入口。
- [ ] 8.13 新增空状态、失败状态和取消流程检查；验收：原型每个状态都能回到可继续的主流程。
- [ ] 8.14 为该主题定义键盘路径和焦点顺序清单；验收：docs/research/spike-14-ux-validation-kit/accessibility/topic-08-keyboard.md 列出逐步按键和预期焦点。
- [ ] 8.15 建立两种交互方案的同任务比较表；验收：docs/research/spike-14-ux-validation-kit/comparisons/topic-08-variants.md 用相同任务和观察指标，不写未进行的用户研究结论。
- [ ] 8.16 检查语义标签、表单说明、状态播报和对比度；验收：逐项列出已检查项与尚未实测项。
- [ ] 8.17 把该主题接入本地 prototype index 和 smoke check；运行 python -m unittest discover -s spikes/spike-14-ux-validation-kit/tests -v，验收：页面链接可达、文案状态可识别。
- [ ] 8.18 在 docs/research/spike-14-ux-validation-kit/findings/topic-08-closure.md 汇总可观察证据与待用户验证问题；验收：测试材料完整且明确未执行真实用户研究。
## 9. 屏幕阅读器语义

- [ ] 9.1 在 docs/research/spike-14-ux-validation-kit/topics/屏幕阅读器语义.md 建立“屏幕阅读器语义”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [ ] 9.2 为“屏幕阅读器语义”新增本地有效合成夹具 spikes/spike-14-ux-validation-kit/fixtures/屏幕阅读器语义-valid.json，并在 spikes/spike-14-ux-validation-kit/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-14-ux-validation-kit/fixtures/屏幕阅读器语义-valid.json 可解析。
- [ ] 9.3 在 spikes/spike-14-ux-validation-kit/tests/test_屏幕阅读器语义.py 写预期行为测试，并在 spikes/spike-14-ux-validation-kit/src/屏幕阅读器语义.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-14-ux-validation-kit/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [ ] 9.4 实现 spikes/spike-14-ux-validation-kit/src/屏幕阅读器语义.py 中处理“屏幕阅读器语义”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-14-ux-validation-kit/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [ ] 9.5 新增 spikes/spike-14-ux-validation-kit/fixtures/屏幕阅读器语义-invalid.json 表示“屏幕阅读器语义”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-14-ux-validation-kit/fixtures/屏幕阅读器语义-invalid.json 可解析且 README 指出无效字段。
- [ ] 9.6 为“屏幕阅读器语义”定义稳定诊断码和可定位消息，并补充到 test_屏幕阅读器语义.py；运行 python -m unittest discover -s spikes/spike-14-ux-validation-kit/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 9.7 增加“屏幕阅读器语义”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-14-ux-validation-kit/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 9.8 在 docs/research/spike-14-ux-validation-kit/comparisons/屏幕阅读器语义.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 9.9 在 spikes/spike-14-ux-validation-kit/benchmarks/bench_屏幕阅读器语义.py 建立可重复规模阶梯并记录“屏幕阅读器语义”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 9.10 在 docs/research/spike-14-ux-validation-kit/findings/屏幕阅读器语义.md 总结“屏幕阅读器语义”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-14-ux-validation-kit/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

- [ ] 9.11 为该 UX 主题补充可执行任务卡和观察字段，不填写虚构用户结果；验收：docs/research/spike-14-ux-validation-kit/evaluation/topic-09-script.md 明确目标、步骤、观察点。
- [ ] 9.12 组合该主题与相邻关键流程，写出恢复/返回路径原型；验收：spikes/spike-14-ux-validation-kit/prototypes/topic-09.html 每个状态都有可见入口。
- [ ] 9.13 新增空状态、失败状态和取消流程检查；验收：原型每个状态都能回到可继续的主流程。
- [ ] 9.14 为该主题定义键盘路径和焦点顺序清单；验收：docs/research/spike-14-ux-validation-kit/accessibility/topic-09-keyboard.md 列出逐步按键和预期焦点。
- [ ] 9.15 建立两种交互方案的同任务比较表；验收：docs/research/spike-14-ux-validation-kit/comparisons/topic-09-variants.md 用相同任务和观察指标，不写未进行的用户研究结论。
- [ ] 9.16 检查语义标签、表单说明、状态播报和对比度；验收：逐项列出已检查项与尚未实测项。
- [ ] 9.17 把该主题接入本地 prototype index 和 smoke check；运行 python -m unittest discover -s spikes/spike-14-ux-validation-kit/tests -v，验收：页面链接可达、文案状态可识别。
- [ ] 9.18 在 docs/research/spike-14-ux-validation-kit/findings/topic-09-closure.md 汇总可观察证据与待用户验证问题；验收：测试材料完整且明确未执行真实用户研究。
## 10. 窄屏布局

- [ ] 10.1 在 docs/research/spike-14-ux-validation-kit/topics/窄屏布局.md 建立“窄屏布局”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [ ] 10.2 为“窄屏布局”新增本地有效合成夹具 spikes/spike-14-ux-validation-kit/fixtures/窄屏布局-valid.json，并在 spikes/spike-14-ux-validation-kit/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-14-ux-validation-kit/fixtures/窄屏布局-valid.json 可解析。
- [ ] 10.3 在 spikes/spike-14-ux-validation-kit/tests/test_窄屏布局.py 写预期行为测试，并在 spikes/spike-14-ux-validation-kit/src/窄屏布局.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-14-ux-validation-kit/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [ ] 10.4 实现 spikes/spike-14-ux-validation-kit/src/窄屏布局.py 中处理“窄屏布局”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-14-ux-validation-kit/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [ ] 10.5 新增 spikes/spike-14-ux-validation-kit/fixtures/窄屏布局-invalid.json 表示“窄屏布局”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-14-ux-validation-kit/fixtures/窄屏布局-invalid.json 可解析且 README 指出无效字段。
- [ ] 10.6 为“窄屏布局”定义稳定诊断码和可定位消息，并补充到 test_窄屏布局.py；运行 python -m unittest discover -s spikes/spike-14-ux-validation-kit/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 10.7 增加“窄屏布局”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-14-ux-validation-kit/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 10.8 在 docs/research/spike-14-ux-validation-kit/comparisons/窄屏布局.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 10.9 在 spikes/spike-14-ux-validation-kit/benchmarks/bench_窄屏布局.py 建立可重复规模阶梯并记录“窄屏布局”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 10.10 在 docs/research/spike-14-ux-validation-kit/findings/窄屏布局.md 总结“窄屏布局”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-14-ux-validation-kit/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

- [ ] 10.11 为该 UX 主题补充可执行任务卡和观察字段，不填写虚构用户结果；验收：docs/research/spike-14-ux-validation-kit/evaluation/topic-10-script.md 明确目标、步骤、观察点。
- [ ] 10.12 组合该主题与相邻关键流程，写出恢复/返回路径原型；验收：spikes/spike-14-ux-validation-kit/prototypes/topic-10.html 每个状态都有可见入口。
- [ ] 10.13 新增空状态、失败状态和取消流程检查；验收：原型每个状态都能回到可继续的主流程。
- [ ] 10.14 为该主题定义键盘路径和焦点顺序清单；验收：docs/research/spike-14-ux-validation-kit/accessibility/topic-10-keyboard.md 列出逐步按键和预期焦点。
- [ ] 10.15 建立两种交互方案的同任务比较表；验收：docs/research/spike-14-ux-validation-kit/comparisons/topic-10-variants.md 用相同任务和观察指标，不写未进行的用户研究结论。
- [ ] 10.16 检查语义标签、表单说明、状态播报和对比度；验收：逐项列出已检查项与尚未实测项。
- [ ] 10.17 把该主题接入本地 prototype index 和 smoke check；运行 python -m unittest discover -s spikes/spike-14-ux-validation-kit/tests -v，验收：页面链接可达、文案状态可识别。
- [ ] 10.18 在 docs/research/spike-14-ux-validation-kit/findings/topic-10-closure.md 汇总可观察证据与待用户验证问题；验收：测试材料完整且明确未执行真实用户研究。
## 11. 色彩对比和主题

- [ ] 11.1 在 docs/research/spike-14-ux-validation-kit/topics/色彩对比和主题.md 建立“色彩对比和主题”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [ ] 11.2 为“色彩对比和主题”新增本地有效合成夹具 spikes/spike-14-ux-validation-kit/fixtures/色彩对比和主题-valid.json，并在 spikes/spike-14-ux-validation-kit/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-14-ux-validation-kit/fixtures/色彩对比和主题-valid.json 可解析。
- [ ] 11.3 在 spikes/spike-14-ux-validation-kit/tests/test_色彩对比和主题.py 写预期行为测试，并在 spikes/spike-14-ux-validation-kit/src/色彩对比和主题.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-14-ux-validation-kit/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [ ] 11.4 实现 spikes/spike-14-ux-validation-kit/src/色彩对比和主题.py 中处理“色彩对比和主题”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-14-ux-validation-kit/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [ ] 11.5 新增 spikes/spike-14-ux-validation-kit/fixtures/色彩对比和主题-invalid.json 表示“色彩对比和主题”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-14-ux-validation-kit/fixtures/色彩对比和主题-invalid.json 可解析且 README 指出无效字段。
- [ ] 11.6 为“色彩对比和主题”定义稳定诊断码和可定位消息，并补充到 test_色彩对比和主题.py；运行 python -m unittest discover -s spikes/spike-14-ux-validation-kit/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 11.7 增加“色彩对比和主题”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-14-ux-validation-kit/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 11.8 在 docs/research/spike-14-ux-validation-kit/comparisons/色彩对比和主题.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 11.9 在 spikes/spike-14-ux-validation-kit/benchmarks/bench_色彩对比和主题.py 建立可重复规模阶梯并记录“色彩对比和主题”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 11.10 在 docs/research/spike-14-ux-validation-kit/findings/色彩对比和主题.md 总结“色彩对比和主题”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-14-ux-validation-kit/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

- [ ] 11.11 为该 UX 主题补充可执行任务卡和观察字段，不填写虚构用户结果；验收：docs/research/spike-14-ux-validation-kit/evaluation/topic-11-script.md 明确目标、步骤、观察点。
- [ ] 11.12 组合该主题与相邻关键流程，写出恢复/返回路径原型；验收：spikes/spike-14-ux-validation-kit/prototypes/topic-11.html 每个状态都有可见入口。
- [ ] 11.13 新增空状态、失败状态和取消流程检查；验收：原型每个状态都能回到可继续的主流程。
- [ ] 11.14 为该主题定义键盘路径和焦点顺序清单；验收：docs/research/spike-14-ux-validation-kit/accessibility/topic-11-keyboard.md 列出逐步按键和预期焦点。
- [ ] 11.15 建立两种交互方案的同任务比较表；验收：docs/research/spike-14-ux-validation-kit/comparisons/topic-11-variants.md 用相同任务和观察指标，不写未进行的用户研究结论。
- [ ] 11.16 检查语义标签、表单说明、状态播报和对比度；验收：逐项列出已检查项与尚未实测项。
- [ ] 11.17 把该主题接入本地 prototype index 和 smoke check；运行 python -m unittest discover -s spikes/spike-14-ux-validation-kit/tests -v，验收：页面链接可达、文案状态可识别。
- [ ] 11.18 在 docs/research/spike-14-ux-validation-kit/findings/topic-11-closure.md 汇总可观察证据与待用户验证问题；验收：测试材料完整且明确未执行真实用户研究。
## 12. reduced motion 偏好

- [ ] 12.1 在 docs/research/spike-14-ux-validation-kit/topics/reduced-motion-偏好.md 建立“reduced motion 偏好”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [ ] 12.2 为“reduced motion 偏好”新增本地有效合成夹具 spikes/spike-14-ux-validation-kit/fixtures/reduced-motion-偏好-valid.json，并在 spikes/spike-14-ux-validation-kit/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-14-ux-validation-kit/fixtures/reduced-motion-偏好-valid.json 可解析。
- [ ] 12.3 在 spikes/spike-14-ux-validation-kit/tests/test_reduced_motion_偏好.py 写预期行为测试，并在 spikes/spike-14-ux-validation-kit/src/reduced_motion_偏好.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-14-ux-validation-kit/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [ ] 12.4 实现 spikes/spike-14-ux-validation-kit/src/reduced_motion_偏好.py 中处理“reduced motion 偏好”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-14-ux-validation-kit/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [ ] 12.5 新增 spikes/spike-14-ux-validation-kit/fixtures/reduced-motion-偏好-invalid.json 表示“reduced motion 偏好”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-14-ux-validation-kit/fixtures/reduced-motion-偏好-invalid.json 可解析且 README 指出无效字段。
- [ ] 12.6 为“reduced motion 偏好”定义稳定诊断码和可定位消息，并补充到 test_reduced_motion_偏好.py；运行 python -m unittest discover -s spikes/spike-14-ux-validation-kit/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 12.7 增加“reduced motion 偏好”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-14-ux-validation-kit/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 12.8 在 docs/research/spike-14-ux-validation-kit/comparisons/reduced-motion-偏好.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 12.9 在 spikes/spike-14-ux-validation-kit/benchmarks/bench_reduced_motion_偏好.py 建立可重复规模阶梯并记录“reduced motion 偏好”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 12.10 在 docs/research/spike-14-ux-validation-kit/findings/reduced-motion-偏好.md 总结“reduced motion 偏好”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-14-ux-validation-kit/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

- [ ] 12.11 为该 UX 主题补充可执行任务卡和观察字段，不填写虚构用户结果；验收：docs/research/spike-14-ux-validation-kit/evaluation/topic-12-script.md 明确目标、步骤、观察点。
- [ ] 12.12 组合该主题与相邻关键流程，写出恢复/返回路径原型；验收：spikes/spike-14-ux-validation-kit/prototypes/topic-12.html 每个状态都有可见入口。
- [ ] 12.13 新增空状态、失败状态和取消流程检查；验收：原型每个状态都能回到可继续的主流程。
- [ ] 12.14 为该主题定义键盘路径和焦点顺序清单；验收：docs/research/spike-14-ux-validation-kit/accessibility/topic-12-keyboard.md 列出逐步按键和预期焦点。
- [ ] 12.15 建立两种交互方案的同任务比较表；验收：docs/research/spike-14-ux-validation-kit/comparisons/topic-12-variants.md 用相同任务和观察指标，不写未进行的用户研究结论。
- [ ] 12.16 检查语义标签、表单说明、状态播报和对比度；验收：逐项列出已检查项与尚未实测项。
- [ ] 12.17 把该主题接入本地 prototype index 和 smoke check；运行 python -m unittest discover -s spikes/spike-14-ux-validation-kit/tests -v，验收：页面链接可达、文案状态可识别。
- [ ] 12.18 在 docs/research/spike-14-ux-validation-kit/findings/topic-12-closure.md 汇总可观察证据与待用户验证问题；验收：测试材料完整且明确未执行真实用户研究。
## 13. 空白、加载和失败状态

- [ ] 13.1 在 docs/research/spike-14-ux-validation-kit/topics/空白加载和失败状态.md 建立“空白、加载和失败状态”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [ ] 13.2 为“空白、加载和失败状态”新增本地有效合成夹具 spikes/spike-14-ux-validation-kit/fixtures/空白加载和失败状态-valid.json，并在 spikes/spike-14-ux-validation-kit/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-14-ux-validation-kit/fixtures/空白加载和失败状态-valid.json 可解析。
- [ ] 13.3 在 spikes/spike-14-ux-validation-kit/tests/test_空白加载和失败状态.py 写预期行为测试，并在 spikes/spike-14-ux-validation-kit/src/空白加载和失败状态.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-14-ux-validation-kit/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [ ] 13.4 实现 spikes/spike-14-ux-validation-kit/src/空白加载和失败状态.py 中处理“空白、加载和失败状态”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-14-ux-validation-kit/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [ ] 13.5 新增 spikes/spike-14-ux-validation-kit/fixtures/空白加载和失败状态-invalid.json 表示“空白、加载和失败状态”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-14-ux-validation-kit/fixtures/空白加载和失败状态-invalid.json 可解析且 README 指出无效字段。
- [ ] 13.6 为“空白、加载和失败状态”定义稳定诊断码和可定位消息，并补充到 test_空白加载和失败状态.py；运行 python -m unittest discover -s spikes/spike-14-ux-validation-kit/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 13.7 增加“空白、加载和失败状态”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-14-ux-validation-kit/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 13.8 在 docs/research/spike-14-ux-validation-kit/comparisons/空白加载和失败状态.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 13.9 在 spikes/spike-14-ux-validation-kit/benchmarks/bench_空白加载和失败状态.py 建立可重复规模阶梯并记录“空白、加载和失败状态”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 13.10 在 docs/research/spike-14-ux-validation-kit/findings/空白加载和失败状态.md 总结“空白、加载和失败状态”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-14-ux-validation-kit/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

- [ ] 13.11 为该 UX 主题补充可执行任务卡和观察字段，不填写虚构用户结果；验收：docs/research/spike-14-ux-validation-kit/evaluation/topic-13-script.md 明确目标、步骤、观察点。
- [ ] 13.12 组合该主题与相邻关键流程，写出恢复/返回路径原型；验收：spikes/spike-14-ux-validation-kit/prototypes/topic-13.html 每个状态都有可见入口。
- [ ] 13.13 新增空状态、失败状态和取消流程检查；验收：原型每个状态都能回到可继续的主流程。
- [ ] 13.14 为该主题定义键盘路径和焦点顺序清单；验收：docs/research/spike-14-ux-validation-kit/accessibility/topic-13-keyboard.md 列出逐步按键和预期焦点。
- [ ] 13.15 建立两种交互方案的同任务比较表；验收：docs/research/spike-14-ux-validation-kit/comparisons/topic-13-variants.md 用相同任务和观察指标，不写未进行的用户研究结论。
- [ ] 13.16 检查语义标签、表单说明、状态播报和对比度；验收：逐项列出已检查项与尚未实测项。
- [ ] 13.17 把该主题接入本地 prototype index 和 smoke check；运行 python -m unittest discover -s spikes/spike-14-ux-validation-kit/tests -v，验收：页面链接可达、文案状态可识别。
- [ ] 13.18 在 docs/research/spike-14-ux-validation-kit/findings/topic-13-closure.md 汇总可观察证据与待用户验证问题；验收：测试材料完整且明确未执行真实用户研究。
## 14. 数据流图缩放与总览

- [ ] 14.1 在 docs/research/spike-14-ux-validation-kit/topics/数据流图缩放与总览.md 建立“数据流图缩放与总览”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [ ] 14.2 为“数据流图缩放与总览”新增本地有效合成夹具 spikes/spike-14-ux-validation-kit/fixtures/数据流图缩放与总览-valid.json，并在 spikes/spike-14-ux-validation-kit/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-14-ux-validation-kit/fixtures/数据流图缩放与总览-valid.json 可解析。
- [ ] 14.3 在 spikes/spike-14-ux-validation-kit/tests/test_数据流图缩放与总览.py 写预期行为测试，并在 spikes/spike-14-ux-validation-kit/src/数据流图缩放与总览.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-14-ux-validation-kit/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [ ] 14.4 实现 spikes/spike-14-ux-validation-kit/src/数据流图缩放与总览.py 中处理“数据流图缩放与总览”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-14-ux-validation-kit/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [ ] 14.5 新增 spikes/spike-14-ux-validation-kit/fixtures/数据流图缩放与总览-invalid.json 表示“数据流图缩放与总览”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-14-ux-validation-kit/fixtures/数据流图缩放与总览-invalid.json 可解析且 README 指出无效字段。
- [ ] 14.6 为“数据流图缩放与总览”定义稳定诊断码和可定位消息，并补充到 test_数据流图缩放与总览.py；运行 python -m unittest discover -s spikes/spike-14-ux-validation-kit/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 14.7 增加“数据流图缩放与总览”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-14-ux-validation-kit/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 14.8 在 docs/research/spike-14-ux-validation-kit/comparisons/数据流图缩放与总览.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 14.9 在 spikes/spike-14-ux-validation-kit/benchmarks/bench_数据流图缩放与总览.py 建立可重复规模阶梯并记录“数据流图缩放与总览”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 14.10 在 docs/research/spike-14-ux-validation-kit/findings/数据流图缩放与总览.md 总结“数据流图缩放与总览”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-14-ux-validation-kit/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

- [ ] 14.11 为该 UX 主题补充可执行任务卡和观察字段，不填写虚构用户结果；验收：docs/research/spike-14-ux-validation-kit/evaluation/topic-14-script.md 明确目标、步骤、观察点。
- [ ] 14.12 组合该主题与相邻关键流程，写出恢复/返回路径原型；验收：spikes/spike-14-ux-validation-kit/prototypes/topic-14.html 每个状态都有可见入口。
- [ ] 14.13 新增空状态、失败状态和取消流程检查；验收：原型每个状态都能回到可继续的主流程。
- [ ] 14.14 为该主题定义键盘路径和焦点顺序清单；验收：docs/research/spike-14-ux-validation-kit/accessibility/topic-14-keyboard.md 列出逐步按键和预期焦点。
- [ ] 14.15 建立两种交互方案的同任务比较表；验收：docs/research/spike-14-ux-validation-kit/comparisons/topic-14-variants.md 用相同任务和观察指标，不写未进行的用户研究结论。
- [ ] 14.16 检查语义标签、表单说明、状态播报和对比度；验收：逐项列出已检查项与尚未实测项。
- [ ] 14.17 把该主题接入本地 prototype index 和 smoke check；运行 python -m unittest discover -s spikes/spike-14-ux-validation-kit/tests -v，验收：页面链接可达、文案状态可识别。
- [ ] 14.18 在 docs/research/spike-14-ux-validation-kit/findings/topic-14-closure.md 汇总可观察证据与待用户验证问题；验收：测试材料完整且明确未执行真实用户研究。
## 15. 方案对比表交互

- [ ] 15.1 在 docs/research/spike-14-ux-validation-kit/topics/方案对比表交互.md 建立“方案对比表交互”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [ ] 15.2 为“方案对比表交互”新增本地有效合成夹具 spikes/spike-14-ux-validation-kit/fixtures/方案对比表交互-valid.json，并在 spikes/spike-14-ux-validation-kit/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-14-ux-validation-kit/fixtures/方案对比表交互-valid.json 可解析。
- [ ] 15.3 在 spikes/spike-14-ux-validation-kit/tests/test_方案对比表交互.py 写预期行为测试，并在 spikes/spike-14-ux-validation-kit/src/方案对比表交互.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-14-ux-validation-kit/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [ ] 15.4 实现 spikes/spike-14-ux-validation-kit/src/方案对比表交互.py 中处理“方案对比表交互”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-14-ux-validation-kit/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [ ] 15.5 新增 spikes/spike-14-ux-validation-kit/fixtures/方案对比表交互-invalid.json 表示“方案对比表交互”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-14-ux-validation-kit/fixtures/方案对比表交互-invalid.json 可解析且 README 指出无效字段。
- [ ] 15.6 为“方案对比表交互”定义稳定诊断码和可定位消息，并补充到 test_方案对比表交互.py；运行 python -m unittest discover -s spikes/spike-14-ux-validation-kit/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 15.7 增加“方案对比表交互”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-14-ux-validation-kit/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 15.8 在 docs/research/spike-14-ux-validation-kit/comparisons/方案对比表交互.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 15.9 在 spikes/spike-14-ux-validation-kit/benchmarks/bench_方案对比表交互.py 建立可重复规模阶梯并记录“方案对比表交互”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 15.10 在 docs/research/spike-14-ux-validation-kit/findings/方案对比表交互.md 总结“方案对比表交互”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-14-ux-validation-kit/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

- [ ] 15.11 为该 UX 主题补充可执行任务卡和观察字段，不填写虚构用户结果；验收：docs/research/spike-14-ux-validation-kit/evaluation/topic-15-script.md 明确目标、步骤、观察点。
- [ ] 15.12 组合该主题与相邻关键流程，写出恢复/返回路径原型；验收：spikes/spike-14-ux-validation-kit/prototypes/topic-15.html 每个状态都有可见入口。
- [ ] 15.13 新增空状态、失败状态和取消流程检查；验收：原型每个状态都能回到可继续的主流程。
- [ ] 15.14 为该主题定义键盘路径和焦点顺序清单；验收：docs/research/spike-14-ux-validation-kit/accessibility/topic-15-keyboard.md 列出逐步按键和预期焦点。
- [ ] 15.15 建立两种交互方案的同任务比较表；验收：docs/research/spike-14-ux-validation-kit/comparisons/topic-15-variants.md 用相同任务和观察指标，不写未进行的用户研究结论。
- [ ] 15.16 检查语义标签、表单说明、状态播报和对比度；验收：逐项列出已检查项与尚未实测项。
- [ ] 15.17 把该主题接入本地 prototype index 和 smoke check；运行 python -m unittest discover -s spikes/spike-14-ux-validation-kit/tests -v，验收：页面链接可达、文案状态可识别。
- [ ] 15.18 在 docs/research/spike-14-ux-validation-kit/findings/topic-15-closure.md 汇总可观察证据与待用户验证问题；验收：测试材料完整且明确未执行真实用户研究。
## 16. 用户研究任务和脚本

- [ ] 16.1 在 docs/research/spike-14-ux-validation-kit/topics/用户研究任务和脚本.md 建立“用户研究任务和脚本”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [ ] 16.2 为“用户研究任务和脚本”新增本地有效合成夹具 spikes/spike-14-ux-validation-kit/fixtures/用户研究任务和脚本-valid.json，并在 spikes/spike-14-ux-validation-kit/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-14-ux-validation-kit/fixtures/用户研究任务和脚本-valid.json 可解析。
- [ ] 16.3 在 spikes/spike-14-ux-validation-kit/tests/test_用户研究任务和脚本.py 写预期行为测试，并在 spikes/spike-14-ux-validation-kit/src/用户研究任务和脚本.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-14-ux-validation-kit/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [ ] 16.4 实现 spikes/spike-14-ux-validation-kit/src/用户研究任务和脚本.py 中处理“用户研究任务和脚本”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-14-ux-validation-kit/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [ ] 16.5 新增 spikes/spike-14-ux-validation-kit/fixtures/用户研究任务和脚本-invalid.json 表示“用户研究任务和脚本”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-14-ux-validation-kit/fixtures/用户研究任务和脚本-invalid.json 可解析且 README 指出无效字段。
- [ ] 16.6 为“用户研究任务和脚本”定义稳定诊断码和可定位消息，并补充到 test_用户研究任务和脚本.py；运行 python -m unittest discover -s spikes/spike-14-ux-validation-kit/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 16.7 增加“用户研究任务和脚本”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-14-ux-validation-kit/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 16.8 在 docs/research/spike-14-ux-validation-kit/comparisons/用户研究任务和脚本.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 16.9 在 spikes/spike-14-ux-validation-kit/benchmarks/bench_用户研究任务和脚本.py 建立可重复规模阶梯并记录“用户研究任务和脚本”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 16.10 在 docs/research/spike-14-ux-validation-kit/findings/用户研究任务和脚本.md 总结“用户研究任务和脚本”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-14-ux-validation-kit/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

- [ ] 16.11 为该 UX 主题补充可执行任务卡和观察字段，不填写虚构用户结果；验收：docs/research/spike-14-ux-validation-kit/evaluation/topic-16-script.md 明确目标、步骤、观察点。
- [ ] 16.12 组合该主题与相邻关键流程，写出恢复/返回路径原型；验收：spikes/spike-14-ux-validation-kit/prototypes/topic-16.html 每个状态都有可见入口。
- [ ] 16.13 新增空状态、失败状态和取消流程检查；验收：原型每个状态都能回到可继续的主流程。
- [ ] 16.14 为该主题定义键盘路径和焦点顺序清单；验收：docs/research/spike-14-ux-validation-kit/accessibility/topic-16-keyboard.md 列出逐步按键和预期焦点。
- [ ] 16.15 建立两种交互方案的同任务比较表；验收：docs/research/spike-14-ux-validation-kit/comparisons/topic-16-variants.md 用相同任务和观察指标，不写未进行的用户研究结论。
- [ ] 16.16 检查语义标签、表单说明、状态播报和对比度；验收：逐项列出已检查项与尚未实测项。
- [ ] 16.17 把该主题接入本地 prototype index 和 smoke check；运行 python -m unittest discover -s spikes/spike-14-ux-validation-kit/tests -v，验收：页面链接可达、文案状态可识别。
- [ ] 16.18 在 docs/research/spike-14-ux-validation-kit/findings/topic-16-closure.md 汇总可观察证据与待用户验证问题；验收：测试材料完整且明确未执行真实用户研究。
## 17. 本地 HTML 交互原型

- [ ] 17.1 在 docs/research/spike-14-ux-validation-kit/topics/本地-html-交互原型.md 建立“本地 HTML 交互原型”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [ ] 17.2 为“本地 HTML 交互原型”新增本地有效合成夹具 spikes/spike-14-ux-validation-kit/fixtures/本地-html-交互原型-valid.json，并在 spikes/spike-14-ux-validation-kit/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-14-ux-validation-kit/fixtures/本地-html-交互原型-valid.json 可解析。
- [ ] 17.3 在 spikes/spike-14-ux-validation-kit/tests/test_本地_html_交互原型.py 写预期行为测试，并在 spikes/spike-14-ux-validation-kit/src/本地_html_交互原型.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-14-ux-validation-kit/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [ ] 17.4 实现 spikes/spike-14-ux-validation-kit/src/本地_html_交互原型.py 中处理“本地 HTML 交互原型”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-14-ux-validation-kit/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [ ] 17.5 新增 spikes/spike-14-ux-validation-kit/fixtures/本地-html-交互原型-invalid.json 表示“本地 HTML 交互原型”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-14-ux-validation-kit/fixtures/本地-html-交互原型-invalid.json 可解析且 README 指出无效字段。
- [ ] 17.6 为“本地 HTML 交互原型”定义稳定诊断码和可定位消息，并补充到 test_本地_html_交互原型.py；运行 python -m unittest discover -s spikes/spike-14-ux-validation-kit/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 17.7 增加“本地 HTML 交互原型”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-14-ux-validation-kit/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 17.8 在 docs/research/spike-14-ux-validation-kit/comparisons/本地-html-交互原型.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 17.9 在 spikes/spike-14-ux-validation-kit/benchmarks/bench_本地_html_交互原型.py 建立可重复规模阶梯并记录“本地 HTML 交互原型”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 17.10 在 docs/research/spike-14-ux-validation-kit/findings/本地-html-交互原型.md 总结“本地 HTML 交互原型”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-14-ux-validation-kit/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

- [ ] 17.11 为该 UX 主题补充可执行任务卡和观察字段，不填写虚构用户结果；验收：docs/research/spike-14-ux-validation-kit/evaluation/topic-17-script.md 明确目标、步骤、观察点。
- [ ] 17.12 组合该主题与相邻关键流程，写出恢复/返回路径原型；验收：spikes/spike-14-ux-validation-kit/prototypes/topic-17.html 每个状态都有可见入口。
- [ ] 17.13 新增空状态、失败状态和取消流程检查；验收：原型每个状态都能回到可继续的主流程。
- [ ] 17.14 为该主题定义键盘路径和焦点顺序清单；验收：docs/research/spike-14-ux-validation-kit/accessibility/topic-17-keyboard.md 列出逐步按键和预期焦点。
- [ ] 17.15 建立两种交互方案的同任务比较表；验收：docs/research/spike-14-ux-validation-kit/comparisons/topic-17-variants.md 用相同任务和观察指标，不写未进行的用户研究结论。
- [ ] 17.16 检查语义标签、表单说明、状态播报和对比度；验收：逐项列出已检查项与尚未实测项。
- [ ] 17.17 把该主题接入本地 prototype index 和 smoke check；运行 python -m unittest discover -s spikes/spike-14-ux-validation-kit/tests -v，验收：页面链接可达、文案状态可识别。
- [ ] 17.18 在 docs/research/spike-14-ux-validation-kit/findings/topic-17-closure.md 汇总可观察证据与待用户验证问题；验收：测试材料完整且明确未执行真实用户研究。
## 18. 任务成功指标与观察记录模板

- [ ] 18.1 在 docs/research/spike-14-ux-validation-kit/topics/任务成功指标与观察记录模板.md 建立“任务成功指标与观察记录模板”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [ ] 18.2 为“任务成功指标与观察记录模板”新增本地有效合成夹具 spikes/spike-14-ux-validation-kit/fixtures/任务成功指标与观察记录模板-valid.json，并在 spikes/spike-14-ux-validation-kit/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-14-ux-validation-kit/fixtures/任务成功指标与观察记录模板-valid.json 可解析。
- [ ] 18.3 在 spikes/spike-14-ux-validation-kit/tests/test_任务成功指标与观察记录模板.py 写预期行为测试，并在 spikes/spike-14-ux-validation-kit/src/任务成功指标与观察记录模板.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-14-ux-validation-kit/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [ ] 18.4 实现 spikes/spike-14-ux-validation-kit/src/任务成功指标与观察记录模板.py 中处理“任务成功指标与观察记录模板”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-14-ux-validation-kit/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [ ] 18.5 新增 spikes/spike-14-ux-validation-kit/fixtures/任务成功指标与观察记录模板-invalid.json 表示“任务成功指标与观察记录模板”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-14-ux-validation-kit/fixtures/任务成功指标与观察记录模板-invalid.json 可解析且 README 指出无效字段。
- [ ] 18.6 为“任务成功指标与观察记录模板”定义稳定诊断码和可定位消息，并补充到 test_任务成功指标与观察记录模板.py；运行 python -m unittest discover -s spikes/spike-14-ux-validation-kit/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 18.7 增加“任务成功指标与观察记录模板”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-14-ux-validation-kit/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 18.8 在 docs/research/spike-14-ux-validation-kit/comparisons/任务成功指标与观察记录模板.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 18.9 在 spikes/spike-14-ux-validation-kit/benchmarks/bench_任务成功指标与观察记录模板.py 建立可重复规模阶梯并记录“任务成功指标与观察记录模板”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 18.10 在 docs/research/spike-14-ux-validation-kit/findings/任务成功指标与观察记录模板.md 总结“任务成功指标与观察记录模板”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-14-ux-validation-kit/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

- [ ] 18.11 为该 UX 主题补充可执行任务卡和观察字段，不填写虚构用户结果；验收：docs/research/spike-14-ux-validation-kit/evaluation/topic-18-script.md 明确目标、步骤、观察点。
- [ ] 18.12 组合该主题与相邻关键流程，写出恢复/返回路径原型；验收：spikes/spike-14-ux-validation-kit/prototypes/topic-18.html 每个状态都有可见入口。
- [ ] 18.13 新增空状态、失败状态和取消流程检查；验收：原型每个状态都能回到可继续的主流程。
- [ ] 18.14 为该主题定义键盘路径和焦点顺序清单；验收：docs/research/spike-14-ux-validation-kit/accessibility/topic-18-keyboard.md 列出逐步按键和预期焦点。
- [ ] 18.15 建立两种交互方案的同任务比较表；验收：docs/research/spike-14-ux-validation-kit/comparisons/topic-18-variants.md 用相同任务和观察指标，不写未进行的用户研究结论。
- [ ] 18.16 检查语义标签、表单说明、状态播报和对比度；验收：逐项列出已检查项与尚未实测项。
- [ ] 18.17 把该主题接入本地 prototype index 和 smoke check；运行 python -m unittest discover -s spikes/spike-14-ux-validation-kit/tests -v，验收：页面链接可达、文案状态可识别。
- [ ] 18.18 在 docs/research/spike-14-ux-validation-kit/findings/topic-18-closure.md 汇总可观察证据与待用户验证问题；验收：测试材料完整且明确未执行真实用户研究。
## 19. 证据结论和后续优先级

- [ ] 19.1 在 docs/research/spike-14-ux-validation-kit/topics/证据结论和后续优先级.md 建立“证据结论和后续优先级”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [ ] 19.2 为“证据结论和后续优先级”新增本地有效合成夹具 spikes/spike-14-ux-validation-kit/fixtures/证据结论和后续优先级-valid.json，并在 spikes/spike-14-ux-validation-kit/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-14-ux-validation-kit/fixtures/证据结论和后续优先级-valid.json 可解析。
- [ ] 19.3 在 spikes/spike-14-ux-validation-kit/tests/test_证据结论和后续优先级.py 写预期行为测试，并在 spikes/spike-14-ux-validation-kit/src/证据结论和后续优先级.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-14-ux-validation-kit/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [ ] 19.4 实现 spikes/spike-14-ux-validation-kit/src/证据结论和后续优先级.py 中处理“证据结论和后续优先级”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-14-ux-validation-kit/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [ ] 19.5 新增 spikes/spike-14-ux-validation-kit/fixtures/证据结论和后续优先级-invalid.json 表示“证据结论和后续优先级”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-14-ux-validation-kit/fixtures/证据结论和后续优先级-invalid.json 可解析且 README 指出无效字段。
- [ ] 19.6 为“证据结论和后续优先级”定义稳定诊断码和可定位消息，并补充到 test_证据结论和后续优先级.py；运行 python -m unittest discover -s spikes/spike-14-ux-validation-kit/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 19.7 增加“证据结论和后续优先级”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-14-ux-validation-kit/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 19.8 在 docs/research/spike-14-ux-validation-kit/comparisons/证据结论和后续优先级.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 19.9 在 spikes/spike-14-ux-validation-kit/benchmarks/bench_证据结论和后续优先级.py 建立可重复规模阶梯并记录“证据结论和后续优先级”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 19.10 在 docs/research/spike-14-ux-validation-kit/findings/证据结论和后续优先级.md 总结“证据结论和后续优先级”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-14-ux-validation-kit/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

- [ ] 19.11 为该 UX 主题补充可执行任务卡和观察字段，不填写虚构用户结果；验收：docs/research/spike-14-ux-validation-kit/evaluation/topic-19-script.md 明确目标、步骤、观察点。
- [ ] 19.12 组合该主题与相邻关键流程，写出恢复/返回路径原型；验收：spikes/spike-14-ux-validation-kit/prototypes/topic-19.html 每个状态都有可见入口。
- [ ] 19.13 新增空状态、失败状态和取消流程检查；验收：原型每个状态都能回到可继续的主流程。
- [ ] 19.14 为该主题定义键盘路径和焦点顺序清单；验收：docs/research/spike-14-ux-validation-kit/accessibility/topic-19-keyboard.md 列出逐步按键和预期焦点。
- [ ] 19.15 建立两种交互方案的同任务比较表；验收：docs/research/spike-14-ux-validation-kit/comparisons/topic-19-variants.md 用相同任务和观察指标，不写未进行的用户研究结论。
- [ ] 19.16 检查语义标签、表单说明、状态播报和对比度；验收：逐项列出已检查项与尚未实测项。
- [ ] 19.17 把该主题接入本地 prototype index 和 smoke check；运行 python -m unittest discover -s spikes/spike-14-ux-validation-kit/tests -v，验收：页面链接可达、文案状态可识别。
- [ ] 19.18 在 docs/research/spike-14-ux-validation-kit/findings/topic-19-closure.md 汇总可观察证据与待用户验证问题；验收：测试材料完整且明确未执行真实用户研究。
## Workflow follow-up

- Review the research and prototype outputs before archiving the change.
