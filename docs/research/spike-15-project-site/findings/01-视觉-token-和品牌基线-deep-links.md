# 任务 1.13：深链接与项目页 base path 验证

## 范围与来源

本记录只覆盖“视觉 token 和品牌基线”当前静态原型的片段深链接、项目页 base path 下的页面与相对资源解析。它是可替换的 Phase-0 探索证据，不是 Specry 部署架构、长期 URL 设计或生产批准。

| 类型 | 本地来源 | 本次用途 |
| --- | --- | --- |
| 部署契约 | [`spec.md:36-43`](../../../../openspec/changes/spike-15-project-site/specs/project-site/spec.md) | 页面与资源须能在 repository project-page 路径下解析。 |
| 实验约束 | [`design.md:19-24`](../../../../openspec/changes/spike-15-project-site/design.md) | 使用标准库、隔离产物和 Python unittest discovery。 |
| 被检页面与生成器 | [`site/index.html`](../../../../spikes/spike-15-project-site/site/index.html)、[`render_site.py`](../../../../spikes/spike-15-project-site/render_site.py) | 检查片段目标、HTML URL 属性和本地资源引用。 |
| 既有路径检查 | [`static-safety.md`](01-视觉-token-和品牌基线-static-safety.md) | 延续 HTML 属性与 CSS `url(...)` 的绝对站点根路径扫描，不把静态扫描等同于深链接实测。 |
| 本次验证实现 | [`test_site_01-视觉-token-和品牌基线.py`](../../../../spikes/spike-15-project-site/tests/test_site_01-视觉-token-和品牌基线.py)、[`test_site_01_static.py`](../../../../spikes/spike-15-project-site/tests/test_site_01_static.py) | 新增片段解析和仅绑定回环地址的项目前缀 HTTP 测试；ASCII 别名供 discovery 导入。 |

本次没有修改站点运行源；现有 `assets/...`、片段链接和 `index.html` 已能满足所测场景，因此只补充测试与本记录。

## 验证方法

1. 用 `html.parser.HTMLParser` 收集页面 `id` 和 URL 属性，断言所有 `id` 唯一，并覆盖 `#main-content`、`#sources` 及四个 token 分组入口。每个同页片段都必须有实际目标。
2. 使用合成项目页路径 `/synthetic-project/index.html`，通过 `urllib.parse.urljoin` 解析片段；断言解析后仍位于该页面且 fragment 不变。该步骤只处理字符串，不访问 `example` 或任何公网地址。
3. 在测试内启动仅绑定 `127.0.0.1` 随机端口的临时 HTTP 服务，将 `site/` 挂载到 `/synthetic-project/`。直接请求 `/synthetic-project/` 和 `/synthetic-project/index.html#tokens-color`，再解析并请求 HTML 中的两份 CSS、一份 JavaScript 和一份中文文件名 JSON。
4. HTTP 客户端显式禁用代理。非 ASCII URL path 在请求前按 UTF-8 百分号编码；服务器按原路径解码并定位本地文件。测试结束后关闭服务和线程。
5. 请求不带项目前缀的 `/assets/css/site.css` 作为合成负对照，预期为 404。这样，若被测资源改成 `/assets/...`，同一 HTTP 用例会失败，而不是误用站点根路径取得成功。
6. 既有静态断言继续扫描生成页面、生成器 HTML URL 属性及 CSS `url(...)`，拒绝以 `/` 开头的本地站点根路径。

## 观察结果

以下为本次实际执行的本地结果：

- 页面片段均有唯一目标；片段在合成项目页路径下解析后保持 `/synthetic-project/index.html`，没有跳到域名根目录。
- 临时服务对项目前缀首页和 `#tokens-color` 深链接所指页面均返回 200，响应含 `id="tokens-color"`。片段不发送到服务器，因此目标存在性由独立 HTML 断言验证。
- `assets/css/tokens.css`、`assets/css/site.css`、`assets/js/brand-interactions.js` 和 `assets/data/01-视觉-token-和品牌基线.json` 均解析到 `/synthetic-project/` 下，HTTP 状态为 200 且响应非空。
- 根路径负对照 `/assets/css/site.css` 返回 404；被测资源仍全部通过，说明这些请求不依赖该根路径。
- 页面与生成器的受检 HTML URL 属性、两份 CSS 和生成器中的受检 `url(...)` 均未检出绝对站点根路径。
- 中途一次主题测试因 `urllib` 客户端不能直接发送中文 URL 而出现 `UnicodeEncodeError`；加入 UTF-8 path 编码后重新运行通过。这是测试客户端修正，不是对站点运行源的修补，也不能据此推断浏览器行为。
- 最终主题子套件实际运行 **10 项，10 项通过**，结果为 `OK`。
- 最终从仓库根目录执行以下指定命令，实际运行 **39 项，39 项通过**，结果为 `OK`，退出码 0：

```sh
python -m unittest discover -s spikes/spike-15-project-site/tests -v
```

主题子套件可单独复现：

```sh
python -m unittest discover -s spikes/spike-15-project-site/tests -p 'test_site_01_static.py' -v
```

## 验收映射

- **深链接**：同页片段有唯一目标；直接打开项目前缀首页和带 `#tokens-color` 的页面均取得含目标的 HTML。
- **项目页 base path 下的相对资源**：CSS、JavaScript 和 JSON 均保留 `/synthetic-project/` 前缀并通过本地 HTTP 请求。
- **不依赖以斜线开头的根路径**：既有静态扫描通过，且会拒绝根路径的本地 HTTP 负对照返回 404，被测资源仍全部成功。
- **指定测试命令**：完整 discovery 最终为 39 项通过、`OK`。

## 限制

- 这是合成前缀和本地 HTTP 映射验证，没有部署或访问 GitHub Pages，不能证明真实 Pages 配置、缓存、重定向或发布后的可用性。
- 没有启动浏览器；未实测 fragment 导航后的滚动、焦点、历史记录或 JavaScript 增强行为。HTTP 200 与目标 `id` 存在不等于完整浏览器深链接体验验收。
- HTTP 子测试直接请求 HTML 中列出的站点资源，不是完整浏览器依赖图。它不覆盖未来新增的 CSS `@import`、字体、图片或 JavaScript 动态请求；本次既有 CSS 根路径扫描也只覆盖已实现的检查形式。
- `../../../openspec/...` 等仓库来源链接按工作树解析，不属于当前 `site/` 发布目录内的资源。本任务继续验证其本地文件存在性和非根路径形式，但不声称它们在 Pages 发布后可访问。
- 根路径负对照只证明当前受检资源不需要 `/assets/...`，不是对所有未来页面、URL 属性、错误页或其他主题的保证。
- 测试服务是任务专用夹具，不是建议的部署服务器或 Specry 架构组件。

## 未验证假设

- 假设单段合成前缀 `/synthetic-project/` 足以代表当前单页原型的 repository project-page 场景；多级前缀和实际仓库名尚未实测。
- 假设发布时会把 `site/` 内容原样映射到项目前缀并保持目录结构；实际上传产物和路径映射尚未检查。
- 假设测试客户端的 UTF-8 百分号编码与目标浏览器处理中文资源 URL 的方式一致；尚未做浏览器对照实测。
- 假设当前片段入口代表本主题需要支持的深链接集合；未来新增详情页、筛选状态或路由后的深链接策略仍未决定。
