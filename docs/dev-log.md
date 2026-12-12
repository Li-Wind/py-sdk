# 开发日志

记录实现过程中的关键进展、踩坑和决策线索。按日期倒序排列，最新在最上面。

## 2026-12-12

- 建立 docs-as-code 文档体系：新增 `docs/index.md`、`docs/architecture.md`、`docs/dev-log.md` 和 ADR 目录。
- 引入 `mkdocs-material` 作为开发依赖，新增 `mkdocs.yml`，本地预览命令为 `uv run mkdocs serve`。
- 约定 ADR 编号规则与模板，新增 [ADR-0001](adr/0001-use-mkdocs-material.md)，正式记录文档工具选型（MkDocs + Material）。
- 新增 [ADR-0002](adr/0002-make-repository-public.md)：决定将仓库从私有转为公开，以便在免费计划下启用 GitHub Pages 发布文档；公开前需完成密钥与敏感信息的检查。
- 下一步：执行仓库公开前的检查并调整可见性，随后发布文档站点；继续完善 `utils` 模块及其测试，并按模块补充设计文档。
