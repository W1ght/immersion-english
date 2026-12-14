"""把 content/*.md 构建成静态网站，输出到 site/。

用法:  pip install markdown-it-py
       python build.py            # 构建
       python build.py --serve    # 构建并在 http://127.0.0.1:8000 预览

       # 把 yomitan-guide 的 README 构建成独立网站（yomitan-guide 仓库的 Pages 工作流用）
       python build.py --guide path/to/README.md --out path/to/site
"""
from __future__ import annotations

import hashlib
import html
from urllib.parse import unquote
import json
import re
import shutil
import sys
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path

from markdown_it import MarkdownIt

ROOT = Path(__file__).resolve().parent
CONTENT = ROOT / "content"
PAGES = ROOT / "pages"
THEME = ROOT / "theme"
OUT = ROOT / "site"

SITE = {
    "name": "Immersion English",
    "title": "英语沉浸学习指南",
    "description": "一份中文写成的英语沉浸式学习指南，以 Refold 方法为理论基础。",
    "repo": "https://github.com/W1ght/immersion-english",
    "url": "https://w1ght.github.io/immersion-english/",
    "mark": "E",
    "footer": "以 Refold 方法为理论基础 · 参照《日语沉浸学习指南》结构改写",
}

# Yomitan 词典指南：覆盖日语、英语、韩语等多种语言，单独成站，和本站互相链接
GUIDE = {
    "name": "Yomitan Dictionaries",
    "title": "Yomitan 词典指南",
    "description": "常见 Yomitan 词典的来源、适用场景和推荐组合：日语、英语、韩语及其他语言。",
    "repo": "https://github.com/W1ght/yomitan-guide",
    "url": "https://w1ght.github.io/yomitan-guide/",
    "mark": "Y",
    "footer": "词典来源整理自 MarvNC、Shoui、Kuuuube、Wiktionary to Yomitan 和 FreeMdict",
}

# 单页之外的独立页面：pages/<slug>.md -> site/<slug>/index.html
SUBPAGES: dict[str, dict[str, str]] = {}

# 搬走的页面：旧地址 site/<slug>/ 跳到新网址（保留 #小节）
MOVED = {"yomitan": GUIDE["url"]}


