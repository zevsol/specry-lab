# 任务 1.11：事实来源、状态与仓库链接

## 范围与来源

本记录只覆盖“视觉 token 和品牌基线”主题内容 JSON 中 `facts` 集合的 F-01–F-07。契约要求研究页面区分事实、探索结果、假设和未决选择，并链接来源、标明证据边界，见 [`spec.md:9-16`](../../../../openspec/changes/spike-15-project-site/specs/project-site/spec.md)。本工作仍是可替换的 Phase-0 探索，见 [`proposal.md:24-26`](../../../../openspec/changes/spike-15-project-site/proposal.md)；这些状态标签不是 Specry 产品架构或品牌决定的批准记录。

[`01-视觉-token-和品牌基线.json`](../../../../spikes/spike-15-project-site/site/assets/data/01-视觉-token-和品牌基线.json) 中的 `source.path` 是仓库链接的唯一数据入口；[`render_site.py`](../../../../spikes/spike-15-project-site/render_site.py) 将它渲染为相对仓库工作树的 `a.repository-link`，不另存一份可能失配的 URL。`observations`、`limitations` 和 `unverified_assumptions` 继续保持独立分类，不计入这 7 条仓库事实与契约要求。

| ID | 状态值 | 可见状态 | 仓库来源 |
| --- | --- | --- | --- |
| F-01 | `repository-documented` | 仓库事实 · 已记录 | [`proposal.md:5`](../../../../openspec/changes/spike-15-project-site/proposal.md) |
| F-02 | `goal-not-verified` | 仓库目标 · 非验收结果 | [`proposal.md:5`](../../../../openspec/changes/spike-15-project-site/proposal.md)、[`spec.md:3-5`](../../../../openspec/changes/spike-15-project-site/specs/project-site/spec.md) |
| F-03 | `requirement-not-acceptance` | 契约要求 · 待独立验收 | [`spec.md:9-16`](../../../../openspec/changes/spike-15-project-site/specs/project-site/spec.md) |
| F-04 | `requirement-not-acceptance` | 契约要求 · 待独立验收 | [`spec.md:27-34`](../../../../openspec/changes/spike-15-project-site/specs/project-site/spec.md) |
| F-05 | `requirement-not-acceptance` | 契约要求 · 待独立验收 | [`spec.md:36-43`](../../../../openspec/changes/spike-15-project-site/specs/project-site/spec.md) |
| F-06 | `spike-constraint` | 设计约束 · 仅适用于本 Spike | [`design.md:19-24`](../../../../openspec/changes/spike-15-project-site/design.md) |
| F-07 | `replaceable-phase-0` | 范围事实 · 可替换 Phase-0 | [`proposal.md:24-26`](../../../../openspec/changes/spike-15-project-site/proposal.md) |

## 观察结果

以下均为本次从仓库根目录实际执行的本地结果：

1. `python -m json.tool` 解析主题 JSON 成功，退出码为 0。
2. `PYTHONDONTWRITEBYTECODE=1 python -m unittest discover -s spikes/spike-15-project-site/tests -v` 实际运行 **36 项**，结果为 `OK`。其中新增的 [`test_brand_baseline_provenance.py`](../../../../spikes/spike-15-project-site/tests/test_brand_baseline_provenance.py) 两项测试逐条检查：事实 ID 唯一，陈述、状态和来源非空，状态值有可见标签，来源路径无 scheme/netloc 且不是站点根绝对路径，目标仍位于仓库内并实际存在；渲染后的每条事实也都有状态和一个或多个仓库链接。
3. 通过仅绑定 `127.0.0.1` 随机端口的临时静态服务器，在本机 Headless Chromium 打开生成页面并检查 DOM；实际输出为 `Chromium DOM: 7/7 facts have one status label and repository links`，进程退出码为 0。临时浏览器配置和服务器均在检查后清理。
4. 生成后的 [`site/index.html`](../../../../spikes/spike-15-project-site/site/index.html) 与当前 JSON 和渲染器一致；完整测试中的可重复生成断言通过。

复现数据与 Python 检查：

```sh
PYTHONDONTWRITEBYTECODE=1 python spikes/spike-15-project-site/render_site.py
PYTHONDONTWRITEBYTECODE=1 python -m json.tool spikes/spike-15-project-site/site/assets/data/01-视觉-token-和品牌基线.json >/dev/null
PYTHONDONTWRITEBYTECODE=1 python -m unittest discover -s spikes/spike-15-project-site/tests -v
```

## 限制

- 检查范围是当前主题的 7 条 `facts`，不是其他 18 个主题，也不是对仓库全部陈述的穷尽审计。
- 路径存在性、JSON 解析和 DOM 断言不验证引文是否永远语义完整；来源行号仍用于人工复核。
- Chromium 检查只确认本机渲染 DOM 中存在状态与链接，没有逐一点击发布后的链接，也没有进行屏幕阅读器或跨浏览器实测。
- 相对仓库链接在当前工作树可解析；只部署 `site/` 时来源文档是否可达仍未验证。本次没有部署、提交、推送或访问公网服务。

## 未验证假设

- 假设以 `source.path` 派生仓库链接足以满足这个本地 Spike 的可追溯性；长期内容格式是否需要独立发布链接仍未决定。
- 假设当前五个状态值足以区分本主题的事实、目标、要求和探索范围；它们尚未经过更多主题或真实读者验证，不应视为已批准的全站状态模型。
- 假设仓库研究文档可继续作为发布后的证据来源；其 Pages 打包或镜像方式仍属后续发布设计问题。
