# Tasks

## 1. 视觉 token 和品牌基线

- [x] 1.1 在 docs/research/spike-15-project-site/topics/01-视觉-token-和品牌基线.md 建立“视觉 token 和品牌基线”事实和验收简报，引用本仓库来源并标明未知；验收：文件含 Source、Unknown、Acceptance。
- [x] 1.2 在 spikes/spike-15-project-site/site/assets/data/01-视觉-token-和品牌基线.json 建立“视觉 token 和品牌基线”的本地内容数据，并链接仓库材料；验收：python -m json.tool spikes/spike-15-project-site/site/assets/data/01-视觉-token-和品牌基线.json 可解析且每条事实有 source 字段。
- [x] 1.3 在 spikes/spike-15-project-site/site/ 中为“视觉 token 和品牌基线”实现语义化页面区块或模板，复用共享导航和设计 token；验收：页面有唯一标题、主 landmark 和可见来源链接。
- [x] 1.4 为“视觉 token 和品牌基线”添加渐进增强交互，优先使用原生链接/表单和无依赖 JavaScript；验收：脚本关闭时核心内容仍可读，交互状态可见。
- [x] 1.5 为“视觉 token 和品牌基线”补充窄屏与宽屏样式，并遵守 prefers-reduced-motion；验收：CSS 无横向溢出且检查清单列出两个 viewport。
- [x] 1.6 为“视觉 token 和品牌基线”实现空数据、无匹配和运行错误状态；验收：状态文案可读、可恢复，并且无 JavaScript 时提供静态说明。
- [x] 1.7 为“视觉 token 和品牌基线”补充键盘焦点、可访问名称、语义结构和对比度检查；验收：研究材料列出可逐步执行的键盘检查并注明未做屏幕阅读器实测。
- [x] 1.8 在 spikes/spike-15-project-site/tests/test_site_01-视觉-token-和品牌基线.py 增加 Python 标准库静态检查；运行 python -m unittest discover -s spikes/spike-15-project-site/tests -v，验收：断言页面标题、来源链接和本地资源存在。
- [x] 1.9 对“视觉 token 和品牌基线”执行静态安全与部署路径检查，确保不使用 eval、远程脚本或绝对站点根路径；运行该主题测试，验收：仓库源文件中检查项通过。
- [x] 1.10 在 docs/research/spike-15-project-site/findings/01-视觉-token-和品牌基线.md 记录实现边界、事实来源、复现命令和未验证事项；验收：站点测试全通过且所有链接可追溯到本地材料。

- [x] 1.11 为该站点主题的全部事实添加来源、状态标签和仓库链接；验收：本地内容 JSON 解析成功且没有无来源事实。
- [ ] 1.12 把该主题接入本地搜索/筛选索引并测试组合条件；运行 python -m unittest discover -s spikes/spike-15-project-site/tests -v，验收：命中、无匹配和清除条件都可观察。
- [ ] 1.13 为该主题验证深链接和项目页 base path 下的相对资源；运行 python -m unittest discover -s spikes/spike-15-project-site/tests -v，验收：站点不依赖以斜线开头的根路径。
- [ ] 1.14 补充该主题的空、加载、错误或无 JavaScript fallback；验收：核心内容无需脚本仍可阅读。
- [ ] 1.15 检查该主题控件的 keyboard order、focus visibility 和 accessible name；验收：逐项写入本地检查材料且无未声明实测。
- [ ] 1.16 把该主题加入 Python 标准库静态 HTML/link 测试；运行 python -m unittest discover -s spikes/spike-15-project-site/tests -v，验收：标题、source、资源与内部链接断言通过。
- [ ] 1.17 对该主题执行安全/轻量检查，禁止远程脚本、eval 和未经转义的 HTML 注入；验收：静态扫描报告和 source test 通过。
- [ ] 1.18 在 docs/research/spike-15-project-site/findings/topic-01-closure.md 记录事实来源、交互限制和部署路径；运行全套静态测试，验收：所有内部链接可追溯且 site artifact 文件齐全。
## 2. 项目首页和定位文案

- [ ] 2.1 在 docs/research/spike-15-project-site/topics/02-项目首页和定位文案.md 建立“项目首页和定位文案”事实和验收简报，引用本仓库来源并标明未知；验收：文件含 Source、Unknown、Acceptance。
- [ ] 2.2 在 spikes/spike-15-project-site/site/assets/data/02-项目首页和定位文案.json 建立“项目首页和定位文案”的本地内容数据，并链接仓库材料；验收：python -m json.tool spikes/spike-15-project-site/site/assets/data/02-项目首页和定位文案.json 可解析且每条事实有 source 字段。
- [ ] 2.3 在 spikes/spike-15-project-site/site/ 中为“项目首页和定位文案”实现语义化页面区块或模板，复用共享导航和设计 token；验收：页面有唯一标题、主 landmark 和可见来源链接。
- [ ] 2.4 为“项目首页和定位文案”添加渐进增强交互，优先使用原生链接/表单和无依赖 JavaScript；验收：脚本关闭时核心内容仍可读，交互状态可见。
- [ ] 2.5 为“项目首页和定位文案”补充窄屏与宽屏样式，并遵守 prefers-reduced-motion；验收：CSS 无横向溢出且检查清单列出两个 viewport。
- [ ] 2.6 为“项目首页和定位文案”实现空数据、无匹配和运行错误状态；验收：状态文案可读、可恢复，并且无 JavaScript 时提供静态说明。
- [ ] 2.7 为“项目首页和定位文案”补充键盘焦点、可访问名称、语义结构和对比度检查；验收：研究材料列出可逐步执行的键盘检查并注明未做屏幕阅读器实测。
- [ ] 2.8 在 spikes/spike-15-project-site/tests/test_site_02-项目首页和定位文案.py 增加 Python 标准库静态检查；运行 python -m unittest discover -s spikes/spike-15-project-site/tests -v，验收：断言页面标题、来源链接和本地资源存在。
- [ ] 2.9 对“项目首页和定位文案”执行静态安全与部署路径检查，确保不使用 eval、远程脚本或绝对站点根路径；运行该主题测试，验收：仓库源文件中检查项通过。
- [ ] 2.10 在 docs/research/spike-15-project-site/findings/02-项目首页和定位文案.md 记录实现边界、事实来源、复现命令和未验证事项；验收：站点测试全通过且所有链接可追溯到本地材料。

- [ ] 2.11 为该站点主题的全部事实添加来源、状态标签和仓库链接；验收：本地内容 JSON 解析成功且没有无来源事实。
- [ ] 2.12 把该主题接入本地搜索/筛选索引并测试组合条件；运行 python -m unittest discover -s spikes/spike-15-project-site/tests -v，验收：命中、无匹配和清除条件都可观察。
- [ ] 2.13 为该主题验证深链接和项目页 base path 下的相对资源；运行 python -m unittest discover -s spikes/spike-15-project-site/tests -v，验收：站点不依赖以斜线开头的根路径。
- [ ] 2.14 补充该主题的空、加载、错误或无 JavaScript fallback；验收：核心内容无需脚本仍可阅读。
- [ ] 2.15 检查该主题控件的 keyboard order、focus visibility 和 accessible name；验收：逐项写入本地检查材料且无未声明实测。
- [ ] 2.16 把该主题加入 Python 标准库静态 HTML/link 测试；运行 python -m unittest discover -s spikes/spike-15-project-site/tests -v，验收：标题、source、资源与内部链接断言通过。
- [ ] 2.17 对该主题执行安全/轻量检查，禁止远程脚本、eval 和未经转义的 HTML 注入；验收：静态扫描报告和 source test 通过。
- [ ] 2.18 在 docs/research/spike-15-project-site/findings/topic-02-closure.md 记录事实来源、交互限制和部署路径；运行全套静态测试，验收：所有内部链接可追溯且 site artifact 文件齐全。
## 3. 全站导航与当前页状态

- [ ] 3.1 在 docs/research/spike-15-project-site/topics/03-全站导航与当前页状态.md 建立“全站导航与当前页状态”事实和验收简报，引用本仓库来源并标明未知；验收：文件含 Source、Unknown、Acceptance。
- [ ] 3.2 在 spikes/spike-15-project-site/site/assets/data/03-全站导航与当前页状态.json 建立“全站导航与当前页状态”的本地内容数据，并链接仓库材料；验收：python -m json.tool spikes/spike-15-project-site/site/assets/data/03-全站导航与当前页状态.json 可解析且每条事实有 source 字段。
- [ ] 3.3 在 spikes/spike-15-project-site/site/ 中为“全站导航与当前页状态”实现语义化页面区块或模板，复用共享导航和设计 token；验收：页面有唯一标题、主 landmark 和可见来源链接。
- [ ] 3.4 为“全站导航与当前页状态”添加渐进增强交互，优先使用原生链接/表单和无依赖 JavaScript；验收：脚本关闭时核心内容仍可读，交互状态可见。
- [ ] 3.5 为“全站导航与当前页状态”补充窄屏与宽屏样式，并遵守 prefers-reduced-motion；验收：CSS 无横向溢出且检查清单列出两个 viewport。
- [ ] 3.6 为“全站导航与当前页状态”实现空数据、无匹配和运行错误状态；验收：状态文案可读、可恢复，并且无 JavaScript 时提供静态说明。
- [ ] 3.7 为“全站导航与当前页状态”补充键盘焦点、可访问名称、语义结构和对比度检查；验收：研究材料列出可逐步执行的键盘检查并注明未做屏幕阅读器实测。
- [ ] 3.8 在 spikes/spike-15-project-site/tests/test_site_03-全站导航与当前页状态.py 增加 Python 标准库静态检查；运行 python -m unittest discover -s spikes/spike-15-project-site/tests -v，验收：断言页面标题、来源链接和本地资源存在。
- [ ] 3.9 对“全站导航与当前页状态”执行静态安全与部署路径检查，确保不使用 eval、远程脚本或绝对站点根路径；运行该主题测试，验收：仓库源文件中检查项通过。
- [ ] 3.10 在 docs/research/spike-15-project-site/findings/03-全站导航与当前页状态.md 记录实现边界、事实来源、复现命令和未验证事项；验收：站点测试全通过且所有链接可追溯到本地材料。

