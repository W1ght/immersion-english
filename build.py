"""把 content/*.md 构建成静态网站，输出到 site/。

用法:  pip install markdown-it-py
       python build.py            # 构建
       python build.py --serve    # 构建并在 http://127.0.0.1:8000 预览
"""
from __future__ import annotations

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
THEME = ROOT / "theme"
OUT = ROOT / "site"

SITE = {
    "name": "Immersion English",
    "title": "英语沉浸学习指南",
    "description": "面向中文母语者的英语沉浸式学习指南，以 Refold 方法为理论基础。",
    "repo": "https://github.com/W1ght/immersion-english",
    "url": "https://w1ght.github.io/immersion-english/",
}

# 顶部导航：(文字, 图标, 目标页 slug；None 表示首页)
NAV = [
    ("首页", "home", None),
    ("新手路线", "school", "02-roadmap"),
    ("语料", "article", "03-media"),
    ("工具", "build", "07-tools"),
    ("辞典", "translate", "08-dictionaries"),
]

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
    "edit": "M3 17.25V21h3.75L17.81 9.94l-3.75-3.75L3 17.25zM20.71 7.04c.39-.39.39-1.02 0-1.41l-2.34-2.34c-.39-.39-1.02-.39-1.41 0l-1.83 1.83 3.75 3.75 1.83-1.83z",
    "contrast": "M20 15.31L23.31 12 20 8.69V4h-4.69L12 .69 8.69 4H4v4.69L.69 12 4 15.31V20h4.69L12 23.31 15.31 20H20v-4.69zM12 18V6c3.31 0 6 2.69 6 6s-2.69 6-6 6z",
    "light_mode": "M12 7c-2.76 0-5 2.24-5 5s2.24 5 5 5 5-2.24 5-5-2.24-5-5-5zM2 13h2c.55 0 1-.45 1-1s-.45-1-1-1H2c-.55 0-1 .45-1 1s.45 1 1 1zm18 0h2c.55 0 1-.45 1-1s-.45-1-1-1h-2c-.55 0-1 .45-1 1s.45 1 1 1zM11 2v2c0 .55.45 1 1 1s1-.45 1-1V2c0-.55-.45-1-1-1s-1 .45-1 1zm0 18v2c0 .55.45 1 1 1s1-.45 1-1v-2c0-.55-.45-1-1-1s-1 .45-1 1zM5.99 4.58c-.39-.39-1.03-.39-1.41 0-.39.39-.39 1.03 0 1.41l1.06 1.06c.39.39 1.03.39 1.41 0s.39-1.03 0-1.41L5.99 4.58zm12.37 12.37c-.39-.39-1.03-.39-1.41 0-.39.39-.39 1.03 0 1.41l1.06 1.06c.39.39 1.03.39 1.41 0 .39-.39.39-1.03 0-1.41l-1.06-1.06zm1.06-10.96c.39-.39.39-1.03 0-1.41-.39-.39-1.03-.39-1.41 0l-1.06 1.06c-.39.39-.39 1.03 0 1.41s1.03.39 1.41 0l1.06-1.06zM7.05 18.36c.39-.39.39-1.03 0-1.41-.39-.39-1.03-.39-1.41 0l-1.06 1.06c-.39.39-.39 1.03 0 1.41s1.03.39 1.41 0l1.06-1.06z",
    "dark_mode": "M12 3c-4.97 0-9 4.03-9 9s4.03 9 9 9 9-4.03 9-9c0-.46-.04-.92-.1-1.36-.98 1.37-2.58 2.26-4.4 2.26-2.98 0-5.4-2.42-5.4-5.4 0-1.81.89-3.42 2.26-4.4-.44-.06-.9-.1-1.36-.1z",
    "check": "M9 16.17L4.83 12l-1.42 1.41L9 19 21 7l-1.41-1.41z",
    "toc": "M3 9h14V7H3v2zm0 4h14v-2H3v2zm0 4h14v-2H3v2zm16 0h2v-2h-2v2zm0-10v2h2V7h-2zm0 6h2v-2h-2v2z",
    "close": "M19 6.41L17.59 5 12 10.59 6.41 5 5 6.41 10.59 12 5 17.59 6.41 19 12 13.41 17.59 19 19 17.59 13.41 12z",
    "github": "M12 .5C5.65.5.5 5.65.5 12c0 5.08 3.29 9.39 7.86 10.91.58.11.79-.25.79-.56v-2c-3.2.7-3.87-1.37-3.87-1.37-.52-1.33-1.28-1.69-1.28-1.69-1.04-.71.08-.7.08-.7 1.15.08 1.76 1.18 1.76 1.18 1.03 1.76 2.69 1.25 3.35.96.1-.75.4-1.25.73-1.54-2.55-.29-5.24-1.28-5.24-5.69 0-1.26.45-2.28 1.18-3.09-.12-.29-.51-1.46.11-3.05 0 0 .97-.31 3.17 1.18a11 11 0 0 1 5.77 0c2.2-1.49 3.17-1.18 3.17-1.18.63 1.59.23 2.76.11 3.05.74.81 1.18 1.83 1.18 3.09 0 4.42-2.69 5.39-5.25 5.68.41.36.78 1.06.78 2.14v3.17c0 .31.21.67.8.56A11.5 11.5 0 0 0 23.5 12C23.5 5.65 18.35.5 12 .5z",
}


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
class Page:
    slug: str
    title: str
    icon: str
    description: str
    body_md: str
    html: str = ""
    headings: list[Heading] = field(default_factory=list)

    @property
    def href(self) -> str:
        return f"{self.slug}.html"

    @property
    def source(self) -> str:
        return f"content/{self.slug}.md"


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


