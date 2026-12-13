# 开发日志

记录实现过程中的关键进展、踩坑和决策线索。按日期倒序排列，最新在最上面。

## 2026-12-13

- 新建 Claude Marketplace [claude-marketplace](https://github.com/Li-Wind/claude-marketplace) 用于辅助开发。
- 整理并提交了 [Python Software Development Kit Documentation](https://li-wind.github.io/py-sdk/)。
- 新增 [ADR-0003：使用 GitHub Actions 发布文档](adr/0003-deploy-docs-with-github-actions.md)，推送文档变更到 `dev` 后自动构建发布，先观察一段时间。

手动发布命令保留为兜底：

```bash
uv run mkdocs build --strict
uv run mkdocs gh-deploy --force
```

## 2026-12-12

- 新增 [ADR-0002：将 py-sdk 仓库从私有转为公开](adr/0002-make-repository-public.md)。
- 新增 [ADR-0001：使用 MkDocs + Material 管理项目文档](adr/0001-use-mkdocs-material.md)。
