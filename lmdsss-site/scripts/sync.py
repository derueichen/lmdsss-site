#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
從 Substack 自動同步新文章。
若 Substack 無法連線(例如擋掉伺服器請求),會略過同步、
直接用現有文章重建網站,確保部署不中斷。

用法:python3 scripts/sync.py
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
UA = {
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
                  "AppleWebKit/537.36 (KHTML, like Gecko) "
                  "Chrome/126.0.0.0 Safari/537.36",
    "Accept": "application/json,text/html;q=0.9,*/*;q=0.8",
    "Accept-Language": "zh-TW,zh;q=0.9,en;q=0.8",
    "Referer": BASE + "/archive",
}


def fetch_json(url):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode("utf-8"))


def existing_slugs():
    slugs = set()
    for f in CONTENT.glob("*.md"):
        slugs.add(re.sub(r"^\d{4}-\d{2}-\d{2}-", "", f.stem))
    return slugs


def guess_category(title):
    """依標題關鍵字自動分類,之後可在 .md 檔手動調整 category 欄位。"""
    t = title or ""
    if re.search(r"宣傳|報名|講座|邀請|讀書會|直播|分享會|線上分享|工作坊", t):
        return "活動與講座"
    if re.search(r"後記|AAR|回顧|年會|紀錄|演練後", t):
        return "行動紀錄"
    return "知識與技術"


def to_markdown(html):
    h = html2text.HTML2Text()
    h.body_width = 0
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
        f"category: {guess_category(title)}",
        f"substack_url: {post.get('canonical_url', '')}",
    ]
    if cover:
        fm.append(f"cover: {cover}")
    fm.append("---")

    out = CONTENT / f"{date}-{slug}.md"
    out.write_text("\n".join(fm) + "\n\n" + body_md + "\n", encoding="utf-8")
    print(f"  + 新增文章:{title}")


def sync():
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
                continue
            full = fetch_json(f"{BASE}/api/v1/posts/{slug}")
            save_post(full)
            known.add(slug)
            new_count += 1
            time.sleep(1)
        if len(archive) < 20:
            break
        offset += 20
    print(f"同步完成:{new_count} 篇新文章")


def main():
    CONTENT.mkdir(exist_ok=True)
    try:
        sync()
    except Exception as e:
        print(f"⚠️ 無法連上 Substack,略過同步(原因:{e})")
        print("將以現有文章重建網站。")

    import subprocess, sys
    subprocess.run([sys.executable, str(ROOT / "scripts" / "build.py")], check=True)


if __name__ == "__main__":
    main()
