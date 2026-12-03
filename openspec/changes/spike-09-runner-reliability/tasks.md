# Tasks

## 1. runner 状态转换表

- [x] 1.1 在 docs/research/spike-09-runner-reliability/topics/runner-状态转换表.md 建立“runner 状态转换表”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [x] 1.2 为“runner 状态转换表”新增本地有效合成夹具 spikes/spike-09-runner-reliability/fixtures/runner-状态转换表-valid.json，并在 spikes/spike-09-runner-reliability/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-09-runner-reliability/fixtures/runner-状态转换表-valid.json 可解析。
- [x] 1.3 在 spikes/spike-09-runner-reliability/tests/test_runner_状态转换表.py 写预期行为测试，并在 spikes/spike-09-runner-reliability/src/runner_状态转换表.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [x] 1.4 实现 spikes/spike-09-runner-reliability/src/runner_状态转换表.py 中处理“runner 状态转换表”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [x] 1.5 新增 spikes/spike-09-runner-reliability/fixtures/runner-状态转换表-invalid.json 表示“runner 状态转换表”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-09-runner-reliability/fixtures/runner-状态转换表-invalid.json 可解析且 README 指出无效字段。
- [x] 1.6 为“runner 状态转换表”定义稳定诊断码和可定位消息，并补充到 test_runner_状态转换表.py；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [x] 1.7 增加“runner 状态转换表”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [x] 1.8 在 docs/research/spike-09-runner-reliability/comparisons/runner-状态转换表.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [x] 1.9 在 spikes/spike-09-runner-reliability/benchmarks/bench_runner_状态转换表.py 建立可重复规模阶梯并记录“runner 状态转换表”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [x] 1.10 在 docs/research/spike-09-runner-reliability/findings/runner-状态转换表.md 总结“runner 状态转换表”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

- [x] 1.11 为该主题生成固定种子的 request sequence，混合成功、取消、超时和重试；验收：spikes/spike-09-runner-reliability/fixtures/mutations/topic-01.json 可重复生成。
- [x] 1.12 组合该主题与 CLI/HTTP 两个 adapter，新增 parity 测试；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：同一 synthetic request 的结果和 error code 一致。
- [x] 1.13 加入并发请求、截止时间竞态和重复 idempotency key 的边界；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：请求上下文隔离且终态唯一。
- [x] 1.14 在 docs/research/spike-09-runner-reliability/comparisons/topic-01-failure-matrix.md 比较瞬时与永久失败策略；验收：每个类别有重试决定和依据。
- [x] 1.15 在 spikes/spike-09-runner-reliability/benchmarks/topic-01-scale.py 模拟 10、100、1000 个本地请求；验收：计数、排队和失败结果输出为机器可读数据。
- [x] 1.16 为该主题加入 token 脱敏、stdout 截断和异常清理的安全测试；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：合成凭据片段不出现在日志输出。
- [x] 1.17 新增从 dispatch 到取消/收尾的端到端故障场景；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：子进程状态和 runner 终态均可预测。
- [x] 1.18 在 docs/research/spike-09-runner-reliability/findings/topic-01-closure.md 汇总故障注入证据与缺口；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：复现命令可执行且完整 suite 通过。
## 2. 并发启动的串行与并行语义

- [x] 2.1 在 docs/research/spike-09-runner-reliability/topics/并发启动的串行与并行语义.md 建立“并发启动的串行与并行语义”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [x] 2.2 为“并发启动的串行与并行语义”新增本地有效合成夹具 spikes/spike-09-runner-reliability/fixtures/并发启动的串行与并行语义-valid.json，并在 spikes/spike-09-runner-reliability/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-09-runner-reliability/fixtures/并发启动的串行与并行语义-valid.json 可解析。
- [x] 2.3 在 spikes/spike-09-runner-reliability/tests/test_并发启动的串行与并行语义.py 写预期行为测试，并在 spikes/spike-09-runner-reliability/src/并发启动的串行与并行语义.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [x] 2.4 实现 spikes/spike-09-runner-reliability/src/并发启动的串行与并行语义.py 中处理“并发启动的串行与并行语义”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [x] 2.5 新增 spikes/spike-09-runner-reliability/fixtures/并发启动的串行与并行语义-invalid.json 表示“并发启动的串行与并行语义”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-09-runner-reliability/fixtures/并发启动的串行与并行语义-invalid.json 可解析且 README 指出无效字段。
- [x] 2.6 为“并发启动的串行与并行语义”定义稳定诊断码和可定位消息，并补充到 test_并发启动的串行与并行语义.py；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [x] 2.7 增加“并发启动的串行与并行语义”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [x] 2.8 在 docs/research/spike-09-runner-reliability/comparisons/并发启动的串行与并行语义.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [x] 2.9 在 spikes/spike-09-runner-reliability/benchmarks/bench_并发启动的串行与并行语义.py 建立可重复规模阶梯并记录“并发启动的串行与并行语义”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [x] 2.10 在 docs/research/spike-09-runner-reliability/findings/并发启动的串行与并行语义.md 总结“并发启动的串行与并行语义”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

- [x] 2.11 为该主题生成固定种子的 request sequence，混合成功、取消、超时和重试；验收：spikes/spike-09-runner-reliability/fixtures/mutations/topic-02.json 可重复生成。
- [x] 2.12 组合该主题与 CLI/HTTP 两个 adapter，新增 parity 测试；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：同一 synthetic request 的结果和 error code 一致。
- [x] 2.13 加入并发请求、截止时间竞态和重复 idempotency key 的边界；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：请求上下文隔离且终态唯一。
- [x] 2.14 在 docs/research/spike-09-runner-reliability/comparisons/topic-02-failure-matrix.md 比较瞬时与永久失败策略；验收：每个类别有重试决定和依据。
- [x] 2.15 在 spikes/spike-09-runner-reliability/benchmarks/topic-02-scale.py 模拟 10、100、1000 个本地请求；验收：计数、排队和失败结果输出为机器可读数据。
- [x] 2.16 为该主题加入 token 脱敏、stdout 截断和异常清理的安全测试；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：合成凭据片段不出现在日志输出。
- [x] 2.17 新增从 dispatch 到取消/收尾的端到端故障场景；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：子进程状态和 runner 终态均可预测。
- [x] 2.18 在 docs/research/spike-09-runner-reliability/findings/topic-02-closure.md 汇总故障注入证据与缺口；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：复现命令可执行且完整 suite 通过。
## 3. 幂等请求键

- [x] 3.1 在 docs/research/spike-09-runner-reliability/topics/幂等请求键.md 建立“幂等请求键”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [x] 3.2 为“幂等请求键”新增本地有效合成夹具 spikes/spike-09-runner-reliability/fixtures/幂等请求键-valid.json，并在 spikes/spike-09-runner-reliability/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-09-runner-reliability/fixtures/幂等请求键-valid.json 可解析。
- [x] 3.3 在 spikes/spike-09-runner-reliability/tests/test_幂等请求键.py 写预期行为测试，并在 spikes/spike-09-runner-reliability/src/幂等请求键.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [x] 3.4 实现 spikes/spike-09-runner-reliability/src/幂等请求键.py 中处理“幂等请求键”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [x] 3.5 新增 spikes/spike-09-runner-reliability/fixtures/幂等请求键-invalid.json 表示“幂等请求键”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-09-runner-reliability/fixtures/幂等请求键-invalid.json 可解析且 README 指出无效字段。
- [x] 3.6 为“幂等请求键”定义稳定诊断码和可定位消息，并补充到 test_幂等请求键.py；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [x] 3.7 增加“幂等请求键”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [x] 3.8 在 docs/research/spike-09-runner-reliability/comparisons/幂等请求键.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [x] 3.9 在 spikes/spike-09-runner-reliability/benchmarks/bench_幂等请求键.py 建立可重复规模阶梯并记录“幂等请求键”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [x] 3.10 在 docs/research/spike-09-runner-reliability/findings/幂等请求键.md 总结“幂等请求键”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

