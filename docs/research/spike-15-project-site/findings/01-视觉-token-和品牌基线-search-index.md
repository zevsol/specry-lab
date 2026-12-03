# 任务 1.12：本地搜索与组合筛选索引

## 范围与来源

本记录只覆盖“视觉 token 和品牌基线”的本地 token 索引，不是跨研究搜索，也不是 Specry 生产搜索架构。契约要求目录使用本地数据按关键词或主题筛选，见 [`spec.md:18-25`](../../../../openspec/changes/spike-15-project-site/specs/project-site/spec.md)；实现继续使用可替换 Phase-0 原型和确定性合成数据，见 [`proposal.md:24-26`](../../../../openspec/changes/spike-15-project-site/proposal.md) 与 [`design.md:19-24`](../../../../openspec/changes/spike-15-project-site/design.md)。

[`render_site.py`](../../../../spikes/spike-15-project-site/render_site.py) 为每条 token 输出分组键和检索文本，并生成带可访问标签的分组选择框。[`brand-interactions.js`](../../../../spikes/spike-15-project-site/site/assets/js/brand-interactions.js) 在初始化时从现有 DOM 行建立本地索引；关键词与分组采用 AND 组合，状态区域分别显示命中或无匹配，清除按钮同时重置两个条件。筛选逻辑没有 `fetch`、远程脚本或外部运行时依赖。

## 观察结果

以下均为本次实际执行的本地结果：

1. Python 静态测试确认生成页面含 20 条索引行、4 个分组键及对应选项；每条索引行都有非空 `data-search`。生成页面与当前渲染器一致。
2. Node 子套件实际运行 **14 项，14 项通过**。组合条件用例分别断言：命中时只保留匹配行和分组；关键词相同但分组不匹配时全部隐藏并显示恢复提示；清除后关键词与分组均为空、状态提示隐藏且全部行和分组恢复。
3. 从仓库根目录执行 `python -m unittest discover -s spikes/spike-15-project-site/tests -v`，实际运行 **37 项，37 项通过**，结果为 `OK`。
4. 通过仅绑定 `127.0.0.1` 随机端口的临时静态服务，在本机 Headless Chromium 中加载 [`browser_interaction_harness.html`](../../../../spikes/spike-15-project-site/tests/browser_interaction_harness.html) 并实际操作页面。增强交互 **23 项**、无脚本 **8 项**均为 `PASS`。其中真实主题数据的可观察结果为：
   - 分组“字体”加关键词“body”命中 **3 条**，状态文本同时显示两个条件；
   - 保持关键词并切换到“色彩”后无匹配，所有行和分组隐藏，提示提供清除路径；
   - 点击“清除筛选”后两个控件均复位，**20 条** token 和 **4 个分组**全部恢复。

复现生成和测试：

```sh
python spikes/spike-15-project-site/render_site.py
python -m unittest discover -s spikes/spike-15-project-site/tests -v
```

浏览器检查可从仓库根目录启动仅监听回环地址的服务，再打开测试交互页：

```sh
python -m http.server 8000 --bind 127.0.0.1 --directory spikes/spike-15-project-site
```

浏览器地址为 `http://127.0.0.1:8000/tests/browser_interaction_harness.html`。本次临时服务与浏览器配置均已清理，没有部署或访问公网服务。

## 限制

- 索引只包含当前主题的 20 条合成 token，不覆盖其他主题、跨研究全文或真实项目语料；结果不能推导出内容覆盖率或性能结论。
- 检索是初始化时的 DOM 快照和简单子串匹配；没有分词、排序、拼音、模糊匹配或动态内容同步。JSON 改动仍需重新生成页面才会进入静态索引。
- 浏览器观察仅来自本机 Chromium；未进行其他浏览器、屏幕阅读器、触屏或 GitHub Pages 部署后的实测。
- 测试证明本地筛选与恢复行为，不证明关键词是否符合真实读者预期，也不证明该交互应成为长期产品接口。

## 未验证假设

- 假设分组名、token 名、候选值和语义角色足以支持本主题的初步查找；仍需更多主题和读者任务验证。
- 假设关键词与分组的 AND 语义是本 Spike 中有用的组合方式；这不是已批准的全站筛选规则。
- 假设初始化快照适用于当前静态且已提交的内容；若未来支持运行时增删条目，索引更新策略仍未验证。
- 假设当前小规模实现无需额外索引数据结构；没有进行规模阶梯或性能测量，不作生产性能推断。
