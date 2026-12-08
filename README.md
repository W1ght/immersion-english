# 英语沉浸学习指南

一份中文写成的英语沉浸式学习指南，以 Refold 方法为理论基础。

**在线阅读：<https://w1ght.github.io/immersion-english/>**

## 目录结构

| 路径 | 内容 |
| --- | --- |
| `content/*.md` | 正文，每个文件是一章，构建后拼成一个单页。文件名决定顺序，开头的 `title / icon / description` 决定章节标题、图标和简介 |
| `pages/*.md` | 单页之外的独立页面，构建成 `site/<名字>/`，在 `build.py` 的 `SUBPAGES` 里登记。`pages/yomitan.md` 由 `tools/sync_yomitan.py` 从 [yomitan-guide](https://github.com/W1ght/yomitan-guide) 同步，别直接改 |
| `theme/` | 网站模板（`base.html`）、样式（`style.css`）、脚本（`app.js`）和配色（`palette.css`） |
| `build.py` | 把 `content/` 构建成单页网站 `site/index.html`（侧边栏目录 + 搜索），并为旧的分章节地址生成跳转页 |
| `tools/gen_palette.py` | 用种子色生成 Material 3 配色 |
| `tools/sync_yomitan.py` | 把 yomitan-guide 的 README 同步成 `pages/yomitan.md` |

推送到 `main` 后，GitHub Actions 会自动构建并发布到 GitHub Pages。

## 本地预览

```bash
pip install markdown-it-py
python build.py --serve     # 打开 http://127.0.0.1:8000
```

## 换主题色

```bash
pip install materialyoucolor
python tools/gen_palette.py "#3F7A5A" "#8A7A3A"   # 主色种子、强调卡片种子
```

## 写作约定

- 每章用 `##` 作为小节标题，`###` 作为子标题，它们会出现在侧边栏和搜索结果里
- 链接到其他小节，直接写 `[文字](#小节标题锚点)` 即可；找不到锚点会构建失败
- 可用图标见 `build.py` 里的 `ICONS`