- [x] 3.11 为该主题生成固定种子的 request sequence，混合成功、取消、超时和重试；验收：spikes/spike-09-runner-reliability/fixtures/mutations/topic-03.json 可重复生成。
- [ ] 3.12 组合该主题与 CLI/HTTP 两个 adapter，新增 parity 测试；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：同一 synthetic request 的结果和 error code 一致。
- [ ] 3.13 加入并发请求、截止时间竞态和重复 idempotency key 的边界；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：请求上下文隔离且终态唯一。
- [ ] 3.14 在 docs/research/spike-09-runner-reliability/comparisons/topic-03-failure-matrix.md 比较瞬时与永久失败策略；验收：每个类别有重试决定和依据。
- [ ] 3.15 在 spikes/spike-09-runner-reliability/benchmarks/topic-03-scale.py 模拟 10、100、1000 个本地请求；验收：计数、排队和失败结果输出为机器可读数据。
- [ ] 3.16 为该主题加入 token 脱敏、stdout 截断和异常清理的安全测试；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：合成凭据片段不出现在日志输出。
- [ ] 3.17 新增从 dispatch 到取消/收尾的端到端故障场景；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：子进程状态和 runner 终态均可预测。
- [ ] 3.18 在 docs/research/spike-09-runner-reliability/findings/topic-03-closure.md 汇总故障注入证据与缺口；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：复现命令可执行且完整 suite 通过。
## 4. deadline 与取消传播

- [ ] 4.1 在 docs/research/spike-09-runner-reliability/topics/deadline-与取消传播.md 建立“deadline 与取消传播”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [ ] 4.2 为“deadline 与取消传播”新增本地有效合成夹具 spikes/spike-09-runner-reliability/fixtures/deadline-与取消传播-valid.json，并在 spikes/spike-09-runner-reliability/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-09-runner-reliability/fixtures/deadline-与取消传播-valid.json 可解析。
- [ ] 4.3 在 spikes/spike-09-runner-reliability/tests/test_deadline_与取消传播.py 写预期行为测试，并在 spikes/spike-09-runner-reliability/src/deadline_与取消传播.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [ ] 4.4 实现 spikes/spike-09-runner-reliability/src/deadline_与取消传播.py 中处理“deadline 与取消传播”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [ ] 4.5 新增 spikes/spike-09-runner-reliability/fixtures/deadline-与取消传播-invalid.json 表示“deadline 与取消传播”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-09-runner-reliability/fixtures/deadline-与取消传播-invalid.json 可解析且 README 指出无效字段。
- [ ] 4.6 为“deadline 与取消传播”定义稳定诊断码和可定位消息，并补充到 test_deadline_与取消传播.py；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 4.7 增加“deadline 与取消传播”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 4.8 在 docs/research/spike-09-runner-reliability/comparisons/deadline-与取消传播.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 4.9 在 spikes/spike-09-runner-reliability/benchmarks/bench_deadline_与取消传播.py 建立可重复规模阶梯并记录“deadline 与取消传播”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 4.10 在 docs/research/spike-09-runner-reliability/findings/deadline-与取消传播.md 总结“deadline 与取消传播”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

- [ ] 4.11 为该主题生成固定种子的 request sequence，混合成功、取消、超时和重试；验收：spikes/spike-09-runner-reliability/fixtures/mutations/topic-04.json 可重复生成。
- [ ] 4.12 组合该主题与 CLI/HTTP 两个 adapter，新增 parity 测试；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：同一 synthetic request 的结果和 error code 一致。
- [ ] 4.13 加入并发请求、截止时间竞态和重复 idempotency key 的边界；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：请求上下文隔离且终态唯一。
- [ ] 4.14 在 docs/research/spike-09-runner-reliability/comparisons/topic-04-failure-matrix.md 比较瞬时与永久失败策略；验收：每个类别有重试决定和依据。
- [ ] 4.15 在 spikes/spike-09-runner-reliability/benchmarks/topic-04-scale.py 模拟 10、100、1000 个本地请求；验收：计数、排队和失败结果输出为机器可读数据。
- [ ] 4.16 为该主题加入 token 脱敏、stdout 截断和异常清理的安全测试；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：合成凭据片段不出现在日志输出。
- [ ] 4.17 新增从 dispatch 到取消/收尾的端到端故障场景；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：子进程状态和 runner 终态均可预测。
- [ ] 4.18 在 docs/research/spike-09-runner-reliability/findings/topic-04-closure.md 汇总故障注入证据与缺口；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：复现命令可执行且完整 suite 通过。
## 5. 瞬时错误和永久错误重试分类

- [ ] 5.1 在 docs/research/spike-09-runner-reliability/topics/瞬时错误和永久错误重试分类.md 建立“瞬时错误和永久错误重试分类”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [ ] 5.2 为“瞬时错误和永久错误重试分类”新增本地有效合成夹具 spikes/spike-09-runner-reliability/fixtures/瞬时错误和永久错误重试分类-valid.json，并在 spikes/spike-09-runner-reliability/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-09-runner-reliability/fixtures/瞬时错误和永久错误重试分类-valid.json 可解析。
- [ ] 5.3 在 spikes/spike-09-runner-reliability/tests/test_瞬时错误和永久错误重试分类.py 写预期行为测试，并在 spikes/spike-09-runner-reliability/src/瞬时错误和永久错误重试分类.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [ ] 5.4 实现 spikes/spike-09-runner-reliability/src/瞬时错误和永久错误重试分类.py 中处理“瞬时错误和永久错误重试分类”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [ ] 5.5 新增 spikes/spike-09-runner-reliability/fixtures/瞬时错误和永久错误重试分类-invalid.json 表示“瞬时错误和永久错误重试分类”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-09-runner-reliability/fixtures/瞬时错误和永久错误重试分类-invalid.json 可解析且 README 指出无效字段。
- [ ] 5.6 为“瞬时错误和永久错误重试分类”定义稳定诊断码和可定位消息，并补充到 test_瞬时错误和永久错误重试分类.py；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 5.7 增加“瞬时错误和永久错误重试分类”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 5.8 在 docs/research/spike-09-runner-reliability/comparisons/瞬时错误和永久错误重试分类.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 5.9 在 spikes/spike-09-runner-reliability/benchmarks/bench_瞬时错误和永久错误重试分类.py 建立可重复规模阶梯并记录“瞬时错误和永久错误重试分类”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 5.10 在 docs/research/spike-09-runner-reliability/findings/瞬时错误和永久错误重试分类.md 总结“瞬时错误和永久错误重试分类”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

