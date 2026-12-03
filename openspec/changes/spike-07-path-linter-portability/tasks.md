# Tasks

## 1. POSIX dot segment 归一化

- [x] 1.1 在 docs/research/spike-07-path-linter-portability/topics/posix-dot-segment-归一化.md 建立“POSIX dot segment 归一化”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [x] 1.2 为“POSIX dot segment 归一化”新增本地有效合成夹具 spikes/spike-07-path-linter-portability/fixtures/posix-dot-segment-归一化-valid.json，并在 spikes/spike-07-path-linter-portability/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-07-path-linter-portability/fixtures/posix-dot-segment-归一化-valid.json 可解析。
- [x] 1.3 在 spikes/spike-07-path-linter-portability/tests/test_posix_dot_segment_归一化.py 写预期行为测试，并在 spikes/spike-07-path-linter-portability/src/posix_dot_segment_归一化.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [x] 1.4 实现 spikes/spike-07-path-linter-portability/src/posix_dot_segment_归一化.py 中处理“POSIX dot segment 归一化”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [x] 1.5 新增 spikes/spike-07-path-linter-portability/fixtures/posix-dot-segment-归一化-invalid.json 表示“POSIX dot segment 归一化”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-07-path-linter-portability/fixtures/posix-dot-segment-归一化-invalid.json 可解析且 README 指出无效字段。
- [x] 1.6 为“POSIX dot segment 归一化”定义稳定诊断码和可定位消息，并补充到 test_posix_dot_segment_归一化.py；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [x] 1.7 增加“POSIX dot segment 归一化”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [x] 1.8 在 docs/research/spike-07-path-linter-portability/comparisons/posix-dot-segment-归一化.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [x] 1.9 在 spikes/spike-07-path-linter-portability/benchmarks/bench_posix_dot_segment_归一化.py 建立可重复规模阶梯并记录“POSIX dot segment 归一化”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [x] 1.10 在 docs/research/spike-07-path-linter-portability/findings/posix-dot-segment-归一化.md 总结“POSIX dot segment 归一化”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

- [x] 1.11 为该主题生成带固定种子的路径 mutation corpus；验收：POSIX、Windows、UNC 变体写入 spikes/spike-07-path-linter-portability/fixtures/mutations/topic-01.json 且重复生成字节一致。
- [x] 1.12 组合该主题与父目录穿越/相似前缀案例，新增回归测试；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：仓库根边界的允许/拒绝结果清楚。
- [x] 1.13 加入 percent-encoding、Unicode normalization、mixed separator 的成对边界；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：每对路径有明确等价或拒绝断言。
- [x] 1.14 在 docs/research/spike-07-path-linter-portability/comparisons/topic-01-platform-matrix.md 比较 POSIX/Windows 语义；验收：差异列出输入、预期、实现观察和来源。
- [x] 1.15 在 spikes/spike-07-path-linter-portability/benchmarks/topic-01-scale.py 对 10、100、1000 个路径生成 linter 结果；验收：机器可读计数可重复。
- [x] 1.16 为该主题增加拒绝路径与建议修复的安全测试；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：建议不会把越界路径自动改写为看似安全的路径。
- [x] 1.17 新增从路径解析到 JSON/SARIF 输出的端到端场景；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：两个输出格式的规则码和定位一致。
- [x] 1.18 在 docs/research/spike-07-path-linter-portability/findings/topic-01-closure.md 汇总兼容矩阵与边界；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：引用输入和结果文件存在且全套测试通过。
## 2. Windows drive 与根目录语义

- [x] 2.1 在 docs/research/spike-07-path-linter-portability/topics/windows-drive-与根目录语义.md 建立“Windows drive 与根目录语义”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [x] 2.2 为“Windows drive 与根目录语义”新增本地有效合成夹具 spikes/spike-07-path-linter-portability/fixtures/windows-drive-与根目录语义-valid.json，并在 spikes/spike-07-path-linter-portability/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-07-path-linter-portability/fixtures/windows-drive-与根目录语义-valid.json 可解析。
- [x] 2.3 在 spikes/spike-07-path-linter-portability/tests/test_windows_drive_与根目录语义.py 写预期行为测试，并在 spikes/spike-07-path-linter-portability/src/windows_drive_与根目录语义.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [x] 2.4 实现 spikes/spike-07-path-linter-portability/src/windows_drive_与根目录语义.py 中处理“Windows drive 与根目录语义”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [x] 2.5 新增 spikes/spike-07-path-linter-portability/fixtures/windows-drive-与根目录语义-invalid.json 表示“Windows drive 与根目录语义”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-07-path-linter-portability/fixtures/windows-drive-与根目录语义-invalid.json 可解析且 README 指出无效字段。
- [x] 2.6 为“Windows drive 与根目录语义”定义稳定诊断码和可定位消息，并补充到 test_windows_drive_与根目录语义.py；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [x] 2.7 增加“Windows drive 与根目录语义”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [x] 2.8 在 docs/research/spike-07-path-linter-portability/comparisons/windows-drive-与根目录语义.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [x] 2.9 在 spikes/spike-07-path-linter-portability/benchmarks/bench_windows_drive_与根目录语义.py 建立可重复规模阶梯并记录“Windows drive 与根目录语义”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [x] 2.10 在 docs/research/spike-07-path-linter-portability/findings/windows-drive-与根目录语义.md 总结“Windows drive 与根目录语义”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

- [x] 2.11 为该主题生成带固定种子的路径 mutation corpus；验收：POSIX、Windows、UNC 变体写入 spikes/spike-07-path-linter-portability/fixtures/mutations/topic-02.json 且重复生成字节一致。
- [x] 2.12 组合该主题与父目录穿越/相似前缀案例，新增回归测试；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：仓库根边界的允许/拒绝结果清楚。
- [x] 2.13 加入 percent-encoding、Unicode normalization、mixed separator 的成对边界；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：每对路径有明确等价或拒绝断言。
- [x] 2.14 在 docs/research/spike-07-path-linter-portability/comparisons/topic-02-platform-matrix.md 比较 POSIX/Windows 语义；验收：差异列出输入、预期、实现观察和来源。
- [x] 2.15 在 spikes/spike-07-path-linter-portability/benchmarks/topic-02-scale.py 对 10、100、1000 个路径生成 linter 结果；验收：机器可读计数可重复。
- [x] 2.16 为该主题增加拒绝路径与建议修复的安全测试；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：建议不会把越界路径自动改写为看似安全的路径。
- [x] 2.17 新增从路径解析到 JSON/SARIF 输出的端到端场景；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：两个输出格式的规则码和定位一致。
- [x] 2.18 在 docs/research/spike-07-path-linter-portability/findings/topic-02-closure.md 汇总兼容矩阵与边界；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：引用输入和结果文件存在且全套测试通过。
## 3. UNC 网络路径识别

- [x] 3.1 在 docs/research/spike-07-path-linter-portability/topics/unc-网络路径识别.md 建立“UNC 网络路径识别”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [x] 3.2 为“UNC 网络路径识别”新增本地有效合成夹具 spikes/spike-07-path-linter-portability/fixtures/unc-网络路径识别-valid.json，并在 spikes/spike-07-path-linter-portability/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-07-path-linter-portability/fixtures/unc-网络路径识别-valid.json 可解析。
- [x] 3.3 在 spikes/spike-07-path-linter-portability/tests/test_unc_网络路径识别.py 写预期行为测试，并在 spikes/spike-07-path-linter-portability/src/unc_网络路径识别.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [x] 3.4 实现 spikes/spike-07-path-linter-portability/src/unc_网络路径识别.py 中处理“UNC 网络路径识别”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [x] 3.5 新增 spikes/spike-07-path-linter-portability/fixtures/unc-网络路径识别-invalid.json 表示“UNC 网络路径识别”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-07-path-linter-portability/fixtures/unc-网络路径识别-invalid.json 可解析且 README 指出无效字段。
- [x] 3.6 为“UNC 网络路径识别”定义稳定诊断码和可定位消息，并补充到 test_unc_网络路径识别.py；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [x] 3.7 增加“UNC 网络路径识别”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [x] 3.8 在 docs/research/spike-07-path-linter-portability/comparisons/unc-网络路径识别.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [x] 3.9 在 spikes/spike-07-path-linter-portability/benchmarks/bench_unc_网络路径识别.py 建立可重复规模阶梯并记录“UNC 网络路径识别”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [x] 3.10 在 docs/research/spike-07-path-linter-portability/findings/unc-网络路径识别.md 总结“UNC 网络路径识别”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

