# ADR-0003: 使用 GitHub Actions 发布文档

- **状态**：已采纳
- **日期**：2026-12-13
- **相关文档**：[ADR-0001 使用 MkDocs + Material 管理项目文档](0001-use-mkdocs-material.md)、[ADR-0002 将 py-sdk 仓库从私有转为公开](0002-make-repository-public.md)

## 背景

此前发布文档需要在本地依次执行 `mkdocs build --strict` 和 `mkdocs gh-deploy --force`，依赖人工记得每一步，构建结果也受本地环境（Python、依赖版本、工作区未提交内容）影响。仓库公开后，GitHub Actions 对公开仓库免费。

## 决策

使用 GitHub Actions 自动发布文档：

- 推送 `docs/**`、`mkdocs.yml`、`pyproject.toml`、`uv.lock` 或 workflow 本身到 `dev` 分支时，自动触发 `.github/workflows/docs.yml`。
- 流水线从 `uv.lock` 安装依赖，执行 `mkdocs build --strict`，再通过 `mkdocs gh-deploy --force` 发布到 `gh-pages` 分支；GitHub Pages 设置保持不变。
- 保留手动执行两条命令的方式，作为 Actions 不可用时的兜底。
- 先观察一段时间；稳定后合并到 `main` 时，把触发分支和 `edit_uri` 一起切换到 `main`。