- [ ] 5.11 为该主题生成固定种子的 request sequence，混合成功、取消、超时和重试；验收：spikes/spike-09-runner-reliability/fixtures/mutations/topic-05.json 可重复生成。
- [ ] 5.12 组合该主题与 CLI/HTTP 两个 adapter，新增 parity 测试；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：同一 synthetic request 的结果和 error code 一致。
- [ ] 5.13 加入并发请求、截止时间竞态和重复 idempotency key 的边界；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：请求上下文隔离且终态唯一。
- [ ] 5.14 在 docs/research/spike-09-runner-reliability/comparisons/topic-05-failure-matrix.md 比较瞬时与永久失败策略；验收：每个类别有重试决定和依据。
- [ ] 5.15 在 spikes/spike-09-runner-reliability/benchmarks/topic-05-scale.py 模拟 10、100、1000 个本地请求；验收：计数、排队和失败结果输出为机器可读数据。
- [ ] 5.16 为该主题加入 token 脱敏、stdout 截断和异常清理的安全测试；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：合成凭据片段不出现在日志输出。
- [ ] 5.17 新增从 dispatch 到取消/收尾的端到端故障场景；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：子进程状态和 runner 终态均可预测。
- [ ] 5.18 在 docs/research/spike-09-runner-reliability/findings/topic-05-closure.md 汇总故障注入证据与缺口；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：复现命令可执行且完整 suite 通过。
## 6. CLI 与 HTTP adapter 结果映射

- [ ] 6.1 在 docs/research/spike-09-runner-reliability/topics/cli-与-http-adapter-结果映射.md 建立“CLI 与 HTTP adapter 结果映射”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [ ] 6.2 为“CLI 与 HTTP adapter 结果映射”新增本地有效合成夹具 spikes/spike-09-runner-reliability/fixtures/cli-与-http-adapter-结果映射-valid.json，并在 spikes/spike-09-runner-reliability/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-09-runner-reliability/fixtures/cli-与-http-adapter-结果映射-valid.json 可解析。
- [ ] 6.3 在 spikes/spike-09-runner-reliability/tests/test_cli_与_http_adapter_结果映射.py 写预期行为测试，并在 spikes/spike-09-runner-reliability/src/cli_与_http_adapter_结果映射.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [ ] 6.4 实现 spikes/spike-09-runner-reliability/src/cli_与_http_adapter_结果映射.py 中处理“CLI 与 HTTP adapter 结果映射”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [ ] 6.5 新增 spikes/spike-09-runner-reliability/fixtures/cli-与-http-adapter-结果映射-invalid.json 表示“CLI 与 HTTP adapter 结果映射”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-09-runner-reliability/fixtures/cli-与-http-adapter-结果映射-invalid.json 可解析且 README 指出无效字段。
- [ ] 6.6 为“CLI 与 HTTP adapter 结果映射”定义稳定诊断码和可定位消息，并补充到 test_cli_与_http_adapter_结果映射.py；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 6.7 增加“CLI 与 HTTP adapter 结果映射”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 6.8 在 docs/research/spike-09-runner-reliability/comparisons/cli-与-http-adapter-结果映射.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 6.9 在 spikes/spike-09-runner-reliability/benchmarks/bench_cli_与_http_adapter_结果映射.py 建立可重复规模阶梯并记录“CLI 与 HTTP adapter 结果映射”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 6.10 在 docs/research/spike-09-runner-reliability/findings/cli-与-http-adapter-结果映射.md 总结“CLI 与 HTTP adapter 结果映射”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

- [ ] 6.11 为该主题生成固定种子的 request sequence，混合成功、取消、超时和重试；验收：spikes/spike-09-runner-reliability/fixtures/mutations/topic-06.json 可重复生成。
- [ ] 6.12 组合该主题与 CLI/HTTP 两个 adapter，新增 parity 测试；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：同一 synthetic request 的结果和 error code 一致。
- [ ] 6.13 加入并发请求、截止时间竞态和重复 idempotency key 的边界；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：请求上下文隔离且终态唯一。
- [ ] 6.14 在 docs/research/spike-09-runner-reliability/comparisons/topic-06-failure-matrix.md 比较瞬时与永久失败策略；验收：每个类别有重试决定和依据。
- [ ] 6.15 在 spikes/spike-09-runner-reliability/benchmarks/topic-06-scale.py 模拟 10、100、1000 个本地请求；验收：计数、排队和失败结果输出为机器可读数据。
- [ ] 6.16 为该主题加入 token 脱敏、stdout 截断和异常清理的安全测试；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：合成凭据片段不出现在日志输出。
- [ ] 6.17 新增从 dispatch 到取消/收尾的端到端故障场景；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：子进程状态和 runner 终态均可预测。
- [ ] 6.18 在 docs/research/spike-09-runner-reliability/findings/topic-06-closure.md 汇总故障注入证据与缺口；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：复现命令可执行且完整 suite 通过。
## 7. 认证信息脱敏

- [ ] 7.1 在 docs/research/spike-09-runner-reliability/topics/认证信息脱敏.md 建立“认证信息脱敏”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [ ] 7.2 为“认证信息脱敏”新增本地有效合成夹具 spikes/spike-09-runner-reliability/fixtures/认证信息脱敏-valid.json，并在 spikes/spike-09-runner-reliability/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-09-runner-reliability/fixtures/认证信息脱敏-valid.json 可解析。
- [ ] 7.3 在 spikes/spike-09-runner-reliability/tests/test_认证信息脱敏.py 写预期行为测试，并在 spikes/spike-09-runner-reliability/src/认证信息脱敏.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [ ] 7.4 实现 spikes/spike-09-runner-reliability/src/认证信息脱敏.py 中处理“认证信息脱敏”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [ ] 7.5 新增 spikes/spike-09-runner-reliability/fixtures/认证信息脱敏-invalid.json 表示“认证信息脱敏”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-09-runner-reliability/fixtures/认证信息脱敏-invalid.json 可解析且 README 指出无效字段。
- [ ] 7.6 为“认证信息脱敏”定义稳定诊断码和可定位消息，并补充到 test_认证信息脱敏.py；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 7.7 增加“认证信息脱敏”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 7.8 在 docs/research/spike-09-runner-reliability/comparisons/认证信息脱敏.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 7.9 在 spikes/spike-09-runner-reliability/benchmarks/bench_认证信息脱敏.py 建立可重复规模阶梯并记录“认证信息脱敏”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 7.10 在 docs/research/spike-09-runner-reliability/findings/认证信息脱敏.md 总结“认证信息脱敏”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

- [ ] 7.11 为该主题生成固定种子的 request sequence，混合成功、取消、超时和重试；验收：spikes/spike-09-runner-reliability/fixtures/mutations/topic-07.json 可重复生成。
- [ ] 7.12 组合该主题与 CLI/HTTP 两个 adapter，新增 parity 测试；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：同一 synthetic request 的结果和 error code 一致。
- [ ] 7.13 加入并发请求、截止时间竞态和重复 idempotency key 的边界；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：请求上下文隔离且终态唯一。
- [ ] 7.14 在 docs/research/spike-09-runner-reliability/comparisons/topic-07-failure-matrix.md 比较瞬时与永久失败策略；验收：每个类别有重试决定和依据。
- [ ] 7.15 在 spikes/spike-09-runner-reliability/benchmarks/topic-07-scale.py 模拟 10、100、1000 个本地请求；验收：计数、排队和失败结果输出为机器可读数据。
- [ ] 7.16 为该主题加入 token 脱敏、stdout 截断和异常清理的安全测试；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：合成凭据片段不出现在日志输出。
- [ ] 7.17 新增从 dispatch 到取消/收尾的端到端故障场景；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：子进程状态和 runner 终态均可预测。
- [ ] 7.18 在 docs/research/spike-09-runner-reliability/findings/topic-07-closure.md 汇总故障注入证据与缺口；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：复现命令可执行且完整 suite 通过。
## 8. 配额耗尽响应分类

