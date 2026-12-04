import json
from html import escape
from pathlib import Path

SPIKE_ROOT = Path(__file__).resolve().parent
SITE_ROOT = SPIKE_ROOT / "site"
DATA_PATH = SITE_ROOT / "assets" / "data" / "01-视觉-token-和品牌基线.json"
PAGE_PATH = SITE_ROOT / "index.html"
TOKENS_PATH = SITE_ROOT / "assets" / "css" / "tokens.css"

KIND_LABELS = {
    "repository_fact": "仓库事实",
    "repository_goal": "仓库目标",
    "contract_requirement": "契约要求",
    "design_constraint": "设计约束",
    "scope_fact": "范围事实",
    "local_static_observation": "本地静态观察",
}

FACT_STATUS_LABELS = {
    "repository-documented": "已记录",
    "goal-not-verified": "非验收结果",
    "requirement-not-acceptance": "待独立验收",
    "spike-constraint": "仅适用于本 Spike",
    "replaceable-phase-0": "可替换 Phase-0",
}

TOKEN_GROUPS = (
    ("色彩", "color"),
    ("字体", "typography"),
    ("空间与形状", "space_and_shape"),
    ("动效候选", "motion"),
)


def render_navigation():
    return """<header class="site-header">
  <div class="shell header-layout">
    <a class="brand" href="index.html">Specry <span>Spike 15</span></a>
    <nav aria-label="主导航">
      <ul class="nav-list">
        <li><a href="index.html" aria-current="page">品牌基线</a></li>
        <li><a href="#sources">事实来源</a></li>
        <li><a href="assets/data/01-视觉-token-和品牌基线.json">本地内容数据</a></li>
      </ul>
    </nav>
  </div>
</header>"""


def render_source_links(sources):
    return "、".join(
        f'<a class="source-link repository-link" href="../../../{escape(source["path"], quote=True)}">'
        f'{escape(source["path"])}</a>'
        f'<span class="source-lines">（第 {escape(source["lines"])} 行）</span>'
        for source in sources
    )


def render_facts(facts):
    items = []
    for fact in facts:
        kind = KIND_LABELS.get(fact["kind"], fact["kind"])
        status = fact["status"]
        status_label = FACT_STATUS_LABELS[status]
        items.append(
            f'<li class="evidence-item" id="{escape(fact["id"], quote=True)}">'
            f'<p><span class="status-label" data-status="{escape(status, quote=True)}">'
            f'{escape(kind)} · {escape(status_label)}</span> '
            f'{escape(fact["statement"])}</p>'
            f'<p class="source-line"><span class="source-label">来源与仓库链接：</span>'
            f'{render_source_links(fact["source"])}</p></li>'
        )
    return "".join(items)


def render_token_jump_links(tokens):
    return "".join(
        f'<li><a href="#tokens-{key}">{escape(label)}</a></li>'
        for label, key in TOKEN_GROUPS
        if tokens.get(key)
    )


def render_token_jump_navigation(tokens):
    links = render_token_jump_links(tokens)
    if not links:
        return ""
    return (
        '<div class="token-jump-nav"><p>快速跳转：</p>'
        f'<ul class="nav-list">{links}</ul></div>'
    )


def render_token_groups(tokens):
    groups = []
    for label, key in TOKEN_GROUPS:
        if not tokens.get(key):
            continue
        rows = "".join(
            f'<tr data-token-row data-group-key="{key}" '
            f'data-search="{escape(" ".join((label, token["name"], token["value"], token["role"])), quote=True)}">'
            f'<th scope="row"><code>{escape(token["name"])}</code></th>'
            f'<td><code>{escape(token["value"])}</code></td>'
            f'<td>{escape(token["role"])}</td>'
            "</tr>"
            for token in tokens[key]
        )
        groups.append(
            f'<details class="token-group" data-token-group data-group-key="{key}" '
            f'data-label="{escape(label, quote=True)}" open aria-labelledby="tokens-{key}">'
            f'<summary><h3 id="tokens-{key}">{label}</h3></summary>'
            '<div class="table-scroll"><table>'
            '<thead><tr><th scope="col">Token</th><th scope="col">合成候选值</th>'
            '<th scope="col">语义角色</th></tr></thead>'
            f'<tbody>{rows}</tbody></table></div></details>'
        )
    return "".join(groups)


def render_token_state(tokens):
    has_tokens = any(tokens.get(key) for _, key in TOKEN_GROUPS)
    state = "ready" if has_tokens else "empty"
    hidden = " hidden" if has_tokens else ""
    recovery_hidden = " hidden" if has_tokens else ""
    message = ""
    if not has_tokens:
        message = "暂无可显示的视觉 token。可继续阅读品牌文案基线，或打开上方“本地内容数据”检查后重新加载本页。"
    return (
        f'<div class="token-state" data-token-state data-state="{state}"{hidden}>'
        f'<p data-token-state-message role="status" aria-live="polite">{message}</p>'
        '<div class="token-state-actions">'
        '<button type="button" data-token-retry hidden>重试</button>'
        f'<a href="#brand-title" data-empty-recovery{recovery_hidden}>继续阅读品牌文案基线</a>'
        '</div></div>'
    )