- [ ] 3.11 为该站点主题的全部事实添加来源、状态标签和仓库链接；验收：本地内容 JSON 解析成功且没有无来源事实。
- [ ] 3.12 把该主题接入本地搜索/筛选索引并测试组合条件；运行 python -m unittest discover -s spikes/spike-15-project-site/tests -v，验收：命中、无匹配和清除条件都可观察。
- [ ] 3.13 为该主题验证深链接和项目页 base path 下的相对资源；运行 python -m unittest discover -s spikes/spike-15-project-site/tests -v，验收：站点不依赖以斜线开头的根路径。
- [ ] 3.14 补充该主题的空、加载、错误或无 JavaScript fallback；验收：核心内容无需脚本仍可阅读。
- [ ] 3.15 检查该主题控件的 keyboard order、focus visibility 和 accessible name；验收：逐项写入本地检查材料且无未声明实测。
- [ ] 3.16 把该主题加入 Python 标准库静态 HTML/link 测试；运行 python -m unittest discover -s spikes/spike-15-project-site/tests -v，验收：标题、source、资源与内部链接断言通过。
- [ ] 3.17 对该主题执行安全/轻量检查，禁止远程脚本、eval 和未经转义的 HTML 注入；验收：静态扫描报告和 source test 通过。
- [ ] 3.18 在 docs/research/spike-15-project-site/findings/topic-03-closure.md 记录事实来源、交互限制和部署路径；运行全套静态测试，验收：所有内部链接可追溯且 site artifact 文件齐全。
## 4. 研究目录页

- [ ] 4.1 在 docs/research/spike-15-project-site/topics/04-研究目录页.md 建立“研究目录页”事实和验收简报，引用本仓库来源并标明未知；验收：文件含 Source、Unknown、Acceptance。
- [ ] 4.2 在 spikes/spike-15-project-site/site/assets/data/04-研究目录页.json 建立“研究目录页”的本地内容数据，并链接仓库材料；验收：python -m json.tool spikes/spike-15-project-site/site/assets/data/04-研究目录页.json 可解析且每条事实有 source 字段。
- [ ] 4.3 在 spikes/spike-15-project-site/site/ 中为“研究目录页”实现语义化页面区块或模板，复用共享导航和设计 token；验收：页面有唯一标题、主 landmark 和可见来源链接。
- [ ] 4.4 为“研究目录页”添加渐进增强交互，优先使用原生链接/表单和无依赖 JavaScript；验收：脚本关闭时核心内容仍可读，交互状态可见。
- [ ] 4.5 为“研究目录页”补充窄屏与宽屏样式，并遵守 prefers-reduced-motion；验收：CSS 无横向溢出且检查清单列出两个 viewport。
- [ ] 4.6 为“研究目录页”实现空数据、无匹配和运行错误状态；验收：状态文案可读、可恢复，并且无 JavaScript 时提供静态说明。
- [ ] 4.7 为“研究目录页”补充键盘焦点、可访问名称、语义结构和对比度检查；验收：研究材料列出可逐步执行的键盘检查并注明未做屏幕阅读器实测。
- [ ] 4.8 在 spikes/spike-15-project-site/tests/test_site_04-研究目录页.py 增加 Python 标准库静态检查；运行 python -m unittest discover -s spikes/spike-15-project-site/tests -v，验收：断言页面标题、来源链接和本地资源存在。
- [ ] 4.9 对“研究目录页”执行静态安全与部署路径检查，确保不使用 eval、远程脚本或绝对站点根路径；运行该主题测试，验收：仓库源文件中检查项通过。
- [ ] 4.10 在 docs/research/spike-15-project-site/findings/04-研究目录页.md 记录实现边界、事实来源、复现命令和未验证事项；验收：站点测试全通过且所有链接可追溯到本地材料。

- [ ] 4.11 为该站点主题的全部事实添加来源、状态标签和仓库链接；验收：本地内容 JSON 解析成功且没有无来源事实。
- [ ] 4.12 把该主题接入本地搜索/筛选索引并测试组合条件；运行 python -m unittest discover -s spikes/spike-15-project-site/tests -v，验收：命中、无匹配和清除条件都可观察。
- [ ] 4.13 为该主题验证深链接和项目页 base path 下的相对资源；运行 python -m unittest discover -s spikes/spike-15-project-site/tests -v，验收：站点不依赖以斜线开头的根路径。
- [ ] 4.14 补充该主题的空、加载、错误或无 JavaScript fallback；验收：核心内容无需脚本仍可阅读。
- [ ] 4.15 检查该主题控件的 keyboard order、focus visibility 和 accessible name；验收：逐项写入本地检查材料且无未声明实测。
- [ ] 4.16 把该主题加入 Python 标准库静态 HTML/link 测试；运行 python -m unittest discover -s spikes/spike-15-project-site/tests -v，验收：标题、source、资源与内部链接断言通过。
- [ ] 4.17 对该主题执行安全/轻量检查，禁止远程脚本、eval 和未经转义的 HTML 注入；验收：静态扫描报告和 source test 通过。
- [ ] 4.18 在 docs/research/spike-15-project-site/findings/topic-04-closure.md 记录事实来源、交互限制和部署路径；运行全套静态测试，验收：所有内部链接可追溯且 site artifact 文件齐全。
## 5. 跨研究全文搜索

- [ ] 5.1 在 docs/research/spike-15-project-site/topics/05-跨研究全文搜索.md 建立“跨研究全文搜索”事实和验收简报，引用本仓库来源并标明未知；验收：文件含 Source、Unknown、Acceptance。
- [ ] 5.2 在 spikes/spike-15-project-site/site/assets/data/05-跨研究全文搜索.json 建立“跨研究全文搜索”的本地内容数据，并链接仓库材料；验收：python -m json.tool spikes/spike-15-project-site/site/assets/data/05-跨研究全文搜索.json 可解析且每条事实有 source 字段。
- [ ] 5.3 在 spikes/spike-15-project-site/site/ 中为“跨研究全文搜索”实现语义化页面区块或模板，复用共享导航和设计 token；验收：页面有唯一标题、主 landmark 和可见来源链接。
- [ ] 5.4 为“跨研究全文搜索”添加渐进增强交互，优先使用原生链接/表单和无依赖 JavaScript；验收：脚本关闭时核心内容仍可读，交互状态可见。
- [ ] 5.5 为“跨研究全文搜索”补充窄屏与宽屏样式，并遵守 prefers-reduced-motion；验收：CSS 无横向溢出且检查清单列出两个 viewport。
- [ ] 5.6 为“跨研究全文搜索”实现空数据、无匹配和运行错误状态；验收：状态文案可读、可恢复，并且无 JavaScript 时提供静态说明。
- [ ] 5.7 为“跨研究全文搜索”补充键盘焦点、可访问名称、语义结构和对比度检查；验收：研究材料列出可逐步执行的键盘检查并注明未做屏幕阅读器实测。
- [ ] 5.8 在 spikes/spike-15-project-site/tests/test_site_05-跨研究全文搜索.py 增加 Python 标准库静态检查；运行 python -m unittest discover -s spikes/spike-15-project-site/tests -v，验收：断言页面标题、来源链接和本地资源存在。
- [ ] 5.9 对“跨研究全文搜索”执行静态安全与部署路径检查，确保不使用 eval、远程脚本或绝对站点根路径；运行该主题测试，验收：仓库源文件中检查项通过。
- [ ] 5.10 在 docs/research/spike-15-project-site/findings/05-跨研究全文搜索.md 记录实现边界、事实来源、复现命令和未验证事项；验收：站点测试全通过且所有链接可追溯到本地材料。