- [x] 3.11 为该主题生成带固定种子的路径 mutation corpus；验收：POSIX、Windows、UNC 变体写入 spikes/spike-07-path-linter-portability/fixtures/mutations/topic-03.json 且重复生成字节一致。
- [x] 3.12 组合该主题与父目录穿越/相似前缀案例，新增回归测试；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：仓库根边界的允许/拒绝结果清楚。
- [x] 3.13 加入 percent-encoding、Unicode normalization、mixed separator 的成对边界；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：每对路径有明确等价或拒绝断言。
- [x] 3.14 在 docs/research/spike-07-path-linter-portability/comparisons/topic-03-platform-matrix.md 比较 POSIX/Windows 语义；验收：差异列出输入、预期、实现观察和来源。
- [x] 3.15 在 spikes/spike-07-path-linter-portability/benchmarks/topic-03-scale.py 对 10、100、1000 个路径生成 linter 结果；验收：机器可读计数可重复。
- [x] 3.16 为该主题增加拒绝路径与建议修复的安全测试；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：建议不会把越界路径自动改写为看似安全的路径。
- [!] 3.17 新增从路径解析到 JSON/SARIF 输出的端到端场景；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：两个输出格式的规则码和定位一致。 <!-- FAILED: inspect the matching Actions run -->
- [x] 3.18 在 docs/research/spike-07-path-linter-portability/findings/topic-03-closure.md 汇总兼容矩阵与边界；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：引用输入和结果文件存在且全套测试通过。
## 4. 混合斜杠规范化

- [x] 4.1 在 docs/research/spike-07-path-linter-portability/topics/混合斜杠规范化.md 建立“混合斜杠规范化”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [x] 4.2 为“混合斜杠规范化”新增本地有效合成夹具 spikes/spike-07-path-linter-portability/fixtures/混合斜杠规范化-valid.json，并在 spikes/spike-07-path-linter-portability/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-07-path-linter-portability/fixtures/混合斜杠规范化-valid.json 可解析。
- [x] 4.3 在 spikes/spike-07-path-linter-portability/tests/test_混合斜杠规范化.py 写预期行为测试，并在 spikes/spike-07-path-linter-portability/src/混合斜杠规范化.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [x] 4.4 实现 spikes/spike-07-path-linter-portability/src/混合斜杠规范化.py 中处理“混合斜杠规范化”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [x] 4.5 新增 spikes/spike-07-path-linter-portability/fixtures/混合斜杠规范化-invalid.json 表示“混合斜杠规范化”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-07-path-linter-portability/fixtures/混合斜杠规范化-invalid.json 可解析且 README 指出无效字段。
- [x] 4.6 为“混合斜杠规范化”定义稳定诊断码和可定位消息，并补充到 test_混合斜杠规范化.py；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [x] 4.7 增加“混合斜杠规范化”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [x] 4.8 在 docs/research/spike-07-path-linter-portability/comparisons/混合斜杠规范化.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [x] 4.9 在 spikes/spike-07-path-linter-portability/benchmarks/bench_混合斜杠规范化.py 建立可重复规模阶梯并记录“混合斜杠规范化”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [x] 4.10 在 docs/research/spike-07-path-linter-portability/findings/混合斜杠规范化.md 总结“混合斜杠规范化”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

- [x] 4.11 为该主题生成带固定种子的路径 mutation corpus；验收：POSIX、Windows、UNC 变体写入 spikes/spike-07-path-linter-portability/fixtures/mutations/topic-04.json 且重复生成字节一致。
- [x] 4.12 组合该主题与父目录穿越/相似前缀案例，新增回归测试；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：仓库根边界的允许/拒绝结果清楚。
- [x] 4.13 加入 percent-encoding、Unicode normalization、mixed separator 的成对边界；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：每对路径有明确等价或拒绝断言。
- [x] 4.14 在 docs/research/spike-07-path-linter-portability/comparisons/topic-04-platform-matrix.md 比较 POSIX/Windows 语义；验收：差异列出输入、预期、实现观察和来源。
- [x] 4.15 在 spikes/spike-07-path-linter-portability/benchmarks/topic-04-scale.py 对 10、100、1000 个路径生成 linter 结果；验收：机器可读计数可重复。
- [x] 4.16 为该主题增加拒绝路径与建议修复的安全测试；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：建议不会把越界路径自动改写为看似安全的路径。
- [x] 4.17 新增从路径解析到 JSON/SARIF 输出的端到端场景；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：两个输出格式的规则码和定位一致。
- [x] 4.18 在 docs/research/spike-07-path-linter-portability/findings/topic-04-closure.md 汇总兼容矩阵与边界；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：引用输入和结果文件存在且全套测试通过。
## 5. URL percent escape 解码策略

- [x] 5.1 在 docs/research/spike-07-path-linter-portability/topics/url-percent-escape-解码策略.md 建立“URL percent escape 解码策略”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [x] 5.2 为“URL percent escape 解码策略”新增本地有效合成夹具 spikes/spike-07-path-linter-portability/fixtures/url-percent-escape-解码策略-valid.json，并在 spikes/spike-07-path-linter-portability/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-07-path-linter-portability/fixtures/url-percent-escape-解码策略-valid.json 可解析。
- [x] 5.3 在 spikes/spike-07-path-linter-portability/tests/test_url_percent_escape_解码策略.py 写预期行为测试，并在 spikes/spike-07-path-linter-portability/src/url_percent_escape_解码策略.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [x] 5.4 实现 spikes/spike-07-path-linter-portability/src/url_percent_escape_解码策略.py 中处理“URL percent escape 解码策略”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [x] 5.5 新增 spikes/spike-07-path-linter-portability/fixtures/url-percent-escape-解码策略-invalid.json 表示“URL percent escape 解码策略”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-07-path-linter-portability/fixtures/url-percent-escape-解码策略-invalid.json 可解析且 README 指出无效字段。
- [x] 5.6 为“URL percent escape 解码策略”定义稳定诊断码和可定位消息，并补充到 test_url_percent_escape_解码策略.py；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [x] 5.7 增加“URL percent escape 解码策略”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [x] 5.8 在 docs/research/spike-07-path-linter-portability/comparisons/url-percent-escape-解码策略.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [x] 5.9 在 spikes/spike-07-path-linter-portability/benchmarks/bench_url_percent_escape_解码策略.py 建立可重复规模阶梯并记录“URL percent escape 解码策略”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [x] 5.10 在 docs/research/spike-07-path-linter-portability/findings/url-percent-escape-解码策略.md 总结“URL percent escape 解码策略”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

- [x] 5.11 为该主题生成带固定种子的路径 mutation corpus；验收：POSIX、Windows、UNC 变体写入 spikes/spike-07-path-linter-portability/fixtures/mutations/topic-05.json 且重复生成字节一致。
- [x] 5.12 组合该主题与父目录穿越/相似前缀案例，新增回归测试；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：仓库根边界的允许/拒绝结果清楚。
- [x] 5.13 加入 percent-encoding、Unicode normalization、mixed separator 的成对边界；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：每对路径有明确等价或拒绝断言。
- [x] 5.14 在 docs/research/spike-07-path-linter-portability/comparisons/topic-05-platform-matrix.md 比较 POSIX/Windows 语义；验收：差异列出输入、预期、实现观察和来源。
- [x] 5.15 在 spikes/spike-07-path-linter-portability/benchmarks/topic-05-scale.py 对 10、100、1000 个路径生成 linter 结果；验收：机器可读计数可重复。
- [x] 5.16 为该主题增加拒绝路径与建议修复的安全测试；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：建议不会把越界路径自动改写为看似安全的路径。
- [x] 5.17 新增从路径解析到 JSON/SARIF 输出的端到端场景；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：两个输出格式的规则码和定位一致。
- [x] 5.18 在 docs/research/spike-07-path-linter-portability/findings/topic-05-closure.md 汇总兼容矩阵与边界；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：引用输入和结果文件存在且全套测试通过。
## 6. Unicode NFC 与 NFD 等价性

