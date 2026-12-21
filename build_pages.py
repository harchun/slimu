#!/usr/bin/env python3
"""Generate game detail pages, compliance pages, extra articles, sitemap.
Run after editing index.html / reviews data. Reads GAMES from index.html,
reviews from reviews.json (in repo), writes game/<slug>/index.html etc.
"""
import re, json, os, html, glob

ROOT = os.path.dirname(os.path.abspath(__file__))
SITE = "https://slimu.app"
CSS = """body{margin:0;background:#050b18;color:#e6f0ff;font-family:system-ui,-apple-system,'Noto Sans TC',sans-serif;line-height:1.85}
.wrap{max-width:860px;margin:0 auto;padding:24px 18px 60px}
a{color:#39d5ff}h1{font-size:30px;line-height:1.4}h2{margin-top:34px;color:#8dff57}
img.cover{width:100%;border-radius:14px;aspect-ratio:16/9;object-fit:cover}
.play{display:inline-block;background:#8dff57;color:#06130a;font-weight:700;padding:12px 26px;border-radius:10px;text-decoration:none;margin:14px 0}
.tag{display:inline-block;border:1px solid #2b4a73;border-radius:999px;padding:2px 12px;margin:2px;font-size:13px;color:#bcd7f5}
.card{background:#0a1730;border:1px solid #1d3a5f;border-radius:12px;padding:16px 20px;margin:14px 0}
.rel{display:grid;grid-template-columns:repeat(auto-fill,minmax(180px,1fr));gap:12px}
.rel a{background:#0a1730;border:1px solid #1d3a5f;border-radius:10px;padding:10px;text-decoration:none;color:#e6f0ff}
.rel img{width:100%;aspect-ratio:16/9;object-fit:cover;border-radius:6px}
footer{margin-top:50px;color:#8aa6c4;font-size:14px}"""

def esc(s): return html.escape(str(s or ""), quote=True)

PLACEHOLDER_ALT = "封面待補（缺圖示意，非遊戲截圖）"
def _fallback(title):
    return "this.onerror=null;this.src='/placeholder.svg';this.alt='" + esc(title) + " " + PLACEHOLDER_ALT + "'"
def cover_img(g, cls="cover"):
    if g.get("img"):
        return '<img class="%s" src="%s" alt="%s 遊戲畫面" loading="lazy" onerror="%s">' % (cls, esc(g["img"]), esc(g["title"]), _fallback(g["title"]))
    return '<img class="%s" src="/placeholder.svg" alt="%s %s" title="%s" loading="lazy">' % (cls, esc(g["title"]), PLACEHOLDER_ALT, PLACEHOLDER_ALT)
def rel_img(x):
    if x.get("img"):
        return '<img src="%s" alt="%s" loading="lazy" onerror="%s">' % (esc(x["img"]), esc(x["title"]), _fallback(x["title"]))
    return '<img src="/placeholder.svg" alt="%s %s" title="%s" loading="lazy">' % (esc(x["title"]), PLACEHOLDER_ALT, PLACEHOLDER_ALT)

def page(title, desc, body, canonical, jsonld=None, noindex=False, lang="zh-Hant-TW"):
    if isinstance(jsonld, list):
        jsonld = {"@context": "https://schema.org", "@graph": jsonld}
    ld = f'<script type="application/ld+json">{json.dumps(jsonld, ensure_ascii=False)}</script>' if jsonld else ""
    robots = '<meta name="robots" content="noindex">' if noindex else ""
    return f"""<!DOCTYPE html><html lang="{lang}"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)}</title><meta name="description" content="{esc(desc)}">{robots}
<link rel="canonical" href="{canonical}">
<meta property="og:type" content="website"><meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}"><meta property="og:url" content="{canonical}">
<meta property="og:image" content="{SITE}/og.png"><link rel="icon" href="/favicon.svg"><script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-6960658220806277" crossorigin="anonymous"></script>{ld}
<style>{CSS}</style></head><body><div class="wrap">
<header><a href="/"><img src="/logo.svg" alt="史萊姆的洞穴" style="height:44px"></a></header>
{body}
<footer>© 2026 <a href="https://www.instagram.com/xiongds0707/" target="_blank" rel="noopener noreferrer">熊半仙</a> 版權所有 ·
<a href="/about.html">關於我們</a> · <a href="/privacy.html">隱私權政策</a> ·
<a href="/disclaimer.html">免責聲明</a> · <a href="/contact.html">聯絡我們</a></footer>
</div></body></html>"""