- [ ] 5.11 为该站点主题的全部事实添加来源、状态标签和仓库链接；验收：本地内容 JSON 解析成功且没有无来源事实。
- [ ] 5.12 把该主题接入本地搜索/筛选索引并测试组合条件；运行 python -m unittest discover -s spikes/spike-15-project-site/tests -v，验收：命中、无匹配和清除条件都可观察。
- [ ] 5.13 为该主题验证深链接和项目页 base path 下的相对资源；运行 python -m unittest discover -s spikes/spike-15-project-site/tests -v，验收：站点不依赖以斜线开头的根路径。
- [ ] 5.14 补充该主题的空、加载、错误或无 JavaScript fallback；验收：核心内容无需脚本仍可阅读。
- [ ] 5.15 检查该主题控件的 keyboard order、focus visibility 和 accessible name；验收：逐项写入本地检查材料且无未声明实测。
- [ ] 5.16 把该主题加入 Python 标准库静态 HTML/link 测试；运行 python -m unittest discover -s spikes/spike-15-project-site/tests -v，验收：标题、source、资源与内部链接断言通过。
- [ ] 5.17 对该主题执行安全/轻量检查，禁止远程脚本、eval 和未经转义的 HTML 注入；验收：静态扫描报告和 source test 通过。
- [ ] 5.18 在 docs/research/spike-15-project-site/findings/topic-05-closure.md 记录事实来源、交互限制和部署路径；运行全套静态测试，验收：所有内部链接可追溯且 site artifact 文件齐全。
## 6. 标签筛选和排序

- [ ] 6.1 在 docs/research/spike-15-project-site/topics/06-标签筛选和排序.md 建立“标签筛选和排序”事实和验收简报，引用本仓库来源并标明未知；验收：文件含 Source、Unknown、Acceptance。
- [ ] 6.2 在 spikes/spike-15-project-site/site/assets/data/06-标签筛选和排序.json 建立“标签筛选和排序”的本地内容数据，并链接仓库材料；验收：python -m json.tool spikes/spike-15-project-site/site/assets/data/06-标签筛选和排序.json 可解析且每条事实有 source 字段。
- [ ] 6.3 在 spikes/spike-15-project-site/site/ 中为“标签筛选和排序”实现语义化页面区块或模板，复用共享导航和设计 token；验收：页面有唯一标题、主 landmark 和可见来源链接。
- [ ] 6.4 为“标签筛选和排序”添加渐进增强交互，优先使用原生链接/表单和无依赖 JavaScript；验收：脚本关闭时核心内容仍可读，交互状态可见。
- [ ] 6.5 为“标签筛选和排序”补充窄屏与宽屏样式，并遵守 prefers-reduced-motion；验收：CSS 无横向溢出且检查清单列出两个 viewport。
- [ ] 6.6 为“标签筛选和排序”实现空数据、无匹配和运行错误状态；验收：状态文案可读、可恢复，并且无 JavaScript 时提供静态说明。
- [ ] 6.7 为“标签筛选和排序”补充键盘焦点、可访问名称、语义结构和对比度检查；验收：研究材料列出可逐步执行的键盘检查并注明未做屏幕阅读器实测。
- [ ] 6.8 在 spikes/spike-15-project-site/tests/test_site_06-标签筛选和排序.py 增加 Python 标准库静态检查；运行 python -m unittest discover -s spikes/spike-15-project-site/tests -v，验收：断言页面标题、来源链接和本地资源存在。
- [ ] 6.9 对“标签筛选和排序”执行静态安全与部署路径检查，确保不使用 eval、远程脚本或绝对站点根路径；运行该主题测试，验收：仓库源文件中检查项通过。
- [ ] 6.10 在 docs/research/spike-15-project-site/findings/06-标签筛选和排序.md 记录实现边界、事实来源、复现命令和未验证事项；验收：站点测试全通过且所有链接可追溯到本地材料。

- [ ] 6.11 为该站点主题的全部事实添加来源、状态标签和仓库链接；验收：本地内容 JSON 解析成功且没有无来源事实。
- [ ] 6.12 把该主题接入本地搜索/筛选索引并测试组合条件；运行 python -m unittest discover -s spikes/spike-15-project-site/tests -v，验收：命中、无匹配和清除条件都可观察。
- [ ] 6.13 为该主题验证深链接和项目页 base path 下的相对资源；运行 python -m unittest discover -s spikes/spike-15-project-site/tests -v，验收：站点不依赖以斜线开头的根路径。
- [ ] 6.14 补充该主题的空、加载、错误或无 JavaScript fallback；验收：核心内容无需脚本仍可阅读。
- [ ] 6.15 检查该主题控件的 keyboard order、focus visibility 和 accessible name；验收：逐项写入本地检查材料且无未声明实测。
- [ ] 6.16 把该主题加入 Python 标准库静态 HTML/link 测试；运行 python -m unittest discover -s spikes/spike-15-project-site/tests -v，验收：标题、source、资源与内部链接断言通过。
- [ ] 6.17 对该主题执行安全/轻量检查，禁止远程脚本、eval 和未经转义的 HTML 注入；验收：静态扫描报告和 source test 通过。
- [ ] 6.18 在 docs/research/spike-15-project-site/findings/topic-06-closure.md 记录事实来源、交互限制和部署路径；运行全套静态测试，验收：所有内部链接可追溯且 site artifact 文件齐全。
## 7. Spike 详情模板

- [ ] 7.1 在 docs/research/spike-15-project-site/topics/07-spike-详情模板.md 建立“Spike 详情模板”事实和验收简报，引用本仓库来源并标明未知；验收：文件含 Source、Unknown、Acceptance。
- [ ] 7.2 在 spikes/spike-15-project-site/site/assets/data/07-spike-详情模板.json 建立“Spike 详情模板”的本地内容数据，并链接仓库材料；验收：python -m json.tool spikes/spike-15-project-site/site/assets/data/07-spike-详情模板.json 可解析且每条事实有 source 字段。
- [ ] 7.3 在 spikes/spike-15-project-site/site/ 中为“Spike 详情模板”实现语义化页面区块或模板，复用共享导航和设计 token；验收：页面有唯一标题、主 landmark 和可见来源链接。
- [ ] 7.4 为“Spike 详情模板”添加渐进增强交互，优先使用原生链接/表单和无依赖 JavaScript；验收：脚本关闭时核心内容仍可读，交互状态可见。
- [ ] 7.5 为“Spike 详情模板”补充窄屏与宽屏样式，并遵守 prefers-reduced-motion；验收：CSS 无横向溢出且检查清单列出两个 viewport。
- [ ] 7.6 为“Spike 详情模板”实现空数据、无匹配和运行错误状态；验收：状态文案可读、可恢复，并且无 JavaScript 时提供静态说明。
- [ ] 7.7 为“Spike 详情模板”补充键盘焦点、可访问名称、语义结构和对比度检查；验收：研究材料列出可逐步执行的键盘检查并注明未做屏幕阅读器实测。
- [ ] 7.8 在 spikes/spike-15-project-site/tests/test_site_07-spike-详情模板.py 增加 Python 标准库静态检查；运行 python -m unittest discover -s spikes/spike-15-project-site/tests -v，验收：断言页面标题、来源链接和本地资源存在。
- [ ] 7.9 对“Spike 详情模板”执行静态安全与部署路径检查，确保不使用 eval、远程脚本或绝对站点根路径；运行该主题测试，验收：仓库源文件中检查项通过。
- [ ] 7.10 在 docs/research/spike-15-project-site/findings/07-spike-详情模板.md 记录实现边界、事实来源、复现命令和未验证事项；验收：站点测试全通过且所有链接可追溯到本地材料。

- [ ] 7.11 为该站点主题的全部事实添加来源、状态标签和仓库链接；验收：本地内容 JSON 解析成功且没有无来源事实。
- [ ] 7.12 把该主题接入本地搜索/筛选索引并测试组合条件；运行 python -m unittest discover -s spikes/spike-15-project-site/tests -v，验收：命中、无匹配和清除条件都可观察。
- [ ] 7.13 为该主题验证深链接和项目页 base path 下的相对资源；运行 python -m unittest discover -s spikes/spike-15-project-site/tests -v，验收：站点不依赖以斜线开头的根路径。
- [ ] 7.14 补充该主题的空、加载、错误或无 JavaScript fallback；验收：核心内容无需脚本仍可阅读。
- [ ] 7.15 检查该主题控件的 keyboard order、focus visibility 和 accessible name；验收：逐项写入本地检查材料且无未声明实测。
- [ ] 7.16 把该主题加入 Python 标准库静态 HTML/link 测试；运行 python -m unittest discover -s spikes/spike-15-project-site/tests -v，验收：标题、source、资源与内部链接断言通过。
- [ ] 7.17 对该主题执行安全/轻量检查，禁止远程脚本、eval 和未经转义的 HTML 注入；验收：静态扫描报告和 source test 通过。
- [ ] 7.18 在 docs/research/spike-15-project-site/findings/topic-07-closure.md 记录事实来源、交互限制和部署路径；运行全套静态测试，验收：所有内部链接可追溯且 site artifact 文件齐全。
## 8. 事实、假设和限制标记