- [ ] 8.1 在 docs/research/spike-09-runner-reliability/topics/配额耗尽响应分类.md 建立“配额耗尽响应分类”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [ ] 8.2 为“配额耗尽响应分类”新增本地有效合成夹具 spikes/spike-09-runner-reliability/fixtures/配额耗尽响应分类-valid.json，并在 spikes/spike-09-runner-reliability/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-09-runner-reliability/fixtures/配额耗尽响应分类-valid.json 可解析。
- [ ] 8.3 在 spikes/spike-09-runner-reliability/tests/test_配额耗尽响应分类.py 写预期行为测试，并在 spikes/spike-09-runner-reliability/src/配额耗尽响应分类.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [ ] 8.4 实现 spikes/spike-09-runner-reliability/src/配额耗尽响应分类.py 中处理“配额耗尽响应分类”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [ ] 8.5 新增 spikes/spike-09-runner-reliability/fixtures/配额耗尽响应分类-invalid.json 表示“配额耗尽响应分类”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-09-runner-reliability/fixtures/配额耗尽响应分类-invalid.json 可解析且 README 指出无效字段。
- [ ] 8.6 为“配额耗尽响应分类”定义稳定诊断码和可定位消息，并补充到 test_配额耗尽响应分类.py；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 8.7 增加“配额耗尽响应分类”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 8.8 在 docs/research/spike-09-runner-reliability/comparisons/配额耗尽响应分类.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 8.9 在 spikes/spike-09-runner-reliability/benchmarks/bench_配额耗尽响应分类.py 建立可重复规模阶梯并记录“配额耗尽响应分类”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 8.10 在 docs/research/spike-09-runner-reliability/findings/配额耗尽响应分类.md 总结“配额耗尽响应分类”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

- [ ] 8.11 为该主题生成固定种子的 request sequence，混合成功、取消、超时和重试；验收：spikes/spike-09-runner-reliability/fixtures/mutations/topic-08.json 可重复生成。
- [ ] 8.12 组合该主题与 CLI/HTTP 两个 adapter，新增 parity 测试；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：同一 synthetic request 的结果和 error code 一致。
- [ ] 8.13 加入并发请求、截止时间竞态和重复 idempotency key 的边界；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：请求上下文隔离且终态唯一。
- [ ] 8.14 在 docs/research/spike-09-runner-reliability/comparisons/topic-08-failure-matrix.md 比较瞬时与永久失败策略；验收：每个类别有重试决定和依据。
- [ ] 8.15 在 spikes/spike-09-runner-reliability/benchmarks/topic-08-scale.py 模拟 10、100、1000 个本地请求；验收：计数、排队和失败结果输出为机器可读数据。
- [ ] 8.16 为该主题加入 token 脱敏、stdout 截断和异常清理的安全测试；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：合成凭据片段不出现在日志输出。
- [ ] 8.17 新增从 dispatch 到取消/收尾的端到端故障场景；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：子进程状态和 runner 终态均可预测。
- [ ] 8.18 在 docs/research/spike-09-runner-reliability/findings/topic-08-closure.md 汇总故障注入证据与缺口；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：复现命令可执行且完整 suite 通过。
## 9. stdout 增量输出与截断

- [ ] 9.1 在 docs/research/spike-09-runner-reliability/topics/stdout-增量输出与截断.md 建立“stdout 增量输出与截断”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [ ] 9.2 为“stdout 增量输出与截断”新增本地有效合成夹具 spikes/spike-09-runner-reliability/fixtures/stdout-增量输出与截断-valid.json，并在 spikes/spike-09-runner-reliability/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-09-runner-reliability/fixtures/stdout-增量输出与截断-valid.json 可解析。
- [ ] 9.3 在 spikes/spike-09-runner-reliability/tests/test_stdout_增量输出与截断.py 写预期行为测试，并在 spikes/spike-09-runner-reliability/src/stdout_增量输出与截断.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [ ] 9.4 实现 spikes/spike-09-runner-reliability/src/stdout_增量输出与截断.py 中处理“stdout 增量输出与截断”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [ ] 9.5 新增 spikes/spike-09-runner-reliability/fixtures/stdout-增量输出与截断-invalid.json 表示“stdout 增量输出与截断”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-09-runner-reliability/fixtures/stdout-增量输出与截断-invalid.json 可解析且 README 指出无效字段。
- [ ] 9.6 为“stdout 增量输出与截断”定义稳定诊断码和可定位消息，并补充到 test_stdout_增量输出与截断.py；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 9.7 增加“stdout 增量输出与截断”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 9.8 在 docs/research/spike-09-runner-reliability/comparisons/stdout-增量输出与截断.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 9.9 在 spikes/spike-09-runner-reliability/benchmarks/bench_stdout_增量输出与截断.py 建立可重复规模阶梯并记录“stdout 增量输出与截断”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 9.10 在 docs/research/spike-09-runner-reliability/findings/stdout-增量输出与截断.md 总结“stdout 增量输出与截断”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

- [ ] 9.11 为该主题生成固定种子的 request sequence，混合成功、取消、超时和重试；验收：spikes/spike-09-runner-reliability/fixtures/mutations/topic-09.json 可重复生成。
- [ ] 9.12 组合该主题与 CLI/HTTP 两个 adapter，新增 parity 测试；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：同一 synthetic request 的结果和 error code 一致。
- [ ] 9.13 加入并发请求、截止时间竞态和重复 idempotency key 的边界；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：请求上下文隔离且终态唯一。
- [ ] 9.14 在 docs/research/spike-09-runner-reliability/comparisons/topic-09-failure-matrix.md 比较瞬时与永久失败策略；验收：每个类别有重试决定和依据。
- [ ] 9.15 在 spikes/spike-09-runner-reliability/benchmarks/topic-09-scale.py 模拟 10、100、1000 个本地请求；验收：计数、排队和失败结果输出为机器可读数据。
- [ ] 9.16 为该主题加入 token 脱敏、stdout 截断和异常清理的安全测试；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：合成凭据片段不出现在日志输出。
- [ ] 9.17 新增从 dispatch 到取消/收尾的端到端故障场景；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：子进程状态和 runner 终态均可预测。
- [ ] 9.18 在 docs/research/spike-09-runner-reliability/findings/topic-09-closure.md 汇总故障注入证据与缺口；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：复现命令可执行且完整 suite 通过。
## 10. 结构化错误 envelope

- [ ] 10.1 在 docs/research/spike-09-runner-reliability/topics/结构化错误-envelope.md 建立“结构化错误 envelope”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [ ] 10.2 为“结构化错误 envelope”新增本地有效合成夹具 spikes/spike-09-runner-reliability/fixtures/结构化错误-envelope-valid.json，并在 spikes/spike-09-runner-reliability/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-09-runner-reliability/fixtures/结构化错误-envelope-valid.json 可解析。
- [ ] 10.3 在 spikes/spike-09-runner-reliability/tests/test_结构化错误_envelope.py 写预期行为测试，并在 spikes/spike-09-runner-reliability/src/结构化错误_envelope.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [ ] 10.4 实现 spikes/spike-09-runner-reliability/src/结构化错误_envelope.py 中处理“结构化错误 envelope”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [ ] 10.5 新增 spikes/spike-09-runner-reliability/fixtures/结构化错误-envelope-invalid.json 表示“结构化错误 envelope”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-09-runner-reliability/fixtures/结构化错误-envelope-invalid.json 可解析且 README 指出无效字段。
- [ ] 10.6 为“结构化错误 envelope”定义稳定诊断码和可定位消息，并补充到 test_结构化错误_envelope.py；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 10.7 增加“结构化错误 envelope”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 10.8 在 docs/research/spike-09-runner-reliability/comparisons/结构化错误-envelope.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 10.9 在 spikes/spike-09-runner-reliability/benchmarks/bench_结构化错误_envelope.py 建立可重复规模阶梯并记录“结构化错误 envelope”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 10.10 在 docs/research/spike-09-runner-reliability/findings/结构化错误-envelope.md 总结“结构化错误 envelope”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

