# 地頭蛇計畫官方網站

這是「地頭蛇計畫」的官方網站，文章內容同步自 [Substack 部落格](https://lmdsssproject.substack.com/)。

## 網站包含什麼

- `index.html`：首頁（計畫介紹 + 所有文章列表）
- `about.html`：關於計畫
- `posts/`：13 篇文章頁（會隨同步自動增加）
- `content/`：文章原始檔（Markdown 格式，網頁由此產生）
- `pages/about.md`：關於頁原始檔
- `scripts/build.py`：把 Markdown 轉成網頁
- `scripts/sync.py`：從 Substack 抓新文章
- `.github/workflows/sync.yml`：GitHub 自動化設定（每天自動同步 + 部署）

---

## 🚀 上線教學（GitHub Pages，免費）

只需要做一次，之後全自動。

### 第 1 步：建立 GitHub 帳號與 repo

1. 到 https://github.com 註冊帳號（若已有可跳過）
2. 點右上角「+」→「New repository」
3. Repository name 輸入 `lmdsss-site`（或任何名字），選 **Public**，按「Create repository」

### 第 2 步：上傳這個資料夾的所有檔案

最簡單的方式（不用裝任何軟體）：

1. 在剛建立的 repo 頁面，點「uploading an existing file」
2. 把這個資料夾裡的**全部檔案與資料夾**拖進去
   （注意：`.github` 是隱藏資料夾，若拖曳漏掉，可改用下面的指令方式）
3. 按「Commit changes」

或用指令（Mac 打開「終端機」，先 cd 到這個資料夾）：

```bash
git init
git add -A
git commit -m "地頭蛇計畫網站上線"
git branch -M main
git remote add origin https://github.com/你的帳號/lmdsss-site.git
git push -u origin main
```

### 第 3 步：開啟 GitHub Pages

1. 進入 repo → 上方「Settings」→ 左邊「Pages」
2. 「Source」選擇 **GitHub Actions**
3. 回到上方「Actions」頁籤 → 若有提示，按「I understand… enable them」啟用
4. 左側點「同步 Substack 文章並部署網站」→ 右側「Run workflow」→ 綠色按鈕執行一次

幾分鐘後，網站就會上線在：

```
https://你的帳號.github.io/lmdsss-site/
```

### 第 4 步（可選）：使用自己的網域

在 Settings → Pages → Custom domain 填入你們購買的網域（例如 `lmdsss.tw`），並依照指示到網域商設定 DNS。

---

## 🔄 之後怎麼更新文章？

**什麼都不用做。** 你們照常在 Substack 發文，GitHub 每天早上 6 點（台灣時間）會自動：

1. 檢查 Substack 有沒有新文章
2. 有的話抓下來、轉成網頁
3. 自動重新部署網站

想立刻同步，也可以到 repo 的 Actions 頁面手動按「Run workflow」。

## ✍️ 想手動加一篇只放網站、不放 Substack 的文章？

1. 在 `content/` 新增一個檔案，命名為 `2026-08-01-my-post.md`（日期-代稱）
2. 開頭照這個格式寫：

```
---
title: 文章標題
subtitle: 一句話摘要（可留空）
date: 2026-08-01
author: 陳沛穎
---

這裡開始用 Markdown 寫內文……
```

3. 上傳到 GitHub 的 `content/` 資料夾，網站會自動重建。

## 🖥️ 在自己電腦上預覽（可選）

需要 Python 3：

```bash
pip install -r requirements.txt
python3 scripts/build.py      # 產生網頁
open index.html               # 用瀏覽器打開預覽
```