- [x] 6.1 在 docs/research/spike-07-path-linter-portability/topics/unicode-nfc-与-nfd-等价性.md 建立“Unicode NFC 与 NFD 等价性”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [x] 6.2 为“Unicode NFC 与 NFD 等价性”新增本地有效合成夹具 spikes/spike-07-path-linter-portability/fixtures/unicode-nfc-与-nfd-等价性-valid.json，并在 spikes/spike-07-path-linter-portability/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-07-path-linter-portability/fixtures/unicode-nfc-与-nfd-等价性-valid.json 可解析。
- [x] 6.3 在 spikes/spike-07-path-linter-portability/tests/test_unicode_nfc_与_nfd_等价性.py 写预期行为测试，并在 spikes/spike-07-path-linter-portability/src/unicode_nfc_与_nfd_等价性.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [x] 6.4 实现 spikes/spike-07-path-linter-portability/src/unicode_nfc_与_nfd_等价性.py 中处理“Unicode NFC 与 NFD 等价性”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [ ] 6.5 新增 spikes/spike-07-path-linter-portability/fixtures/unicode-nfc-与-nfd-等价性-invalid.json 表示“Unicode NFC 与 NFD 等价性”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-07-path-linter-portability/fixtures/unicode-nfc-与-nfd-等价性-invalid.json 可解析且 README 指出无效字段。
- [ ] 6.6 为“Unicode NFC 与 NFD 等价性”定义稳定诊断码和可定位消息，并补充到 test_unicode_nfc_与_nfd_等价性.py；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 6.7 增加“Unicode NFC 与 NFD 等价性”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 6.8 在 docs/research/spike-07-path-linter-portability/comparisons/unicode-nfc-与-nfd-等价性.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 6.9 在 spikes/spike-07-path-linter-portability/benchmarks/bench_unicode_nfc_与_nfd_等价性.py 建立可重复规模阶梯并记录“Unicode NFC 与 NFD 等价性”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 6.10 在 docs/research/spike-07-path-linter-portability/findings/unicode-nfc-与-nfd-等价性.md 总结“Unicode NFC 与 NFD 等价性”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

- [ ] 6.11 为该主题生成带固定种子的路径 mutation corpus；验收：POSIX、Windows、UNC 变体写入 spikes/spike-07-path-linter-portability/fixtures/mutations/topic-06.json 且重复生成字节一致。
- [ ] 6.12 组合该主题与父目录穿越/相似前缀案例，新增回归测试；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：仓库根边界的允许/拒绝结果清楚。
- [ ] 6.13 加入 percent-encoding、Unicode normalization、mixed separator 的成对边界；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：每对路径有明确等价或拒绝断言。
- [ ] 6.14 在 docs/research/spike-07-path-linter-portability/comparisons/topic-06-platform-matrix.md 比较 POSIX/Windows 语义；验收：差异列出输入、预期、实现观察和来源。
- [ ] 6.15 在 spikes/spike-07-path-linter-portability/benchmarks/topic-06-scale.py 对 10、100、1000 个路径生成 linter 结果；验收：机器可读计数可重复。
- [ ] 6.16 为该主题增加拒绝路径与建议修复的安全测试；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：建议不会把越界路径自动改写为看似安全的路径。
- [ ] 6.17 新增从路径解析到 JSON/SARIF 输出的端到端场景；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：两个输出格式的规则码和定位一致。
- [ ] 6.18 在 docs/research/spike-07-path-linter-portability/findings/topic-06-closure.md 汇总兼容矩阵与边界；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：引用输入和结果文件存在且全套测试通过。
## 7. 跨平台大小写碰撞

- [ ] 7.1 在 docs/research/spike-07-path-linter-portability/topics/跨平台大小写碰撞.md 建立“跨平台大小写碰撞”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [ ] 7.2 为“跨平台大小写碰撞”新增本地有效合成夹具 spikes/spike-07-path-linter-portability/fixtures/跨平台大小写碰撞-valid.json，并在 spikes/spike-07-path-linter-portability/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-07-path-linter-portability/fixtures/跨平台大小写碰撞-valid.json 可解析。
- [ ] 7.3 在 spikes/spike-07-path-linter-portability/tests/test_跨平台大小写碰撞.py 写预期行为测试，并在 spikes/spike-07-path-linter-portability/src/跨平台大小写碰撞.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [ ] 7.4 实现 spikes/spike-07-path-linter-portability/src/跨平台大小写碰撞.py 中处理“跨平台大小写碰撞”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [ ] 7.5 新增 spikes/spike-07-path-linter-portability/fixtures/跨平台大小写碰撞-invalid.json 表示“跨平台大小写碰撞”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-07-path-linter-portability/fixtures/跨平台大小写碰撞-invalid.json 可解析且 README 指出无效字段。
- [ ] 7.6 为“跨平台大小写碰撞”定义稳定诊断码和可定位消息，并补充到 test_跨平台大小写碰撞.py；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 7.7 增加“跨平台大小写碰撞”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 7.8 在 docs/research/spike-07-path-linter-portability/comparisons/跨平台大小写碰撞.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 7.9 在 spikes/spike-07-path-linter-portability/benchmarks/bench_跨平台大小写碰撞.py 建立可重复规模阶梯并记录“跨平台大小写碰撞”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 7.10 在 docs/research/spike-07-path-linter-portability/findings/跨平台大小写碰撞.md 总结“跨平台大小写碰撞”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

- [ ] 7.11 为该主题生成带固定种子的路径 mutation corpus；验收：POSIX、Windows、UNC 变体写入 spikes/spike-07-path-linter-portability/fixtures/mutations/topic-07.json 且重复生成字节一致。
- [ ] 7.12 组合该主题与父目录穿越/相似前缀案例，新增回归测试；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：仓库根边界的允许/拒绝结果清楚。
- [ ] 7.13 加入 percent-encoding、Unicode normalization、mixed separator 的成对边界；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：每对路径有明确等价或拒绝断言。
- [ ] 7.14 在 docs/research/spike-07-path-linter-portability/comparisons/topic-07-platform-matrix.md 比较 POSIX/Windows 语义；验收：差异列出输入、预期、实现观察和来源。
- [ ] 7.15 在 spikes/spike-07-path-linter-portability/benchmarks/topic-07-scale.py 对 10、100、1000 个路径生成 linter 结果；验收：机器可读计数可重复。
- [ ] 7.16 为该主题增加拒绝路径与建议修复的安全测试；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：建议不会把越界路径自动改写为看似安全的路径。
- [ ] 7.17 新增从路径解析到 JSON/SARIF 输出的端到端场景；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：两个输出格式的规则码和定位一致。
- [ ] 7.18 在 docs/research/spike-07-path-linter-portability/findings/topic-07-closure.md 汇总兼容矩阵与边界；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：引用输入和结果文件存在且全套测试通过。
## 8. Windows reserved device names

