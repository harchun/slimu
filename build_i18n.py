#!/usr/bin/env python3
"""Generate per-language paths for slimu.app from root index.html.

Daily sync flow: update root index.html (games data etc.), then run
`python3 build_i18n.py` in this directory. It (idempotently) patches the
root page's language routing, regenerates en/ ja/ ko/ fr/ zh-cn/ pages,
rewrites sitemap.xml, and keeps README instructions. Then snapshot-push
all files including the language subdirectories.
"""
import os, re, json

ROOT = os.path.dirname(os.path.abspath(__file__))
BASE = "https://slimu.app"

LANGS = {
    "zh-Hant": {"path": "/", "dir": None, "html": "zh-Hant-TW", "hreflang": "zh-Hant",
        "site": "史萊姆的洞穴",
        "title": "史萊姆的洞穴｜AI 遊戲介紹站 — 每天蒐集新 AI 網頁遊戲",
        "desc": "史萊姆的洞穴專門蒐集與介紹 AI 協作開發的網頁遊戲：免下載點開就能玩，依類型分類、公開數據排行榜、倖存者系列專區，收錄繁中、英文、日文、韓文等國際作品。",
        "ogtitle": "史萊姆的洞穴｜AI 遊戲介紹站",
        "ogdesc": "每天蒐集新 AI 網頁遊戲：分類、排行榜、倖存者系列，免下載點開就能玩。",
        "keywords": "AI遊戲,AI網頁遊戲,史萊姆的洞穴,倖存者系列,臺北狂飆,80億分之1,免費網頁遊戲"},
    "zh-Hans": {"path": "/zh-cn/", "dir": "zh-cn", "html": "zh-Hans", "hreflang": "zh-Hans",
        "site": "史莱姆的洞穴",
        "title": "史莱姆的洞穴｜AI 游戏介绍站 — 每天搜集新 AI 网页游戏",
        "desc": "史莱姆的洞穴专门搜集与介绍 AI 协作开发的网页游戏：免下载点开就能玩，依类型分类、公开数据排行榜、幸存者系列专区，收录繁中、英文、日文、韩文等国际作品。",
        "ogtitle": "史莱姆的洞穴｜AI 游戏介绍站",
        "ogdesc": "每天搜集新 AI 网页游戏：分类、排行榜、幸存者系列，免下载点开就能玩。",
        "keywords": "AI游戏,AI网页游戏,史莱姆的洞穴,幸存者系列,免费网页游戏"},
    "en": {"path": "/en/", "dir": "en", "html": "en", "hreflang": "en",
        "site": "The Slime Cave",
        "title": "The Slime Cave | AI Game Directory — New AI Web Games Daily",
        "desc": "The Slime Cave collects and introduces AI-made web games: no downloads, play in your browser. Categories, rankings from public data, a Survivors section, and games in Chinese, English, Japanese, Korean and more.",
        "ogtitle": "The Slime Cave | AI Game Directory",
        "ogdesc": "New AI web games collected daily: categories, rankings, Survivors section. No downloads, play in your browser.",
        "keywords": "AI games,AI web games,The Slime Cave,free browser games,survivor games"},
    "ja": {"path": "/ja/", "dir": "ja", "html": "ja", "hreflang": "ja",
        "site": "スライムの洞窟",
        "title": "スライムの洞窟｜AIゲーム紹介サイト — 新しいAIウェブゲームを毎日収集",
        "desc": "スライムの洞窟はAIで作られたウェブゲームを収集・紹介するサイトです。ダウンロード不要でブラウザですぐ遊べます。カテゴリ分類、公開データのランキング、サバイバー系特集、中国語・英語・日本語・韓国語などの作品を収録。",
        "ogtitle": "スライムの洞窟｜AIゲーム紹介サイト",
        "ogdesc": "新しいAIウェブゲームを毎日収集。カテゴリ、ランキング、サバイバー系。ダウンロード不要。",
        "keywords": "AIゲーム,AIウェブゲーム,スライムの洞窟,無料ブラウザゲーム"},
    "ko": {"path": "/ko/", "dir": "ko", "html": "ko", "hreflang": "ko",
        "site": "슬라임의 동굴",
        "title": "슬라임의 동굴｜AI 게임 소개 사이트 — 새 AI 웹게임 매일 수집",
        "desc": "슬라임의 동굴은 AI로 만든 웹게임을 수집하고 소개하는 사이트입니다. 다운로드 없이 브라우저에서 바로 플레이. 카테고리 분류, 공개 데이터 랭킹, 서바이버 시리즈 특집, 중국어·영어·일본어·한국어 등 국제 작품 수록.",
        "ogtitle": "슬라임의 동굴｜AI 게임 소개 사이트",
        "ogdesc": "새 AI 웹게임을 매일 수집. 카테고리, 랭킹, 서바이버 시리즈. 다운로드 없이 바로 플레이.",
        "keywords": "AI 게임,AI 웹게임,슬라임의 동굴,무료 브라우저 게임"},
    "fr": {"path": "/fr/", "dir": "fr", "html": "fr", "hreflang": "fr",
        "site": "La Grotte du Slime",
        "title": "La Grotte du Slime | Annuaire de jeux IA — Nouveaux jeux web IA chaque jour",
        "desc": "La Grotte du Slime collecte et présente des jeux web créés avec l’IA : sans téléchargement, jouez dans le navigateur. Catégories, classements basés sur des données publiques, section Survivors, jeux en chinois, anglais, japonais, coréen et plus.",
        "ogtitle": "La Grotte du Slime | Annuaire de jeux IA",
        "ogdesc": "De nouveaux jeux web IA collectés chaque jour : catégories, classements, section Survivors. Sans téléchargement.",
        "keywords": "jeux IA,jeux web IA,La Grotte du Slime,jeux navigateur gratuits"},
}

