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

def _strip_tags(t):
    return " ".join(re.sub(r"<[^>]+>", " ", t or "").split())

NEW_ARTICLES = [
 {"slug": "how-to-pick-ai-web-games",
  "title": "AI 網頁遊戲怎麼挑？從本站 631 款收錄整理出的 5 個判斷方法",
  "date": "2026-12-22",
  "body": """<p>史萊姆的洞穴截至 2026 年 12 月 22 日收錄了 631 款 AI 網頁遊戲，全部免下載、點開瀏覽器就能玩。但選擇太多反而帶來一個新問題：不知道從哪一款開始。這篇文章把本站每天查證時用的判斷方法整理出來，玩家照著做，三分鐘就能決定一款遊戲值不值得繼續玩。</p>
<p>第一，先看語言。631 款裡英文 286 款、繁體中文 154 款、簡體中文 86 款、日文 21 款、韓文 7 款，其餘是多語言或小語種。介面語言看不懂，再好玩的遊戲也玩不下去。先從自己看得懂的語言下手，語言篩選器就是為此而設。英文遊戲通常數量最多、題材最廣；繁中遊戲則是在地題材與同人改編的大本營。</p>
<p>第二，看有沒有公開數據。631 款裡只有 188 款附公開數據（遊玩次數、按讚數、討論量或同時在線），其餘標示「數據未公開」。有數字不代表一定好玩，但至少代表有人玩過、被討論過，踩雷機率低很多。完全沒有任何公開痕跡的遊戲，不是不收，而是要靠自己的三分鐘試玩來判斷。</p>
<p>第三，看 AI 證據是不是作者自己說的。本站只收錄作者原站明言 AI 協作開發的作品，例如「Made by Claude」「built with AI」這類寫在作者自己頁面上的話。631 款裡標註 Claude 的有 244 款、GPT 77 款、TRAE 23 款，另有 257 款作者沒公開用什麼模型，本站就標示未公開，不猜。作者敢把 AI 寫出來，通常也代表他對作品有一定信心。</p>
<p>第四，自己玩三分鐘。點開之後不要先看畫面漂不漂亮，先檢查三件事：移動順不順、目標清不清楚、第一次回饋來得快不快。好玩的遊戲通常三十秒內就讓你知道自己在做什麼、做對了有什麼回饋。如果三分鐘還不知道目標是什麼，再精緻的畫面也留不住人。</p>
<p>第五，只進作者原站。這一點本站在每一篇安全提醒裡都寫：本站的遊玩連結一律指向作者本人網站。搜尋結果裡排在前面的不一定是原站，長得很像、要求登入或下載執行檔的幾乎都是複製站。養成習慣：從本站卡片點進去，或認明作者在社群公布的連結。</p>
<p>最後，沒有一款遊戲適合所有人。動作類 191 款最多，喜歡刺激就從這裡找；想放鬆就看休閒小品 127 款；想慢慢經營就看模擬經營 110 款。先用分類與語言縮小範圍，再用上面五個方法挑，631 款就不會是負擔，而是一座每天都在長大的遊樂場。</p>"""},
 {"slug": "why-ai-web-games-wont-load",
  "title": "為什麼有些 AI 遊戲打不開？失效連結、區域阻擋與複製站的檢查清單",
  "date": "2026-12-22",
  "body": """<p>本站每天查證遊玩連結，最常遇到的狀況不是遊戲不好玩，而是遊戲打不開。打不開的原因有好幾種，有些是遊戲真的沒了，有些只是你被擋在門外，還有些是有人故意設了陷阱。這篇文章把本站實際遇過的狀況整理成檢查清單。</p>
<p>第一種是作者下架或部署停用。最直接的例子是《Soccar》，它的 Vercel 站點回傳 402，部署已經停用，怎麼試都玩不了；《勇者不夠》的 itch 頁面回傳 404，作者已經把頁面下架。這兩款本站都已經下架處理，收錄數也跟著扣掉。AI 遊戲很多是個人作品，作者可能換平台、可能棄坑，連結失效是這個領域的常態，不是本站沒查證。</p>
<p>第二種是區域阻擋。有些託管在 TRAE 平台的遊戲，從特定地區打開會看到「抱歉，您当前区域不支持访问」，這是平台擋地區，不是遊戲壞掉，也不是你的網路有問題。本站查證時遇到這種狀況不會立刻下架，因為台灣的玩家可能打得開。反過來說，你在台灣打不開、別人打得開，也可能是同一個原因。</p>
<p>第三種是 Cloudflare 之類的防護擋人。有些作者網站會對機房 IP 或爬蟲顯示驗證畫面，一般家用網路的使用者完全不受影響。這也是本站不用自動化程式判定生死的原因：程式說打不開，不等於人打不開；一定要對照作者最近的發文與社群動態，確認遊戲還在營運，才做決定。</p>
<p>第四種最危險：複製站。熱門遊戲一出來，很快就有人架一個長得很像的站，名字只差一個字，畫面幾乎一樣，目的卻是騙你輸入帳號密碼、下載不明檔案或點進詐騙頁面。真正的作者原站通常有幾個特徵：網址穩定、頁面上找得到作者的社群帳號、遊戲本身就是主角，一進去不會先跳一堆視窗要你做別的事。</p>
<p>遇到打不開的遊戲，照這五項檢查：第一，看網址是不是作者原站；第二，換個網路或裝置試一次，排除區域與防護問題；第三，去作者的社群看最近有沒有發文，確認遊戲還在營運；第四，絕對不要為了玩遊戲輸入密碼或下載執行檔；第五，回本站找同一款遊戲，本站的連結就是查證過的作者原站，如果本站已經下架，代表查證後確認玩不了了。</p>
<p>AI 讓做遊戲變得容易，也讓仿冒變得容易。打不開不一定是壞事，有時候是網站幫你擋掉了一個陷阱。多花三秒鐘確認網址，開心才能長久。</p>"""},
]