- [ ] 8.1 在 docs/research/spike-15-project-site/topics/08-事实假设和限制标记.md 建立“事实、假设和限制标记”事实和验收简报，引用本仓库来源并标明未知；验收：文件含 Source、Unknown、Acceptance。
- [ ] 8.2 在 spikes/spike-15-project-site/site/assets/data/08-事实假设和限制标记.json 建立“事实、假设和限制标记”的本地内容数据，并链接仓库材料；验收：python -m json.tool spikes/spike-15-project-site/site/assets/data/08-事实假设和限制标记.json 可解析且每条事实有 source 字段。
- [ ] 8.3 在 spikes/spike-15-project-site/site/ 中为“事实、假设和限制标记”实现语义化页面区块或模板，复用共享导航和设计 token；验收：页面有唯一标题、主 landmark 和可见来源链接。
- [ ] 8.4 为“事实、假设和限制标记”添加渐进增强交互，优先使用原生链接/表单和无依赖 JavaScript；验收：脚本关闭时核心内容仍可读，交互状态可见。
- [ ] 8.5 为“事实、假设和限制标记”补充窄屏与宽屏样式，并遵守 prefers-reduced-motion；验收：CSS 无横向溢出且检查清单列出两个 viewport。
- [ ] 8.6 为“事实、假设和限制标记”实现空数据、无匹配和运行错误状态；验收：状态文案可读、可恢复，并且无 JavaScript 时提供静态说明。
- [ ] 8.7 为“事实、假设和限制标记”补充键盘焦点、可访问名称、语义结构和对比度检查；验收：研究材料列出可逐步执行的键盘检查并注明未做屏幕阅读器实测。
- [ ] 8.8 在 spikes/spike-15-project-site/tests/test_site_08-事实假设和限制标记.py 增加 Python 标准库静态检查；运行 python -m unittest discover -s spikes/spike-15-project-site/tests -v，验收：断言页面标题、来源链接和本地资源存在。
- [ ] 8.9 对“事实、假设和限制标记”执行静态安全与部署路径检查，确保不使用 eval、远程脚本或绝对站点根路径；运行该主题测试，验收：仓库源文件中检查项通过。
- [ ] 8.10 在 docs/research/spike-15-project-site/findings/08-事实假设和限制标记.md 记录实现边界、事实来源、复现命令和未验证事项；验收：站点测试全通过且所有链接可追溯到本地材料。

- [ ] 8.11 为该站点主题的全部事实添加来源、状态标签和仓库链接；验收：本地内容 JSON 解析成功且没有无来源事实。
- [ ] 8.12 把该主题接入本地搜索/筛选索引并测试组合条件；运行 python -m unittest discover -s spikes/spike-15-project-site/tests -v，验收：命中、无匹配和清除条件都可观察。
- [ ] 8.13 为该主题验证深链接和项目页 base path 下的相对资源；运行 python -m unittest discover -s spikes/spike-15-project-site/tests -v，验收：站点不依赖以斜线开头的根路径。
- [ ] 8.14 补充该主题的空、加载、错误或无 JavaScript fallback；验收：核心内容无需脚本仍可阅读。
- [ ] 8.15 检查该主题控件的 keyboard order、focus visibility 和 accessible name；验收：逐项写入本地检查材料且无未声明实测。
- [ ] 8.16 把该主题加入 Python 标准库静态 HTML/link 测试；运行 python -m unittest discover -s spikes/spike-15-project-site/tests -v，验收：标题、source、资源与内部链接断言通过。
- [ ] 8.17 对该主题执行安全/轻量检查，禁止远程脚本、eval 和未经转义的 HTML 注入；验收：静态扫描报告和 source test 通过。
- [ ] 8.18 在 docs/research/spike-15-project-site/findings/topic-08-closure.md 记录事实来源、交互限制和部署路径；运行全套静态测试，验收：所有内部链接可追溯且 site artifact 文件齐全。
## 9. 研究集成关系图

- [ ] 9.1 在 docs/research/spike-15-project-site/topics/09-研究集成关系图.md 建立“研究集成关系图”事实和验收简报，引用本仓库来源并标明未知；验收：文件含 Source、Unknown、Acceptance。
- [ ] 9.2 在 spikes/spike-15-project-site/site/assets/data/09-研究集成关系图.json 建立“研究集成关系图”的本地内容数据，并链接仓库材料；验收：python -m json.tool spikes/spike-15-project-site/site/assets/data/09-研究集成关系图.json 可解析且每条事实有 source 字段。
- [ ] 9.3 在 spikes/spike-15-project-site/site/ 中为“研究集成关系图”实现语义化页面区块或模板，复用共享导航和设计 token；验收：页面有唯一标题、主 landmark 和可见来源链接。
- [ ] 9.4 为“研究集成关系图”添加渐进增强交互，优先使用原生链接/表单和无依赖 JavaScript；验收：脚本关闭时核心内容仍可读，交互状态可见。
- [ ] 9.5 为“研究集成关系图”补充窄屏与宽屏样式，并遵守 prefers-reduced-motion；验收：CSS 无横向溢出且检查清单列出两个 viewport。
- [ ] 9.6 为“研究集成关系图”实现空数据、无匹配和运行错误状态；验收：状态文案可读、可恢复，并且无 JavaScript 时提供静态说明。
- [ ] 9.7 为“研究集成关系图”补充键盘焦点、可访问名称、语义结构和对比度检查；验收：研究材料列出可逐步执行的键盘检查并注明未做屏幕阅读器实测。
- [ ] 9.8 在 spikes/spike-15-project-site/tests/test_site_09-研究集成关系图.py 增加 Python 标准库静态检查；运行 python -m unittest discover -s spikes/spike-15-project-site/tests -v，验收：断言页面标题、来源链接和本地资源存在。
- [ ] 9.9 对“研究集成关系图”执行静态安全与部署路径检查，确保不使用 eval、远程脚本或绝对站点根路径；运行该主题测试，验收：仓库源文件中检查项通过。
- [ ] 9.10 在 docs/research/spike-15-project-site/findings/09-研究集成关系图.md 记录实现边界、事实来源、复现命令和未验证事项；验收：站点测试全通过且所有链接可追溯到本地材料。

- [ ] 9.11 为该站点主题的全部事实添加来源、状态标签和仓库链接；验收：本地内容 JSON 解析成功且没有无来源事实。
- [ ] 9.12 把该主题接入本地搜索/筛选索引并测试组合条件；运行 python -m unittest discover -s spikes/spike-15-project-site/tests -v，验收：命中、无匹配和清除条件都可观察。
- [ ] 9.13 为该主题验证深链接和项目页 base path 下的相对资源；运行 python -m unittest discover -s spikes/spike-15-project-site/tests -v，验收：站点不依赖以斜线开头的根路径。
- [ ] 9.14 补充该主题的空、加载、错误或无 JavaScript fallback；验收：核心内容无需脚本仍可阅读。
- [ ] 9.15 检查该主题控件的 keyboard order、focus visibility 和 accessible name；验收：逐项写入本地检查材料且无未声明实测。
- [ ] 9.16 把该主题加入 Python 标准库静态 HTML/link 测试；运行 python -m unittest discover -s spikes/spike-15-project-site/tests -v，验收：标题、source、资源与内部链接断言通过。
- [ ] 9.17 对该主题执行安全/轻量检查，禁止远程脚本、eval 和未经转义的 HTML 注入；验收：静态扫描报告和 source test 通过。
- [ ] 9.18 在 docs/research/spike-15-project-site/findings/topic-09-closure.md 记录事实来源、交互限制和部署路径；运行全套静态测试，验收：所有内部链接可追溯且 site artifact 文件齐全。
## 10. 拓扑交互演示

- [ ] 10.1 在 docs/research/spike-15-project-site/topics/10-拓扑交互演示.md 建立“拓扑交互演示”事实和验收简报，引用本仓库来源并标明未知；验收：文件含 Source、Unknown、Acceptance。
- [ ] 10.2 在 spikes/spike-15-project-site/site/assets/data/10-拓扑交互演示.json 建立“拓扑交互演示”的本地内容数据，并链接仓库材料；验收：python -m json.tool spikes/spike-15-project-site/site/assets/data/10-拓扑交互演示.json 可解析且每条事实有 source 字段。
- [ ] 10.3 在 spikes/spike-15-project-site/site/ 中为“拓扑交互演示”实现语义化页面区块或模板，复用共享导航和设计 token；验收：页面有唯一标题、主 landmark 和可见来源链接。
- [ ] 10.4 为“拓扑交互演示”添加渐进增强交互，优先使用原生链接/表单和无依赖 JavaScript；验收：脚本关闭时核心内容仍可读，交互状态可见。
- [ ] 10.5 为“拓扑交互演示”补充窄屏与宽屏样式，并遵守 prefers-reduced-motion；验收：CSS 无横向溢出且检查清单列出两个 viewport。
- [ ] 10.6 为“拓扑交互演示”实现空数据、无匹配和运行错误状态；验收：状态文案可读、可恢复，并且无 JavaScript 时提供静态说明。
- [ ] 10.7 为“拓扑交互演示”补充键盘焦点、可访问名称、语义结构和对比度检查；验收：研究材料列出可逐步执行的键盘检查并注明未做屏幕阅读器实测。
- [ ] 10.8 在 spikes/spike-15-project-site/tests/test_site_10-拓扑交互演示.py 增加 Python 标准库静态检查；运行 python -m unittest discover -s spikes/spike-15-project-site/tests -v，验收：断言页面标题、来源链接和本地资源存在。
- [ ] 10.9 对“拓扑交互演示”执行静态安全与部署路径检查，确保不使用 eval、远程脚本或绝对站点根路径；运行该主题测试，验收：仓库源文件中检查项通过。
- [ ] 10.10 在 docs/research/spike-15-project-site/findings/10-拓扑交互演示.md 记录实现边界、事实来源、复现命令和未验证事项；验收：站点测试全通过且所有链接可追溯到本地材料。

