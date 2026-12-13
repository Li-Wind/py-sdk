# ADR-0001: 使用 MkDocs + Material 管理项目文档

- **状态**：已采纳
- **日期**：2026-12-12
- **相关文档**：[Material for MkDocs 官方文档](https://squidfunk.github.io/mkdocs-material/)、[MkDocs 官方文档](https://www.mkdocs.org/)

## 背景

项目需要一个记录实现过程和决策的地方。希望文档跟代码放在一起、能版本化、能本地预览，同时不额外维护 Node.js 工具链。

## 决策

文档以 Markdown 放在仓库 `docs/` 目录，用 **MkDocs + Material for MkDocs** 生成站点，跟代码一起提交、一起评审。
