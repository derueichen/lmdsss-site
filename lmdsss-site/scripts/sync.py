#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
從 Substack 自動同步新文章。

流程：
1. 讀取 Substack 公開 API 的文章清單
2. 比對 content/ 內已有的文章（以 slug 判斷）
3. 新文章：下載內文 HTML → 轉成 Markdown → 存進 content/
4. 重新執行 build.py 產生網頁

用法：python3 scripts/sync.py
"""
import json
import re
import time
import urllib.request
from pathlib import Path

import html2text

ROOT = Path(__file__).resolve().parent.parent
CONTENT = ROOT / "content"
BASE = "https://lmdsssproject.substack.com"
UA = {"User-Agent": "Mozilla/5.0 (lmdsss-site sync bot)"}


def fetch_json(url):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode("utf-8"))


def existing_slugs():
    slugs = set()
    for f in CONTENT.glob("*.md"):
        slugs.add(re.sub(r"^\d{4}-\d{2}-\d{2}-", "", f.stem))
    return slugs


def to_markdown(html):
    h = html2text.HTML2Text()
    h.body_width = 0          # 不自動斷行（中文必要）
    h.ignore_emphasis = False
    h.ignore_images = False
    h.ignore_links = False
    return h.handle(html).strip()


def save_post(post):
    slug = post["slug"]
    date = post.get("post_date", "")[:10]
    title = (post.get("title") or slug).strip()
    subtitle = (post.get("subtitle") or "").strip().replace("\n", " ")
    cover = post.get("cover_image") or ""
    authors = "、".join(
        b.get("name", "") for b in post.get("publishedBylines", []) if b.get("name")
    ) or "地頭蛇計畫"
    body_md = to_markdown(post.get("body_html") or "")

    fm = [
        "---",
        f"title: {title}",
        f"subtitle: {subtitle}",
        f"date: {date}",
        f"author: {authors}",
        f"substack_url: {post.get('canonical_url', '')}",
    ]
    if cover:
        fm.append(f"cover: {cover}")
    fm.append("---")

    out = CONTENT / f"{date}-{slug}.md"
    out.write_text("\n".join(fm) + "\n\n" + body_md + "\n", encoding="utf-8")
    print(f"  + 新增文章：{title}")


def main():
    CONTENT.mkdir(exist_ok=True)
    known = existing_slugs()
    new_count = 0
    offset = 0
    while True:
        archive = fetch_json(f"{BASE}/api/v1/archive?sort=new&offset={offset}&limit=20")
        if not archive:
            break
        for item in archive:
            slug = item.get("slug")
            if not slug or slug in known:
                continue
            if item.get("audience") not in (None, "everyone"):
                continue  # 跳過付費限定文章
            full = fetch_json(f"{BASE}/api/v1/posts/{slug}")
            save_post(full)
            known.add(slug)
            new_count += 1
            time.sleep(1)
        if len(archive) < 20:
            break
        offset += 20

    print(f"同步完成：{new_count} 篇新文章")

    # 重新產生網站
    import subprocess, sys
    subprocess.run([sys.executable, str(ROOT / "scripts" / "build.py")], check=True)


if __name__ == "__main__":
    main()
