"""把 W1ght/yomitan-guide 的 README 同步成 pages/yomitan.md（站点的 /yomitan/ 页面）。

用法:  python tools/sync_yomitan.py              # 从 GitHub 拉最新 README
       python tools/sync_yomitan.py README.md    # 用本地文件

指南的正本在 yomitan-guide 仓库，改内容请改那边，再跑一次本脚本。
"""
from __future__ import annotations

import re
import sys
import urllib.request
from pathlib import Path

RAW = "https://raw.githubusercontent.com/W1ght/yomitan-guide/main/README.md"
OUT = Path(__file__).resolve().parent.parent / "pages" / "yomitan.md"

FRONT = """---
title: Yomitan 词典指南
icon: book
description: 常见 Yomitan 词典的来源、适用场景和推荐组合：日语、英语、韩语及其他语言。
---

"""


def main() -> None:
    if len(sys.argv) > 1:
        text = Path(sys.argv[1]).read_text(encoding="utf-8")
    else:
        with urllib.request.urlopen(RAW, timeout=30) as r:
            text = r.read().decode("utf-8")
    text = text.replace("\r\n", "\n")
    text = re.sub(r"\A# .*\n+", "", text)        # 标题由页面头部显示
    text = re.sub(r"(?m)^---\n\n?", "", text)    # 分隔线在网页里多余
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(FRONT + text.strip() + "\n", encoding="utf-8", newline="\n")
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
