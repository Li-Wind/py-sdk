# ADR-0001: 使用 MkDocs + Material 管理项目文档

- **状态**：已采纳
- **日期**：2026-12-12
- **相关文档**：[架构总览](../architecture.md)、[MkDocs + Material 快速上手](../guides/mkdocs-quickstart.md)

## 背景

项目需要一个记录实现过程和技术决策的地方。约束和诉求：

- 仓库是 GitHub 个人账号的私有仓库，免费计划不提供 Wiki 功能。
- 文档要跟代码一起版本化，能随 PR 评审、能追溯历史。
- 主要使用 Python 技术栈，不希望为文档额外维护 Node.js 工具链。
- 要能本地预览，最好将来仓库公开后可以直接发布静态站点。
- 上手成本要低，新同学能在一两次操作内开始写文档。

## 决策

采用 docs-as-code：文档以 Markdown 放在仓库 `docs/` 目录，使用 **MkDocs + Material for MkDocs** 构建站点。

- `mkdocs-material` 加入开发依赖组（`[dependency-groups].dev`）。
- 站点配置为根目录的 `mkdocs.yml`，导航在 `nav` 中维护。
- 本地预览：`uv run mkdocs serve`；构建检查：`uv run mkdocs build --strict`。
- 重要技术决策用 ADR 记录（`docs/adr/`），日常进展记录在 `docs/dev-log.md`。
- 构建产物 `site/` 不提交到仓库。

## 备选方案

### GitHub Wiki

- 优点：GitHub 原生，网页端即可编辑。
- 缺点：免费个人账号的私有仓库没有此功能；内容独立于代码仓库，无法随代码一起评审和回滚。

### 纯 Markdown，不引入站点生成器

- 优点：零依赖，GitHub 网页可直接渲染。
- 缺点：没有统一的导航、站内搜索、主题和静态站点输出；文档一多就难以浏览。

### Sphinx + Furo

- 优点：Python 生态的标准方案，`autodoc` 自动生成 API 文档能力强。
- 缺点：配置和主题定制更复杂，传统以 reStructuredText 为主；当前以叙述型文档为主，收益不足。

### Docusaurus / VitePress / Astro Starlight

- 优点：功能丰富，版本化、多语言、博客等生态成熟。
- 缺点：需要 Node.js 工具链；对本项目当前的文档规模来说过重。

### GitBook / Mintlify 等 SaaS

- 优点：托管、协作体验好。
- 缺点：内容与代码分离，私有性和套餐限制需要额外考虑；个人项目没有必要。

## 后果

- **正面**：文档与代码同仓库、同分支演进；免费且无需额外服务；Markdown 内容与主题解耦，迁移成本低；本地预览简单，新同学上手快。
- **负面/代价**：Material for MkDocs 将于 2027-05-05 停止维护（此前仍有严重问题和安全修复），后续需要关注同团队的继任者 Zensical 或更换主题；私有仓库在免费计划下不能发布 GitHub Pages，文档暂时只能在本地预览或在仓库内阅读。
- **后续行动**：需要 API 参考时评估 `mkdocstrings`；2027 年前评估迁移到 Zensical 或其他 MkDocs 主题；仓库公开后可考虑用 GitHub Pages 发布 `site/`。