FAQ = {
 "zh-Hant": None,  # keep original
 "zh-Hans": [("史莱姆的洞穴是什么？","专门搜集与介绍 AI 协作开发网页游戏的网站，收录免下载、点开浏览器就能玩的作品，依类型分类并以公开数据做排行榜，每天更新。"),
   ("排行榜数据从哪里来？","只使用查得到的公开数据（游玩人次、按赞数、讨论量、同时在线），每笔附来源与查证日期；查不到的标示「数据未公开」，不编造。"),
   ("玩这些游戏安全吗？","本站只连结作者本人网站。要求登入帐号或下载执行档的游戏不要玩，复制站也不要进。")],
 "en": [("What is The Slime Cave?","A directory of AI-made web games you can play right in your browser with no downloads, organized by category with rankings from public data, updated daily."),
   ("Where does the ranking data come from?","Only verifiable public data (plays, likes, discussion, concurrent players), each with a source and check date. Unknown figures are marked as not published, never invented."),
   ("Are these games safe to play?","We only link to the authors' own sites. Don't play games that ask you to log in or download executables, and avoid copycat sites.")],
 "ja": [("スライムの洞窟とは？","AIで作られたウェブゲームを収集・紹介するサイトです。ダウンロード不要でブラウザですぐ遊べる作品をカテゴリ別に整理し、公開データでランキングを作成、毎日更新しています。"),
   ("ランキングのデータはどこから？","確認できる公開データ（プレイ数、いいね数、話題量、同時接続）のみを使用し、出典と確認日を付けています。分からない数値は未公開と表示し、捏造しません。"),
   ("これらのゲームは安全ですか？","作者本人のサイトのみにリンクしています。ログインや実行ファイルのダウンロードを求めるゲームは遊ばず、コピーサイトにも入らないでください。")],
 "ko": [("슬라임의 동굴은 무엇인가요?","AI로 만든 웹게임을 수집하고 소개하는 사이트입니다. 다운로드 없이 브라우저에서 바로 플레이할 수 있는 작품을 카테고리별로 정리하고 공개 데이터로 랭킹을 만들며 매일 업데이트합니다."),
   ("랭킹 데이터는 어디서 오나요?","확인 가능한 공개 데이터(플레이 수, 좋아요 수, 토론량, 동시 접속)만 사용하며 출처와 확인 날짜를 표시합니다. 알 수 없는 수치는 미공개로 표시하고 만들지 않습니다."),
   ("이 게임들은 안전한가요?","저자 본인의 사이트에만 링크합니다. 로그인이나 실행 파일 다운로드를 요구하는 게임은 플레이하지 말고 복제 사이트도 피하세요.")],
 "fr": [("Qu’est-ce que La Grotte du Slime ?","Un annuaire de jeux web créés avec l’IA, jouables directement dans le navigateur sans téléchargement, classés par catégorie avec des classements basés sur des données publiques, mis à jour chaque jour."),
   ("D’où viennent les données des classements ?","Uniquement des données publiques vérifiables (parties jouées, mentions J’aime, discussions, joueurs simultanés), avec source et date. Les chiffres inconnus sont indiqués comme non publiés, jamais inventés."),
   ("Ces jeux sont-ils sûrs ?","Nous ne lions que les sites des auteurs. Ne jouez pas aux jeux qui demandent une connexion ou le téléchargement d’exécutables, et évitez les sites copiés.")],
}