- [ ] 10.11 为该主题生成固定种子的 request sequence，混合成功、取消、超时和重试；验收：spikes/spike-09-runner-reliability/fixtures/mutations/topic-10.json 可重复生成。
- [ ] 10.12 组合该主题与 CLI/HTTP 两个 adapter，新增 parity 测试；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：同一 synthetic request 的结果和 error code 一致。
- [ ] 10.13 加入并发请求、截止时间竞态和重复 idempotency key 的边界；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：请求上下文隔离且终态唯一。
- [ ] 10.14 在 docs/research/spike-09-runner-reliability/comparisons/topic-10-failure-matrix.md 比较瞬时与永久失败策略；验收：每个类别有重试决定和依据。
- [ ] 10.15 在 spikes/spike-09-runner-reliability/benchmarks/topic-10-scale.py 模拟 10、100、1000 个本地请求；验收：计数、排队和失败结果输出为机器可读数据。
- [ ] 10.16 为该主题加入 token 脱敏、stdout 截断和异常清理的安全测试；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：合成凭据片段不出现在日志输出。
- [ ] 10.17 新增从 dispatch 到取消/收尾的端到端故障场景；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：子进程状态和 runner 终态均可预测。
- [ ] 10.18 在 docs/research/spike-09-runner-reliability/findings/topic-10-closure.md 汇总故障注入证据与缺口；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：复现命令可执行且完整 suite 通过。
## 11. 离线本地 command dispatch

- [ ] 11.1 在 docs/research/spike-09-runner-reliability/topics/离线本地-command-dispatch.md 建立“离线本地 command dispatch”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [ ] 11.2 为“离线本地 command dispatch”新增本地有效合成夹具 spikes/spike-09-runner-reliability/fixtures/离线本地-command-dispatch-valid.json，并在 spikes/spike-09-runner-reliability/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-09-runner-reliability/fixtures/离线本地-command-dispatch-valid.json 可解析。
- [ ] 11.3 在 spikes/spike-09-runner-reliability/tests/test_离线本地_command_dispatch.py 写预期行为测试，并在 spikes/spike-09-runner-reliability/src/离线本地_command_dispatch.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [ ] 11.4 实现 spikes/spike-09-runner-reliability/src/离线本地_command_dispatch.py 中处理“离线本地 command dispatch”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [ ] 11.5 新增 spikes/spike-09-runner-reliability/fixtures/离线本地-command-dispatch-invalid.json 表示“离线本地 command dispatch”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-09-runner-reliability/fixtures/离线本地-command-dispatch-invalid.json 可解析且 README 指出无效字段。
- [ ] 11.6 为“离线本地 command dispatch”定义稳定诊断码和可定位消息，并补充到 test_离线本地_command_dispatch.py；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 11.7 增加“离线本地 command dispatch”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 11.8 在 docs/research/spike-09-runner-reliability/comparisons/离线本地-command-dispatch.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 11.9 在 spikes/spike-09-runner-reliability/benchmarks/bench_离线本地_command_dispatch.py 建立可重复规模阶梯并记录“离线本地 command dispatch”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 11.10 在 docs/research/spike-09-runner-reliability/findings/离线本地-command-dispatch.md 总结“离线本地 command dispatch”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

- [ ] 11.11 为该主题生成固定种子的 request sequence，混合成功、取消、超时和重试；验收：spikes/spike-09-runner-reliability/fixtures/mutations/topic-11.json 可重复生成。
- [ ] 11.12 组合该主题与 CLI/HTTP 两个 adapter，新增 parity 测试；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：同一 synthetic request 的结果和 error code 一致。
- [ ] 11.13 加入并发请求、截止时间竞态和重复 idempotency key 的边界；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：请求上下文隔离且终态唯一。
- [ ] 11.14 在 docs/research/spike-09-runner-reliability/comparisons/topic-11-failure-matrix.md 比较瞬时与永久失败策略；验收：每个类别有重试决定和依据。
- [ ] 11.15 在 spikes/spike-09-runner-reliability/benchmarks/topic-11-scale.py 模拟 10、100、1000 个本地请求；验收：计数、排队和失败结果输出为机器可读数据。
- [ ] 11.16 为该主题加入 token 脱敏、stdout 截断和异常清理的安全测试；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：合成凭据片段不出现在日志输出。
- [ ] 11.17 新增从 dispatch 到取消/收尾的端到端故障场景；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：子进程状态和 runner 终态均可预测。
- [ ] 11.18 在 docs/research/spike-09-runner-reliability/findings/topic-11-closure.md 汇总故障注入证据与缺口；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：复现命令可执行且完整 suite 通过。
## 12. 超时后的子进程清理

- [ ] 12.1 在 docs/research/spike-09-runner-reliability/topics/超时后的子进程清理.md 建立“超时后的子进程清理”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [ ] 12.2 为“超时后的子进程清理”新增本地有效合成夹具 spikes/spike-09-runner-reliability/fixtures/超时后的子进程清理-valid.json，并在 spikes/spike-09-runner-reliability/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-09-runner-reliability/fixtures/超时后的子进程清理-valid.json 可解析。
- [ ] 12.3 在 spikes/spike-09-runner-reliability/tests/test_超时后的子进程清理.py 写预期行为测试，并在 spikes/spike-09-runner-reliability/src/超时后的子进程清理.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [ ] 12.4 实现 spikes/spike-09-runner-reliability/src/超时后的子进程清理.py 中处理“超时后的子进程清理”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [ ] 12.5 新增 spikes/spike-09-runner-reliability/fixtures/超时后的子进程清理-invalid.json 表示“超时后的子进程清理”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-09-runner-reliability/fixtures/超时后的子进程清理-invalid.json 可解析且 README 指出无效字段。
- [ ] 12.6 为“超时后的子进程清理”定义稳定诊断码和可定位消息，并补充到 test_超时后的子进程清理.py；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 12.7 增加“超时后的子进程清理”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 12.8 在 docs/research/spike-09-runner-reliability/comparisons/超时后的子进程清理.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 12.9 在 spikes/spike-09-runner-reliability/benchmarks/bench_超时后的子进程清理.py 建立可重复规模阶梯并记录“超时后的子进程清理”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 12.10 在 docs/research/spike-09-runner-reliability/findings/超时后的子进程清理.md 总结“超时后的子进程清理”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

- [ ] 12.11 为该主题生成固定种子的 request sequence，混合成功、取消、超时和重试；验收：spikes/spike-09-runner-reliability/fixtures/mutations/topic-12.json 可重复生成。
- [ ] 12.12 组合该主题与 CLI/HTTP 两个 adapter，新增 parity 测试；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：同一 synthetic request 的结果和 error code 一致。
- [ ] 12.13 加入并发请求、截止时间竞态和重复 idempotency key 的边界；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：请求上下文隔离且终态唯一。
- [ ] 12.14 在 docs/research/spike-09-runner-reliability/comparisons/topic-12-failure-matrix.md 比较瞬时与永久失败策略；验收：每个类别有重试决定和依据。
- [ ] 12.15 在 spikes/spike-09-runner-reliability/benchmarks/topic-12-scale.py 模拟 10、100、1000 个本地请求；验收：计数、排队和失败结果输出为机器可读数据。
- [ ] 12.16 为该主题加入 token 脱敏、stdout 截断和异常清理的安全测试；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：合成凭据片段不出现在日志输出。
- [ ] 12.17 新增从 dispatch 到取消/收尾的端到端故障场景；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：子进程状态和 runner 终态均可预测。
- [ ] 12.18 在 docs/research/spike-09-runner-reliability/findings/topic-12-closure.md 汇总故障注入证据与缺口；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：复现命令可执行且完整 suite 通过。
## 13. 并发请求上下文隔离

