#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
地頭蛇計畫網站產生器 —「行動手冊」風格(簡潔版)
讀取 content/*.md(文章)與 pages/about.md(關於頁),
產生 index.html、about.html 與 posts/*.html 靜態網頁。

用法:python3 scripts/build.py
"""
import re
from pathlib import Path

import markdown

ROOT = Path(__file__).resolve().parent.parent
CONTENT = ROOT / "content"
PAGES = ROOT / "pages"
POSTS_OUT = ROOT / "posts"

SITE_TITLE = "地頭蛇計畫"
SITE_DESC = "一起探索基層診所平戰轉換，建構社區戰時傷患穩定點的行動。"
SUBSTACK_URL = "https://lmdsssproject.substack.com"
LOGO_URL = "https://substackcdn.com/image/fetch/$s_!V_Ug!,w_600,c_limit,f_auto,q_auto:best,fl_progressive:steep/https%3A%2F%2Fsubstack-post-media.s3.amazonaws.com%2Fpublic%2Fimages%2Feada04b2-96d4-43c1-af67-415a5dfc2f24_1000x1000.png"
CONTACT_EMAIL = "contact.peiyingc@gmail.com"

MD = markdown.Markdown(extensions=["extra", "sane_lists"])


def parse_front_matter(text):
    meta, body = {}, text
    m = re.match(r"^---\s*\n(.*?)\n---\s*\n", text, re.S)
    if m:
        for line in m.group(1).splitlines():
            if ":" in line:
                k, v = line.split(":", 1)
                meta[k.strip()] = v.strip()
        body = text[m.end():]
    return meta, body


def md_to_html(body):
    MD.reset()
    return MD.convert(body)


def page_shell(title, content, depth=0, active=""):
    prefix = "../" * depth
    nav_items = [
        ("index.html", "首頁", "home"),
        ("index.html#articles", "文章", "articles"),
        ("about.html", "關於計畫", "about"),
    ]
    nav = "".join(
        f'<a href="{prefix}{href}" class="{"active" if key == active else ""}">{label}</a>'
        for href, label, key in nav_items
    )
    return f"""<!DOCTYPE html>
<html lang="zh-Hant">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{SITE_DESC}">
<link rel="icon" href="{LOGO_URL}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Noto+Sans+TC:wght@400;500;700;900&family=IBM+Plex+Mono:wght@400;600&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{prefix}assets/style.css">
</head>
<body>
<header class="site-header">
  <div class="wrap header-inner">
    <a class="brand" href="{prefix}index.html">
      <img src="{LOGO_URL}" alt="地頭蛇計畫 logo">
      <span>地頭蛇計畫</span>
    </a>
    <nav>{nav}
      <a class="btn-subscribe" href="{SUBSTACK_URL}/welcome" target="_blank" rel="noopener">訂閱電子報</a>
    </nav>
  </div>
</header>
<main>
{content}
</main>
<footer class="site-footer">
  <div class="wrap">
    <p><strong>地頭蛇計畫</strong>｜{SITE_DESC}</p>
    <p>▶ <a href="{SUBSTACK_URL}/welcome" target="_blank" rel="noopener">訂閱電子報</a>　▶ 合作洽詢:<a href="mailto:{CONTACT_EMAIL}">{CONTACT_EMAIL}</a></p>
    <p class="fine">© 地頭蛇計畫 · 文章同步自 <a href="{SUBSTACK_URL}" target="_blank" rel="noopener">Substack</a></p>
  </div>
</footer>
</body>
</html>"""


TAB_CLASS = {"行動紀錄": "c-record", "知識與技術": "c-knowledge", "活動與講座": "c-event"}


def load_posts():
    posts = []
    for f in sorted(CONTENT.glob("*.md"), reverse=True):
        meta, body = parse_front_matter(f.read_text(encoding="utf-8"))
        slug = re.sub(r"^\d{4}-\d{2}-\d{2}-", "", f.stem)
        posts.append({
            "slug": slug,
            "title": meta.get("title", slug),
            "subtitle": meta.get("subtitle", ""),
            "date": meta.get("date", ""),
            "author": meta.get("author", ""),
            "cover": meta.get("cover", ""),
            "category": meta.get("category", "其他"),
            "substack_url": meta.get("substack_url", ""),
            "html": md_to_html(body),
        })
    posts.sort(key=lambda p: p["date"], reverse=True)
    return posts


def excerpt(post, n=80):
    text = post["subtitle"] or re.sub(r"<[^>]+>", "", post["html"]).strip()
    text = re.sub(r"\s+", " ", text)
    return text[:n] + ("……" if len(text) > n else "")


def entry_row(post):
    thumb = (
        f'<img class="entry-thumb" loading="lazy" src="{post["cover"]}" alt="">'
        if post["cover"] else '<span></span>'
    )
    return f"""<a class="entry" data-category="{post['category']}" href="posts/{post['slug']}.html">
  <div class="entry-body">
    <span class="tab">{post['category']}</span>
    <h3>{post['title']}</h3>
    <p>{excerpt(post)}</p>
    <time>{post['date']}｜{post['author']}</time>
  </div>
  {thumb}
</a>"""


def build_index(posts):
    cover = f"""
<section class="hero">
  <div class="wrap">
    <div class="cover">
      <div class="cover-main">
        <img class="cover-logo" src="{LOGO_URL}" alt="地頭蛇計畫">
        <div>
          <h1>地頭蛇計畫</h1>
          <p class="subtitle">{SITE_DESC}</p>
          <div class="hero-actions">
            <a class="btn" href="#articles">閱讀文章</a>
            <a class="btn ghost" href="about.html">關於計畫</a>
          </div>
        </div>
      </div>
    </div>
  </div>
</section>
<section class="intro">
  <div class="wrap">
    <div class="sec-head"><h2>我們在做什麼</h2><span class="rule"></span></div>
    <div class="intro-grid">
      <div><span>01</span><h3>診所情境演練</h3><p>舉辦「平戰轉換・診所先行」工作坊,訓練處置大出血、氣道阻塞等可逆死因,並在真實診所模擬戰時「第一小時、第一天、第一週」的應變流程。</p></div>
      <div><span>02</span><h3>跨單位聯合演練</h3><p>與軍警、消防、民防及地區醫院共同演練,聚焦「診所端/臨時急救站」運作:接收傷患、延長傷患照護(PCC)、資源調度與後送決策。</p></div>
      <div><span>03</span><h3>開源知識共享</h3><p>透過線上讀書會、直播與文章,把演練與閱讀的收穫整理成開源指引,成為更多人開始行動的起點。</p></div>
    </div>
  </div>
</section>"""
    preferred = ["行動紀錄", "知識與技術", "活動與講座"]
    found = [c for c in preferred if any(p["category"] == c for p in posts)]
    found += sorted({p["category"] for p in posts} - set(found))
    chips = '<button class="on" data-cat="全部">全部</button>' + "".join(
        f'<button data-cat="{c}">{c}</button>' for c in found
    )
    rows = "\n".join(entry_row(p) for p in posts)
    articles = f"""
<section id="articles" class="articles">
  <div class="wrap">
    <div class="sec-head"><h2>所有文章</h2><span class="rule"></span></div>
    <div class="index-tools">
      <div class="search-box">
        <label for="q">搜尋</label>
        <input id="q" type="search" placeholder="輸入關鍵字,例如:止血帶、PCC、演練…">
      </div>
      <div class="cat-filter" id="catFilter">{chips}</div>
    </div>
    <div class="entry-list" id="entryList">
{rows}
    </div>
    <p class="no-result" id="noResult">查無符合的文章,請換個關鍵字</p>
  </div>
</section>
<script>
(function () {{
  var activeCat = '全部';
  var q = document.getElementById('q');
  var entries = Array.prototype.slice.call(document.querySelectorAll('.entry'));
  var noResult = document.getElementById('noResult');
  function apply() {{
    var kw = (q.value || '').trim().toLowerCase();
    var shown = 0;
    entries.forEach(function (e) {{
      var okCat = activeCat === '全部' || e.dataset.category === activeCat;
      var okKw = !kw || e.textContent.toLowerCase().indexOf(kw) !== -1;
      var show = okCat && okKw;
      e.classList.toggle('hide', !show);
      if (show) shown++;
    }});
    noResult.style.display = shown ? 'none' : 'block';
  }}
  q.addEventListener('input', apply);
  document.querySelectorAll('#catFilter button').forEach(function (btn) {{
    btn.addEventListener('click', function () {{
      document.querySelectorAll('#catFilter button').forEach(function (b) {{ b.classList.remove('on'); }});
      btn.classList.add('on');
      activeCat = btn.dataset.cat;
      apply();
    }});
  }});
}})();
</script>"""
    (ROOT / "index.html").write_text(
        page_shell(f"{SITE_TITLE}｜{SITE_DESC}", cover + articles, depth=0, active="home"),
        encoding="utf-8",
    )


def build_about():
    meta, body = parse_front_matter((PAGES / "about.md").read_text(encoding="utf-8"))
    html = md_to_html(body)
    content = f"""
<div class="page-outer"><div class="wrap">
<article class="page">
  <h1>{meta.get('title', '關於地頭蛇計畫')}</h1>
  <p class="post-meta">更新時間:{meta.get('updated', '')}</p>
  <div class="prose">{html}</div>
</article>
</div></div>"""
    (ROOT / "about.html").write_text(
        page_shell(f"關於計畫｜{SITE_TITLE}", content, depth=0, active="about"),
        encoding="utf-8",
    )


def build_posts(posts):
    POSTS_OUT.mkdir(exist_ok=True)
    for i, post in enumerate(posts):
        older = posts[i + 1] if i + 1 < len(posts) else None
        newer = posts[i - 1] if i > 0 else None
        nav = '<nav class="post-nav">'
        if newer:
            nav += f'<a href="{newer["slug"]}.html">← 較新一篇</a>'
        if older:
            nav += f'<a class="right" href="{older["slug"]}.html">較舊一篇 →</a>'
        nav += "</nav>"
        src = (
            f'<p class="post-source">本文同步自 <a href="{post["substack_url"]}" target="_blank" rel="noopener">Substack 原文</a></p>'
            if post["substack_url"] else ""
        )
        tab_cls = TAB_CLASS.get(post["category"], "")
        content = f"""
<div class="page-outer"><div class="wrap">
<article class="page" data-category="{post['category']}">
  <p class="crumbs"><a href="../index.html#articles">← 回文章列表</a></p>
  <span class="tab {tab_cls}">{post['category']}</span>
  <h1>{post['title']}</h1>
  <p class="post-meta">{post['date']}｜{post['author']}</p>
  <div class="prose">{post['html']}</div>
  {src}
  {nav}
</article>
</div></div>"""
        (POSTS_OUT / f"{post['slug']}.html").write_text(
            page_shell(f"{post['title']}｜{SITE_TITLE}", content, depth=1, active="articles"),
            encoding="utf-8",
        )


def main():
    posts = load_posts()
    build_about()
    build_index(posts)
    build_posts(posts)
    print(f"完成:index.html、about.html 與 {len(posts)} 篇文章頁")


if __name__ == "__main__":
    main()