# Material Symbols（Apache-2.0）的 SVG 路径，24x24
ICONS = {
    "home": "M10 20v-6h4v6h5v-8h3L12 3 2 12h3v8z",
    "school": "M5 13.18v4L12 21l7-3.82v-4L12 17l-7-3.82zM12 3L1 9l11 6 9-4.91V17h2V9L12 3z",
    "article": "M19 3H5c-1.1 0-2 .9-2 2v14c0 1.1.9 2 2 2h14c1.1 0 2-.9 2-2V5c0-1.1-.9-2-2-2zm-5 14H7v-2h7v2zm3-4H7v-2h10v2zm0-4H7V7h10v2z",
    "build": "M22.7 19l-9.1-9.1c.9-2.3.4-5-1.5-6.9-2-2-5-2.4-7.4-1.3L9 6 6 9 1.6 4.7C.4 7.1.9 10.1 2.9 12.1c1.9 1.9 4.6 2.4 6.9 1.5l9.1 9.1c.4.4 1 .4 1.4 0l2.3-2.3c.5-.4.5-1.1.1-1.4z",
    "translate": "M12.87 15.07l-2.54-2.51.03-.03c1.74-1.94 2.98-4.17 3.71-6.53H17V4h-7V2H8v2H1v1.99h11.17C11.5 7.92 10.44 9.75 9 11.35 8.07 10.32 7.3 9.19 6.69 8h-2c.73 1.63 1.73 3.17 2.98 4.56l-5.09 5.02L4 19l5-5 3.11 3.11.76-2.04zM18.5 10h-2L12 22h2l1.12-3h4.75L21 22h2l-4.5-12zm-2.62 7l1.62-4.33L19.12 17h-3.24z",
    "explore": "M12 10.9c-.61 0-1.1.49-1.1 1.1s.49 1.1 1.1 1.1c.61 0 1.1-.49 1.1-1.1s-.49-1.1-1.1-1.1zM12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm2.19 12.19L6 18l3.81-8.19L18 6l-3.81 8.19z",
    "movie": "M18 4l2 4h-3l-2-4h-2l2 4h-3l-2-4H8l2 4H7L5 4H4c-1.1 0-1.99.9-1.99 2L2 18c0 1.1.9 2 2 2h16c1.1 0 2-.9 2-2V4h-4z",
    "headphones": "M12 1c-4.97 0-9 4.03-9 9v7c0 1.66 1.34 3 3 3h3v-8H5v-2c0-3.87 3.13-7 7-7s7 3.13 7 7v2h-4v8h3c1.66 0 3-1.34 3-3v-7c0-4.97-4.03-9-9-9z",
    "book": "M18 2H6c-1.1 0-2 .9-2 2v16c0 1.1.9 2 2 2h12c1.1 0 2-.9 2-2V4c0-1.1-.9-2-2-2zM6 4h5v8l-2.5-1.5L6 12V4z",
    "mic": "M12 14c1.66 0 2.99-1.34 2.99-3L15 5c0-1.66-1.34-3-3-3S9 3.34 9 5v6c0 1.66 1.34 3 3 3zm5.3-3c0 3-2.54 5.1-5.3 5.1S6.7 14 6.7 11H5c0 3.41 2.72 6.23 6 6.72V21h2v-3.28c3.28-.48 6-3.3 6-6.72h-1.7z",
    "history": "M13 3c-4.97 0-9 4.03-9 9H1l3.89 3.89.07.14L9 12H6c0-3.87 3.13-7 7-7s7 3.13 7 7-3.13 7-7 7c-1.93 0-3.68-.79-4.94-2.06l-1.42 1.42C8.27 19.99 10.51 21 13 21c4.97 0 9-4.03 9-9s-4.03-9-9-9zm-1 5v5l4.28 2.54.72-1.21-3.5-2.08V8H12z",
    "search": "M15.5 14h-.79l-.28-.27C15.41 12.59 16 11.11 16 9.5 16 5.91 13.09 3 9.5 3S3 5.91 3 9.5 5.91 16 9.5 16c1.61 0 3.09-.59 4.23-1.57l.27.28v.79l5 4.99L20.49 19l-4.99-5zm-6 0C7.01 14 5 11.99 5 9.5S7.01 5 9.5 5 14 7.01 14 9.5 11.99 14 9.5 14z",
    "arrow_forward": "M12 4l-1.41 1.41L16.17 11H4v2h12.17l-5.58 5.59L12 20l8-8z",
    "arrow_back": "M20 11H7.83l5.59-5.59L12 4l-8 8 8 8 1.41-1.41L7.83 13H20v-2z",
    "north_east": "M9 5v2h6.59L4 18.59 5.41 20 17 8.41V15h2V5z",
    "contrast": "M20 15.31L23.31 12 20 8.69V4h-4.69L12 .69 8.69 4H4v4.69L.69 12 4 15.31V20h4.69L12 23.31 15.31 20H20v-4.69zM12 18V6c3.31 0 6 2.69 6 6s-2.69 6-6 6z",
    "light_mode": "M12 7c-2.76 0-5 2.24-5 5s2.24 5 5 5 5-2.24 5-5-2.24-5-5-5zM2 13h2c.55 0 1-.45 1-1s-.45-1-1-1H2c-.55 0-1 .45-1 1s.45 1 1 1zm18 0h2c.55 0 1-.45 1-1s-.45-1-1-1h-2c-.55 0-1 .45-1 1s.45 1 1 1zM11 2v2c0 .55.45 1 1 1s1-.45 1-1V2c0-.55-.45-1-1-1s-1 .45-1 1zm0 18v2c0 .55.45 1 1 1s1-.45 1-1v-2c0-.55-.45-1-1-1s-1 .45-1 1zM5.99 4.58c-.39-.39-1.03-.39-1.41 0-.39.39-.39 1.03 0 1.41l1.06 1.06c.39.39 1.03.39 1.41 0s.39-1.03 0-1.41L5.99 4.58zm12.37 12.37c-.39-.39-1.03-.39-1.41 0-.39.39-.39 1.03 0 1.41l1.06 1.06c.39.39 1.03.39 1.41 0 .39-.39.39-1.03 0-1.41l-1.06-1.06zm1.06-10.96c.39-.39.39-1.03 0-1.41-.39-.39-1.03-.39-1.41 0l-1.06 1.06c-.39.39-.39 1.03 0 1.41s1.03.39 1.41 0l1.06-1.06zM7.05 18.36c.39-.39.39-1.03 0-1.41-.39-.39-1.03-.39-1.41 0l-1.06 1.06c-.39.39-.39 1.03 0 1.41s1.03.39 1.41 0l1.06-1.06z",
    "dark_mode": "M12 3c-4.97 0-9 4.03-9 9s4.03 9 9 9 9-4.03 9-9c0-.46-.04-.92-.1-1.36-.98 1.37-2.58 2.26-4.4 2.26-2.98 0-5.4-2.42-5.4-5.4 0-1.81.89-3.42 2.26-4.4-.44-.06-.9-.1-1.36-.1z",
    "check": "M9 16.17L4.83 12l-1.42 1.41L9 19 21 7l-1.41-1.41z",
    "toc": "M3 9h14V7H3v2zm0 4h14v-2H3v2zm0 4h14v-2H3v2zm16 0h2v-2h-2v2zm0-10v2h2V7h-2zm0 6h2v-2h-2v2z",
    "close": "M19 6.41L17.59 5 12 10.59 6.41 5 5 6.41 10.59 12 5 17.59 6.41 19 12 13.41 17.59 19 19 17.59 13.41 12z",
    "github": "M12 .5C5.65.5.5 5.65.5 12c0 5.08 3.29 9.39 7.86 10.91.58.11.79-.25.79-.56v-2c-3.2.7-3.87-1.37-3.87-1.37-.52-1.33-1.28-1.69-1.28-1.69-1.04-.71.08-.7.08-.7 1.15.08 1.76 1.18 1.76 1.18 1.03 1.76 2.69 1.25 3.35.96.1-.75.4-1.25.73-1.54-2.55-.29-5.24-1.28-5.24-5.69 0-1.26.45-2.28 1.18-3.09-.12-.29-.51-1.46.11-3.05 0 0 .97-.31 3.17 1.18a11 11 0 0 1 5.77 0c2.2-1.49 3.17-1.18 3.17-1.18.63 1.59.23 2.76.11 3.05.74.81 1.18 1.83 1.18 3.09 0 4.42-2.69 5.39-5.25 5.68.41.36.78 1.06.78 2.14v3.17c0 .31.21.67.8.56A11.5 11.5 0 0 0 23.5 12C23.5 5.65 18.35.5 12 .5z",
}



