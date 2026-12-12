# MkDocs + Material 快速上手

> 本仓库已经配置完成：克隆仓库后执行 `uv sync`，从第 4 步开始即可。
> 下面的完整步骤适用于从一个全新项目开始搭建文档站。

## 1. 安装

在项目根目录执行：

```bash
uv add --dev mkdocs-material
```

`mkdocs-material` 会自动带上 `mkdocs` 本体。加 `--dev` 表示只用于写文档，不会打进 SDK 发布包。

## 2. 建文档目录和首页

项目根目录下创建 `docs/` 文件夹，里面新建 `index.md`：

```markdown
# 我的项目文档

欢迎！这里是文档首页。

## 快速开始

...写上你最想让读者看的内容...
```

MkDocs 默认把 `docs/` 当作文档目录，`index.md` 就是首页。

## 3. 建配置文件

项目根目录新建 `mkdocs.yml`：

```yaml
site_name: 我的项目文档

theme:
  name: material

nav:
  - 首页: index.md
```

- `site_name`：网站标题
- `theme.name`：指定使用 Material 主题
- `nav`：左侧导航，路径都相对于 `docs/`

## 4. 本地预览

```bash
uv run mkdocs serve
```

浏览器打开 <http://127.0.0.1:8000>。修改任何 `.md` 文件后页面会自动刷新；停止按 `Ctrl+C`。

## 5. 添加新页面

1. 在 `docs/` 下新建文件，例如 `docs/guide.md`
2. 在 `mkdocs.yml` 的 `nav` 中登记：

```yaml
nav:
  - 首页: index.md
  - 使用指南: guide.md
```

保存后预览页面会自动更新。

## 6. 生成静态网站

```bash
uv run mkdocs build
```

生成的 HTML 在 `site/` 目录中，用于部署。平时写文档只用 `serve` 预览即可；`site/` 不要提交到 git。

## 日常只需要记三件事

| 想做什么 | 操作 |
| --- | --- |
| 写文档 | 在 `docs/` 下新增 `.md`，并登记到 `nav` |
| 看效果 | `uv run mkdocs serve` |
| 发布 | `uv run mkdocs build` |

最终目录结构：

```
项目/
├── mkdocs.yml
├── docs/
│   ├── index.md
│   └── guide.md
└── ...
```
