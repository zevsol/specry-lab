# 任务 1.9：视觉 token 和品牌基线的静态安全与部署路径检查

## 范围与结论边界

本记录只对应 `spike-15-project-site` 的任务 1.9，检查当前“视觉 token 和品牌基线”原型的仓库源文件是否使用 `eval`、远程脚本或绝对站点根路径。它仍是可替换的 Phase-0 探索，不是 Specry 安全规范、部署架构或生产批准。

本次只新增标准库静态检查和本地合成反例，没有修改页面行为、OpenSpec 产物或任务勾选状态，没有调用外部模型、付费 API 或公网服务。任务 1.13 的深链接验证、任务 1.17 的 HTML 注入检查和任务 1.10 的主题收尾不在本次完成范围内。

## Source

| 类型 | 本地来源 | 本次用途 |
| --- | --- | --- |
| 范围事实 | [`openspec/changes/spike-15-project-site/proposal.md`](../../../../openspec/changes/spike-15-project-site/proposal.md) | 限定为可替换研究，不批准产品架构或生产 API。 |
| 设计与测试约束 | [`openspec/changes/spike-15-project-site/design.md`](../../../../openspec/changes/spike-15-project-site/design.md) | 使用标准库、确定性合成数据、隔离产物和 Python unittest discovery。 |
| 部署契约 | [`openspec/changes/spike-15-project-site/specs/project-site/spec.md`](../../../../openspec/changes/spike-15-project-site/specs/project-site/spec.md) | 静态资源须适配 repository project-page 路径，且不依赖外部运行时服务。 |
| 探索性主题基线 | [`docs/research/spike-15-project-site/topics/01-视觉-token-和品牌基线.md`](../topics/01-视觉-token-和品牌基线.md) | 本地资源与视觉候选仍属探索范围，具体数值不是品牌决定。 |
| 被检运行源 | [`render_site.py`](../../../../spikes/spike-15-project-site/render_site.py)、[`site/index.html`](../../../../spikes/spike-15-project-site/site/index.html)、[`brand-interactions.js`](../../../../spikes/spike-15-project-site/site/assets/js/brand-interactions.js)、[`tokens.css`](../../../../spikes/spike-15-project-site/site/assets/css/tokens.css)、[`site.css`](../../../../spikes/spike-15-project-site/site/assets/css/site.css) | 检查生成器模板、生成页面、交互脚本和样式引用。 |
| 检查实现 | [`tests/test_site_01-视觉-token-和品牌基线.py`](../../../../spikes/spike-15-project-site/tests/test_site_01-视觉-token-和品牌基线.py)、[`tests/test_site_01_static.py`](../../../../spikes/spike-15-project-site/tests/test_site_01_static.py) | 主题测试及可供 unittest discovery 导入的 ASCII 别名。 |

## 检查方法

1. **禁用 `eval`**：对 `site/index.html`、`brand-interactions.js` 和 `render_site.py` 做不区分大小写的词边界扫描。测试源中的合成反例不是站点运行源，不计入站点源文件的通过声明。
2. **禁止远程脚本**：用 `html.parser.HTMLParser` 读取生成页面和生成器中的 `<script>`；带 `src` 的脚本不得含 URL scheme 或 netloc，并且必须解析到当前仓库内的本地文件。协议相对地址也会因 netloc 非空而被拒绝。
3. **禁止绝对站点根路径**：检查页面和生成器中的 `href`、`src`、`action`、`formaction`、`poster`、`data` 属性，以及两份 CSS 和生成器中的 `url(...)`。本地引用的 path 以 `/` 开头即判为违规；`#fragment`、`../relative` 和 `assets/local` 不属于该违规。带 scheme 或 netloc 的远程 URL 不会被误归为本地根路径。
4. **验证检查可失败**：在同一单元测试内构造合成 `eval`、HTTPS/协议相对脚本、根路径链接和 CSS 根路径反例，同时保留 `evaluate(...)` 与相对路径的负对照。所有地址都只是字符串，测试不会发起请求或执行脚本。
5. **保留既有检查**：页面标题、可见来源链接、本地样式/脚本/JSON 资源及文件存在性断言继续运行。