ICONS["chevron_right"] = "M10 6L8.59 7.41 13.17 12l-4.58 4.59L10 18l6-6z"
ICONS["menu"] = "M3 18h18v-2H3v2zm0-5h18v-2H3v2zm0-7v2h18V6H3z"


def icon(name: str, cls: str = "icon") -> str:
    return f'<svg class="{cls}" viewBox="0 0 24 24" aria-hidden="true"><path d="{ICONS[name]}"/></svg>'


def slugify(text: str) -> str:
    """与 GitHub 一致的标题锚点规则（保留中文）。"""
    s = re.sub(r"[^\w\- ]", "", text.strip().lower())
    return s.replace(" ", "-")


@dataclass
class Heading:
    level: int
    text: str
    id: str


@dataclass
class Chapter:
    slug: str
    title: str
    icon: str
    description: str
    body_md: str
    id: str = ""
    html: str = ""
    headings: list[Heading] = field(default_factory=list)


def parse_front_matter(text: str) -> tuple[dict[str, str], str]:
    meta: dict[str, str] = {}
    if text.startswith("---"):
        _, fm, body = text.split("---", 2)
        for line in fm.strip().splitlines():
            key, _, value = line.partition(":")
            meta[key.strip()] = value.strip()
        return meta, body.lstrip()
    return meta, text


md = MarkdownIt("commonmark", {"html": True}).enable(["table", "strikethrough"])


class IdRegistry:
    """全页唯一的锚点 id。"""

    def __init__(self) -> None:
        self.seen: dict[str, int] = {}

    def take(self, base: str) -> str:
        n = self.seen.get(base, 0)
        self.seen[base] = n + 1
        return base if n == 0 else f"{base}-{n}"


def render(ch: Chapter, ids: IdRegistry) -> None:
    tokens = md.parse(ch.body_md)
    for i, tok in enumerate(tokens):
        if tok.type == "heading_open" and tok.tag in ("h2", "h3"):
            text = "".join(c.content for c in tokens[i + 1].children or [] if c.type in ("text", "code_inline"))
            hid = ids.take(slugify(text))
            tok.attrSet("id", hid)
            ch.headings.append(Heading(int(tok.tag[1]), text, hid))
    out = md.renderer.render(tokens, md.options, {})
    out = label_cells(out)
    out = out.replace("<table>", '<div class="table-wrap"><table>').replace("</table>", "</table></div>")
    # 裸链接只显示域名和路径，去掉 https://
    out = re.sub(r'<a href="(https?://([^"]+))">(?:https?://)?\2</a>', lambda m: f'<a href="{m[1]}">{m[2].rstrip("/")}</a>', out)
    out = re.sub(r'<a href="(https?://[^"]+)"', r'<a href="\1" target="_blank" rel="noopener"', out)
    out = re.sub(
        r'<(h[23]) id="([^"]+)">(.*?)</\1>',
        lambda m: f'<{m[1]} id="{m[2]}">{m[3]}<a class="anchor" href="#{m[2]}" aria-label="链接到此处">#</a></{m[1]}>',
        out,
    )
    ch.html = out