def render(page: Page) -> None:
    tokens = md.parse(page.body_md)
    seen: dict[str, int] = {}
    for i, tok in enumerate(tokens):
        if tok.type == "heading_open" and tok.tag in ("h2", "h3"):
            text = "".join(c.content for c in tokens[i + 1].children or [] if c.type in ("text", "code_inline"))
            base = slugify(text)
            n = seen.get(base, 0)
            seen[base] = n + 1
            hid = base if n == 0 else f"{base}-{n}"
            tok.attrSet("id", hid)
            page.headings.append(Heading(int(tok.tag[1]), text, hid))
    out = md.renderer.render(tokens, md.options, {})
    out = out.replace("<table>", '<div class="table-wrap"><table>').replace("</table>", "</table></div>")
    out = re.sub(r'<a href="(https?://[^"]+)"', r'<a href="\1" target="_blank" rel="noopener"', out)
    # 标题后加锚点链接
    out = re.sub(
        r'<(h[23]) id="([^"]+)">(.*?)</\1>',
        lambda m: f'<{m[1]} id="{m[2]}">{m[3]}<a class="anchor" href="#{m[2]}" aria-label="链接到此处">#</a></{m[1]}>',
        out,
    )
    page.html = out


def plain(md_text: str) -> str:
    t = re.sub(r"`([^`]*)`", r"\1", md_text)
    t = re.sub(r"!?\[([^\]]*)\]\([^)]*\)", r"\1", t)
    t = re.sub(r"<(https?://[^>]+)>", r"\1", t)
    t = re.sub(r"[*_>#|]+", " ", t)
    t = re.sub(r"-{3,}", " ", t)
    return re.sub(r"\s+", " ", t).strip()


def search_entries(page: Page) -> list[dict]:
    entries = []
    chunks = re.split(r"(?m)^(#{2,3} .*)$", page.body_md)
    ids = iter(page.headings)
    intro = plain(chunks[0])
    entries.append({"t": page.title, "p": page.title, "u": page.href, "x": (page.description + " " + intro)[:400]})
    for k in range(1, len(chunks), 2):
        h = next(ids)
        entries.append({"t": h.text, "p": page.title, "u": f"{page.href}#{h.id}", "x": plain(chunks[k + 1])[:1200]})
    return entries