def render_observations(observations):
    return "".join(
        f'<article class="boundary-item" id="{escape(item["id"], quote=True)}">'
        f'<h3>{escape(item["id"])} · {escape(KIND_LABELS.get(item["kind"], item["kind"]))}</h3>'
        f'<p>{escape(item["statement"])}</p>'
        f'<p><strong>证据边界：</strong>{escape(item["scope"])}</p>'
        f'<p class="source-line"><span class="source-label">来源：</span>'
        f'{render_source_links(item["source"])}</p></article>'
        for item in observations
    )


def render_unknowns(unknowns):
    return "".join(
        f'<li id="{escape(item["id"], quote=True)}"><p>{escape(item["question"])}</p>'
        f'<p><strong>关闭所需：</strong>{escape(item["resolution_needed"])}</p></li>'
        for item in unknowns
    )


def render_assumptions(assumptions):
    return "".join(
        f'<li id="{escape(item["id"], quote=True)}">{escape(item["statement"])}</li>'
        for item in assumptions
    )


def collect_sources(data):
    records = [
        data["topic"],
        data["visual_tokens"],
        data["brand_baseline"],
        *data["facts"],
        *data["observations"],
        *data["unknowns"],
        *data["limitations"],
        *data["unverified_assumptions"],
    ]
    sources = {}
    for record in records:
        for source in record["source"]:
            entry = sources.setdefault(source["path"], [])
            if source["lines"] not in entry:
                entry.append(source["lines"])
    return sources


def render_sources(sources):
    items = []
    for path, lines in sources.items():
        href = f'../../../{escape(path, quote=True)}'
        items.append(
            f'<li><a class="source-link" href="{href}">{escape(path)}</a>'
            f'<span class="source-lines">（引用行：{escape("、".join(lines))}）</span></li>'
        )
    return "".join(items)