## 观察结果

- 当前页面与生成器各有一个脚本引用，均为 `assets/js/brand-interactions.js`；没有远程脚本 `src`，本地目标文件存在。
- 当前页面和生成器的受检 HTML URL 属性均未使用绝对站点根路径；两份 CSS 与生成器的受检 `url(...)` 也没有此类路径。
- 当前页面、交互脚本和生成器中未检出独立 `eval` 词项。
- 合成反例能被对应判定识别，相对链接和 `evaluate(...)` 不会被误报。中间一次运行曾暴露“远程 URL 的 path 也被当作本地根路径”的辅助函数缺陷；加入 scheme/netloc 排除后，最终主题测试和完整 discovery 均通过。中间失败不作为通过结果。
- 本次没有发现需要修改站点运行源的违规项，因此变更仅限测试和本研究记录。

## 复现命令与实际结果

命令均从仓库根目录执行。

### 该主题测试

中文文件名不是可导入的 Python 模块名，直接用它作为 discovery 的 `-p` 过滤值时，本地观察到 `Ran 0 tests`、退出码 5，不能作为通过依据。因此使用仓库已有的 ASCII 别名加载同一测试类：

```sh
python -m unittest discover -s spikes/spike-15-project-site/tests -p 'test_site_01_static.py' -v
```

最终实际结果：`Ran 8 tests in 0.006s`，`OK`，退出码 0。八项包括三项既有标题/来源/资源检查，以及五项新增的 `eval`、远程脚本、HTML 根路径、CSS 根路径和合成反例检查。

### 本 Spike 完整 Python discovery

```sh
python -m unittest discover -s spikes/spike-15-project-site/tests -v
```

最终实际结果：`Ran 34 tests in 0.109s`，`OK`，退出码 0。该命令包含主题测试别名加载的八项检查；耗时只是本次本地观察，不是性能门槛。

## 任务 1.9 验收映射

- **不使用 `eval`**：页面、脚本和生成器源文件的静态断言通过。
- **不使用远程脚本**：页面和生成器模板中的脚本引用均为存在的本地相对资源；HTTPS 与协议相对合成反例会被拒绝。
- **不使用绝对站点根路径**：页面、生成器和 CSS 的受检引用断言通过，相对资源与片段链接保持可用。
- **运行该主题测试**：通过 ASCII discovery 别名实际运行 8 项，最终 `OK`；完整本 Spike discovery 另行运行 34 项，最终 `OK`。

## 限制

- 这是当前文件快照的静态检查，不是完整 JavaScript/CSS 语法解析、数据流分析、CSP 审计、依赖供应链审计或全面 XSS 验证；不能据此声称不存在其他安全问题。
- `eval` 词项检查不覆盖所有等价动态代码执行方式。远程脚本检查也不等于禁止所有其他类型的网络能力；这些超出任务 1.9 的明确检查项。
- 合成反例只证明所列形式会触发对应判定，不证明大小写变体、转义、动态拼接、未来新增的 `srcset`、meta refresh 或所有 CSS 语法均已覆盖。
- 没有启动浏览器、部署到 GitHub Pages、访问 project-page URL 或实测深链接；静态相对路径通过不等于发布后链接已经可用。
- 测试文件包含不会执行的合成违规字符串；通过声明只针对上方列出的站点运行源和生成器，不应把测试夹具误当作远程运行时依赖。

## 未验证假设

- 假设当前列出的 HTML URL 属性和 CSS `url(...)` 足以覆盖本主题现有部署路径；未来新增资源属性或动态 URL 构造时需要扩展检查。
- 假设生成器中的静态 `<script>` 和 URL 属性继续代表生成页面的部署引用；若未来改为动态生成标签，仅扫描生成器源码将不再充分。
- 假设当前相对引用在预期 repository project-page base path 下可保持同样结构；该假设仍需后续本地 HTTP 深链接检查和实际部署验证。
- 假设把 HTTPS、协议相对和其他带 scheme/netloc 的脚本统一拒绝符合本 Spike 的“本地运行源”边界；这不是对未来 Specry 产品脚本策略的批准。