def nav_html(active: str | None, pages_by_slug: dict[str, Page]) -> str:
    items = []
    for label, ic, slug in NAV:
        href = "index.html" if slug is None else pages_by_slug[slug].href
        on = " is-active" if slug == active else ""
        cur = ' aria-current="page"' if slug == active else ""
        items.append(f'<a class="nav-item{on}" href="{href}"{cur}>{icon(ic)}<span>{label}</span></a>')
    return "".join(items)


def shell(title: str, body: str, active: str | None, pages_by_slug: dict[str, Page], desc: str) -> str:
    tpl = (THEME / "base.html").read_text(encoding="utf-8")
    full_title = SITE["title"] if title == SITE["title"] else f"{title} - {SITE['title']}"
    return (
        tpl.replace("{{title}}", html.escape(full_title))
        .replace("{{description}}", html.escape(desc))
        .replace("{{site_name}}", SITE["name"])
        .replace("{{nav}}", nav_html(active, pages_by_slug))
        .replace("{{repo}}", SITE["repo"])
        .replace("{{body}}", body)
        .replace("{{year}}", str(date.today().year))
        .replace("{{footer_links}}", footer_links(pages_by_slug))
        .replace("{{icon:search}}", icon("search"))
        .replace("{{icon:github}}", icon("github"))
        .replace("{{icon:north_east}}", icon("north_east"))
        .replace("{{icon:contrast}}", icon("contrast", "icon theme-icon theme-icon-system"))
        .replace("{{icon:light_mode}}", icon("light_mode"))
        .replace("{{icon:dark_mode}}", icon("dark_mode"))
        .replace("{{icon:check}}", icon("check", "icon check"))
        .replace("{{icon:light_mode_btn}}", icon("light_mode", "icon theme-icon theme-icon-light"))
        .replace("{{icon:dark_mode_btn}}", icon("dark_mode", "icon theme-icon theme-icon-dark"))
        .replace("{{icon:close}}", icon("close"))
    )


def footer_links(pages_by_slug: dict[str, Page]) -> str:
    picks = ["01-start", "02-roadmap", "07-tools", "10-changelog"]
    return "".join(f'<a href="{pages_by_slug[s].href}">{pages_by_slug[s].title}</a>' for s in picks)