- [ ] 10.11 为该站点主题的全部事实添加来源、状态标签和仓库链接；验收：本地内容 JSON 解析成功且没有无来源事实。
- [ ] 10.12 把该主题接入本地搜索/筛选索引并测试组合条件；运行 python -m unittest discover -s spikes/spike-15-project-site/tests -v，验收：命中、无匹配和清除条件都可观察。
- [ ] 10.13 为该主题验证深链接和项目页 base path 下的相对资源；运行 python -m unittest discover -s spikes/spike-15-project-site/tests -v，验收：站点不依赖以斜线开头的根路径。
- [ ] 10.14 补充该主题的空、加载、错误或无 JavaScript fallback；验收：核心内容无需脚本仍可阅读。
- [ ] 10.15 检查该主题控件的 keyboard order、focus visibility 和 accessible name；验收：逐项写入本地检查材料且无未声明实测。
- [ ] 10.16 把该主题加入 Python 标准库静态 HTML/link 测试；运行 python -m unittest discover -s spikes/spike-15-project-site/tests -v，验收：标题、source、资源与内部链接断言通过。
- [ ] 10.17 对该主题执行安全/轻量检查，禁止远程脚本、eval 和未经转义的 HTML 注入；验收：静态扫描报告和 source test 通过。
- [ ] 10.18 在 docs/research/spike-15-project-site/findings/topic-10-closure.md 记录事实来源、交互限制和部署路径；运行全套静态测试，验收：所有内部链接可追溯且 site artifact 文件齐全。
## 11. YAML 与 dataflow 演示

- [ ] 11.1 在 docs/research/spike-15-project-site/topics/11-yaml-与-dataflow-演示.md 建立“YAML 与 dataflow 演示”事实和验收简报，引用本仓库来源并标明未知；验收：文件含 Source、Unknown、Acceptance。
- [ ] 11.2 在 spikes/spike-15-project-site/site/assets/data/11-yaml-与-dataflow-演示.json 建立“YAML 与 dataflow 演示”的本地内容数据，并链接仓库材料；验收：python -m json.tool spikes/spike-15-project-site/site/assets/data/11-yaml-与-dataflow-演示.json 可解析且每条事实有 source 字段。
- [ ] 11.3 在 spikes/spike-15-project-site/site/ 中为“YAML 与 dataflow 演示”实现语义化页面区块或模板，复用共享导航和设计 token；验收：页面有唯一标题、主 landmark 和可见来源链接。
- [ ] 11.4 为“YAML 与 dataflow 演示”添加渐进增强交互，优先使用原生链接/表单和无依赖 JavaScript；验收：脚本关闭时核心内容仍可读，交互状态可见。
- [ ] 11.5 为“YAML 与 dataflow 演示”补充窄屏与宽屏样式，并遵守 prefers-reduced-motion；验收：CSS 无横向溢出且检查清单列出两个 viewport。
- [ ] 11.6 为“YAML 与 dataflow 演示”实现空数据、无匹配和运行错误状态；验收：状态文案可读、可恢复，并且无 JavaScript 时提供静态说明。
- [ ] 11.7 为“YAML 与 dataflow 演示”补充键盘焦点、可访问名称、语义结构和对比度检查；验收：研究材料列出可逐步执行的键盘检查并注明未做屏幕阅读器实测。
- [ ] 11.8 在 spikes/spike-15-project-site/tests/test_site_11-yaml-与-dataflow-演示.py 增加 Python 标准库静态检查；运行 python -m unittest discover -s spikes/spike-15-project-site/tests -v，验收：断言页面标题、来源链接和本地资源存在。
- [ ] 11.9 对“YAML 与 dataflow 演示”执行静态安全与部署路径检查，确保不使用 eval、远程脚本或绝对站点根路径；运行该主题测试，验收：仓库源文件中检查项通过。
- [ ] 11.10 在 docs/research/spike-15-project-site/findings/11-yaml-与-dataflow-演示.md 记录实现边界、事实来源、复现命令和未验证事项；验收：站点测试全通过且所有链接可追溯到本地材料。

- [ ] 11.11 为该站点主题的全部事实添加来源、状态标签和仓库链接；验收：本地内容 JSON 解析成功且没有无来源事实。
- [ ] 11.12 把该主题接入本地搜索/筛选索引并测试组合条件；运行 python -m unittest discover -s spikes/spike-15-project-site/tests -v，验收：命中、无匹配和清除条件都可观察。
- [ ] 11.13 为该主题验证深链接和项目页 base path 下的相对资源；运行 python -m unittest discover -s spikes/spike-15-project-site/tests -v，验收：站点不依赖以斜线开头的根路径。
- [ ] 11.14 补充该主题的空、加载、错误或无 JavaScript fallback；验收：核心内容无需脚本仍可阅读。
- [ ] 11.15 检查该主题控件的 keyboard order、focus visibility 和 accessible name；验收：逐项写入本地检查材料且无未声明实测。
- [ ] 11.16 把该主题加入 Python 标准库静态 HTML/link 测试；运行 python -m unittest discover -s spikes/spike-15-project-site/tests -v，验收：标题、source、资源与内部链接断言通过。
- [ ] 11.17 对该主题执行安全/轻量检查，禁止远程脚本、eval 和未经转义的 HTML 注入；验收：静态扫描报告和 source test 通过。
- [ ] 11.18 在 docs/research/spike-15-project-site/findings/topic-11-closure.md 记录事实来源、交互限制和部署路径；运行全套静态测试，验收：所有内部链接可追溯且 site artifact 文件齐全。
## 12. path 与 decomposer 演示

- [ ] 12.1 在 docs/research/spike-15-project-site/topics/12-path-与-decomposer-演示.md 建立“path 与 decomposer 演示”事实和验收简报，引用本仓库来源并标明未知；验收：文件含 Source、Unknown、Acceptance。
- [ ] 12.2 在 spikes/spike-15-project-site/site/assets/data/12-path-与-decomposer-演示.json 建立“path 与 decomposer 演示”的本地内容数据，并链接仓库材料；验收：python -m json.tool spikes/spike-15-project-site/site/assets/data/12-path-与-decomposer-演示.json 可解析且每条事实有 source 字段。
- [ ] 12.3 在 spikes/spike-15-project-site/site/ 中为“path 与 decomposer 演示”实现语义化页面区块或模板，复用共享导航和设计 token；验收：页面有唯一标题、主 landmark 和可见来源链接。
- [ ] 12.4 为“path 与 decomposer 演示”添加渐进增强交互，优先使用原生链接/表单和无依赖 JavaScript；验收：脚本关闭时核心内容仍可读，交互状态可见。
- [ ] 12.5 为“path 与 decomposer 演示”补充窄屏与宽屏样式，并遵守 prefers-reduced-motion；验收：CSS 无横向溢出且检查清单列出两个 viewport。
- [ ] 12.6 为“path 与 decomposer 演示”实现空数据、无匹配和运行错误状态；验收：状态文案可读、可恢复，并且无 JavaScript 时提供静态说明。
- [ ] 12.7 为“path 与 decomposer 演示”补充键盘焦点、可访问名称、语义结构和对比度检查；验收：研究材料列出可逐步执行的键盘检查并注明未做屏幕阅读器实测。
- [ ] 12.8 在 spikes/spike-15-project-site/tests/test_site_12-path-与-decomposer-演示.py 增加 Python 标准库静态检查；运行 python -m unittest discover -s spikes/spike-15-project-site/tests -v，验收：断言页面标题、来源链接和本地资源存在。
- [ ] 12.9 对“path 与 decomposer 演示”执行静态安全与部署路径检查，确保不使用 eval、远程脚本或绝对站点根路径；运行该主题测试，验收：仓库源文件中检查项通过。
- [ ] 12.10 在 docs/research/spike-15-project-site/findings/12-path-与-decomposer-演示.md 记录实现边界、事实来源、复现命令和未验证事项；验收：站点测试全通过且所有链接可追溯到本地材料。

- [ ] 12.11 为该站点主题的全部事实添加来源、状态标签和仓库链接；验收：本地内容 JSON 解析成功且没有无来源事实。
- [ ] 12.12 把该主题接入本地搜索/筛选索引并测试组合条件；运行 python -m unittest discover -s spikes/spike-15-project-site/tests -v，验收：命中、无匹配和清除条件都可观察。
- [ ] 12.13 为该主题验证深链接和项目页 base path 下的相对资源；运行 python -m unittest discover -s spikes/spike-15-project-site/tests -v，验收：站点不依赖以斜线开头的根路径。
- [ ] 12.14 补充该主题的空、加载、错误或无 JavaScript fallback；验收：核心内容无需脚本仍可阅读。
- [ ] 12.15 检查该主题控件的 keyboard order、focus visibility 和 accessible name；验收：逐项写入本地检查材料且无未声明实测。
- [ ] 12.16 把该主题加入 Python 标准库静态 HTML/link 测试；运行 python -m unittest discover -s spikes/spike-15-project-site/tests -v，验收：标题、source、资源与内部链接断言通过。
- [ ] 12.17 对该主题执行安全/轻量检查，禁止远程脚本、eval 和未经转义的 HTML 注入；验收：静态扫描报告和 source test 通过。
- [ ] 12.18 在 docs/research/spike-15-project-site/findings/topic-12-closure.md 记录事实来源、交互限制和部署路径；运行全套静态测试，验收：所有内部链接可追溯且 site artifact 文件齐全。
## 13. 静态实验目录与结果来源