HREFLANG_BLOCK = "\n".join(
    [f'<link rel="alternate" hreflang="{v["hreflang"]}" href="{BASE}{v["path"]}">' for v in LANGS.values()]
    + [f'<link rel="alternate" hreflang="x-default" href="{BASE}/">'])

ROUTING_JS = """const LANG_PATHS={'zh-Hant':'/','zh-Hans':'/zh-cn/','en':'/en/','ja':'/ja/','ko':'/ko/','fr':'/fr/'};
const PATH_LANG={'/':'zh-Hant','/index.html':'zh-Hant','/zh-cn/':'zh-Hans','/en/':'en','/ja/':'ja','/ko/':'ko','/fr/':'fr'};
let lang=PATH_LANG[location.pathname]||'zh-Hant';
if(lang==='zh-Hant'&&!/bot|crawl|spider|slurp|bingpreview/i.test(navigator.userAgent)){
 const q=new URLSearchParams(location.search).get('lang');
 const saved=localStorage.getItem('slimu-lang');
 const nav=(navigator.language||'').toLowerCase();
 const detected=nav.startsWith('ja')?'ja':nav.startsWith('ko')?'ko':nav.startsWith('fr')?'fr':nav.startsWith('en')?'en':(nav.includes('cn')||nav.includes('hans')||nav.startsWith('zh-cn')||nav.startsWith('zh-sg'))?'zh-Hans':'zh-Hant';
 const target=(q&&LANG_PATHS[q])?q:(saved&&LANG_PATHS[saved])?saved:detected;
 if(target!=='zh-Hant'){localStorage.setItem('slimu-lang',target);location.replace(LANG_PATHS[target]);}
}
if(lang!=='zh-Hant')localStorage.setItem('slimu-lang',lang);"""

def patch_root(html):
    # hreflang block -> independent paths
    html = re.sub(r'(<link rel="canonical"[^>]*>\n)(?:<link rel="alternate" hreflang=[^\n]*\n)+',
                  r'\1' + HREFLANG_BLOCK + "\n", html, count=1)
    # language routing JS (idempotent)
    if "LANG_PATHS" not in html:
        html = re.sub(r"let lang=new URLSearchParams\(location\.search\).*?\nif\(!I18N\[lang\]\)lang='zh-Hant';",
                      ROUTING_JS + "\nif(!I18N[lang])lang='zh-Hant';", html, count=1, flags=re.S)
        html = html.replace(
            "document.getElementById('lang').onchange=e=>{lang=e.target.value;localStorage.setItem('slimu-lang',lang);applyLang()};",
            "document.getElementById('lang').onchange=e=>{localStorage.setItem('slimu-lang',e.target.value);location.href=LANG_PATHS[e.target.value]||'/'};")
    return html