def label_cells(out: str) -> str:
    """给每个表格单元格加 data-label（对应列名），窄屏下表格按卡片显示时用。"""

    def table(m: re.Match) -> str:
        t = m[0]
        heads = [re.sub(r"<[^>]+>", "", h).strip() for h in re.findall(r"<th[^>]*>(.*?)</th>", t, re.S)]

        def row(r: re.Match) -> str:
            k = iter(range(len(heads) or 1))
            return re.sub(r"<td(?=[ >])", lambda _: f'<td data-label="{html.escape(heads[next(k)] if heads else "")}"', r[0])

        return re.sub(r"<tr>.*?</tr>", row, t, flags=re.S)

    return re.sub(r"<table>.*?</table>", table, out, flags=re.S)


def plain(md_text: str) -> str:
    t = re.sub(r"<[^>]+>", " ", md_text)
    t = re.sub(r"`([^`]*)`", r"\1", t)
    t = re.sub(r"!?\[([^\]]*)\]\([^)]*\)", r"\1", t)
    t = re.sub(r"[*_>#|]+", " ", t)
    t = re.sub(r"-{3,}", " ", t)
    return re.sub(r"\s+", " ", t).strip()


def search_entries(ch: Chapter, cap: int = 1200, prefix: str = "") -> list[dict]:
    entries = []
    chunks = re.split(r"(?m)^(#{2,3} .*)$", ch.body_md)
    heads = iter(ch.headings)
    entries.append({"t": ch.title, "p": ch.title, "u": f"{prefix}#{ch.id}", "x": (ch.description + " " + plain(chunks[0]))[:400]})
    for k in range(1, len(chunks), 2):
        h = next(heads)
        entries.append({"t": h.text, "p": ch.title, "u": f"{prefix}#{h.id}", "x": plain(chunks[k + 1])[:cap]})
    return entries


def sidebar_html(chapters: list[Chapter], before: list[tuple[str, str, str]] = (), after: list[tuple[str, str, str]] = ()) -> str:
    """树状目录：章 → 二级标题 → 三级标题，有子项的节点可以展开 / 折叠。"""

    def node(level: int, href: str, label: str, kids: str, lead: str = "") -> str:
        start_open = bool(kids) and level == 1  # 章默认展开
        twisty = (
            f'<button class="twisty" type="button" aria-expanded="{"true" if start_open else "false"}" aria-label="展开 / 折叠">{icon("chevron_right")}</button>'
            if kids else '<span class="twisty-gap"></span>'
        )
        sub = f'<div class="kids"><div class="kids-inner">{kids}</div></div>' if kids else ""
        return (
            f'<div class="node lvl{level}{" has-kids" if kids else ""}{" open" if start_open else ""}"{" data-pinned=\"1\"" if start_open else ""}>'
            f'<div class="row">{twisty}<a href="{href}">{lead}<span class="label">{label}</span></a></div>{sub}</div>'
        )

    def link(item: tuple[str, str, str]) -> str:
        href, label, ico = item
        return node(1, href, html.escape(label), "", f'<span class="nav-icon">{icon(ico)}</span>')

    out = [link(i) for i in before]
    for ch in chapters:
        h2_nodes = []
        h3_buf: list[str] = []
        cur: Heading | None = None

        def flush() -> None:
            if cur is not None:
                h2_nodes.append(node(2, f"#{cur.id}", html.escape(cur.text), "".join(h3_buf)))

        for h in ch.headings:
            if h.level == 2:
                flush()
                cur, h3_buf = h, []
            elif cur is not None:
                h3_buf.append(node(3, f"#{h.id}", html.escape(h.text), ""))
            else:  # 章节里没有二级标题时，三级标题直接挂在章下面
                h2_nodes.append(node(3, f"#{h.id}", html.escape(h.text), ""))
        flush()
        out.append(node(1, f"#{ch.id}", ch.title, "".join(h2_nodes), f'<span class="nav-icon">{icon(ch.icon)}</span>'))
    out += [link(i) for i in after]
    return f'<div class="tree">{"".join(out)}</div>'


