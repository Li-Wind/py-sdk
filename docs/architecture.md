# 架构总览

> 本页是骨架，随实现推进持续更新。状态说明：✅ 已实现 / 🚧 实现中 / 📋 规划中（目录已预留）。

## 包布局

源码位于 `src/pysdk/`，测试位于 `tests/`，目录结构与包结构一一对应。

| 模块 | 职责 | 状态 |
| --- | --- | --- |
| `pysdk.utils.datetime` | 基于 pendulum 的日期时间工具，如 `DatetimeHelper` | ✅ 已有实现和单元测试 |
| `pysdk.utils.typing` | 类型提示速查与约定（笔记型模块） | ✅ 已有内容 |
| `pysdk.adapters` | 外部系统适配层 | 📋 |
| `pysdk.auth` | 认证与凭据管理 | 📋 |
| `pysdk.cache` | 缓存抽象与实现 | 📋 |
| `pysdk.cli` | 命令行入口与子命令 | 📋 |
| `pysdk.core` | 核心公共逻辑 | 📋 |
| `pysdk.http` | HTTP 客户端；`http.streaming` 放流式响应处理 | 📋 |
| `pysdk.models` | 数据模型 | 📋 |
| `pysdk.observability` | 日志、指标、追踪 | 📋 |
| `pysdk.storage` | 存储抽象 | 📋 |
| `pysdk.testing` | 测试辅助工具 | 📋 |
| `pysdk.tools` | 面向使用者的工具函数 | 📋 |

“规划中”模块的职责是按模块名给出的初步定位，实际实现时可在对应设计文档中修正。

## 分层约定

待补充：模块间依赖方向、错误处理策略、配置与依赖注入方式、公共 API 的稳定性约定。

## 测试与质量

- 单元测试位于 `tests/unit/`，目录结构与 `src/pysdk/` 对应。
- 运行测试：`uv run pytest`。
- 文档站点构建检查：`uv run mkdocs build --strict`。