- [ ] 8.1 在 docs/research/spike-07-path-linter-portability/topics/windows-reserved-device-names.md 建立“Windows reserved device names”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [ ] 8.2 为“Windows reserved device names”新增本地有效合成夹具 spikes/spike-07-path-linter-portability/fixtures/windows-reserved-device-names-valid.json，并在 spikes/spike-07-path-linter-portability/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-07-path-linter-portability/fixtures/windows-reserved-device-names-valid.json 可解析。
- [ ] 8.3 在 spikes/spike-07-path-linter-portability/tests/test_windows_reserved_device_names.py 写预期行为测试，并在 spikes/spike-07-path-linter-portability/src/windows_reserved_device_names.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [ ] 8.4 实现 spikes/spike-07-path-linter-portability/src/windows_reserved_device_names.py 中处理“Windows reserved device names”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [ ] 8.5 新增 spikes/spike-07-path-linter-portability/fixtures/windows-reserved-device-names-invalid.json 表示“Windows reserved device names”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-07-path-linter-portability/fixtures/windows-reserved-device-names-invalid.json 可解析且 README 指出无效字段。
- [ ] 8.6 为“Windows reserved device names”定义稳定诊断码和可定位消息，并补充到 test_windows_reserved_device_names.py；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 8.7 增加“Windows reserved device names”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 8.8 在 docs/research/spike-07-path-linter-portability/comparisons/windows-reserved-device-names.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 8.9 在 spikes/spike-07-path-linter-portability/benchmarks/bench_windows_reserved_device_names.py 建立可重复规模阶梯并记录“Windows reserved device names”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 8.10 在 docs/research/spike-07-path-linter-portability/findings/windows-reserved-device-names.md 总结“Windows reserved device names”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

- [ ] 8.11 为该主题生成带固定种子的路径 mutation corpus；验收：POSIX、Windows、UNC 变体写入 spikes/spike-07-path-linter-portability/fixtures/mutations/topic-08.json 且重复生成字节一致。
- [ ] 8.12 组合该主题与父目录穿越/相似前缀案例，新增回归测试；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：仓库根边界的允许/拒绝结果清楚。
- [ ] 8.13 加入 percent-encoding、Unicode normalization、mixed separator 的成对边界；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：每对路径有明确等价或拒绝断言。
- [ ] 8.14 在 docs/research/spike-07-path-linter-portability/comparisons/topic-08-platform-matrix.md 比较 POSIX/Windows 语义；验收：差异列出输入、预期、实现观察和来源。
- [ ] 8.15 在 spikes/spike-07-path-linter-portability/benchmarks/topic-08-scale.py 对 10、100、1000 个路径生成 linter 结果；验收：机器可读计数可重复。
- [ ] 8.16 为该主题增加拒绝路径与建议修复的安全测试；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：建议不会把越界路径自动改写为看似安全的路径。
- [ ] 8.17 新增从路径解析到 JSON/SARIF 输出的端到端场景；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：两个输出格式的规则码和定位一致。
- [ ] 8.18 在 docs/research/spike-07-path-linter-portability/findings/topic-08-closure.md 汇总兼容矩阵与边界；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：引用输入和结果文件存在且全套测试通过。
## 9. 符号链接越界

- [ ] 9.1 在 docs/research/spike-07-path-linter-portability/topics/符号链接越界.md 建立“符号链接越界”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [ ] 9.2 为“符号链接越界”新增本地有效合成夹具 spikes/spike-07-path-linter-portability/fixtures/符号链接越界-valid.json，并在 spikes/spike-07-path-linter-portability/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-07-path-linter-portability/fixtures/符号链接越界-valid.json 可解析。
- [ ] 9.3 在 spikes/spike-07-path-linter-portability/tests/test_符号链接越界.py 写预期行为测试，并在 spikes/spike-07-path-linter-portability/src/符号链接越界.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [ ] 9.4 实现 spikes/spike-07-path-linter-portability/src/符号链接越界.py 中处理“符号链接越界”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [ ] 9.5 新增 spikes/spike-07-path-linter-portability/fixtures/符号链接越界-invalid.json 表示“符号链接越界”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-07-path-linter-portability/fixtures/符号链接越界-invalid.json 可解析且 README 指出无效字段。
- [ ] 9.6 为“符号链接越界”定义稳定诊断码和可定位消息，并补充到 test_符号链接越界.py；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 9.7 增加“符号链接越界”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 9.8 在 docs/research/spike-07-path-linter-portability/comparisons/符号链接越界.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 9.9 在 spikes/spike-07-path-linter-portability/benchmarks/bench_符号链接越界.py 建立可重复规模阶梯并记录“符号链接越界”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 9.10 在 docs/research/spike-07-path-linter-portability/findings/符号链接越界.md 总结“符号链接越界”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

- [ ] 9.11 为该主题生成带固定种子的路径 mutation corpus；验收：POSIX、Windows、UNC 变体写入 spikes/spike-07-path-linter-portability/fixtures/mutations/topic-09.json 且重复生成字节一致。
- [ ] 9.12 组合该主题与父目录穿越/相似前缀案例，新增回归测试；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：仓库根边界的允许/拒绝结果清楚。
- [ ] 9.13 加入 percent-encoding、Unicode normalization、mixed separator 的成对边界；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：每对路径有明确等价或拒绝断言。
- [ ] 9.14 在 docs/research/spike-07-path-linter-portability/comparisons/topic-09-platform-matrix.md 比较 POSIX/Windows 语义；验收：差异列出输入、预期、实现观察和来源。
- [ ] 9.15 在 spikes/spike-07-path-linter-portability/benchmarks/topic-09-scale.py 对 10、100、1000 个路径生成 linter 结果；验收：机器可读计数可重复。
- [ ] 9.16 为该主题增加拒绝路径与建议修复的安全测试；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：建议不会把越界路径自动改写为看似安全的路径。
- [ ] 9.17 新增从路径解析到 JSON/SARIF 输出的端到端场景；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：两个输出格式的规则码和定位一致。
- [ ] 9.18 在 docs/research/spike-07-path-linter-portability/findings/topic-09-closure.md 汇总兼容矩阵与边界；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：引用输入和结果文件存在且全套测试通过。
## 10. 父目录穿越与相似前缀欺骗

- [ ] 10.1 在 docs/research/spike-07-path-linter-portability/topics/父目录穿越与相似前缀欺骗.md 建立“父目录穿越与相似前缀欺骗”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [ ] 10.2 为“父目录穿越与相似前缀欺骗”新增本地有效合成夹具 spikes/spike-07-path-linter-portability/fixtures/父目录穿越与相似前缀欺骗-valid.json，并在 spikes/spike-07-path-linter-portability/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-07-path-linter-portability/fixtures/父目录穿越与相似前缀欺骗-valid.json 可解析。
- [ ] 10.3 在 spikes/spike-07-path-linter-portability/tests/test_父目录穿越与相似前缀欺骗.py 写预期行为测试，并在 spikes/spike-07-path-linter-portability/src/父目录穿越与相似前缀欺骗.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [ ] 10.4 实现 spikes/spike-07-path-linter-portability/src/父目录穿越与相似前缀欺骗.py 中处理“父目录穿越与相似前缀欺骗”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [ ] 10.5 新增 spikes/spike-07-path-linter-portability/fixtures/父目录穿越与相似前缀欺骗-invalid.json 表示“父目录穿越与相似前缀欺骗”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-07-path-linter-portability/fixtures/父目录穿越与相似前缀欺骗-invalid.json 可解析且 README 指出无效字段。
- [ ] 10.6 为“父目录穿越与相似前缀欺骗”定义稳定诊断码和可定位消息，并补充到 test_父目录穿越与相似前缀欺骗.py；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 10.7 增加“父目录穿越与相似前缀欺骗”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 10.8 在 docs/research/spike-07-path-linter-portability/comparisons/父目录穿越与相似前缀欺骗.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 10.9 在 spikes/spike-07-path-linter-portability/benchmarks/bench_父目录穿越与相似前缀欺骗.py 建立可重复规模阶梯并记录“父目录穿越与相似前缀欺骗”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 10.10 在 docs/research/spike-07-path-linter-portability/findings/父目录穿越与相似前缀欺骗.md 总结“父目录穿越与相似前缀欺骗”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