def sub_meta(html, code):
    v = LANGS[code]
    url = BASE + v["path"]
    html = re.sub(r'<html lang="[^"]*">', f'<html lang="{v["html"]}">', html, count=1)
    html = re.sub(r'<title>[^<]*</title>', f'<title>{v["title"]}</title>', html, count=1)
    html = re.sub(r'(<meta name="description" content=")[^"]*(")', r'\g<1>' + v["desc"] + r'\2', html, count=1)
    html = re.sub(r'(<meta name="keywords" content=")[^"]*(")', r'\g<1>' + v["keywords"] + r'\2', html, count=1)
    html = re.sub(r'<link rel="canonical" href="[^"]*">', f'<link rel="canonical" href="{url}">', html, count=1)
    html = re.sub(r'(<meta property="og:site_name" content=")[^"]*(")', r'\g<1>' + v["site"] + r'\2', html, count=1)
    html = re.sub(r'(<meta property="og:title" content=")[^"]*(")', r'\g<1>' + v["ogtitle"] + r'\2', html, count=1)
    html = re.sub(r'(<meta property="og:description" content=")[^"]*(")', r'\g<1>' + v["ogdesc"] + r'\2', html, count=1)
    html = re.sub(r'(<meta property="og:url" content=")[^"]*(")', r'\g<1>' + url + r'\2', html, count=1)
    html = re.sub(r'(<meta name="twitter:title" content=")[^"]*(")', r'\g<1>' + v["ogtitle"] + r'\2', html, count=1)
    html = re.sub(r'(<meta name="twitter:description" content=")[^"]*(")', r'\g<1>' + v["ogdesc"] + r'\2', html, count=1)
    # logo + static i18n defaults (JS also applies, but crawlers see these)
    html = html.replace('<div class="logo">史萊姆的洞穴<small>', f'<div class="logo">{v["site"]}<small>', 1)
    # FAQ section
    faq = FAQ.get(code)
    if faq:
        block = '<section class="faq">\n<h2 data-i18n="faq">' + faq_title(code) + '</h2>\n' + \
                "\n".join(f"<b>{q}</b>\n<p>{a}</p>" for q, a in faq) + "\n</section>"
        html = re.sub(r'<section class="faq">.*?</section>', block, html, count=1, flags=re.S)
    # JSON-LD WebSite name/url/inLanguage
    def fix_ld(m):
        try:
            data = json.loads(m.group(1))
        except Exception:
            return m.group(0)
        for node in data.get("@graph", []):
            if node.get("@type") == "WebSite":
                node["name"] = v["site"]; node["url"] = url
                node["inLanguage"] = [v["html"]] + [x["html"] for k, x in LANGS.items() if k != code]
            if node.get("@type") == "FAQPage" and faq:
                node["mainEntity"] = [{"@type": "Question", "name": q,
                    "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]
        return '<script type="application/ld+json">' + json.dumps(data, ensure_ascii=False) + "</script>"
    html = re.sub(r'<script type="application/ld\+json">(.*?)</script>', fix_ld, html, count=1, flags=re.S)
    return html

def faq_title(code):
    return {"zh-Hans": "常见问题", "en": "FAQ", "ja": "よくある質問",
            "ko": "자주 묻는 질문", "fr": "Questions fréquentes"}.get(code, "常見問題")

def main():
    with open(os.path.join(ROOT, "index.html"), encoding="utf-8") as f:
        root_html = patch_root(f.read())
    with open(os.path.join(ROOT, "index.html"), "w", encoding="utf-8") as f:
        f.write(root_html)
    for code, v in LANGS.items():
        if not v["dir"]:
            continue
        d = os.path.join(ROOT, v["dir"])
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, "index.html"), "w", encoding="utf-8") as f:
            f.write(sub_meta(root_html, code))
    urls = "".join(
        f"<url><loc>{BASE}{v['path']}</loc><changefreq>daily</changefreq>"
        f"<priority>{'1.0' if v['path']=='/' else '0.9'}</priority></url>\n"
        for v in LANGS.values())
    with open(os.path.join(ROOT, "sitemap.xml"), "w", encoding="utf-8") as f:
        f.write('<?xml version="1.0" encoding="UTF-8"?>\n'
                '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
                + urls + "</urlset>\n")
    print("generated:", [v["path"] for v in LANGS.values()])

if __name__ == "__main__":
    main()