def index_body(pages: list[Page], pages_by_slug: dict[str, Page], changelog: Page) -> str:
    chapters = [p for p in pages if p.slug != "10-changelog"]
    latest = re.search(r"\|\s*(\d{4}/\d{1,2}/\d{1,2})\s*\|\s*([^|]+)\|", changelog.body_md)
    latest_date, latest_text = (latest[1], latest[2].strip()) if latest else ("", "")

    media = [
        ("美剧 / 英剧", "04-video", "美剧--英剧--电影"), ("动画", "04-video", "动画--儿童剧"),
        ("YouTube", "04-video", "youtube"), ("播客", "05-listening", "播客"),
        ("小说", "06-reading", "小说"), ("有声书", "05-listening", "有声书"),
        ("游戏", "06-reading", "游戏"), ("漫画", "06-reading", "漫画"),
    ]
    media_html = "".join(
        f'<a class="chip" href="{pages_by_slug[s].href}#{a}">{label}</a>' for label, s, a in media
    )

    quick = [
        ("02-roadmap", "从哪里开始", "按词汇量判断起点，给新手和“哑巴英语”各一条路线。"),
        ("03-media", "挑选语料", "影视、播客、小说、游戏怎么选，难度怎么判断。"),
        ("07-tools", "配置工具", "Anki + Yomitan + 播放器，一键查词制卡。"),
    ]
    quick_html = "".join(
        f'''<a class="quick-card" href="{pages_by_slug[s].href}">
  <span class="quick-icon">{icon(pages_by_slug[s].icon)}</span>
  <span class="quick-text"><strong>{t}</strong><span>{d}</span></span>
  {icon("arrow_forward", "icon quick-arrow")}
</a>''' for s, t, d in quick
    )

    cards = []
    for n, p in enumerate(chapters, 1):
        h2 = [h for h in p.headings if h.level == 2]
        h3 = [h for h in p.headings if h.level == 3]
        listed = h2 if len(h2) > 1 else (h3 if len(h3) > 1 else h2 + h3)
        rows = "".join(
            f'<a class="row" href="{p.href}#{h.id}"><span class="row-dot"></span><span class="row-text">{html.escape(h.text)}</span>{icon("arrow_forward", "icon row-arrow")}</a>'
            for h in listed[:6]
        )
        cards.append(f'''<section class="chapter-card">
  <a class="chapter-head" href="{p.href}">
    <span class="chapter-no">{n:02d}</span>
    <span class="chapter-icon">{icon(p.icon)}</span>
    <span class="chapter-title">{p.title}</span>
  </a>
  <p class="chapter-desc">{html.escape(p.description)}</p>
  <div class="rows">{rows}</div>
</section>''')

    return f'''
<section class="hero-grid">
  <div class="hero">
    <p class="eyebrow"><span class="dot"></span>Refold 方法 · 面向中文母语者</p>
    <h1 class="display">把英语，<br>过成日常。</h1>
    <p class="hero-lead">不再背单词书、刷题。用你本来就喜欢的美剧、播客、小说和游戏，大量可理解输入，再配合 Anki 记住遇到的生词。</p>
    <div class="hero-actions">
      <a class="btn btn-filled" href="{pages_by_slug["01-start"].href}">{icon("book")}开始阅读</a>
      <a class="btn btn-tonal" href="{pages_by_slug["02-roadmap"].href}">新手路线</a>
    </div>
    <p class="hero-meta"><span>{len(chapters)} 个章节</span><span>/</span><span>开源免费</span><span>/</span><span>随缘更新</span></p>
  </div>
  <aside class="hero-side">
    <p class="side-eyebrow">HELLO, ENGLISH</p>
    <blockquote class="side-quote">找你喜欢的英文内容，每天看、每天听，遇到值得记的词就丢进 Anki，坚持一年。</blockquote>
    <a class="side-foot" href="{changelog.href}">
      <span><small>最近更新 · {latest_date}</small><strong>{html.escape(latest_text)}</strong></span>
      <span class="fab-sm">{icon("north_east")}</span>
    </a>
  </aside>
</section>

<section class="media-strip">
  <span class="strip-label">语料形式</span>
  <div class="chips">{media_html}</div>
</section>

<section class="search-hero">
  <button class="search-field" type="button" data-open-search>
    {icon("search")}<span>搜索指南…</span><kbd>/</kbd>
  </button>
</section>

<section class="quick-grid">{quick_html}</section>

<div class="section-head"><h2>全部章节</h2><span>共 {len(chapters)} 章</span></div>
<section class="chapter-grid">{"".join(cards)}</section>

<a class="contrib" href="{SITE["repo"]}" target="_blank" rel="noopener">
  <span class="contrib-icon">{icon("edit")}</span>
  <span class="contrib-text"><strong>参与完善指南</strong><span>发现错误、失效链接，或者有想推荐的资源？欢迎在 GitHub 提交修改。</span></span>
  <span class="contrib-cta">前往仓库{icon("north_east")}</span>
</a>
'''