- [ ] 13.1 在 docs/research/spike-15-project-site/topics/13-静态实验目录与结果来源.md 建立“静态实验目录与结果来源”事实和验收简报，引用本仓库来源并标明未知；验收：文件含 Source、Unknown、Acceptance。
- [ ] 13.2 在 spikes/spike-15-project-site/site/assets/data/13-静态实验目录与结果来源.json 建立“静态实验目录与结果来源”的本地内容数据，并链接仓库材料；验收：python -m json.tool spikes/spike-15-project-site/site/assets/data/13-静态实验目录与结果来源.json 可解析且每条事实有 source 字段。
- [ ] 13.3 在 spikes/spike-15-project-site/site/ 中为“静态实验目录与结果来源”实现语义化页面区块或模板，复用共享导航和设计 token；验收：页面有唯一标题、主 landmark 和可见来源链接。
- [ ] 13.4 为“静态实验目录与结果来源”添加渐进增强交互，优先使用原生链接/表单和无依赖 JavaScript；验收：脚本关闭时核心内容仍可读，交互状态可见。
- [ ] 13.5 为“静态实验目录与结果来源”补充窄屏与宽屏样式，并遵守 prefers-reduced-motion；验收：CSS 无横向溢出且检查清单列出两个 viewport。
- [ ] 13.6 为“静态实验目录与结果来源”实现空数据、无匹配和运行错误状态；验收：状态文案可读、可恢复，并且无 JavaScript 时提供静态说明。
- [ ] 13.7 为“静态实验目录与结果来源”补充键盘焦点、可访问名称、语义结构和对比度检查；验收：研究材料列出可逐步执行的键盘检查并注明未做屏幕阅读器实测。
- [ ] 13.8 在 spikes/spike-15-project-site/tests/test_site_13-静态实验目录与结果来源.py 增加 Python 标准库静态检查；运行 python -m unittest discover -s spikes/spike-15-project-site/tests -v，验收：断言页面标题、来源链接和本地资源存在。
- [ ] 13.9 对“静态实验目录与结果来源”执行静态安全与部署路径检查，确保不使用 eval、远程脚本或绝对站点根路径；运行该主题测试，验收：仓库源文件中检查项通过。
- [ ] 13.10 在 docs/research/spike-15-project-site/findings/13-静态实验目录与结果来源.md 记录实现边界、事实来源、复现命令和未验证事项；验收：站点测试全通过且所有链接可追溯到本地材料。

- [ ] 13.11 为该站点主题的全部事实添加来源、状态标签和仓库链接；验收：本地内容 JSON 解析成功且没有无来源事实。
- [ ] 13.12 把该主题接入本地搜索/筛选索引并测试组合条件；运行 python -m unittest discover -s spikes/spike-15-project-site/tests -v，验收：命中、无匹配和清除条件都可观察。
- [ ] 13.13 为该主题验证深链接和项目页 base path 下的相对资源；运行 python -m unittest discover -s spikes/spike-15-project-site/tests -v，验收：站点不依赖以斜线开头的根路径。
- [ ] 13.14 补充该主题的空、加载、错误或无 JavaScript fallback；验收：核心内容无需脚本仍可阅读。
- [ ] 13.15 检查该主题控件的 keyboard order、focus visibility 和 accessible name；验收：逐项写入本地检查材料且无未声明实测。
- [ ] 13.16 把该主题加入 Python 标准库静态 HTML/link 测试；运行 python -m unittest discover -s spikes/spike-15-project-site/tests -v，验收：标题、source、资源与内部链接断言通过。
- [ ] 13.17 对该主题执行安全/轻量检查，禁止远程脚本、eval 和未经转义的 HTML 注入；验收：静态扫描报告和 source test 通过。
- [ ] 13.18 在 docs/research/spike-15-project-site/findings/topic-13-closure.md 记录事实来源、交互限制和部署路径；运行全套静态测试，验收：所有内部链接可追溯且 site artifact 文件齐全。
## 14. 开放问题和决策日志

- [ ] 14.1 在 docs/research/spike-15-project-site/topics/14-开放问题和决策日志.md 建立“开放问题和决策日志”事实和验收简报，引用本仓库来源并标明未知；验收：文件含 Source、Unknown、Acceptance。
- [ ] 14.2 在 spikes/spike-15-project-site/site/assets/data/14-开放问题和决策日志.json 建立“开放问题和决策日志”的本地内容数据，并链接仓库材料；验收：python -m json.tool spikes/spike-15-project-site/site/assets/data/14-开放问题和决策日志.json 可解析且每条事实有 source 字段。
- [ ] 14.3 在 spikes/spike-15-project-site/site/ 中为“开放问题和决策日志”实现语义化页面区块或模板，复用共享导航和设计 token；验收：页面有唯一标题、主 landmark 和可见来源链接。
- [ ] 14.4 为“开放问题和决策日志”添加渐进增强交互，优先使用原生链接/表单和无依赖 JavaScript；验收：脚本关闭时核心内容仍可读，交互状态可见。
- [ ] 14.5 为“开放问题和决策日志”补充窄屏与宽屏样式，并遵守 prefers-reduced-motion；验收：CSS 无横向溢出且检查清单列出两个 viewport。
- [ ] 14.6 为“开放问题和决策日志”实现空数据、无匹配和运行错误状态；验收：状态文案可读、可恢复，并且无 JavaScript 时提供静态说明。
- [ ] 14.7 为“开放问题和决策日志”补充键盘焦点、可访问名称、语义结构和对比度检查；验收：研究材料列出可逐步执行的键盘检查并注明未做屏幕阅读器实测。
- [ ] 14.8 在 spikes/spike-15-project-site/tests/test_site_14-开放问题和决策日志.py 增加 Python 标准库静态检查；运行 python -m unittest discover -s spikes/spike-15-project-site/tests -v，验收：断言页面标题、来源链接和本地资源存在。
- [ ] 14.9 对“开放问题和决策日志”执行静态安全与部署路径检查，确保不使用 eval、远程脚本或绝对站点根路径；运行该主题测试，验收：仓库源文件中检查项通过。
- [ ] 14.10 在 docs/research/spike-15-project-site/findings/14-开放问题和决策日志.md 记录实现边界、事实来源、复现命令和未验证事项；验收：站点测试全通过且所有链接可追溯到本地材料。

- [ ] 14.11 为该站点主题的全部事实添加来源、状态标签和仓库链接；验收：本地内容 JSON 解析成功且没有无来源事实。
- [ ] 14.12 把该主题接入本地搜索/筛选索引并测试组合条件；运行 python -m unittest discover -s spikes/spike-15-project-site/tests -v，验收：命中、无匹配和清除条件都可观察。
- [ ] 14.13 为该主题验证深链接和项目页 base path 下的相对资源；运行 python -m unittest discover -s spikes/spike-15-project-site/tests -v，验收：站点不依赖以斜线开头的根路径。
- [ ] 14.14 补充该主题的空、加载、错误或无 JavaScript fallback；验收：核心内容无需脚本仍可阅读。
- [ ] 14.15 检查该主题控件的 keyboard order、focus visibility 和 accessible name；验收：逐项写入本地检查材料且无未声明实测。
- [ ] 14.16 把该主题加入 Python 标准库静态 HTML/link 测试；运行 python -m unittest discover -s spikes/spike-15-project-site/tests -v，验收：标题、source、资源与内部链接断言通过。
- [ ] 14.17 对该主题执行安全/轻量检查，禁止远程脚本、eval 和未经转义的 HTML 注入；验收：静态扫描报告和 source test 通过。
- [ ] 14.18 在 docs/research/spike-15-project-site/findings/topic-14-closure.md 记录事实来源、交互限制和部署路径；运行全套静态测试，验收：所有内部链接可追溯且 site artifact 文件齐全。
## 15. 探索路线图且不暗示承诺