- [ ] 10.11 为该主题生成带固定种子的路径 mutation corpus；验收：POSIX、Windows、UNC 变体写入 spikes/spike-07-path-linter-portability/fixtures/mutations/topic-10.json 且重复生成字节一致。
- [ ] 10.12 组合该主题与父目录穿越/相似前缀案例，新增回归测试；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：仓库根边界的允许/拒绝结果清楚。
- [ ] 10.13 加入 percent-encoding、Unicode normalization、mixed separator 的成对边界；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：每对路径有明确等价或拒绝断言。
- [ ] 10.14 在 docs/research/spike-07-path-linter-portability/comparisons/topic-10-platform-matrix.md 比较 POSIX/Windows 语义；验收：差异列出输入、预期、实现观察和来源。
- [ ] 10.15 在 spikes/spike-07-path-linter-portability/benchmarks/topic-10-scale.py 对 10、100、1000 个路径生成 linter 结果；验收：机器可读计数可重复。
- [ ] 10.16 为该主题增加拒绝路径与建议修复的安全测试；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：建议不会把越界路径自动改写为看似安全的路径。
- [ ] 10.17 新增从路径解析到 JSON/SARIF 输出的端到端场景；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：两个输出格式的规则码和定位一致。
- [ ] 10.18 在 docs/research/spike-07-path-linter-portability/findings/topic-10-closure.md 汇总兼容矩阵与边界；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：引用输入和结果文件存在且全套测试通过。
## 11. glob exclude 规则优先级

- [ ] 11.1 在 docs/research/spike-07-path-linter-portability/topics/glob-exclude-规则优先级.md 建立“glob exclude 规则优先级”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [ ] 11.2 为“glob exclude 规则优先级”新增本地有效合成夹具 spikes/spike-07-path-linter-portability/fixtures/glob-exclude-规则优先级-valid.json，并在 spikes/spike-07-path-linter-portability/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-07-path-linter-portability/fixtures/glob-exclude-规则优先级-valid.json 可解析。
- [ ] 11.3 在 spikes/spike-07-path-linter-portability/tests/test_glob_exclude_规则优先级.py 写预期行为测试，并在 spikes/spike-07-path-linter-portability/src/glob_exclude_规则优先级.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [ ] 11.4 实现 spikes/spike-07-path-linter-portability/src/glob_exclude_规则优先级.py 中处理“glob exclude 规则优先级”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [ ] 11.5 新增 spikes/spike-07-path-linter-portability/fixtures/glob-exclude-规则优先级-invalid.json 表示“glob exclude 规则优先级”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-07-path-linter-portability/fixtures/glob-exclude-规则优先级-invalid.json 可解析且 README 指出无效字段。
- [ ] 11.6 为“glob exclude 规则优先级”定义稳定诊断码和可定位消息，并补充到 test_glob_exclude_规则优先级.py；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 11.7 增加“glob exclude 规则优先级”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 11.8 在 docs/research/spike-07-path-linter-portability/comparisons/glob-exclude-规则优先级.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 11.9 在 spikes/spike-07-path-linter-portability/benchmarks/bench_glob_exclude_规则优先级.py 建立可重复规模阶梯并记录“glob exclude 规则优先级”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 11.10 在 docs/research/spike-07-path-linter-portability/findings/glob-exclude-规则优先级.md 总结“glob exclude 规则优先级”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

- [ ] 11.11 为该主题生成带固定种子的路径 mutation corpus；验收：POSIX、Windows、UNC 变体写入 spikes/spike-07-path-linter-portability/fixtures/mutations/topic-11.json 且重复生成字节一致。
- [ ] 11.12 组合该主题与父目录穿越/相似前缀案例，新增回归测试；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：仓库根边界的允许/拒绝结果清楚。
- [ ] 11.13 加入 percent-encoding、Unicode normalization、mixed separator 的成对边界；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：每对路径有明确等价或拒绝断言。
- [ ] 11.14 在 docs/research/spike-07-path-linter-portability/comparisons/topic-11-platform-matrix.md 比较 POSIX/Windows 语义；验收：差异列出输入、预期、实现观察和来源。
- [ ] 11.15 在 spikes/spike-07-path-linter-portability/benchmarks/topic-11-scale.py 对 10、100、1000 个路径生成 linter 结果；验收：机器可读计数可重复。
- [ ] 11.16 为该主题增加拒绝路径与建议修复的安全测试；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：建议不会把越界路径自动改写为看似安全的路径。
- [ ] 11.17 新增从路径解析到 JSON/SARIF 输出的端到端场景；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：两个输出格式的规则码和定位一致。
- [ ] 11.18 在 docs/research/spike-07-path-linter-portability/findings/topic-11-closure.md 汇总兼容矩阵与边界；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：引用输入和结果文件存在且全套测试通过。
## 12. 扩展名别名和大小写

- [ ] 12.1 在 docs/research/spike-07-path-linter-portability/topics/扩展名别名和大小写.md 建立“扩展名别名和大小写”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [ ] 12.2 为“扩展名别名和大小写”新增本地有效合成夹具 spikes/spike-07-path-linter-portability/fixtures/扩展名别名和大小写-valid.json，并在 spikes/spike-07-path-linter-portability/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-07-path-linter-portability/fixtures/扩展名别名和大小写-valid.json 可解析。
- [ ] 12.3 在 spikes/spike-07-path-linter-portability/tests/test_扩展名别名和大小写.py 写预期行为测试，并在 spikes/spike-07-path-linter-portability/src/扩展名别名和大小写.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [ ] 12.4 实现 spikes/spike-07-path-linter-portability/src/扩展名别名和大小写.py 中处理“扩展名别名和大小写”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [ ] 12.5 新增 spikes/spike-07-path-linter-portability/fixtures/扩展名别名和大小写-invalid.json 表示“扩展名别名和大小写”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-07-path-linter-portability/fixtures/扩展名别名和大小写-invalid.json 可解析且 README 指出无效字段。
- [ ] 12.6 为“扩展名别名和大小写”定义稳定诊断码和可定位消息，并补充到 test_扩展名别名和大小写.py；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 12.7 增加“扩展名别名和大小写”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 12.8 在 docs/research/spike-07-path-linter-portability/comparisons/扩展名别名和大小写.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 12.9 在 spikes/spike-07-path-linter-portability/benchmarks/bench_扩展名别名和大小写.py 建立可重复规模阶梯并记录“扩展名别名和大小写”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 12.10 在 docs/research/spike-07-path-linter-portability/findings/扩展名别名和大小写.md 总结“扩展名别名和大小写”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

- [ ] 12.11 为该主题生成带固定种子的路径 mutation corpus；验收：POSIX、Windows、UNC 变体写入 spikes/spike-07-path-linter-portability/fixtures/mutations/topic-12.json 且重复生成字节一致。
- [ ] 12.12 组合该主题与父目录穿越/相似前缀案例，新增回归测试；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：仓库根边界的允许/拒绝结果清楚。
- [ ] 12.13 加入 percent-encoding、Unicode normalization、mixed separator 的成对边界；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：每对路径有明确等价或拒绝断言。
- [ ] 12.14 在 docs/research/spike-07-path-linter-portability/comparisons/topic-12-platform-matrix.md 比较 POSIX/Windows 语义；验收：差异列出输入、预期、实现观察和来源。
- [ ] 12.15 在 spikes/spike-07-path-linter-portability/benchmarks/topic-12-scale.py 对 10、100、1000 个路径生成 linter 结果；验收：机器可读计数可重复。
- [ ] 12.16 为该主题增加拒绝路径与建议修复的安全测试；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：建议不会把越界路径自动改写为看似安全的路径。
- [ ] 12.17 新增从路径解析到 JSON/SARIF 输出的端到端场景；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：两个输出格式的规则码和定位一致。
- [ ] 12.18 在 docs/research/spike-07-path-linter-portability/findings/topic-12-closure.md 汇总兼容矩阵与边界；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：引用输入和结果文件存在且全套测试通过。
## 13. 空 segment 与尾斜杠