def render_page(data):
    topic = data["topic"]
    title = topic["title"]
    document_title = f"{title} · Specry Spike 15"
    token_status = data["visual_tokens"]
    token_group_count = sum(bool(token_status.get(key)) for _, key in TOKEN_GROUPS)
    if token_group_count:
        no_script_note = "全部 token 默认展开，核心内容不需要脚本。筛选的“无匹配”提示和“运行错误”后的“重试”需要 JavaScript；若本地数据为空，页面会直接显示“空数据”说明和品牌基线链接。可逐组收起或展开、使用以下链接跳转，或打开“本地内容数据”；若显示异常，可重新加载本页。"
    else:
        no_script_note = "当前没有可显示的 token；空数据说明和其余核心内容不需要脚本。可打开“本地内容数据”检查，更新后重新加载本页；品牌文案与事实来源仍可直接阅读。"
    brand = data["brand_baseline"]
    sources = collect_sources(data)

    return f"""<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="description" content="Specry Spike 15 的可替换视觉 token 与品牌基线探索，附仓库来源和证据边界。">
  <title>{escape(document_title)}</title>
  <link rel="stylesheet" href="assets/css/tokens.css">
  <link rel="stylesheet" href="assets/css/site.css">
</head>
<body>
<a class="skip-link" href="#main-content">跳到主要内容</a>
{render_navigation()}
<main id="main-content" class="shell" tabindex="-1">
  <section class="hero" aria-labelledby="page-title">
    <p class="eyebrow">{escape(topic["phase"])} · 可替换探索原型</p>
    <h1 id="page-title">{escape(title)}</h1>
    <p class="lede">用语义角色组织本地视觉候选，让 Specry 研究内容可追溯、探索边界可见。</p>
    <p class="status-banner"><strong>状态：</strong>合成、探索性、未获品牌批准；本页不是 Specry 官方设计系统或生产架构。</p>
  </section>

  <section class="content-section" aria-labelledby="facts-title">
    <p class="section-kicker">Repository evidence</p>
    <h2 id="facts-title">仓库事实与契约要求</h2>
    <p>目标与 MUST 要求是待实现或待验证的契约，不代表已经通过体验验收。</p>
    <ol class="evidence-list">{render_facts(data["facts"])}</ol>
  </section>

  <section class="content-section" aria-labelledby="tokens-title">
    <p class="section-kicker">Synthetic token candidates</p>
    <h2 id="tokens-title">探索性视觉 token</h2>
    <p>{escape(token_status["description"])}</p>
    <p class="source-line"><span class="source-label">角色来源：</span>{render_source_links(token_status["source"])}</p>
    {render_token_jump_navigation(token_status)}
    <form class="token-controls" data-token-controls hidden aria-label="Token 筛选与分组显示控制">
      <div class="token-control-buttons">
        <button type="button" data-expand-all>全部展开</button>
        <button type="button" data-collapse-all>全部收起</button>
      </div>
      <div class="token-filter">
        <label for="token-filter">筛选 token</label>
        <input id="token-filter" type="search" data-token-filter autocomplete="off">
        <label for="token-group-filter">Token 分组</label>
        <select id="token-group-filter" data-token-group-filter>
          <option value="">全部分组</option>{"".join(f'<option value="{key}">{escape(label)}</option>' for label, key in TOKEN_GROUPS if token_status.get(key))}
        </select>
        <button type="button" data-clear-filter disabled>清除筛选</button>
      </div>
      <output data-token-status role="status" aria-live="polite">{token_group_count} 组全部展开。</output>
    </form>
    <noscript>
      <p class="no-script-note"><strong>无 JavaScript：</strong>{no_script_note}</p>
      <div class="no-script-fallback">
        <p>无需脚本可直达：</p>
        <ul class="nav-list">
          <li><a href="#facts-title">阅读仓库事实</a></li>
          <li><a href="#brand-title">阅读品牌文案基线</a></li>
          <li><a href="#sources">查看事实来源</a></li>
          <li><a href="assets/data/01-视觉-token-和品牌基线.json">打开本地内容数据</a></li>
        </ul>
      </div>
    </noscript>
    {render_token_state(token_status)}
    {render_token_groups(token_status)}
  </section>

  <section class="content-section" aria-labelledby="brand-title">
    <p class="section-kicker">Brand baseline</p>
    <h2 id="brand-title">{escape(brand["name"])} 品牌文案基线</h2>
    <p class="status-label">探索性 · 未批准</p>
    <ul>{"".join(f"<li>{escape(principle)}</li>" for principle in brand["principles"])}</ul>
    <p class="source-line"><span class="source-label">来源：</span>{render_source_links(brand["source"])}</p>
  </section>

  <section class="content-section" id="observations" aria-labelledby="observations-title">
    <p class="section-kicker">Observed locally</p>
    <h2 id="observations-title">本地观察</h2>
    <p>本页共享导航、语义主区和 token 引用可由本地静态文件检查；以下条目保留任务 1.1 的观察范围。</p>
    {render_observations(data["observations"])}
  </section>

  <section class="content-section" aria-labelledby="unknowns-title">
    <p class="section-kicker">Open questions</p>
    <h2 id="unknowns-title">Unknown / 未决问题</h2>
    <ul class="boundary-list">{render_unknowns(data["unknowns"])}</ul>
  </section>

  <section class="content-section" id="limitations" aria-labelledby="limitations-title">
    <p class="section-kicker">Limits of this prototype</p>
    <h2 id="limitations-title">限制</h2>
    <ul class="boundary-list">
      <li>静态结构检查不能证明浏览器渲染、对比度、响应式布局或屏幕阅读器体验；这些项目需要后续独立实测。</li>
      <li>来源链接按仓库工作树相对路径生成；GitHub Pages 发布产物中的来源可追溯方式尚未验证。</li>
      <li>token 数值仅用于本地合成原型，不构成品牌、交互或生产架构决定。</li>
    </ul>
  </section>

  <section class="content-section" id="assumptions" aria-labelledby="assumptions-title">
    <p class="section-kicker">Not yet verified</p>
    <h2 id="assumptions-title">未验证假设</h2>
    <ul class="boundary-list">{render_assumptions(data["unverified_assumptions"])}</ul>
  </section>

  <section class="content-section" id="sources" aria-labelledby="sources-title">
    <p class="section-kicker">Traceable sources</p>
    <h2 id="sources-title">可见来源链接</h2>
    <p>以下链接指向本仓库材料；显示的行号用于人工回溯，不表示外部发布页面已经可用。</p>
    <ul class="source-list">{render_sources(sources)}</ul>
  </section>
</main>
<footer class="shell site-footer">
  <p>Specry Spike 15 · Phase-0 可替换研究原型 · 无外部运行时依赖</p>
</footer>
<script src="assets/js/brand-interactions.js" defer></script>
</body>
</html>
"""


def render_tokens_css(data):
    tokens = data["visual_tokens"]
    lines = [
        ":root {",
        "  color-scheme: light;",
    ]
    for token in tokens["color"]:
        lines.append(f'  --color-{token["name"]}: {token["value"]};')
    for group in ("typography", "space_and_shape", "motion"):
        for token in tokens[group]:
            lines.append(f'  --{token["name"]}: {token["value"]};')
    lines.append("}")
    return "\n".join(lines) + "\n"


def main():
    data = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    PAGE_PATH.write_text(render_page(data), encoding="utf-8")
    TOKENS_PATH.write_text(render_tokens_css(data), encoding="utf-8")


if __name__ == "__main__":
    main()
