# 视觉 token 和品牌基线：任务 1.5 响应式检查

本记录只覆盖可替换 Spike 的任务 1.5。断点、间距和动效数值都是本地原型选择，不是已批准的 Specry 设计系统或生产架构。

## Source

- 响应式与可读性契约：[`openspec/changes/spike-15-project-site/specs/project-site/spec.md:27-34`](../../../../openspec/changes/spike-15-project-site/specs/project-site/spec.md)。
- 本地样式：[`spikes/spike-15-project-site/site/assets/css/site.css`](../../../../spikes/spike-15-project-site/site/assets/css/site.css)。
- 静态断言：[`spikes/spike-15-project-site/tests/test_brand_baseline_responsive.py`](../../../../spikes/spike-15-project-site/tests/test_brand_baseline_responsive.py)。
- 浏览器测量：[`spikes/spike-15-project-site/tests/browser_responsive_harness.html`](../../../../spikes/spike-15-project-site/tests/browser_responsive_harness.html)。

## 观察结果

验证环境为本地 `python -m http.server` 与 Chromium 158.0.8127.0 Headless；页面和 iframe 均从 `127.0.0.1` 加载，没有外部运行时请求。最终测量保留浏览器原生滚动条。

### 修改前基线

- 在强制 `prefers-reduced-motion: reduce` 的首次有效测量中，320 × 800 视口的 `documentScrollWidth` 和 `bodyScrollWidth` 均为 680，而 `clientWidth` 为 320，存在页面级横向溢出。
- 同一基线中，1440 × 900 的三个宽度均为 1440；两个视口的 `--duration-normal` 都仍为 160ms，尚未响应减少动态效果偏好。

### 修改后双 viewport 检查清单

- [x] **窄屏 viewport：320 × 800 CSS px**。默认动效与强制减少动态效果两轮均为 `clientWidth=305`、`documentScrollWidth=305`、`bodyScrollWidth=305`；窄屏媒体查询命中，主标题和来源链接有可见布局，页面无横向溢出。
- [x] **宽屏 viewport：1440 × 900 CSS px**。默认动效与强制减少动态效果两轮均为 `clientWidth=1425`、`documentScrollWidth=1425`、`bodyScrollWidth=1425`；宽屏媒体查询命中，主标题和来源链接有可见布局，页面无横向溢出。
- [x] **减少动态效果**。默认偏好下 `--duration-normal=160ms` 且 `scroll-behavior=smooth`；强制 `reduce` 下变为 `0ms` 与 `auto`。静态断言另检查动画和过渡时长在 `reduce` 媒体查询中被覆盖为 `0ms`。
- [x] **局部表格滚动**。两个视口中的 `.table-scroll` 均为 `overflow-x: auto`；表格内容需要时可在局部容器滚动，不扩展页面级滚动宽度。
- [x] **既有交互回归**。`browser_interaction_harness.html` 的增强交互 13 项和无 JavaScript 7 项检查均为 `PASS`，两组 output 均为 `data-status="pass"`。

每个 viewport 在两种动效偏好下都执行 10 项检查，四轮汇总均为 `PASS：320 × 800、1440 × 900`。另外查看了 320 × 800 与 1440 × 900 的首屏截图；当前环境的截图出现中文方框字形，因此这些截图不作为中文可读性或视觉品质通过证据。

## 复现命令

在仓库根目录启动本地服务：

```sh
python -m http.server 8765 --bind 127.0.0.1 --directory spikes/spike-15-project-site
```

运行标准库测试：

```sh
python -m unittest discover -s spikes/spike-15-project-site/tests -v
```

本次实际结果为 `Ran 16 tests`，最终状态 `OK`；其中 JavaScript 子套件由 Python 测试调用并断言 `pass 7`、`fail 0`。

分别在另一个终端执行默认动效和减少动态效果检查；输出中的 `summary`、`narrow-result`、`wide-result` 应均为 `data-status="pass"`：

```sh
chromium --headless=new --no-sandbox --disable-gpu --disable-dev-shm-usage --window-size=1600,1000 --virtual-time-budget=3000 --dump-dom http://127.0.0.1:8765/tests/browser_responsive_harness.html
chromium --headless=new --no-sandbox --disable-gpu --disable-dev-shm-usage --window-size=1600,1000 --force-prefers-reduced-motion --virtual-time-budget=3000 --dump-dom http://127.0.0.1:8765/tests/browser_responsive_harness.html
```

既有交互回归命令：

```sh
chromium --headless=new --no-sandbox --disable-gpu --disable-dev-shm-usage --window-size=1280,900 --virtual-time-budget=3000 --dump-dom http://127.0.0.1:8765/tests/browser_interaction_harness.html
```

## 限制

- 实测只覆盖 Chromium、两个固定 viewport 和当前合成页面；未覆盖 Firefox、WebKit、真实移动设备、中间断点、浏览器缩放、文字放大或后续内容变化。
- `scrollWidth <= clientWidth` 只证明本次页面没有页面级横向溢出，不证明每个表格无需局部横向滚动，也不证明排版精致或内容易读。
- Headless 截图中的中文方框字形使本环境无法验收中文字体回退和实际可读性；未把 `getClientRects()` 的可见布局检查当作字形渲染检查。
- 未做屏幕阅读器、键盘、对比度或真人视觉评估；这些不属于任务 1.5 的已通过结论。
- `--dump-dom` 命令本身不会因 harness 的 `data-status="fail"` 自动返回非零状态，复现时需检查输出状态与各项 JSON 结果。

## 未验证假设

- 假设 47.99rem 与 64rem 适合作为当前原型的窄屏和宽屏边界；它们尚未经过更多页面、真实内容密度或用户设备分布验证。
- 假设本地系统字体栈在目标用户环境能提供完整中英文字形；当前 Headless 环境未能验证这一点。
- 假设当前全局减少动态效果规则足以覆盖本原型；未来新增动画、过渡或滚动行为时仍需重新实测。
