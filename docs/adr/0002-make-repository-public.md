# ADR-0002: 将 py-sdk 仓库从私有转为公开

- **状态**：已采纳
- **日期**：2026-12-12
- **相关文档**：[ADR-0001 使用 MkDocs + Material 管理项目文档](0001-use-mkdocs-material.md)

## 背景

仓库目前是私有仓库，免费计划下无法启用 GitHub Pages 发布文档；项目本身没有保密需求，定位就是一个公开的 Python SDK。

## 决策

将仓库从私有调整为公开，用 GitHub Pages 发布文档，公开前完成一次密钥和敏感信息检查。