- [ ] 13.1 在 docs/research/spike-09-runner-reliability/topics/并发请求上下文隔离.md 建立“并发请求上下文隔离”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [ ] 13.2 为“并发请求上下文隔离”新增本地有效合成夹具 spikes/spike-09-runner-reliability/fixtures/并发请求上下文隔离-valid.json，并在 spikes/spike-09-runner-reliability/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-09-runner-reliability/fixtures/并发请求上下文隔离-valid.json 可解析。
- [ ] 13.3 在 spikes/spike-09-runner-reliability/tests/test_并发请求上下文隔离.py 写预期行为测试，并在 spikes/spike-09-runner-reliability/src/并发请求上下文隔离.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [ ] 13.4 实现 spikes/spike-09-runner-reliability/src/并发请求上下文隔离.py 中处理“并发请求上下文隔离”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [ ] 13.5 新增 spikes/spike-09-runner-reliability/fixtures/并发请求上下文隔离-invalid.json 表示“并发请求上下文隔离”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-09-runner-reliability/fixtures/并发请求上下文隔离-invalid.json 可解析且 README 指出无效字段。
- [ ] 13.6 为“并发请求上下文隔离”定义稳定诊断码和可定位消息，并补充到 test_并发请求上下文隔离.py；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 13.7 增加“并发请求上下文隔离”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 13.8 在 docs/research/spike-09-runner-reliability/comparisons/并发请求上下文隔离.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 13.9 在 spikes/spike-09-runner-reliability/benchmarks/bench_并发请求上下文隔离.py 建立可重复规模阶梯并记录“并发请求上下文隔离”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 13.10 在 docs/research/spike-09-runner-reliability/findings/并发请求上下文隔离.md 总结“并发请求上下文隔离”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

- [ ] 13.11 为该主题生成固定种子的 request sequence，混合成功、取消、超时和重试；验收：spikes/spike-09-runner-reliability/fixtures/mutations/topic-13.json 可重复生成。
- [ ] 13.12 组合该主题与 CLI/HTTP 两个 adapter，新增 parity 测试；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：同一 synthetic request 的结果和 error code 一致。
- [ ] 13.13 加入并发请求、截止时间竞态和重复 idempotency key 的边界；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：请求上下文隔离且终态唯一。
- [ ] 13.14 在 docs/research/spike-09-runner-reliability/comparisons/topic-13-failure-matrix.md 比较瞬时与永久失败策略；验收：每个类别有重试决定和依据。
- [ ] 13.15 在 spikes/spike-09-runner-reliability/benchmarks/topic-13-scale.py 模拟 10、100、1000 个本地请求；验收：计数、排队和失败结果输出为机器可读数据。
- [ ] 13.16 为该主题加入 token 脱敏、stdout 截断和异常清理的安全测试；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：合成凭据片段不出现在日志输出。
- [ ] 13.17 新增从 dispatch 到取消/收尾的端到端故障场景；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：子进程状态和 runner 终态均可预测。
- [ ] 13.18 在 docs/research/spike-09-runner-reliability/findings/topic-13-closure.md 汇总故障注入证据与缺口；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：复现命令可执行且完整 suite 通过。
## 14. 队列 backpressure 行为

- [ ] 14.1 在 docs/research/spike-09-runner-reliability/topics/队列-backpressure-行为.md 建立“队列 backpressure 行为”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [ ] 14.2 为“队列 backpressure 行为”新增本地有效合成夹具 spikes/spike-09-runner-reliability/fixtures/队列-backpressure-行为-valid.json，并在 spikes/spike-09-runner-reliability/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-09-runner-reliability/fixtures/队列-backpressure-行为-valid.json 可解析。
- [ ] 14.3 在 spikes/spike-09-runner-reliability/tests/test_队列_backpressure_行为.py 写预期行为测试，并在 spikes/spike-09-runner-reliability/src/队列_backpressure_行为.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [ ] 14.4 实现 spikes/spike-09-runner-reliability/src/队列_backpressure_行为.py 中处理“队列 backpressure 行为”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [ ] 14.5 新增 spikes/spike-09-runner-reliability/fixtures/队列-backpressure-行为-invalid.json 表示“队列 backpressure 行为”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-09-runner-reliability/fixtures/队列-backpressure-行为-invalid.json 可解析且 README 指出无效字段。
- [ ] 14.6 为“队列 backpressure 行为”定义稳定诊断码和可定位消息，并补充到 test_队列_backpressure_行为.py；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 14.7 增加“队列 backpressure 行为”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 14.8 在 docs/research/spike-09-runner-reliability/comparisons/队列-backpressure-行为.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 14.9 在 spikes/spike-09-runner-reliability/benchmarks/bench_队列_backpressure_行为.py 建立可重复规模阶梯并记录“队列 backpressure 行为”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 14.10 在 docs/research/spike-09-runner-reliability/findings/队列-backpressure-行为.md 总结“队列 backpressure 行为”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

- [ ] 14.11 为该主题生成固定种子的 request sequence，混合成功、取消、超时和重试；验收：spikes/spike-09-runner-reliability/fixtures/mutations/topic-14.json 可重复生成。
- [ ] 14.12 组合该主题与 CLI/HTTP 两个 adapter，新增 parity 测试；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：同一 synthetic request 的结果和 error code 一致。
- [ ] 14.13 加入并发请求、截止时间竞态和重复 idempotency key 的边界；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：请求上下文隔离且终态唯一。
- [ ] 14.14 在 docs/research/spike-09-runner-reliability/comparisons/topic-14-failure-matrix.md 比较瞬时与永久失败策略；验收：每个类别有重试决定和依据。
- [ ] 14.15 在 spikes/spike-09-runner-reliability/benchmarks/topic-14-scale.py 模拟 10、100、1000 个本地请求；验收：计数、排队和失败结果输出为机器可读数据。
- [ ] 14.16 为该主题加入 token 脱敏、stdout 截断和异常清理的安全测试；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：合成凭据片段不出现在日志输出。
- [ ] 14.17 新增从 dispatch 到取消/收尾的端到端故障场景；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：子进程状态和 runner 终态均可预测。
- [ ] 14.18 在 docs/research/spike-09-runner-reliability/findings/topic-14-closure.md 汇总故障注入证据与缺口；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：复现命令可执行且完整 suite 通过。
## 15. 优雅 shutdown 与排空

- [ ] 15.1 在 docs/research/spike-09-runner-reliability/topics/优雅-shutdown-与排空.md 建立“优雅 shutdown 与排空”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [ ] 15.2 为“优雅 shutdown 与排空”新增本地有效合成夹具 spikes/spike-09-runner-reliability/fixtures/优雅-shutdown-与排空-valid.json，并在 spikes/spike-09-runner-reliability/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-09-runner-reliability/fixtures/优雅-shutdown-与排空-valid.json 可解析。
- [ ] 15.3 在 spikes/spike-09-runner-reliability/tests/test_优雅_shutdown_与排空.py 写预期行为测试，并在 spikes/spike-09-runner-reliability/src/优雅_shutdown_与排空.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [ ] 15.4 实现 spikes/spike-09-runner-reliability/src/优雅_shutdown_与排空.py 中处理“优雅 shutdown 与排空”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [ ] 15.5 新增 spikes/spike-09-runner-reliability/fixtures/优雅-shutdown-与排空-invalid.json 表示“优雅 shutdown 与排空”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-09-runner-reliability/fixtures/优雅-shutdown-与排空-invalid.json 可解析且 README 指出无效字段。
- [ ] 15.6 为“优雅 shutdown 与排空”定义稳定诊断码和可定位消息，并补充到 test_优雅_shutdown_与排空.py；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 15.7 增加“优雅 shutdown 与排空”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 15.8 在 docs/research/spike-09-runner-reliability/comparisons/优雅-shutdown-与排空.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 15.9 在 spikes/spike-09-runner-reliability/benchmarks/bench_优雅_shutdown_与排空.py 建立可重复规模阶梯并记录“优雅 shutdown 与排空”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 15.10 在 docs/research/spike-09-runner-reliability/findings/优雅-shutdown-与排空.md 总结“优雅 shutdown 与排空”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

