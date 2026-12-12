# py-sdk 文档

py-sdk 是一个 Python SDK 项目。本目录采用 **docs-as-code** 方式维护：文档与代码放在同一个仓库、同一条分支上，随代码一起提交和评审。

## 文档导航

| 文档 | 内容 |
| --- | --- |
| [架构总览](architecture.md) | 包的模块划分、目录结构与实现状态 |
| [开发日志](dev-log.md) | 按日期记录实现进展、遇到的问题和下一步计划 |
| [决策记录（ADR）](adr/index.md) | 重要技术选型的背景、备选方案和取舍理由 |
| [MkDocs + Material 快速上手](guides/mkdocs-quickstart.md) | 从零搭建文档站的最简步骤 |

## 写作约定

- 新增文档放在 `docs/` 下，并在 `mkdocs.yml` 的 `nav` 中登记，保证侧边栏能导航到。
- 重要的技术选型记录一篇 ADR，模板见 [`adr/template.md`](adr/template.md)。
- 日常实现进展追加到[开发日志](dev-log.md)，重点记录“为什么”和踩过的坑，不要写成提交日志的复读机。
- 文档里引用源码时，使用仓库相对路径（如 `src/pysdk/utils/datetime/datetime_helper.py`），方便在 GitHub 上直接跳转。

## 本地预览

```bash
uv sync                          # 安装依赖（含 dev 依赖）
uv run mkdocs serve              # 本地预览：http://127.0.0.1:8000
uv run mkdocs build --strict     # 构建静态站点到 site/（已在 .gitignore 中）
```

!!! note "为什么不用 GitHub Wiki"
    GitHub 免费个人账号的私有仓库不提供 Wiki 功能。把文档放在 `docs/` 下不依赖任何付费功能，GitHub 网页可以直接渲染 Markdown、支持仓库内搜索；将来仓库公开后，这个 MkDocs 站点也可以直接发布到 GitHub Pages。