def metrics_html(g):
    rows = []
    for label, key in [("遊玩次數","plays"),("按讚數","likes"),("討論量","discussion"),("同時在線","peakOnline")]:
        if g.get(key): rows.append(f"<li>{label}：{g[key]:,}</li>")
    if not rows: return "<p>公開熱度數據未公開。本站只列查得到的數字，查不到就標示未公開，不編造。</p>"
    src = f"<p>數據來源：{esc(g.get('metricsSource'))}（查證日期 {esc(g.get('metricsAsOf'))}）</p>" if g.get("metricsSource") else ""
    return "<ul>" + "".join(rows) + "</ul>" + src

def build_news(urls):
    """Generate /news/ list page + /news/<slug>/ single pages from news.json."""
    np = os.path.join(ROOT, "news.json")
    if not os.path.exists(np):
        return urls
    news = json.load(open(np, encoding="utf-8"))
    for n in news:
        slug = n["slug"]
        play = (f'<p><a class="play" href="{esc(n["playUrl"])}" target="_blank" rel="noopener noreferrer">'
                f'立即開始遊玩</a></p>') if n.get("playUrl") else ""
        body = f"""<h1>{esc(n['title'])}</h1>
<p>作者：熊半仙 · {esc(n['date'])} · 來源：<a href="{esc(n['sourceUrl'])}" target="_blank" rel="noopener noreferrer">{esc(n['source'])}</a></p>
<p>{esc(n['summary'])}</p>
<h2>本站觀點</h2><p>{esc(n['slimuNote'])}</p>
{play}
<p><a href="/news/">← 回 AI 遊戲新聞列表</a></p>"""
        ld = [{"@type": "NewsArticle", "headline": n["title"],
               "datePublished": n["date"],
               "author": {"@type": "Person", "name": "熊半仙"},
               "mainEntityOfPage": f"{SITE}/news/{slug}/",
               "articleBody": (n["summary"] + " " + n["slimuNote"])[:1000]}]
        desc = (n["title"] + "。" + _strip_tags(n["summary"]))[:160]
        d = os.path.join(ROOT, "news", slug); os.makedirs(d, exist_ok=True)
        open(os.path.join(d, "index.html"), "w", encoding="utf-8").write(
            page(n["title"] + " - 史萊姆的洞穴", desc, body, f"{SITE}/news/{slug}/", ld))
        urls.append(f"{SITE}/news/{slug}/")
    items = "".join(
        f'<li><a href="/news/{esc(n["slug"])}/">{esc(n["title"])}</a>（{esc(n["date"])}）'
        f' — {esc(n["summary"][:80])}…</li>' for n in news)
    list_body = f"""<h1>AI 遊戲新聞</h1>
<p>每天精選 3–5 則 AI 遊戲新聞，每則都有本站原創評論與查證，並標明來源與日期。只挑值得上站的事件，不轉貼整檔新聞稿。</p>
<ul>{items}</ul>
<p><a href="/">← 回史萊姆的洞穴首頁看更多 AI 遊戲</a></p>"""
    list_ld = [{"@type": "ItemList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "url": f"{SITE}/news/{n['slug']}/",
         "name": n["title"]} for i, n in enumerate(news)]}]
    d = os.path.join(ROOT, "news"); os.makedirs(d, exist_ok=True)
    open(os.path.join(d, "index.html"), "w", encoding="utf-8").write(
        page("AI 遊戲新聞 - 史萊姆的洞穴",
             "每天精選 3–5 則 AI 遊戲新聞，每則都有本站原創評論與查證，並標明來源與日期。",
             list_body, f"{SITE}/news/", list_ld))
    urls.append(f"{SITE}/news/")
    return urls