- [ ] 15.11 为该主题生成固定种子的 request sequence，混合成功、取消、超时和重试；验收：spikes/spike-09-runner-reliability/fixtures/mutations/topic-15.json 可重复生成。
- [ ] 15.12 组合该主题与 CLI/HTTP 两个 adapter，新增 parity 测试；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：同一 synthetic request 的结果和 error code 一致。
- [ ] 15.13 加入并发请求、截止时间竞态和重复 idempotency key 的边界；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：请求上下文隔离且终态唯一。
- [ ] 15.14 在 docs/research/spike-09-runner-reliability/comparisons/topic-15-failure-matrix.md 比较瞬时与永久失败策略；验收：每个类别有重试决定和依据。
- [ ] 15.15 在 spikes/spike-09-runner-reliability/benchmarks/topic-15-scale.py 模拟 10、100、1000 个本地请求；验收：计数、排队和失败结果输出为机器可读数据。
- [ ] 15.16 为该主题加入 token 脱敏、stdout 截断和异常清理的安全测试；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：合成凭据片段不出现在日志输出。
- [ ] 15.17 新增从 dispatch 到取消/收尾的端到端故障场景；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：子进程状态和 runner 终态均可预测。
- [ ] 15.18 在 docs/research/spike-09-runner-reliability/findings/topic-15-closure.md 汇总故障注入证据与缺口；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：复现命令可执行且完整 suite 通过。
## 16. 资源配额和超限拒绝

- [ ] 16.1 在 docs/research/spike-09-runner-reliability/topics/资源配额和超限拒绝.md 建立“资源配额和超限拒绝”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [ ] 16.2 为“资源配额和超限拒绝”新增本地有效合成夹具 spikes/spike-09-runner-reliability/fixtures/资源配额和超限拒绝-valid.json，并在 spikes/spike-09-runner-reliability/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-09-runner-reliability/fixtures/资源配额和超限拒绝-valid.json 可解析。
- [ ] 16.3 在 spikes/spike-09-runner-reliability/tests/test_资源配额和超限拒绝.py 写预期行为测试，并在 spikes/spike-09-runner-reliability/src/资源配额和超限拒绝.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [ ] 16.4 实现 spikes/spike-09-runner-reliability/src/资源配额和超限拒绝.py 中处理“资源配额和超限拒绝”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [ ] 16.5 新增 spikes/spike-09-runner-reliability/fixtures/资源配额和超限拒绝-invalid.json 表示“资源配额和超限拒绝”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-09-runner-reliability/fixtures/资源配额和超限拒绝-invalid.json 可解析且 README 指出无效字段。
- [ ] 16.6 为“资源配额和超限拒绝”定义稳定诊断码和可定位消息，并补充到 test_资源配额和超限拒绝.py；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 16.7 增加“资源配额和超限拒绝”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 16.8 在 docs/research/spike-09-runner-reliability/comparisons/资源配额和超限拒绝.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 16.9 在 spikes/spike-09-runner-reliability/benchmarks/bench_资源配额和超限拒绝.py 建立可重复规模阶梯并记录“资源配额和超限拒绝”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 16.10 在 docs/research/spike-09-runner-reliability/findings/资源配额和超限拒绝.md 总结“资源配额和超限拒绝”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

- [ ] 16.11 为该主题生成固定种子的 request sequence，混合成功、取消、超时和重试；验收：spikes/spike-09-runner-reliability/fixtures/mutations/topic-16.json 可重复生成。
- [ ] 16.12 组合该主题与 CLI/HTTP 两个 adapter，新增 parity 测试；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：同一 synthetic request 的结果和 error code 一致。
- [ ] 16.13 加入并发请求、截止时间竞态和重复 idempotency key 的边界；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：请求上下文隔离且终态唯一。
- [ ] 16.14 在 docs/research/spike-09-runner-reliability/comparisons/topic-16-failure-matrix.md 比较瞬时与永久失败策略；验收：每个类别有重试决定和依据。
- [ ] 16.15 在 spikes/spike-09-runner-reliability/benchmarks/topic-16-scale.py 模拟 10、100、1000 个本地请求；验收：计数、排队和失败结果输出为机器可读数据。
- [ ] 16.16 为该主题加入 token 脱敏、stdout 截断和异常清理的安全测试；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：合成凭据片段不出现在日志输出。
- [ ] 16.17 新增从 dispatch 到取消/收尾的端到端故障场景；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：子进程状态和 runner 终态均可预测。
- [ ] 16.18 在 docs/research/spike-09-runner-reliability/findings/topic-16-closure.md 汇总故障注入证据与缺口；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：复现命令可执行且完整 suite 通过。
## 17. correlation ID 与日志定位

- [ ] 17.1 在 docs/research/spike-09-runner-reliability/topics/correlation-id-与日志定位.md 建立“correlation ID 与日志定位”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [ ] 17.2 为“correlation ID 与日志定位”新增本地有效合成夹具 spikes/spike-09-runner-reliability/fixtures/correlation-id-与日志定位-valid.json，并在 spikes/spike-09-runner-reliability/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-09-runner-reliability/fixtures/correlation-id-与日志定位-valid.json 可解析。
- [ ] 17.3 在 spikes/spike-09-runner-reliability/tests/test_correlation_id_与日志定位.py 写预期行为测试，并在 spikes/spike-09-runner-reliability/src/correlation_id_与日志定位.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [ ] 17.4 实现 spikes/spike-09-runner-reliability/src/correlation_id_与日志定位.py 中处理“correlation ID 与日志定位”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [ ] 17.5 新增 spikes/spike-09-runner-reliability/fixtures/correlation-id-与日志定位-invalid.json 表示“correlation ID 与日志定位”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-09-runner-reliability/fixtures/correlation-id-与日志定位-invalid.json 可解析且 README 指出无效字段。
- [ ] 17.6 为“correlation ID 与日志定位”定义稳定诊断码和可定位消息，并补充到 test_correlation_id_与日志定位.py；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 17.7 增加“correlation ID 与日志定位”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 17.8 在 docs/research/spike-09-runner-reliability/comparisons/correlation-id-与日志定位.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 17.9 在 spikes/spike-09-runner-reliability/benchmarks/bench_correlation_id_与日志定位.py 建立可重复规模阶梯并记录“correlation ID 与日志定位”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 17.10 在 docs/research/spike-09-runner-reliability/findings/correlation-id-与日志定位.md 总结“correlation ID 与日志定位”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