- [ ] 15.1 在 docs/research/spike-15-project-site/topics/15-探索路线图且不暗示承诺.md 建立“探索路线图且不暗示承诺”事实和验收简报，引用本仓库来源并标明未知；验收：文件含 Source、Unknown、Acceptance。
- [ ] 15.2 在 spikes/spike-15-project-site/site/assets/data/15-探索路线图且不暗示承诺.json 建立“探索路线图且不暗示承诺”的本地内容数据，并链接仓库材料；验收：python -m json.tool spikes/spike-15-project-site/site/assets/data/15-探索路线图且不暗示承诺.json 可解析且每条事实有 source 字段。
- [ ] 15.3 在 spikes/spike-15-project-site/site/ 中为“探索路线图且不暗示承诺”实现语义化页面区块或模板，复用共享导航和设计 token；验收：页面有唯一标题、主 landmark 和可见来源链接。
- [ ] 15.4 为“探索路线图且不暗示承诺”添加渐进增强交互，优先使用原生链接/表单和无依赖 JavaScript；验收：脚本关闭时核心内容仍可读，交互状态可见。
- [ ] 15.5 为“探索路线图且不暗示承诺”补充窄屏与宽屏样式，并遵守 prefers-reduced-motion；验收：CSS 无横向溢出且检查清单列出两个 viewport。
- [ ] 15.6 为“探索路线图且不暗示承诺”实现空数据、无匹配和运行错误状态；验收：状态文案可读、可恢复，并且无 JavaScript 时提供静态说明。
- [ ] 15.7 为“探索路线图且不暗示承诺”补充键盘焦点、可访问名称、语义结构和对比度检查；验收：研究材料列出可逐步执行的键盘检查并注明未做屏幕阅读器实测。
- [ ] 15.8 在 spikes/spike-15-project-site/tests/test_site_15-探索路线图且不暗示承诺.py 增加 Python 标准库静态检查；运行 python -m unittest discover -s spikes/spike-15-project-site/tests -v，验收：断言页面标题、来源链接和本地资源存在。
- [ ] 15.9 对“探索路线图且不暗示承诺”执行静态安全与部署路径检查，确保不使用 eval、远程脚本或绝对站点根路径；运行该主题测试，验收：仓库源文件中检查项通过。
- [ ] 15.10 在 docs/research/spike-15-project-site/findings/15-探索路线图且不暗示承诺.md 记录实现边界、事实来源、复现命令和未验证事项；验收：站点测试全通过且所有链接可追溯到本地材料。

- [ ] 15.11 为该站点主题的全部事实添加来源、状态标签和仓库链接；验收：本地内容 JSON 解析成功且没有无来源事实。
- [ ] 15.12 把该主题接入本地搜索/筛选索引并测试组合条件；运行 python -m unittest discover -s spikes/spike-15-project-site/tests -v，验收：命中、无匹配和清除条件都可观察。
- [ ] 15.13 为该主题验证深链接和项目页 base path 下的相对资源；运行 python -m unittest discover -s spikes/spike-15-project-site/tests -v，验收：站点不依赖以斜线开头的根路径。
- [ ] 15.14 补充该主题的空、加载、错误或无 JavaScript fallback；验收：核心内容无需脚本仍可阅读。
- [ ] 15.15 检查该主题控件的 keyboard order、focus visibility 和 accessible name；验收：逐项写入本地检查材料且无未声明实测。
- [ ] 15.16 把该主题加入 Python 标准库静态 HTML/link 测试；运行 python -m unittest discover -s spikes/spike-15-project-site/tests -v，验收：标题、source、资源与内部链接断言通过。
- [ ] 15.17 对该主题执行安全/轻量检查，禁止远程脚本、eval 和未经转义的 HTML 注入；验收：静态扫描报告和 source test 通过。
- [ ] 15.18 在 docs/research/spike-15-project-site/findings/topic-15-closure.md 记录事实来源、交互限制和部署路径；运行全套静态测试，验收：所有内部链接可追溯且 site artifact 文件齐全。
## 16. 中英术语表

- [ ] 16.1 在 docs/research/spike-15-project-site/topics/16-中英术语表.md 建立“中英术语表”事实和验收简报，引用本仓库来源并标明未知；验收：文件含 Source、Unknown、Acceptance。
- [ ] 16.2 在 spikes/spike-15-project-site/site/assets/data/16-中英术语表.json 建立“中英术语表”的本地内容数据，并链接仓库材料；验收：python -m json.tool spikes/spike-15-project-site/site/assets/data/16-中英术语表.json 可解析且每条事实有 source 字段。
- [ ] 16.3 在 spikes/spike-15-project-site/site/ 中为“中英术语表”实现语义化页面区块或模板，复用共享导航和设计 token；验收：页面有唯一标题、主 landmark 和可见来源链接。
- [ ] 16.4 为“中英术语表”添加渐进增强交互，优先使用原生链接/表单和无依赖 JavaScript；验收：脚本关闭时核心内容仍可读，交互状态可见。
- [ ] 16.5 为“中英术语表”补充窄屏与宽屏样式，并遵守 prefers-reduced-motion；验收：CSS 无横向溢出且检查清单列出两个 viewport。
- [ ] 16.6 为“中英术语表”实现空数据、无匹配和运行错误状态；验收：状态文案可读、可恢复，并且无 JavaScript 时提供静态说明。
- [ ] 16.7 为“中英术语表”补充键盘焦点、可访问名称、语义结构和对比度检查；验收：研究材料列出可逐步执行的键盘检查并注明未做屏幕阅读器实测。
- [ ] 16.8 在 spikes/spike-15-project-site/tests/test_site_16-中英术语表.py 增加 Python 标准库静态检查；运行 python -m unittest discover -s spikes/spike-15-project-site/tests -v，验收：断言页面标题、来源链接和本地资源存在。
- [ ] 16.9 对“中英术语表”执行静态安全与部署路径检查，确保不使用 eval、远程脚本或绝对站点根路径；运行该主题测试，验收：仓库源文件中检查项通过。
- [ ] 16.10 在 docs/research/spike-15-project-site/findings/16-中英术语表.md 记录实现边界、事实来源、复现命令和未验证事项；验收：站点测试全通过且所有链接可追溯到本地材料。

- [ ] 16.11 为该站点主题的全部事实添加来源、状态标签和仓库链接；验收：本地内容 JSON 解析成功且没有无来源事实。
- [ ] 16.12 把该主题接入本地搜索/筛选索引并测试组合条件；运行 python -m unittest discover -s spikes/spike-15-project-site/tests -v，验收：命中、无匹配和清除条件都可观察。
- [ ] 16.13 为该主题验证深链接和项目页 base path 下的相对资源；运行 python -m unittest discover -s spikes/spike-15-project-site/tests -v，验收：站点不依赖以斜线开头的根路径。
- [ ] 16.14 补充该主题的空、加载、错误或无 JavaScript fallback；验收：核心内容无需脚本仍可阅读。
- [ ] 16.15 检查该主题控件的 keyboard order、focus visibility 和 accessible name；验收：逐项写入本地检查材料且无未声明实测。
- [ ] 16.16 把该主题加入 Python 标准库静态 HTML/link 测试；运行 python -m unittest discover -s spikes/spike-15-project-site/tests -v，验收：标题、source、资源与内部链接断言通过。
- [ ] 16.17 对该主题执行安全/轻量检查，禁止远程脚本、eval 和未经转义的 HTML 注入；验收：静态扫描报告和 source test 通过。
- [ ] 16.18 在 docs/research/spike-15-project-site/findings/topic-16-closure.md 记录事实来源、交互限制和部署路径；运行全套静态测试，验收：所有内部链接可追溯且 site artifact 文件齐全。
## 17. 窄屏适配

- [ ] 17.1 在 docs/research/spike-15-project-site/topics/17-窄屏适配.md 建立“窄屏适配”事实和验收简报，引用本仓库来源并标明未知；验收：文件含 Source、Unknown、Acceptance。
- [ ] 17.2 在 spikes/spike-15-project-site/site/assets/data/17-窄屏适配.json 建立“窄屏适配”的本地内容数据，并链接仓库材料；验收：python -m json.tool spikes/spike-15-project-site/site/assets/data/17-窄屏适配.json 可解析且每条事实有 source 字段。
- [ ] 17.3 在 spikes/spike-15-project-site/site/ 中为“窄屏适配”实现语义化页面区块或模板，复用共享导航和设计 token；验收：页面有唯一标题、主 landmark 和可见来源链接。
- [ ] 17.4 为“窄屏适配”添加渐进增强交互，优先使用原生链接/表单和无依赖 JavaScript；验收：脚本关闭时核心内容仍可读，交互状态可见。
- [ ] 17.5 为“窄屏适配”补充窄屏与宽屏样式，并遵守 prefers-reduced-motion；验收：CSS 无横向溢出且检查清单列出两个 viewport。
- [ ] 17.6 为“窄屏适配”实现空数据、无匹配和运行错误状态；验收：状态文案可读、可恢复，并且无 JavaScript 时提供静态说明。
- [ ] 17.7 为“窄屏适配”补充键盘焦点、可访问名称、语义结构和对比度检查；验收：研究材料列出可逐步执行的键盘检查并注明未做屏幕阅读器实测。
- [ ] 17.8 在 spikes/spike-15-project-site/tests/test_site_17-窄屏适配.py 增加 Python 标准库静态检查；运行 python -m unittest discover -s spikes/spike-15-project-site/tests -v，验收：断言页面标题、来源链接和本地资源存在。
- [ ] 17.9 对“窄屏适配”执行静态安全与部署路径检查，确保不使用 eval、远程脚本或绝对站点根路径；运行该主题测试，验收：仓库源文件中检查项通过。
- [ ] 17.10 在 docs/research/spike-15-project-site/findings/17-窄屏适配.md 记录实现边界、事实来源、复现命令和未验证事项；验收：站点测试全通过且所有链接可追溯到本地材料。