def chapter_html(ch: Chapter, n: int) -> str:
    return f'''<section class="chapter" id="{ch.id}" aria-labelledby="{ch.id}-title">
  <header class="chapter-head">
    <h1 class="chapter-title" id="{ch.id}-title">{ch.title}</h1>
  </header>
  <div class="prose">
    {ch.html}
  </div>
</section>'''


def load(files: list[Path]) -> list[Chapter]:
    chapters = []
    for f in files:
        meta, body = parse_front_matter(f.read_text(encoding="utf-8"))
        chapters.append(Chapter(f.stem, meta["title"], meta.get("icon", "article"), meta.get("description", ""), body))
    return finish(chapters)


def finish(chapters: list[Chapter]) -> list[Chapter]:
    """分配锚点、渲染，并检查站内锚点都存在。"""
    ids = IdRegistry()
    for ch in chapters:  # 章节 id 先占位，小节同名时自动加后缀
        ch.id = ids.take(slugify(ch.title))
    for ch in chapters:
        render(ch, ids)

    known = set(ids.seen) | {h.id for ch in chapters for h in ch.headings}
    missing = []
    for ch in chapters:

        def fix(m: re.Match, ch=ch) -> str:
            aid = unquote(m[1])
            if aid not in known:
                missing.append(f"{ch.slug}: #{aid}")
            return f'href="#{aid}"'

        ch.html = re.sub(r'href="#([^"]+)"', fix, ch.html)
    if missing:
        sys.exit("找不到这些锚点：\n  " + "\n  ".join(missing))
    return chapters


def write_page(
    site: dict[str, str],
    root: Path,
    out_dir: Path,
    base: str,
    title: str,
    chapters: list[Chapter],
    sidebar: str,
    index: list[dict],
    links: list[tuple[str, str, str]],
    wide: bool,
) -> None:
    """root: 网站根目录（放 assets/）；base: 从这一页回到根目录的相对前缀（"" 或 "../"）。"""
    out_dir.mkdir(parents=True, exist_ok=True)
    tpl = (THEME / "base.html").read_text(encoding="utf-8")
    page = (
        tpl.replace("{{title}}", html.escape(title))
        .replace("{{description}}", html.escape(chapters[0].description if base else site["description"]))
        .replace("{{site_name}}", site["name"])
        .replace("{{site_title}}", html.escape(site["title"]))
        .replace("{{site_mark}}", site["mark"])
        .replace("{{footer}}", html.escape(site["footer"]))
        .replace("{{repo}}", site["repo"])
        .replace("{{sidebar}}", sidebar)
        .replace("{{drawer_links}}", "".join(f'<a class="drawer-link" href="{h}">{icon(i)}<span>{html.escape(l)}</span></a>' for h, l, i in links))
        .replace("{{body_class}}", "page-wide" if wide else "")
        .replace("{{chapters}}", "\n".join(chapter_html(ch, n) for n, ch in enumerate(chapters, 1)))
        .replace("{{year}}", str(date.today().year))
    )
    page = re.sub(r"\{\{icon:(\w+)\}\}", lambda m: icon(m[1]), page)

    # 每页一份搜索索引（含其他页面的条目），文件名按内容哈希区分
    data = ("window.SEARCH_INDEX=" + json.dumps(index, ensure_ascii=False) + ";").encode("utf-8")
    name = f"search-index-{hashlib.sha1(data).hexdigest()[:8]}.js"
    (root / "assets" / name).write_bytes(data)
    page = page.replace('"assets/search-index.js"', f'"{base}assets/{name}"')
    # 资源地址带上内容哈希，更新后浏览器不会继续用旧缓存
    for asset in ("palette.css", "style.css", "app.js"):
        digest = hashlib.sha1((root / "assets" / asset).read_bytes()).hexdigest()[:8]
        page = page.replace(f'"assets/{asset}"', f'"{base}assets/{asset}?v={digest}"')
    (out_dir / "index.html").write_text(page, encoding="utf-8")


def fresh_site(root: Path) -> None:
    if root.exists():
        shutil.rmtree(root)
    (root / "assets").mkdir(parents=True)
    for f in ("palette.css", "style.css", "app.js"):
        shutil.copy(THEME / f, root / "assets" / f)