def main():
    s = open(os.path.join(ROOT, "index.html"), encoding="utf-8").read()
    games = json.loads(re.search(r"const GAMES\s*=\s*(\[.*?\]);", s, re.S).group(1))
    reviews = {}
    rp = os.path.join(ROOT, "reviews.json")
    if os.path.exists(rp):
        for r in json.load(open(rp, encoding="utf-8")): reviews[r["id"]] = r
    by_id = {g["id"]: g for g in games}
    # standalone article pages: existing homepage articles + new long-form articles
    home_articles = []
    for m in re.finditer(r'<details id="(article-[^"]+)"><summary>(.*?)</summary><div class="art-meta">([^<]+)</div><article[^>]*>(.*?)</article></details>', s, re.S):
        home_articles.append({"slug": m.group(1)[8:], "title": _strip_tags(m.group(2)),
                              "date": m.group(3).split("·")[0].strip(), "body": m.group(4)})
    articles = home_articles + NEW_ARTICLES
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
    # about page: expanded E-E-A-T version with live counts and article index
    import datetime as _dt
    _today = _dt.date.today().isoformat()
    _art_links = "".join(f'<li><a href="/article/{a["slug"]}/">{esc(a["title"])}</a>（{esc(a["date"])}）</li>' for a in articles)
    _about_body = f"""<h1>關於我們</h1>
<p>史萊姆的洞穴是專門介紹 AI 網頁遊戲的網站，由熊半仙經營。截至 {_today}，本站已收錄 {len(games)} 款 AI 網頁遊戲、原創評測詳情頁 {len(reviews)} 頁，全部免下載、點開瀏覽器就能玩。我們每天蒐集新作品，依類型、語言與 AI 模型分類，做排行榜與介紹，讓玩家不用大海撈針，就能找到值得點開的一款。</p>
<h2>經營者是誰</h2><p>本站由熊半仙一人經營與維護。每天的工作是固定的：中午蒐集新出現的 AI 網頁遊戲，用真實瀏覽器一個一個打開確認、查證作者的 AI 開發證據，通過了才收錄；晚上在 Threads、Instagram、Facebook 與 YouTube 發布當天的遊戲介紹與短影片。站上的每一款遊戲、每一篇評測、每一個數字，都是這樣一手查過的，不是自動抓來的清單。</p>
<h2>收錄標準</h2><p>只收錄 AI 協作開發、免下載可在瀏覽器遊玩的遊戲，遊玩連結一律使用作者本人網站。封面優先使用作者預覽圖，沒有才截圖補上，絕不用假圖、不用別款遊戲的圖。要求登入帳號或下載執行檔的遊戲不收；商業私服與推廣文不收；連結失效確認打不開的遊戲會下架，收錄數跟著扣掉。</p>
<h2>公開數據查證原則</h2><p>排行榜與遊戲數據只列查得到的公開數字（遊玩人次、按讚數、討論量、同時在線），每筆附來源與查證日期；查不到的標示「數據未公開」，不編造、不估算灌水。有些遊戲用 Cloudflare 或區域限制擋住自動化檢查，我們會對照作者最近的發文再做判斷，不會憑一次程式檢查就下架一款還活著的遊戲。這是本站建立信任的核心原則。</p>
<h2>本站能給你什麼</h2><p>除了目錄與排行榜，本站提供三種別處沒有的東西：第一，每一款收錄的遊戲都有人工查證的 AI 開發證據；第二，原創評測詳情頁，由經營者親自寫玩法指南、AI 開發亮點與實測點評；第三，長期觀察文章，從收錄數據看 AI 遊戲正在變成什麼樣子。我們的目標是做 AI 網頁遊戲玩家的第一站：想玩、想知道今天有什麼新遊戲、想知道怎麼做一款 AI 遊戲，都可以在這裡找到答案。</p>
<h2>精選文章</h2><ul>{_art_links}</ul>
<h2>聯絡與投稿</h2><p>投稿 AI 遊戲、數據勘誤、版權問題，請見<a href="/contact.html">聯絡我們</a>。附上作者原站連結的遊戲，查證後會收錄進站。</p>
<h2>About Us</h2><p>The Slime Cave is a daily-updated index of AI-made web games, curated by 熊半仙. As of {_today} we list {len(games)} games with {len(reviews)} original review pages. Every game is opened in a real browser and verified against the author's own statement of AI-assisted development before listing. We classify games by genre, language and AI model, and only publish verifiable public metrics with sources and dates.</p>"""
    comp["about.html"] = ("關於我們 - 史萊姆的洞穴", _about_body)
    for name, (t, b) in comp.items():
        open(os.path.join(ROOT, name), "w", encoding="utf-8").write(page(t, t, b, f"{SITE}/{name}"))
    # standalone article pages (homepage articles + new long-form articles)
    for a in articles:
        a_ld = {"@type": "Article", "headline": a["title"],
                "author": {"@type": "Person", "name": "熊半仙"},
                "datePublished": a["date"], "articleBody": _strip_tags(a["body"])}
        a_body = f"""<h1>{esc(a['title'])}</h1><p>作者：熊半仙 · {esc(a['date'])}</p>{a['body']}
<p><a href="/">← 回史萊姆的洞穴首頁看更多 AI 遊戲</a></p>"""
        a_desc = (a["title"] + "。" + _strip_tags(a["body"]))[:160]
        d = os.path.join(ROOT, "article", a["slug"]); os.makedirs(d, exist_ok=True)
        open(os.path.join(d, "index.html"), "w", encoding="utf-8").write(
            page(a["title"] + " - 史萊姆的洞穴", a_desc, a_body, f"{SITE}/article/{a['slug']}/", [a_ld]))
        urls.append(f"{SITE}/article/{a['slug']}/")
    urls = build_news(urls)
    # sitemap (lastmod = build date; priority by page type)
    import datetime
    today = datetime.date.today().isoformat()
    def _prio(u):
        if u == f"{SITE}/": return "1.0"
        if u in (f"{SITE}/zh-cn/", f"{SITE}/en/", f"{SITE}/ja/", f"{SITE}/ko/", f"{SITE}/fr/"): return "0.9"
        if "/game/" in u: return "0.8"
        if "/article/" in u: return "0.7"
        if "/news/" in u: return "0.7"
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
