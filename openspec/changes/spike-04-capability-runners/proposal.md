# 提案：Headless 能力与多入口 Runner Spike

## Why

Specry 的能力是否应与 CLI、MCP 或 HTTP 等交互形式解耦仍是开放问题。通过一个纯本地能力和两个轻量入口，可以检验入口能否复用同一逻辑及错误语义。

## What Changes

- 在 `spikes/spike-04-capability-runners/` 实现一个小型 headless 能力包、CLI 和本地 HTTP 适配器。
- 为核心逻辑和两个入口提供可运行的单元测试。
- 在 `docs/research/spike-04-capability-runners/` 记录适配器差异及 MCP 边界。

## Capabilities

### New Capabilities

- `headless-capability-runner-spike`：让同一个纯函数能力通过多个本地入口调用，并保持一致结果与错误。

### Modified Capabilities

无。

## Impact

- 所有可执行原型和测试仅在本 Spike 目录。
- HTTP 仅绑定本地回环地址，不访问外部网络或服务。
- 不实现完整 MCP 协议，也不把一个原型推广为最终插件架构。