def build() -> None:
    chapters = load(sorted(CONTENT.glob("*.md")))
    subs = {slug: load([PAGES / f"{slug}.md"]) for slug in SUBPAGES}

    fresh_site(OUT)

    main_entries = [e for ch in chapters for e in search_entries(ch)]
    sub_entries = {slug: [e for ch in chs for e in search_entries(ch, cap=6000)] for slug, chs in subs.items()}

    def shifted(entries: list[dict], prefix: str) -> list[dict]:
        return [{**e, "u": prefix + e["u"]} for e in entries]

    # 主页面：搜索框下方放各独立页面和词典指南的入口按钮
    links = [(f"{slug}/", cfg["nav"], "book") for slug, cfg in SUBPAGES.items()] + [(GUIDE["url"], GUIDE["title"], "book")]
    index = main_entries + [e for slug, es in sub_entries.items() for e in shifted(es, f"{slug}/")]
    write_page(SITE, OUT, OUT, "", SITE["title"], chapters, sidebar_html(chapters), index, links, wide=False)

    for slug, chs in subs.items():
        back = [("../", "返回学习指南", "arrow_back")]
        others = [(f"../{s}/", c["nav"], "book") for s, c in SUBPAGES.items() if s != slug]
        index = sub_entries[slug] + shifted(main_entries, "../") + [
            e for s, es in sub_entries.items() if s != slug for e in shifted(es, f"../{s}/")
        ]
        title = f"{chs[0].title} · {SITE['title']}"
        write_page(SITE, OUT, OUT / slug, "../", title, chs, sidebar_html(chs), index, back + others, wide=True)

    for slug, url in MOVED.items():
        write_redirect(OUT / slug / "index.html", url)

    # 旧的分章节地址跳转到单页对应位置（保留 #小节）
    for ch in chapters:
        target = json.dumps(ch.id, ensure_ascii=False)
        (OUT / f"{ch.slug}.html").write_text(
            f'''<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8"><title>{html.escape(ch.title)}</title>
<meta name="robots" content="noindex"><link rel="canonical" href="index.html#{ch.id}">
<script>location.replace("index.html" + (location.hash || "#" + encodeURIComponent({target})));</script>
</head><body><a href="index.html#{ch.id}">{html.escape(ch.title)}</a></body></html>''',
            encoding="utf-8",
        )

    print(f"built {1 + len(subs)} pages ({len(chapters)} chapters), {len(MOVED)} redirects, {len(index)} search entries -> {OUT}")


def write_redirect(path: Path, url: str) -> None:
    """搬走页面的旧地址：带着 #小节 跳到新网址。"""
    path.parent.mkdir(parents=True, exist_ok=True)
    target = json.dumps(url)
    path.write_text(
        f'''<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8"><title>已迁移</title>
<meta name="robots" content="noindex"><link rel="canonical" href="{html.escape(url)}">
<script>location.replace({target} + location.hash);</script>
</head><body><a href="{html.escape(url)}">{html.escape(url)}</a></body></html>''',
        encoding="utf-8",
    )


def guide_chapter(readme: Path) -> Chapter:
    """yomitan-guide 的 README：第一行 # 标题作章名，分隔线在网页里多余。"""
    text = readme.read_text(encoding="utf-8").replace("\r\n", "\n")
    m = re.match(r"# (.*)\n+", text)
    title = m[1].strip() if m else GUIDE["title"]
    body = re.sub(r"(?m)^---\n\n?", "", text[m.end():] if m else text)
    return Chapter("yomitan", title, "book", GUIDE["description"], body.strip() + "\n")


def build_guide(readme: Path, out: Path) -> None:
    chapters = finish([guide_chapter(readme)])
    fresh_site(out)
    index = [e for ch in chapters for e in search_entries(ch, cap=6000)]
    links = [(SITE["url"], SITE["title"], "north_east")]
    write_page(GUIDE, out, out, "", GUIDE["title"], chapters, sidebar_html(chapters), index, links, wide=True)
    print(f"built {GUIDE['title']}, {len(index)} search entries -> {out}")


def arg(name: str) -> str | None:
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else None


if __name__ == "__main__":
    guide = arg("--guide")
    out = Path(arg("--out") or (ROOT / "site-guide" if guide else OUT)).resolve()
    if guide:
        build_guide(Path(guide), out)
    else:
        build()
    if "--serve" in sys.argv:
        import functools
        import http.server

        handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(out))
        print("serving http://127.0.0.1:8000")
        http.server.ThreadingHTTPServer(("127.0.0.1", 8000), handler).serve_forever()