- [ ] 13.1 在 docs/research/spike-07-path-linter-portability/topics/空-segment-与尾斜杠.md 建立“空 segment 与尾斜杠”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [ ] 13.2 为“空 segment 与尾斜杠”新增本地有效合成夹具 spikes/spike-07-path-linter-portability/fixtures/空-segment-与尾斜杠-valid.json，并在 spikes/spike-07-path-linter-portability/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-07-path-linter-portability/fixtures/空-segment-与尾斜杠-valid.json 可解析。
- [ ] 13.3 在 spikes/spike-07-path-linter-portability/tests/test_空_segment_与尾斜杠.py 写预期行为测试，并在 spikes/spike-07-path-linter-portability/src/空_segment_与尾斜杠.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [ ] 13.4 实现 spikes/spike-07-path-linter-portability/src/空_segment_与尾斜杠.py 中处理“空 segment 与尾斜杠”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [ ] 13.5 新增 spikes/spike-07-path-linter-portability/fixtures/空-segment-与尾斜杠-invalid.json 表示“空 segment 与尾斜杠”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-07-path-linter-portability/fixtures/空-segment-与尾斜杠-invalid.json 可解析且 README 指出无效字段。
- [ ] 13.6 为“空 segment 与尾斜杠”定义稳定诊断码和可定位消息，并补充到 test_空_segment_与尾斜杠.py；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 13.7 增加“空 segment 与尾斜杠”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 13.8 在 docs/research/spike-07-path-linter-portability/comparisons/空-segment-与尾斜杠.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 13.9 在 spikes/spike-07-path-linter-portability/benchmarks/bench_空_segment_与尾斜杠.py 建立可重复规模阶梯并记录“空 segment 与尾斜杠”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 13.10 在 docs/research/spike-07-path-linter-portability/findings/空-segment-与尾斜杠.md 总结“空 segment 与尾斜杠”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

- [ ] 13.11 为该主题生成带固定种子的路径 mutation corpus；验收：POSIX、Windows、UNC 变体写入 spikes/spike-07-path-linter-portability/fixtures/mutations/topic-13.json 且重复生成字节一致。
- [ ] 13.12 组合该主题与父目录穿越/相似前缀案例，新增回归测试；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：仓库根边界的允许/拒绝结果清楚。
- [ ] 13.13 加入 percent-encoding、Unicode normalization、mixed separator 的成对边界；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：每对路径有明确等价或拒绝断言。
- [ ] 13.14 在 docs/research/spike-07-path-linter-portability/comparisons/topic-13-platform-matrix.md 比较 POSIX/Windows 语义；验收：差异列出输入、预期、实现观察和来源。
- [ ] 13.15 在 spikes/spike-07-path-linter-portability/benchmarks/topic-13-scale.py 对 10、100、1000 个路径生成 linter 结果；验收：机器可读计数可重复。
- [ ] 13.16 为该主题增加拒绝路径与建议修复的安全测试；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：建议不会把越界路径自动改写为看似安全的路径。
- [ ] 13.17 新增从路径解析到 JSON/SARIF 输出的端到端场景；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：两个输出格式的规则码和定位一致。
- [ ] 13.18 在 docs/research/spike-07-path-linter-portability/findings/topic-13-closure.md 汇总兼容矩阵与边界；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：引用输入和结果文件存在且全套测试通过。
## 14. 多仓库根目录解析

- [ ] 14.1 在 docs/research/spike-07-path-linter-portability/topics/多仓库根目录解析.md 建立“多仓库根目录解析”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [ ] 14.2 为“多仓库根目录解析”新增本地有效合成夹具 spikes/spike-07-path-linter-portability/fixtures/多仓库根目录解析-valid.json，并在 spikes/spike-07-path-linter-portability/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-07-path-linter-portability/fixtures/多仓库根目录解析-valid.json 可解析。
- [ ] 14.3 在 spikes/spike-07-path-linter-portability/tests/test_多仓库根目录解析.py 写预期行为测试，并在 spikes/spike-07-path-linter-portability/src/多仓库根目录解析.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [ ] 14.4 实现 spikes/spike-07-path-linter-portability/src/多仓库根目录解析.py 中处理“多仓库根目录解析”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [ ] 14.5 新增 spikes/spike-07-path-linter-portability/fixtures/多仓库根目录解析-invalid.json 表示“多仓库根目录解析”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-07-path-linter-portability/fixtures/多仓库根目录解析-invalid.json 可解析且 README 指出无效字段。
- [ ] 14.6 为“多仓库根目录解析”定义稳定诊断码和可定位消息，并补充到 test_多仓库根目录解析.py；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 14.7 增加“多仓库根目录解析”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 14.8 在 docs/research/spike-07-path-linter-portability/comparisons/多仓库根目录解析.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 14.9 在 spikes/spike-07-path-linter-portability/benchmarks/bench_多仓库根目录解析.py 建立可重复规模阶梯并记录“多仓库根目录解析”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 14.10 在 docs/research/spike-07-path-linter-portability/findings/多仓库根目录解析.md 总结“多仓库根目录解析”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

- [ ] 14.11 为该主题生成带固定种子的路径 mutation corpus；验收：POSIX、Windows、UNC 变体写入 spikes/spike-07-path-linter-portability/fixtures/mutations/topic-14.json 且重复生成字节一致。
- [ ] 14.12 组合该主题与父目录穿越/相似前缀案例，新增回归测试；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：仓库根边界的允许/拒绝结果清楚。
- [ ] 14.13 加入 percent-encoding、Unicode normalization、mixed separator 的成对边界；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：每对路径有明确等价或拒绝断言。
- [ ] 14.14 在 docs/research/spike-07-path-linter-portability/comparisons/topic-14-platform-matrix.md 比较 POSIX/Windows 语义；验收：差异列出输入、预期、实现观察和来源。
- [ ] 14.15 在 spikes/spike-07-path-linter-portability/benchmarks/topic-14-scale.py 对 10、100、1000 个路径生成 linter 结果；验收：机器可读计数可重复。
- [ ] 14.16 为该主题增加拒绝路径与建议修复的安全测试；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：建议不会把越界路径自动改写为看似安全的路径。
- [ ] 14.17 新增从路径解析到 JSON/SARIF 输出的端到端场景；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：两个输出格式的规则码和定位一致。
- [ ] 14.18 在 docs/research/spike-07-path-linter-portability/findings/topic-14-closure.md 汇总兼容矩阵与边界；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：引用输入和结果文件存在且全套测试通过。
## 15. 诊断源码位置稳定性

- [ ] 15.1 在 docs/research/spike-07-path-linter-portability/topics/诊断源码位置稳定性.md 建立“诊断源码位置稳定性”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [ ] 15.2 为“诊断源码位置稳定性”新增本地有效合成夹具 spikes/spike-07-path-linter-portability/fixtures/诊断源码位置稳定性-valid.json，并在 spikes/spike-07-path-linter-portability/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-07-path-linter-portability/fixtures/诊断源码位置稳定性-valid.json 可解析。
- [ ] 15.3 在 spikes/spike-07-path-linter-portability/tests/test_诊断源码位置稳定性.py 写预期行为测试，并在 spikes/spike-07-path-linter-portability/src/诊断源码位置稳定性.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [ ] 15.4 实现 spikes/spike-07-path-linter-portability/src/诊断源码位置稳定性.py 中处理“诊断源码位置稳定性”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [ ] 15.5 新增 spikes/spike-07-path-linter-portability/fixtures/诊断源码位置稳定性-invalid.json 表示“诊断源码位置稳定性”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-07-path-linter-portability/fixtures/诊断源码位置稳定性-invalid.json 可解析且 README 指出无效字段。
- [ ] 15.6 为“诊断源码位置稳定性”定义稳定诊断码和可定位消息，并补充到 test_诊断源码位置稳定性.py；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 15.7 增加“诊断源码位置稳定性”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 15.8 在 docs/research/spike-07-path-linter-portability/comparisons/诊断源码位置稳定性.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 15.9 在 spikes/spike-07-path-linter-portability/benchmarks/bench_诊断源码位置稳定性.py 建立可重复规模阶梯并记录“诊断源码位置稳定性”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 15.10 在 docs/research/spike-07-path-linter-portability/findings/诊断源码位置稳定性.md 总结“诊断源码位置稳定性”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