- [ ] 17.11 为该站点主题的全部事实添加来源、状态标签和仓库链接；验收：本地内容 JSON 解析成功且没有无来源事实。
- [ ] 17.12 把该主题接入本地搜索/筛选索引并测试组合条件；运行 python -m unittest discover -s spikes/spike-15-project-site/tests -v，验收：命中、无匹配和清除条件都可观察。
- [ ] 17.13 为该主题验证深链接和项目页 base path 下的相对资源；运行 python -m unittest discover -s spikes/spike-15-project-site/tests -v，验收：站点不依赖以斜线开头的根路径。
- [ ] 17.14 补充该主题的空、加载、错误或无 JavaScript fallback；验收：核心内容无需脚本仍可阅读。
- [ ] 17.15 检查该主题控件的 keyboard order、focus visibility 和 accessible name；验收：逐项写入本地检查材料且无未声明实测。
- [ ] 17.16 把该主题加入 Python 标准库静态 HTML/link 测试；运行 python -m unittest discover -s spikes/spike-15-project-site/tests -v，验收：标题、source、资源与内部链接断言通过。
- [ ] 17.17 对该主题执行安全/轻量检查，禁止远程脚本、eval 和未经转义的 HTML 注入；验收：静态扫描报告和 source test 通过。
- [ ] 17.18 在 docs/research/spike-15-project-site/findings/topic-17-closure.md 记录事实来源、交互限制和部署路径；运行全套静态测试，验收：所有内部链接可追溯且 site artifact 文件齐全。
## 18. 可访问性和键盘交互

- [ ] 18.1 在 docs/research/spike-15-project-site/topics/18-可访问性和键盘交互.md 建立“可访问性和键盘交互”事实和验收简报，引用本仓库来源并标明未知；验收：文件含 Source、Unknown、Acceptance。
- [ ] 18.2 在 spikes/spike-15-project-site/site/assets/data/18-可访问性和键盘交互.json 建立“可访问性和键盘交互”的本地内容数据，并链接仓库材料；验收：python -m json.tool spikes/spike-15-project-site/site/assets/data/18-可访问性和键盘交互.json 可解析且每条事实有 source 字段。
- [ ] 18.3 在 spikes/spike-15-project-site/site/ 中为“可访问性和键盘交互”实现语义化页面区块或模板，复用共享导航和设计 token；验收：页面有唯一标题、主 landmark 和可见来源链接。
- [ ] 18.4 为“可访问性和键盘交互”添加渐进增强交互，优先使用原生链接/表单和无依赖 JavaScript；验收：脚本关闭时核心内容仍可读，交互状态可见。
- [ ] 18.5 为“可访问性和键盘交互”补充窄屏与宽屏样式，并遵守 prefers-reduced-motion；验收：CSS 无横向溢出且检查清单列出两个 viewport。
- [ ] 18.6 为“可访问性和键盘交互”实现空数据、无匹配和运行错误状态；验收：状态文案可读、可恢复，并且无 JavaScript 时提供静态说明。
- [ ] 18.7 为“可访问性和键盘交互”补充键盘焦点、可访问名称、语义结构和对比度检查；验收：研究材料列出可逐步执行的键盘检查并注明未做屏幕阅读器实测。
- [ ] 18.8 在 spikes/spike-15-project-site/tests/test_site_18-可访问性和键盘交互.py 增加 Python 标准库静态检查；运行 python -m unittest discover -s spikes/spike-15-project-site/tests -v，验收：断言页面标题、来源链接和本地资源存在。
- [ ] 18.9 对“可访问性和键盘交互”执行静态安全与部署路径检查，确保不使用 eval、远程脚本或绝对站点根路径；运行该主题测试，验收：仓库源文件中检查项通过。
- [ ] 18.10 在 docs/research/spike-15-project-site/findings/18-可访问性和键盘交互.md 记录实现边界、事实来源、复现命令和未验证事项；验收：站点测试全通过且所有链接可追溯到本地材料。

- [ ] 18.11 为该站点主题的全部事实添加来源、状态标签和仓库链接；验收：本地内容 JSON 解析成功且没有无来源事实。
- [ ] 18.12 把该主题接入本地搜索/筛选索引并测试组合条件；运行 python -m unittest discover -s spikes/spike-15-project-site/tests -v，验收：命中、无匹配和清除条件都可观察。
- [ ] 18.13 为该主题验证深链接和项目页 base path 下的相对资源；运行 python -m unittest discover -s spikes/spike-15-project-site/tests -v，验收：站点不依赖以斜线开头的根路径。
- [ ] 18.14 补充该主题的空、加载、错误或无 JavaScript fallback；验收：核心内容无需脚本仍可阅读。
- [ ] 18.15 检查该主题控件的 keyboard order、focus visibility 和 accessible name；验收：逐项写入本地检查材料且无未声明实测。
- [ ] 18.16 把该主题加入 Python 标准库静态 HTML/link 测试；运行 python -m unittest discover -s spikes/spike-15-project-site/tests -v，验收：标题、source、资源与内部链接断言通过。
- [ ] 18.17 对该主题执行安全/轻量检查，禁止远程脚本、eval 和未经转义的 HTML 注入；验收：静态扫描报告和 source test 通过。
- [ ] 18.18 在 docs/research/spike-15-project-site/findings/topic-18-closure.md 记录事实来源、交互限制和部署路径；运行全套静态测试，验收：所有内部链接可追溯且 site artifact 文件齐全。
## 19. 404、元数据、站点地图及 Pages 相对路径

- [ ] 19.1 在 docs/research/spike-15-project-site/topics/19-404元数据站点地图及-pages-相对路径.md 建立“404、元数据、站点地图及 Pages 相对路径”事实和验收简报，引用本仓库来源并标明未知；验收：文件含 Source、Unknown、Acceptance。
- [ ] 19.2 在 spikes/spike-15-project-site/site/assets/data/19-404元数据站点地图及-pages-相对路径.json 建立“404、元数据、站点地图及 Pages 相对路径”的本地内容数据，并链接仓库材料；验收：python -m json.tool spikes/spike-15-project-site/site/assets/data/19-404元数据站点地图及-pages-相对路径.json 可解析且每条事实有 source 字段。
- [ ] 19.3 在 spikes/spike-15-project-site/site/ 中为“404、元数据、站点地图及 Pages 相对路径”实现语义化页面区块或模板，复用共享导航和设计 token；验收：页面有唯一标题、主 landmark 和可见来源链接。
- [ ] 19.4 为“404、元数据、站点地图及 Pages 相对路径”添加渐进增强交互，优先使用原生链接/表单和无依赖 JavaScript；验收：脚本关闭时核心内容仍可读，交互状态可见。
- [ ] 19.5 为“404、元数据、站点地图及 Pages 相对路径”补充窄屏与宽屏样式，并遵守 prefers-reduced-motion；验收：CSS 无横向溢出且检查清单列出两个 viewport。
- [ ] 19.6 为“404、元数据、站点地图及 Pages 相对路径”实现空数据、无匹配和运行错误状态；验收：状态文案可读、可恢复，并且无 JavaScript 时提供静态说明。
- [ ] 19.7 为“404、元数据、站点地图及 Pages 相对路径”补充键盘焦点、可访问名称、语义结构和对比度检查；验收：研究材料列出可逐步执行的键盘检查并注明未做屏幕阅读器实测。
- [ ] 19.8 在 spikes/spike-15-project-site/tests/test_site_19-404元数据站点地图及-pages-相对路径.py 增加 Python 标准库静态检查；运行 python -m unittest discover -s spikes/spike-15-project-site/tests -v，验收：断言页面标题、来源链接和本地资源存在。
- [ ] 19.9 对“404、元数据、站点地图及 Pages 相对路径”执行静态安全与部署路径检查，确保不使用 eval、远程脚本或绝对站点根路径；运行该主题测试，验收：仓库源文件中检查项通过。
- [ ] 19.10 在 docs/research/spike-15-project-site/findings/19-404元数据站点地图及-pages-相对路径.md 记录实现边界、事实来源、复现命令和未验证事项；验收：站点测试全通过且所有链接可追溯到本地材料。

- [ ] 19.11 为该站点主题的全部事实添加来源、状态标签和仓库链接；验收：本地内容 JSON 解析成功且没有无来源事实。
- [ ] 19.12 把该主题接入本地搜索/筛选索引并测试组合条件；运行 python -m unittest discover -s spikes/spike-15-project-site/tests -v，验收：命中、无匹配和清除条件都可观察。
- [ ] 19.13 为该主题验证深链接和项目页 base path 下的相对资源；运行 python -m unittest discover -s spikes/spike-15-project-site/tests -v，验收：站点不依赖以斜线开头的根路径。
- [ ] 19.14 补充该主题的空、加载、错误或无 JavaScript fallback；验收：核心内容无需脚本仍可阅读。
- [ ] 19.15 检查该主题控件的 keyboard order、focus visibility 和 accessible name；验收：逐项写入本地检查材料且无未声明实测。
- [ ] 19.16 把该主题加入 Python 标准库静态 HTML/link 测试；运行 python -m unittest discover -s spikes/spike-15-project-site/tests -v，验收：标题、source、资源与内部链接断言通过。
- [ ] 19.17 对该主题执行安全/轻量检查，禁止远程脚本、eval 和未经转义的 HTML 注入；验收：静态扫描报告和 source test 通过。
- [ ] 19.18 在 docs/research/spike-15-project-site/findings/topic-19-closure.md 记录事实来源、交互限制和部署路径；运行全套静态测试，验收：所有内部链接可追溯且 site artifact 文件齐全。
## Workflow follow-up

- Review the static site and its source evidence before manually deploying it to GitHub Pages.