def page_body(page: Page, number: int | None, prev: Page | None, nxt: Page | None) -> str:
    toc = "".join(
        f'<a class="toc-link lvl{h.level}" href="#{h.id}">{html.escape(h.text)}</a>' for h in page.headings
    )
    no = f'<span class="page-no">{number:02d}</span>' if number else ""
    nav = '<nav class="pager">'
    if prev:
        nav += f'<a class="pager-card" href="{prev.href}"><small>{icon("arrow_back")}上一章</small><strong>{prev.title}</strong></a>'
    else:
        nav += '<span></span>'
    if nxt:
        nav += f'<a class="pager-card next" href="{nxt.href}"><small>下一章{icon("arrow_forward")}</small><strong>{nxt.title}</strong></a>'
    nav += "</nav>"
    return f'''
<header class="page-hero">
  <div>
    <p class="eyebrow"><span class="dot"></span>{no}英语沉浸学习指南</p>
    <h1 class="page-title">{page.title}</h1>
    <p class="page-desc">{html.escape(page.description)}</p>
  </div>
  <span class="page-hero-icon">{icon(page.icon)}</span>
</header>
<div class="doc-layout">
  <aside class="toc" aria-label="本页目录">
    <details class="toc-box" open>
      <summary>{icon("toc")}本页目录</summary>
      <nav class="toc-links">{toc}</nav>
    </details>
  </aside>
  <article class="prose">
    {page.html}
    <a class="edit-link" href="{SITE["repo"]}/edit/main/{page.source}" target="_blank" rel="noopener">{icon("edit")}在 GitHub 上编辑此页</a>
    {nav}
  </article>
</div>
'''


def build() -> None:
    pages: list[Page] = []
    for f in sorted(CONTENT.glob("*.md")):
        meta, body = parse_front_matter(f.read_text(encoding="utf-8"))
        pages.append(Page(f.stem, meta["title"], meta.get("icon", "article"), meta.get("description", ""), body))
    for p in pages:
        render(p)
    by_slug = {p.slug: p for p in pages}

    # 跨页锚点：#id 在本页找不到时，改写到所在页面
    owner = {}
    for p in pages:
        for h in p.headings:
            owner.setdefault(h.id, p)
    missing = []
    for p in pages:
        local = {h.id for h in p.headings}

        def fix(m: re.Match, p=p, local=local) -> str:
            aid = unquote(m[1])
            if aid in local:
                return f'href="#{aid}"'
            if aid in owner:
                return f'href="{owner[aid].href}#{aid}"'
            missing.append(f"{p.slug}: #{aid}")
            return m[0]

        p.html = re.sub(r'href="#([^"]+)"', fix, p.html)
    if missing:
        sys.exit("找不到这些锚点：\n  " + "\n  ".join(missing))

    if OUT.exists():
        shutil.rmtree(OUT)
    (OUT / "assets").mkdir(parents=True)
    for f in ("palette.css", "style.css", "app.js"):
        shutil.copy(THEME / f, OUT / "assets" / f)
    (OUT / ".nojekyll").write_text("")

    chapters = [p for p in pages if p.slug != "10-changelog"]
    changelog = by_slug["10-changelog"]
    (OUT / "index.html").write_text(
        shell(SITE["title"], index_body(pages, by_slug, changelog), None, by_slug, SITE["description"]),
        encoding="utf-8",
    )
    for p in pages:
        if p in chapters:
            i = chapters.index(p)
            prev = chapters[i - 1] if i > 0 else None
            nxt = chapters[i + 1] if i + 1 < len(chapters) else None
            number = i + 1
        else:
            prev = nxt = None
            number = None
        (OUT / p.href).write_text(shell(p.title, page_body(p, number, prev, nxt), p.slug, by_slug, p.description), encoding="utf-8")

    index = [e for p in pages for e in search_entries(p)]
    (OUT / "assets" / "search-index.js").write_text(
        "window.SEARCH_INDEX=" + json.dumps(index, ensure_ascii=False) + ";", encoding="utf-8"
    )
    print(f"built {len(pages) + 1} pages, {len(index)} search entries -> {OUT}")


if __name__ == "__main__":
    build()
    if "--serve" in sys.argv:
        import functools
        import http.server

        handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(OUT))
        print("serving http://127.0.0.1:8000")
        http.server.ThreadingHTTPServer(("127.0.0.1", 8000), handler).serve_forever()