- [ ] 15.11 为该主题生成带固定种子的路径 mutation corpus；验收：POSIX、Windows、UNC 变体写入 spikes/spike-07-path-linter-portability/fixtures/mutations/topic-15.json 且重复生成字节一致。
- [ ] 15.12 组合该主题与父目录穿越/相似前缀案例，新增回归测试；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：仓库根边界的允许/拒绝结果清楚。
- [ ] 15.13 加入 percent-encoding、Unicode normalization、mixed separator 的成对边界；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：每对路径有明确等价或拒绝断言。
- [ ] 15.14 在 docs/research/spike-07-path-linter-portability/comparisons/topic-15-platform-matrix.md 比较 POSIX/Windows 语义；验收：差异列出输入、预期、实现观察和来源。
- [ ] 15.15 在 spikes/spike-07-path-linter-portability/benchmarks/topic-15-scale.py 对 10、100、1000 个路径生成 linter 结果；验收：机器可读计数可重复。
- [ ] 15.16 为该主题增加拒绝路径与建议修复的安全测试；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：建议不会把越界路径自动改写为看似安全的路径。
- [ ] 15.17 新增从路径解析到 JSON/SARIF 输出的端到端场景；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：两个输出格式的规则码和定位一致。
- [ ] 15.18 在 docs/research/spike-07-path-linter-portability/findings/topic-15-closure.md 汇总兼容矩阵与边界；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：引用输入和结果文件存在且全套测试通过。
## 16. 安全修复建议与不可自动修复项

- [ ] 16.1 在 docs/research/spike-07-path-linter-portability/topics/安全修复建议与不可自动修复项.md 建立“安全修复建议与不可自动修复项”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [ ] 16.2 为“安全修复建议与不可自动修复项”新增本地有效合成夹具 spikes/spike-07-path-linter-portability/fixtures/安全修复建议与不可自动修复项-valid.json，并在 spikes/spike-07-path-linter-portability/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-07-path-linter-portability/fixtures/安全修复建议与不可自动修复项-valid.json 可解析。
- [ ] 16.3 在 spikes/spike-07-path-linter-portability/tests/test_安全修复建议与不可自动修复项.py 写预期行为测试，并在 spikes/spike-07-path-linter-portability/src/安全修复建议与不可自动修复项.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [ ] 16.4 实现 spikes/spike-07-path-linter-portability/src/安全修复建议与不可自动修复项.py 中处理“安全修复建议与不可自动修复项”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [ ] 16.5 新增 spikes/spike-07-path-linter-portability/fixtures/安全修复建议与不可自动修复项-invalid.json 表示“安全修复建议与不可自动修复项”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-07-path-linter-portability/fixtures/安全修复建议与不可自动修复项-invalid.json 可解析且 README 指出无效字段。
- [ ] 16.6 为“安全修复建议与不可自动修复项”定义稳定诊断码和可定位消息，并补充到 test_安全修复建议与不可自动修复项.py；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 16.7 增加“安全修复建议与不可自动修复项”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 16.8 在 docs/research/spike-07-path-linter-portability/comparisons/安全修复建议与不可自动修复项.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 16.9 在 spikes/spike-07-path-linter-portability/benchmarks/bench_安全修复建议与不可自动修复项.py 建立可重复规模阶梯并记录“安全修复建议与不可自动修复项”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 16.10 在 docs/research/spike-07-path-linter-portability/findings/安全修复建议与不可自动修复项.md 总结“安全修复建议与不可自动修复项”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

- [ ] 16.11 为该主题生成带固定种子的路径 mutation corpus；验收：POSIX、Windows、UNC 变体写入 spikes/spike-07-path-linter-portability/fixtures/mutations/topic-16.json 且重复生成字节一致。
- [ ] 16.12 组合该主题与父目录穿越/相似前缀案例，新增回归测试；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：仓库根边界的允许/拒绝结果清楚。
- [ ] 16.13 加入 percent-encoding、Unicode normalization、mixed separator 的成对边界；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：每对路径有明确等价或拒绝断言。
- [ ] 16.14 在 docs/research/spike-07-path-linter-portability/comparisons/topic-16-platform-matrix.md 比较 POSIX/Windows 语义；验收：差异列出输入、预期、实现观察和来源。
- [ ] 16.15 在 spikes/spike-07-path-linter-portability/benchmarks/topic-16-scale.py 对 10、100、1000 个路径生成 linter 结果；验收：机器可读计数可重复。
- [ ] 16.16 为该主题增加拒绝路径与建议修复的安全测试；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：建议不会把越界路径自动改写为看似安全的路径。
- [ ] 16.17 新增从路径解析到 JSON/SARIF 输出的端到端场景；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：两个输出格式的规则码和定位一致。
- [ ] 16.18 在 docs/research/spike-07-path-linter-portability/findings/topic-16-closure.md 汇总兼容矩阵与边界；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：引用输入和结果文件存在且全套测试通过。
## 17. JSON 机器可读输出顺序

- [ ] 17.1 在 docs/research/spike-07-path-linter-portability/topics/json-机器可读输出顺序.md 建立“JSON 机器可读输出顺序”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [ ] 17.2 为“JSON 机器可读输出顺序”新增本地有效合成夹具 spikes/spike-07-path-linter-portability/fixtures/json-机器可读输出顺序-valid.json，并在 spikes/spike-07-path-linter-portability/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-07-path-linter-portability/fixtures/json-机器可读输出顺序-valid.json 可解析。
- [ ] 17.3 在 spikes/spike-07-path-linter-portability/tests/test_json_机器可读输出顺序.py 写预期行为测试，并在 spikes/spike-07-path-linter-portability/src/json_机器可读输出顺序.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [ ] 17.4 实现 spikes/spike-07-path-linter-portability/src/json_机器可读输出顺序.py 中处理“JSON 机器可读输出顺序”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [ ] 17.5 新增 spikes/spike-07-path-linter-portability/fixtures/json-机器可读输出顺序-invalid.json 表示“JSON 机器可读输出顺序”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-07-path-linter-portability/fixtures/json-机器可读输出顺序-invalid.json 可解析且 README 指出无效字段。
- [ ] 17.6 为“JSON 机器可读输出顺序”定义稳定诊断码和可定位消息，并补充到 test_json_机器可读输出顺序.py；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 17.7 增加“JSON 机器可读输出顺序”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 17.8 在 docs/research/spike-07-path-linter-portability/comparisons/json-机器可读输出顺序.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 17.9 在 spikes/spike-07-path-linter-portability/benchmarks/bench_json_机器可读输出顺序.py 建立可重复规模阶梯并记录“JSON 机器可读输出顺序”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 17.10 在 docs/research/spike-07-path-linter-portability/findings/json-机器可读输出顺序.md 总结“JSON 机器可读输出顺序”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

- [ ] 17.11 为该主题生成带固定种子的路径 mutation corpus；验收：POSIX、Windows、UNC 变体写入 spikes/spike-07-path-linter-portability/fixtures/mutations/topic-17.json 且重复生成字节一致。
- [ ] 17.12 组合该主题与父目录穿越/相似前缀案例，新增回归测试；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：仓库根边界的允许/拒绝结果清楚。
- [ ] 17.13 加入 percent-encoding、Unicode normalization、mixed separator 的成对边界；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：每对路径有明确等价或拒绝断言。
- [ ] 17.14 在 docs/research/spike-07-path-linter-portability/comparisons/topic-17-platform-matrix.md 比较 POSIX/Windows 语义；验收：差异列出输入、预期、实现观察和来源。
- [ ] 17.15 在 spikes/spike-07-path-linter-portability/benchmarks/topic-17-scale.py 对 10、100、1000 个路径生成 linter 结果；验收：机器可读计数可重复。
- [ ] 17.16 为该主题增加拒绝路径与建议修复的安全测试；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：建议不会把越界路径自动改写为看似安全的路径。
- [ ] 17.17 新增从路径解析到 JSON/SARIF 输出的端到端场景；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：两个输出格式的规则码和定位一致。
- [ ] 17.18 在 docs/research/spike-07-path-linter-portability/findings/topic-17-closure.md 汇总兼容矩阵与边界；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：引用输入和结果文件存在且全套测试通过。
## 18. SARIF 结果映射