def metrics_html(g):
    rows = []
    for label, key in [("遊玩次數","plays"),("按讚數","likes"),("討論量","discussion"),("同時在線","peakOnline")]:
        if g.get(key): rows.append(f"<li>{label}：{g[key]:,}</li>")
    if not rows: return "<p>公開熱度數據未公開。本站只列查得到的數字，查不到就標示未公開，不編造。</p>"
    src = f"<p>數據來源：{esc(g.get('metricsSource'))}（查證日期 {esc(g.get('metricsAsOf'))}）</p>" if g.get("metricsSource") else ""
    return "<ul>" + "".join(rows) + "</ul>" + src

def main():
    s = open(os.path.join(ROOT, "index.html"), encoding="utf-8").read()
    games = json.loads(re.search(r"const GAMES\s*=\s*(\[.*?\]);", s, re.S).group(1))
    reviews = {}
    rp = os.path.join(ROOT, "reviews.json")
    if os.path.exists(rp):
        for r in json.load(open(rp, encoding="utf-8")): reviews[r["id"]] = r
    by_id = {g["id"]: g for g in games}
    urls = [f"{SITE}/", f"{SITE}/zh-cn/", f"{SITE}/en/", f"{SITE}/ja/", f"{SITE}/ko/", f"{SITE}/fr/"]
    for name in ["about.html","privacy.html","disclaimer.html","contact.html"]:
        urls.append(f"{SITE}/{name}")
    slug_of = {}
    for g in games:
        r = reviews.get(g["id"])
        if not r: continue
        slug = r["slug"]; slug_of[g["id"]] = slug
        related = [x for x in games if x["id"] != g["id"] and x["category"] == g["category"]][:4]
        rel_html = "".join(
            f'<a href="/game/{reviews[x["id"]]["slug"]}/">{rel_img(x)}{esc(x["title"])}</a>'
            if x["id"] in reviews else
            f'<a href="/?game={x["id"]}">{rel_img(x)}{esc(x["title"])}</a>'
            for x in related)
        title = f"《{g['title']}》免費線上玩｜玩法介紹、操作攻略與玩家數據 - 史萊姆的洞穴"
        desc = (f"{g['title']}：{g.get('tagline') or ''} "
                f"{g.get('category')}網頁遊戲，支援{g.get('language')}，免下載即開即玩，"
                f"查看玩法攻略、編輯實測點評與公開數據。")[:160]
        body = f"""<h1>《{esc(g['title'])}》免費線上玩</h1>
<p>{esc(g.get('tagline'))}</p>
{cover_img(g)}
<div><span class="tag">{esc(g.get('category'))}</span><span class="tag">{esc(g.get('language'))}</span>
<span class="tag">{esc(g.get('platform'))}</span><span class="tag">{esc(g.get('priceNote') or '免費')}</span></div>
<a class="play" href="{esc(g.get('playUrl'))}" target="_blank" rel="noopener noreferrer">立即開始遊玩</a>
<h2>遊戲介紹</h2><p>{esc(g.get('intro'))}</p>
<h2>玩法與操作指南</h2><p>{esc(r['gameplayGuide'])}</p>
<h2>AI 開發亮點</h2><p>{esc(r['aiHighlight'])}</p><p>作者：{esc(g.get('author'))}</p>
<h2>編輯實測點評</h2><p>{esc(r['editorReview'])}</p>
<div class="card"><b>優點</b><ul>{''.join(f'<li>{esc(p)}</li>' for p in r['pros'])}</ul>
<b>缺點（編輯觀察）</b><ul>{''.join(f'<li>{esc(c)}</li>' for c in r['cons'])}</ul></div>
<h2>玩家數據</h2>{metrics_html(g)}
<h2>相關推薦</h2><div class="rel">{rel_html}</div>
<p><a href="/">← 回史萊姆的洞穴首頁看更多 AI 遊戲</a></p>"""
        vg = {"@type":"VideoGame","name":g["title"],
              "genre":g.get("category"),"gamePlatform":"Web Browser","inLanguage":g.get("language"),
              "author":{"@type":"Person","name":g.get("author")},
              "offers":{"@type":"Offer","price":"0","priceCurrency":"TWD"},
              "url":f"{SITE}/game/{slug}/","image":g.get("img")}
        review = {"@type":"Review","itemReviewed":{"@type":"VideoGame","name":g["title"],"url":f"{SITE}/game/{slug}/"},
              "author":{"@type":"Person","name":"熊半仙"},
              "reviewBody":r["editorReview"],
              "positiveNotes":{"@type":"ItemList","itemListElement":r["pros"]},
              "negativeNotes":{"@type":"ItemList","itemListElement":r["cons"]}}
        faq = {"@type":"FAQPage","mainEntity":[
              {"@type":"Question","name":f"《{g['title']}》怎麼玩？",
               "acceptedAnswer":{"@type":"Answer","text":r["gameplayGuide"]}},
              {"@type":"Question","name":f"《{g['title']}》值得玩嗎？",
               "acceptedAnswer":{"@type":"Answer","text":r["editorReview"]}}]}
        ld = [vg, review, faq]
        d = os.path.join(ROOT, "game", slug); os.makedirs(d, exist_ok=True)
        open(os.path.join(d, "index.html"), "w", encoding="utf-8").write(
            page(title, desc, body, f"{SITE}/game/{slug}/", ld))
        urls.append(f"{SITE}/game/{slug}/")
    # compliance pages
    comp = {
 "about.html": ("關於我們 - 史萊姆的洞穴", """<h1>關於我們</h1>
<p>史萊姆的洞穴是專門介紹 AI 網頁遊戲的網站，由熊半仙經營。我們每天蒐集新開發的 AI 遊戲，依類型、語言與 AI 模型分類，做排行榜與介紹，讓玩家免下載、點開瀏覽器就能玩。</p>
<h2>收錄標準</h2><p>只收錄 AI 協作開發、免下載可在瀏覽器遊玩的遊戲，遊玩連結一律使用作者本人網站。封面優先使用作者預覽圖，沒有才截圖補上，絕不用假圖。</p>
<h2>公開數據查證原則</h2><p>排行榜與遊戲數據只列查得到的公開數字，每筆附來源與查證日期；查不到的標示「數據未公開」，不編造、不估算灌水。這是本站建立信任的核心原則。</p>
<h2>About Us</h2><p>The Slime Cave is a daily-updated index of AI-made web games, curated by 熊半仙. We classify games by genre, language and AI model, and only publish verifiable public metrics with sources and dates.</p>"""),
 "privacy.html": ("隱私權政策 - 史萊姆的洞穴", """<h1>隱私權政策</h1>
<p>本站為靜態網站，不要求註冊會員，不收集姓名、信箱等個人資料。</p>
<h2>Cookie 與 localStorage</h2><p>本站使用瀏覽器 localStorage 保存你的收藏、最近玩過、推薦清單與語言偏好，這些資料只存在你的裝置上，不會上傳到本站伺服器；清除瀏覽器資料即可刪除。</p>
<h2>第三方服務</h2><p>本站可能使用 Google AdSense 顯示廣告，Google 及其合作夥伴可能使用 Cookie 依你的瀏覽紀錄投放廣告，你可至 <a href="https://adssettings.google.com" target="_blank" rel="noopener noreferrer">Google 廣告設定</a> 停用個人化廣告，或至 <a href="https://www.aboutads.info/choices/" target="_blank" rel="noopener noreferrer">aboutads.info</a> 停用第三方供應商的 Cookie；Google 如何使用資料請見 <a href="https://policies.google.com/technologies/partner-sites" target="_blank" rel="noopener noreferrer">Google 合作夥伴網站政策</a>。本站可能使用 Google Analytics 收集匿名流量數據（頁面瀏覽、裝置類型等），不識別個人身分。</p>
<h2>外部連結</h2><p>本站連結至各遊戲作者網站，該等網站的隱私作法與本站無關，請自行查閱。</p>
<h2>Privacy Policy</h2><p>We do not require accounts or collect personal data. Favorites, recent plays and language preferences are stored in your browser's localStorage only. We may use Google AdSense (which may use cookies for ad personalization) and Google Analytics for anonymous traffic statistics.</p>"""),
 "disclaimer.html": ("免責聲明與版權聲明 - 史萊姆的洞穴", """<h1>免責聲明與版權聲明</h1>
<p>本站收錄之所有遊戲，其著作權與商標權均歸原開發者或權利人所有。本站僅提供資訊索引、介紹與評測，不持有、不託管任何遊戲本體，遊玩連結均指向作者原站。</p>
<p>遊戲內容、可用性與數據由原作者負責，本站查證公開數據時已附來源與日期，但不保證即時正確。遊玩前請確認進入的是作者原站；要求登入帳號或下載執行檔的複製站請勿使用。</p>
<h2>版權下架聯繫</h2><p>若您是權利人，認為本站介紹或封面圖侵害您的權益，請透過聯絡頁面與我們聯繫，我們會盡速移除或更正。</p>
<h2>Disclaimer</h2><p>All games belong to their respective creators. This site only provides indexing, introductions and reviews, linking to the original authors' websites. Rights holders may contact us for removal or correction.</p>"""),
 "contact.html": ("聯絡我們 - 史萊姆的洞穴", """<h1>聯絡我們</h1>
<p>投稿 AI 遊戲、數據勘誤、版權問題，歡迎透過以下管道聯繫：</p>
<ul><li>Threads（脆）：<a href="https://www.threads.com/@xiongds0707" target="_blank" rel="noopener noreferrer">@xiongds0707</a> 留言或私訊</li>
<li>Instagram：<a href="https://www.instagram.com/xiongds0707/" target="_blank" rel="noopener noreferrer">@xiongds0707</a></li>
<li>GitHub Issues：<a href="https://github.com/harchun/slimu/issues" target="_blank" rel="noopener noreferrer">harchun/slimu</a>（投稿與勘誤可用站內表單預填）</li></ul>
<p>還有沒收錄到的 AI 遊戲，也歡迎通知我們，附上作者原站連結，我們查證後會收錄進站。</p>
<h2>Contact</h2><p>Reach us via Threads or Instagram @xiongds0707, or open an issue on GitHub (harchun/slimu) for submissions, corrections and copyright requests.</p>"""),
    }
    for name, (t, b) in comp.items():
        open(os.path.join(ROOT, name), "w", encoding="utf-8").write(page(t, t, b, f"{SITE}/{name}"))
    # sitemap (lastmod = build date; priority by page type)
    import datetime
    today = datetime.date.today().isoformat()
    def _prio(u):
        if u == f"{SITE}/": return "1.0"
        if u in (f"{SITE}/zh-cn/", f"{SITE}/en/", f"{SITE}/ja/", f"{SITE}/ko/", f"{SITE}/fr/"): return "0.9"
        if "/game/" in u: return "0.8"
        return "0.5"
    sm = ['<?xml version="1.0" encoding="UTF-8"?>',
          '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for u in urls:
        sm.append(f"<url><loc>{u}</loc><lastmod>{today}</lastmod><changefreq>daily</changefreq><priority>{_prio(u)}</priority></url>")
    sm.append("</urlset>")
    open(os.path.join(ROOT, "sitemap.xml"), "w", encoding="utf-8").write("\n".join(sm))
    json.dump(slug_of, open(os.path.join(ROOT, "game-slugs.json"), "w"), ensure_ascii=False)
    print("pages:", len(slug_of), "urls:", len(urls))

if __name__ == "__main__":
    main()