- [ ] 17.11 为该主题生成固定种子的 request sequence，混合成功、取消、超时和重试；验收：spikes/spike-09-runner-reliability/fixtures/mutations/topic-17.json 可重复生成。
- [ ] 17.12 组合该主题与 CLI/HTTP 两个 adapter，新增 parity 测试；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：同一 synthetic request 的结果和 error code 一致。
- [ ] 17.13 加入并发请求、截止时间竞态和重复 idempotency key 的边界；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：请求上下文隔离且终态唯一。
- [ ] 17.14 在 docs/research/spike-09-runner-reliability/comparisons/topic-17-failure-matrix.md 比较瞬时与永久失败策略；验收：每个类别有重试决定和依据。
- [ ] 17.15 在 spikes/spike-09-runner-reliability/benchmarks/topic-17-scale.py 模拟 10、100、1000 个本地请求；验收：计数、排队和失败结果输出为机器可读数据。
- [ ] 17.16 为该主题加入 token 脱敏、stdout 截断和异常清理的安全测试；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：合成凭据片段不出现在日志输出。
- [ ] 17.17 新增从 dispatch 到取消/收尾的端到端故障场景；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：子进程状态和 runner 终态均可预测。
- [ ] 17.18 在 docs/research/spike-09-runner-reliability/findings/topic-17-closure.md 汇总故障注入证据与缺口；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：复现命令可执行且完整 suite 通过。
## 18. 能力协商和不支持能力处理

- [ ] 18.1 在 docs/research/spike-09-runner-reliability/topics/能力协商和不支持能力处理.md 建立“能力协商和不支持能力处理”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [ ] 18.2 为“能力协商和不支持能力处理”新增本地有效合成夹具 spikes/spike-09-runner-reliability/fixtures/能力协商和不支持能力处理-valid.json，并在 spikes/spike-09-runner-reliability/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-09-runner-reliability/fixtures/能力协商和不支持能力处理-valid.json 可解析。
- [ ] 18.3 在 spikes/spike-09-runner-reliability/tests/test_能力协商和不支持能力处理.py 写预期行为测试，并在 spikes/spike-09-runner-reliability/src/能力协商和不支持能力处理.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [ ] 18.4 实现 spikes/spike-09-runner-reliability/src/能力协商和不支持能力处理.py 中处理“能力协商和不支持能力处理”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [ ] 18.5 新增 spikes/spike-09-runner-reliability/fixtures/能力协商和不支持能力处理-invalid.json 表示“能力协商和不支持能力处理”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-09-runner-reliability/fixtures/能力协商和不支持能力处理-invalid.json 可解析且 README 指出无效字段。
- [ ] 18.6 为“能力协商和不支持能力处理”定义稳定诊断码和可定位消息，并补充到 test_能力协商和不支持能力处理.py；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 18.7 增加“能力协商和不支持能力处理”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 18.8 在 docs/research/spike-09-runner-reliability/comparisons/能力协商和不支持能力处理.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 18.9 在 spikes/spike-09-runner-reliability/benchmarks/bench_能力协商和不支持能力处理.py 建立可重复规模阶梯并记录“能力协商和不支持能力处理”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 18.10 在 docs/research/spike-09-runner-reliability/findings/能力协商和不支持能力处理.md 总结“能力协商和不支持能力处理”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

- [ ] 18.11 为该主题生成固定种子的 request sequence，混合成功、取消、超时和重试；验收：spikes/spike-09-runner-reliability/fixtures/mutations/topic-18.json 可重复生成。
- [ ] 18.12 组合该主题与 CLI/HTTP 两个 adapter，新增 parity 测试；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：同一 synthetic request 的结果和 error code 一致。
- [ ] 18.13 加入并发请求、截止时间竞态和重复 idempotency key 的边界；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：请求上下文隔离且终态唯一。
- [ ] 18.14 在 docs/research/spike-09-runner-reliability/comparisons/topic-18-failure-matrix.md 比较瞬时与永久失败策略；验收：每个类别有重试决定和依据。
- [ ] 18.15 在 spikes/spike-09-runner-reliability/benchmarks/topic-18-scale.py 模拟 10、100、1000 个本地请求；验收：计数、排队和失败结果输出为机器可读数据。
- [ ] 18.16 为该主题加入 token 脱敏、stdout 截断和异常清理的安全测试；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：合成凭据片段不出现在日志输出。
- [ ] 18.17 新增从 dispatch 到取消/收尾的端到端故障场景；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：子进程状态和 runner 终态均可预测。
- [ ] 18.18 在 docs/research/spike-09-runner-reliability/findings/topic-18-closure.md 汇总故障注入证据与缺口；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：复现命令可执行且完整 suite 通过。
## 19. 合成端到端故障注入

- [ ] 19.1 在 docs/research/spike-09-runner-reliability/topics/合成端到端故障注入.md 建立“合成端到端故障注入”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [ ] 19.2 为“合成端到端故障注入”新增本地有效合成夹具 spikes/spike-09-runner-reliability/fixtures/合成端到端故障注入-valid.json，并在 spikes/spike-09-runner-reliability/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-09-runner-reliability/fixtures/合成端到端故障注入-valid.json 可解析。
- [ ] 19.3 在 spikes/spike-09-runner-reliability/tests/test_合成端到端故障注入.py 写预期行为测试，并在 spikes/spike-09-runner-reliability/src/合成端到端故障注入.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [ ] 19.4 实现 spikes/spike-09-runner-reliability/src/合成端到端故障注入.py 中处理“合成端到端故障注入”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [ ] 19.5 新增 spikes/spike-09-runner-reliability/fixtures/合成端到端故障注入-invalid.json 表示“合成端到端故障注入”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-09-runner-reliability/fixtures/合成端到端故障注入-invalid.json 可解析且 README 指出无效字段。
- [ ] 19.6 为“合成端到端故障注入”定义稳定诊断码和可定位消息，并补充到 test_合成端到端故障注入.py；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 19.7 增加“合成端到端故障注入”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 19.8 在 docs/research/spike-09-runner-reliability/comparisons/合成端到端故障注入.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 19.9 在 spikes/spike-09-runner-reliability/benchmarks/bench_合成端到端故障注入.py 建立可重复规模阶梯并记录“合成端到端故障注入”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 19.10 在 docs/research/spike-09-runner-reliability/findings/合成端到端故障注入.md 总结“合成端到端故障注入”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

- [ ] 19.11 为该主题生成固定种子的 request sequence，混合成功、取消、超时和重试；验收：spikes/spike-09-runner-reliability/fixtures/mutations/topic-19.json 可重复生成。
- [ ] 19.12 组合该主题与 CLI/HTTP 两个 adapter，新增 parity 测试；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：同一 synthetic request 的结果和 error code 一致。
- [ ] 19.13 加入并发请求、截止时间竞态和重复 idempotency key 的边界；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：请求上下文隔离且终态唯一。
- [ ] 19.14 在 docs/research/spike-09-runner-reliability/comparisons/topic-19-failure-matrix.md 比较瞬时与永久失败策略；验收：每个类别有重试决定和依据。
- [ ] 19.15 在 spikes/spike-09-runner-reliability/benchmarks/topic-19-scale.py 模拟 10、100、1000 个本地请求；验收：计数、排队和失败结果输出为机器可读数据。
- [ ] 19.16 为该主题加入 token 脱敏、stdout 截断和异常清理的安全测试；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：合成凭据片段不出现在日志输出。
- [ ] 19.17 新增从 dispatch 到取消/收尾的端到端故障场景；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：子进程状态和 runner 终态均可预测。
- [ ] 19.18 在 docs/research/spike-09-runner-reliability/findings/topic-19-closure.md 汇总故障注入证据与缺口；运行 python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v，验收：复现命令可执行且完整 suite 通过。
## Workflow follow-up

- Review the research and prototype outputs before archiving the change.