- [ ] 18.1 在 docs/research/spike-07-path-linter-portability/topics/sarif-结果映射.md 建立“SARIF 结果映射”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [ ] 18.2 为“SARIF 结果映射”新增本地有效合成夹具 spikes/spike-07-path-linter-portability/fixtures/sarif-结果映射-valid.json，并在 spikes/spike-07-path-linter-portability/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-07-path-linter-portability/fixtures/sarif-结果映射-valid.json 可解析。
- [ ] 18.3 在 spikes/spike-07-path-linter-portability/tests/test_sarif_结果映射.py 写预期行为测试，并在 spikes/spike-07-path-linter-portability/src/sarif_结果映射.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [ ] 18.4 实现 spikes/spike-07-path-linter-portability/src/sarif_结果映射.py 中处理“SARIF 结果映射”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [ ] 18.5 新增 spikes/spike-07-path-linter-portability/fixtures/sarif-结果映射-invalid.json 表示“SARIF 结果映射”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-07-path-linter-portability/fixtures/sarif-结果映射-invalid.json 可解析且 README 指出无效字段。
- [ ] 18.6 为“SARIF 结果映射”定义稳定诊断码和可定位消息，并补充到 test_sarif_结果映射.py；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 18.7 增加“SARIF 结果映射”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 18.8 在 docs/research/spike-07-path-linter-portability/comparisons/sarif-结果映射.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 18.9 在 spikes/spike-07-path-linter-portability/benchmarks/bench_sarif_结果映射.py 建立可重复规模阶梯并记录“SARIF 结果映射”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 18.10 在 docs/research/spike-07-path-linter-portability/findings/sarif-结果映射.md 总结“SARIF 结果映射”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

- [ ] 18.11 为该主题生成带固定种子的路径 mutation corpus；验收：POSIX、Windows、UNC 变体写入 spikes/spike-07-path-linter-portability/fixtures/mutations/topic-18.json 且重复生成字节一致。
- [ ] 18.12 组合该主题与父目录穿越/相似前缀案例，新增回归测试；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：仓库根边界的允许/拒绝结果清楚。
- [ ] 18.13 加入 percent-encoding、Unicode normalization、mixed separator 的成对边界；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：每对路径有明确等价或拒绝断言。
- [ ] 18.14 在 docs/research/spike-07-path-linter-portability/comparisons/topic-18-platform-matrix.md 比较 POSIX/Windows 语义；验收：差异列出输入、预期、实现观察和来源。
- [ ] 18.15 在 spikes/spike-07-path-linter-portability/benchmarks/topic-18-scale.py 对 10、100、1000 个路径生成 linter 结果；验收：机器可读计数可重复。
- [ ] 18.16 为该主题增加拒绝路径与建议修复的安全测试；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：建议不会把越界路径自动改写为看似安全的路径。
- [ ] 18.17 新增从路径解析到 JSON/SARIF 输出的端到端场景；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：两个输出格式的规则码和定位一致。
- [ ] 18.18 在 docs/research/spike-07-path-linter-portability/findings/topic-18-closure.md 汇总兼容矩阵与边界；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：引用输入和结果文件存在且全套测试通过。
## 19. 大规模路径集性能与可重复性

- [ ] 19.1 在 docs/research/spike-07-path-linter-portability/topics/大规模路径集性能与可重复性.md 建立“大规模路径集性能与可重复性”证据基线，列出仓库来源路径、输入输出契约、一个未知项和可判定验收例；验收：Evidence、Unknown、Acceptance 三项齐全且路径可定位。
- [ ] 19.2 为“大规模路径集性能与可重复性”新增本地有效合成夹具 spikes/spike-07-path-linter-portability/fixtures/大规模路径集性能与可重复性-valid.json，并在 spikes/spike-07-path-linter-portability/README.md 说明字段和关系；验收：python -m json.tool spikes/spike-07-path-linter-portability/fixtures/大规模路径集性能与可重复性-valid.json 可解析。
- [ ] 19.3 在 spikes/spike-07-path-linter-portability/tests/test_大规模路径集性能与可重复性.py 写预期行为测试，并在 spikes/spike-07-path-linter-portability/src/大规模路径集性能与可重复性.py 放置显式未实现 stub；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：失败点是预期行为断言而不是导入或语法错误。
- [ ] 19.4 实现 spikes/spike-07-path-linter-portability/src/大规模路径集性能与可重复性.py 中处理“大规模路径集性能与可重复性”的确定性逻辑；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：前一项有效案例测试通过且结果与契约一致。
- [ ] 19.5 新增 spikes/spike-07-path-linter-portability/fixtures/大规模路径集性能与可重复性-invalid.json 表示“大规模路径集性能与可重复性”的一个明确无效输入，并记录预期拒绝原因；验收：python -m json.tool spikes/spike-07-path-linter-portability/fixtures/大规模路径集性能与可重复性-invalid.json 可解析且 README 指出无效字段。
- [ ] 19.6 为“大规模路径集性能与可重复性”定义稳定诊断码和可定位消息，并补充到 test_大规模路径集性能与可重复性.py；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：测试断言精确错误码、位置和稳定排序。
- [ ] 19.7 增加“大规模路径集性能与可重复性”至少两个边界值的合成案例并实现预期处理；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：空值、上限或 Unicode 等边界由测试明确断言。
- [ ] 19.8 在 docs/research/spike-07-path-linter-portability/comparisons/大规模路径集性能与可重复性.md 用同一组固定合成输入比较两种处理策略；验收：表格列出输入、观察、取舍和结论限制，且本地命令可重放。
- [ ] 19.9 在 spikes/spike-07-path-linter-portability/benchmarks/bench_大规模路径集性能与可重复性.py 建立可重复规模阶梯并记录“大规模路径集性能与可重复性”的计数或耗时；运行脚本，验收：至少三个规模产生机器可读结果，不虚构性能目标。
- [ ] 19.10 在 docs/research/spike-07-path-linter-portability/findings/大规模路径集性能与可重复性.md 总结“大规模路径集性能与可重复性”的支持证据、假设、未决项和复现命令；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：全套单测通过且引用的夹具与代码文件存在。

- [ ] 19.11 为该主题生成带固定种子的路径 mutation corpus；验收：POSIX、Windows、UNC 变体写入 spikes/spike-07-path-linter-portability/fixtures/mutations/topic-19.json 且重复生成字节一致。
- [ ] 19.12 组合该主题与父目录穿越/相似前缀案例，新增回归测试；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：仓库根边界的允许/拒绝结果清楚。
- [ ] 19.13 加入 percent-encoding、Unicode normalization、mixed separator 的成对边界；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：每对路径有明确等价或拒绝断言。
- [ ] 19.14 在 docs/research/spike-07-path-linter-portability/comparisons/topic-19-platform-matrix.md 比较 POSIX/Windows 语义；验收：差异列出输入、预期、实现观察和来源。
- [ ] 19.15 在 spikes/spike-07-path-linter-portability/benchmarks/topic-19-scale.py 对 10、100、1000 个路径生成 linter 结果；验收：机器可读计数可重复。
- [ ] 19.16 为该主题增加拒绝路径与建议修复的安全测试；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：建议不会把越界路径自动改写为看似安全的路径。
- [ ] 19.17 新增从路径解析到 JSON/SARIF 输出的端到端场景；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：两个输出格式的规则码和定位一致。
- [ ] 19.18 在 docs/research/spike-07-path-linter-portability/findings/topic-19-closure.md 汇总兼容矩阵与边界；运行 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v，验收：引用输入和结果文件存在且全套测试通过。
## Workflow follow-up

- Review the research and prototype outputs before archiving the change.
