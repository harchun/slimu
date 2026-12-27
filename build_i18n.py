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
 if(target!=='zh-Hant'){localStorage.setItem('slimu-lang',target);location.replace(LANG_PATHS[target]+location.search);}
}
if(lang!=='zh-Hant')localStorage.setItem('slimu-lang',lang);"""

UI_JS = r"""
const CAT_I18N={'全部':{'zh-Hans':'全部',en:'All',ja:'すべて',ko:'전체',fr:'Tout'},'倖存者系列':{'zh-Hans':'幸存者系列',en:'Survivors',ja:'サバイバー系',ko:'서바이버 시리즈',fr:'Série Survivors'},'模擬經營':{'zh-Hans':'模拟经营',en:'Simulation / Management',ja:'シミュレーション経営',ko:'시뮬레이션 경영',fr:'Simulation / Gestion'},'角色扮演':{'zh-Hans':'角色扮演',en:'RPG',ja:'RPG',ko:'RPG',fr:'RPG'},'解謎推理':{'zh-Hans':'解谜推理',en:'Puzzle / Mystery',ja:'パズル・推理',ko:'퍼즐 추리',fr:'Puzzle / Mystère'},'動作':{'zh-Hans':'动作',en:'Action',ja:'アクション',ko:'액션',fr:'Action'},'競速':{'zh-Hans':'竞速',en:'Racing',ja:'レース',ko:'레이싱',fr:'Course'},'益智猜謎':{'zh-Hans':'益智猜谜',en:'Puzzle / Quiz',ja:'クイズ・パズル',ko:'퀴즈 퍼즐',fr:'Quiz / Puzzle'},'休閒小品':{'zh-Hans':'休闲小品',en:'Casual',ja:'カジュアル',ko:'캐주얼',fr:'Casual'}};
const VAL_I18N={
'zh-Hans':{'繁體中文':'繁体中文','簡體中文':'简体中文','中英雙語':'中英双语','另有':'另有','等 11 種語言':'等 11 种语言','種語言':'种语言','手機／電腦瀏覽器':'手机／电脑浏览器','電腦／手機瀏覽器':'电脑／手机浏览器','電腦瀏覽器':'电脑浏览器','手機':'手机','瀏覽器':'浏览器','需':'需','手機可玩，建議電腦':'手机可玩，建议电脑','手機未確認':'手机未确认','橫向':'横向','手機橫向':'手机横向','建議':'建议','須自備正版暗黑破壞神 II':'须自备正版暗黑破坏神 II','平台未確認':'平台未确认','免費':'免费','另有選購通行證':'另有选购通行证','已關服':'已关服','可自願捐款':'可自愿捐款','另有外觀寶石內購':'另有外观宝石内购','須自備正版遊戲':'须自备正版游戏','價格未公開':'价格未公开','英文':'英文','日文':'日文','韓文':'韩文','俄文':'俄文','捷克文':'捷克文','葡萄牙文':'葡萄牙文','繁中未確認':'繁中未确认'},
en:{'繁體中文等 11 種語言':'Traditional Chinese + 10 more languages','繁體中文（另有英文、日文）':'Traditional Chinese (also English, Japanese)','英文／簡體中文（繁中未確認）':'English / Simplified Chinese','繁體中文':'Traditional Chinese','簡體中文':'Simplified Chinese','中英雙語':'Chinese / English','英文':'English','日文':'Japanese','韓文':'Korean','俄文':'Russian','捷克文':'Czech','葡萄牙文':'Portuguese','手機／電腦瀏覽器（手機橫向）':'Mobile / desktop browser (landscape)','手機／電腦瀏覽器（橫向）':'Mobile / desktop browser (landscape)','電腦瀏覽器（手機可玩，建議電腦）':'Desktop browser (mobile playable, desktop recommended)','電腦瀏覽器（須自備正版暗黑破壞神 II）':'Desktop browser (own copy of Diablo II required)','手機／電腦瀏覽器':'Mobile / desktop browser','電腦／手機瀏覽器':'Desktop / mobile browser','電腦瀏覽器（手機未確認）':'Desktop browser (mobile unconfirmed)','瀏覽器（平台未確認）':'Browser (platform unconfirmed)','電腦瀏覽器（建議 Chrome）':'Desktop browser (Chrome recommended)','電腦瀏覽器（建議）':'Desktop browser (recommended)','電腦瀏覽器':'Desktop browser','需 WebGL':'WebGL required','需 WebGPU':'WebGPU required','免費（另有選購通行證）':'Free (optional pass)','免費（已關服）':'Free (shut down)','免費（可自願捐款）':'Free (optional donations)','免費（另有外觀寶石內購）':'Free (cosmetic purchases)','免費（須自備正版遊戲）':'Free (own copy of the game required)','價格未公開':'Price not disclosed','免費':'Free'},
ja:{'繁體中文等 11 種語言':'繁体字中国語ほか全11言語','繁體中文（另有英文、日文）':'繁体字中国語（英語・日本語あり）','英文／簡體中文（繁中未確認）':'英語／簡体字中国語','繁體中文':'繁体字中国語','簡體中文':'簡体字中国語','中英雙語':'中国語／英語','英文':'英語','日文':'日本語','韓文':'韓国語','俄文':'ロシア語','捷克文':'チェコ語','葡萄牙文':'ポルトガル語','手機／電腦瀏覽器（手機橫向）':'スマホ／PCブラウザ（横画面）','手機／電腦瀏覽器（橫向）':'スマホ／PCブラウザ（横画面）','電腦瀏覽器（手機可玩，建議電腦）':'PCブラウザ（スマホ可、PC推奨）','電腦瀏覽器（須自備正版暗黑破壞神 II）':'PCブラウザ（Diablo II正規版が必要）','手機／電腦瀏覽器':'スマホ／PCブラウザ','電腦／手機瀏覽器':'PC／スマホブラウザ','電腦瀏覽器（手機未確認）':'PCブラウザ（スマホ未確認）','瀏覽器（平台未確認）':'ブラウザ（プラットフォーム未確認）','電腦瀏覽器（建議 Chrome）':'PCブラウザ（Chrome推奨）','電腦瀏覽器（建議）':'PCブラウザ（推奨）','電腦瀏覽器':'PCブラウザ','需 WebGL':'WebGL必須','需 WebGPU':'WebGPU必須','免費（另有選購通行證）':'無料（有料パスあり）','免費（已關服）':'無料（サービス終了）','免費（可自願捐款）':'無料（任意寄付）','免費（另有外觀寶石內購）':'無料（見た目アイテム課金あり）','免費（須自備正版遊戲）':'無料（正規版ゲームが必要）','價格未公開':'価格未公開','免費':'無料'},
ko:{'繁體中文等 11 種語言':'번체 중국어 등 11개 언어','繁體中文（另有英文、日文）':'번체 중국어(영어·일본어 있음)','英文／簡體中文（繁中未確認）':'영어／간체 중국어','繁體中文':'번체 중국어','簡體中文':'간체 중국어','中英雙語':'중국어／영어','英文':'영어','日文':'일본어','韓文':'한국어','俄文':'러시아어','捷克文':'체코어','葡萄牙文':'포르투갈어','手機／電腦瀏覽器（手機橫向）':'모바일／PC 브라우저(가로 화면)','手機／電腦瀏覽器（橫向）':'모바일／PC 브라우저(가로 화면)','電腦瀏覽器（手機可玩，建議電腦）':'PC 브라우저(모바일 가능, PC 권장)','電腦瀏覽器（須自備正版暗黑破壞神 II）':'PC 브라우저(디아블로 II 정품 필요)','手機／電腦瀏覽器':'모바일／PC 브라우저','電腦／手機瀏覽器':'PC／모바일 브라우저','電腦瀏覽器（手機未確認）':'PC 브라우저(모바일 미확인)','瀏覽器（平台未確認）':'브라우저(플랫폼 미확인)','電腦瀏覽器（建議 Chrome）':'PC 브라우저(Chrome 권장)','電腦瀏覽器（建議）':'PC 브라우저(권장)','電腦瀏覽器':'PC 브라우저','需 WebGL':'WebGL 필요','需 WebGPU':'WebGPU 필요','免費（另有選購通行證）':'무료(유료 패스 있음)','免費（已關服）':'무료(서비스 종료)','免費（可自願捐款）':'무료(자발적 후원)','免費（另有外觀寶石內購）':'무료(외형 아이템 구매 있음)','免費（須自備正版遊戲）':'무료(정품 게임 필요)','價格未公開':'가격 미공개','免費':'무료'},
fr:{'繁體中文等 11 種語言':'Chinois traditionnel + 10 autres langues','繁體中文（另有英文、日文）':'Chinois traditionnel (aussi anglais, japonais)','英文／簡體中文（繁中未確認）':'Anglais / chinois simplifié','繁體中文':'Chinois traditionnel','簡體中文':'Chinois simplifié','中英雙語':'Chinois / anglais','英文':'Anglais','日文':'Japonais','韓文':'Coréen','俄文':'Russe','捷克文':'Tchèque','葡萄牙文':'Portugais','手機／電腦瀏覽器（手機橫向）':'Navigateur mobile / ordinateur (paysage)','手機／電腦瀏覽器（橫向）':'Navigateur mobile / ordinateur (paysage)','電腦瀏覽器（手機可玩，建議電腦）':'Navigateur ordinateur (mobile possible, ordinateur recommandé)','電腦瀏覽器（須自備正版暗黑破壞神 II）':'Navigateur ordinateur (copie de Diablo II requise)','手機／電腦瀏覽器':'Navigateur mobile / ordinateur','電腦／手機瀏覽器':'Navigateur ordinateur / mobile','電腦瀏覽器（手機未確認）':'Navigateur ordinateur (mobile non confirmé)','瀏覽器（平台未確認）':'Navigateur (plateforme non confirmée)','電腦瀏覽器（建議 Chrome）':'Navigateur ordinateur (Chrome recommandé)','電腦瀏覽器（建議）':'Navigateur ordinateur (recommandé)','電腦瀏覽器':'Navigateur ordinateur','需 WebGL':'WebGL requis','需 WebGPU':'WebGPU requis','免費（另有選購通行證）':'Gratuit (pass optionnel)','免費（已關服）':'Gratuit (fermé)','免費（可自願捐款）':'Gratuit (dons volontaires)','免費（另有外觀寶石內購）':'Gratuit (achats cosmétiques)','免費（須自備正版遊戲）':'Gratuit (copie du jeu requise)','價格未公開':'Prix non divulgué','免費':'Gratuit'}};
const RIGHTS={'zh-Hant':'版權所有','zh-Hans':'版权所有',en:'All rights reserved',ja:'全著作権所有',ko:'모든 권리 보유',fr:'Tous droits réservés'};
const ORIG_NOTE={'zh-Hans':'介绍为繁体中文原文',en:'Introduction shown in the original language',ja:'紹介文は原文のまま表示',ko:'소개는 원문으로 표시',fr:'Présentation affichée dans la langue d’origine'};
const SITE_NAME={'zh-Hant':'史萊姆的洞穴','zh-Hans':'史莱姆的洞穴',en:'The Slime Cave',ja:'スライムの洞窟',ko:'슬라임의 동굴',fr:'La Grotte du Slime'};
function catLabel(c){return lang==='zh-Hant'?c:((CAT_I18N[c]||{})[lang]||c)}
function valLabel(v){if(!v||lang==='zh-Hant')return v||'';let s=String(v);const m=VAL_I18N[lang]||{};Object.keys(m).sort((a,b)=>b.length-a.length).forEach(k=>{s=s.split(k).join(m[k])});return s}
"""

def patch_ui(html):
    if "CAT_I18N" in html:
        return html
    # clickable logo -> home view of current language path
    html = html.replace('<div class="logo">史萊姆的洞穴<small>',
                        '<a class="logo" id="logo" href="/" style="text-decoration:none;cursor:pointer">史萊姆的洞穴<small>', 1)
    html = html.replace('THE SLIME CAVE · AI GAMES</small></div>',
                        'THE SLIME CAVE · AI GAMES</small></a>', 1)
    html = html.replace('版權所有</div>', '<span id="rights">版權所有</span></div>', 1)
    # inject UI dictionaries after t()
    html = html.replace("const t=k=>I18N[lang][k]||k;",
                        "const t=k=>I18N[lang][k]||k;" + UI_JS, 1)
    # localized number format
    html = re.sub(r"const fmt=n=>[^;]+;",
        "const fmt=n=>{if(lang==='en'||lang==='fr')return n>=1e6?(n/1e6).toFixed(n%1e6?1:0).replace(/\\.0$/,'')+'M':n>=1e3?(n/1e3).toFixed(n%1e3?1:0).replace(/\\.0$/,'')+'k':n.toLocaleString();const u=lang==='ja'?'万':lang==='ko'?'만':lang==='zh-Hans'?'万':'萬';return n>=10000?(n/10000).toFixed(n%10000?1:0).replace(/\\.0$/,'')+' '+u:n.toLocaleString()};",
        html, count=1)
    # category labels in cats bar, cards, placeholder
    html = html.replace("${c==='全部'?t('allCat'):c==='倖存者系列'?t('survivor'):c}",
                        "${catLabel(c)}")
    html = html.replace("<span>${esc(g.category)} · ${t('noImg')}</span>",
                        "<span>${esc(catLabel(g.category))} · ${t('noImg')}</span>")
    html = html.replace('<span class="chip">${esc(g.category)}</span>',
                        '<span class="chip">${esc(catLabel(g.category))}</span>')
    html = html.replace('<span class="chip">${esc(g.language)}</span>',
                        '<span class="chip">${esc(valLabel(g.language))}</span>')
    # dialog field values + colon + original-language note + source label
    html = html.replace("const rows=[[t('author'),g.author],[t('lang'),g.language],[t('platform'),g.platform],[t('price'),g.priceNote]]",
                        "const rows=[[t('author'),g.author],[t('lang'),valLabel(g.language)],[t('platform'),valLabel(g.platform)],[t('price'),valLabel(g.priceNote)]]")
    html = html.replace("`<span class=\"chip\">${r[0]}：${esc(r[1])}</span>`",
                        "`<span class=\"chip\">${r[0]}${lang.startsWith('zh')?'：':': '}${esc(r[1])}</span>`")
    html = html.replace("<div class=\"lbl\">${t('intro')}</div>",
                        "${ORIG_NOTE[lang]?`<p class=\"src\">${ORIG_NOTE[lang]}</p>`:''}<div class=\"lbl\">${t('intro')}</div>")
    html = html.replace("${g.metricsSource?`<p class=\"src\">${esc(g.metricsSource)}",
                        "${g.metricsSource?`<p class=\"src\">${t('source')}${lang.startsWith('zh')?'：':': '}${esc(g.metricsSource)}")
    html = html.replace("${t('source')}：<a href=",
                        "${t('source')}${lang.startsWith('zh')?'：':': '}<a href=")
    # applyLang: logo name/href, rights, document title stays static per page
    html = html.replace("document.getElementById('q').placeholder=t('search');",
        "document.getElementById('q').placeholder=t('search');const lg=document.getElementById('logo');if(lg){lg.href=LANG_PATHS[lang];const li=lg.querySelector('img');if(li)li.alt=SITE_NAME[lang];else if(lg.childNodes[0])lg.childNodes[0].textContent=SITE_NAME[lang]}const rt=document.getElementById('rights');if(rt)rt.textContent=RIGHTS[lang];")
    # logo click -> home view reset
    html = html.replace("applyLang();\n/* Three.js",
        "const logoEl=document.getElementById('logo');if(logoEl)logoEl.addEventListener('click',e=>{e.preventDefault();cat='全部';query='';document.getElementById('q').value='';setView('home');renderCats();renderGrid();scrollTo({top:0,behavior:'smooth'})});\napplyLang();\n/* Three.js", 1)
    return html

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
    return patch_ui(html)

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
    html = html.replace('<a class="logo" id="logo" href="/"',
                        f'<a class="logo" id="logo" href="{v["path"]}"', 1)
    html = re.sub(r'(<a class="logo" id="logo" href="[^"]*"[^>]*>)[^<]*(<small>)',
                  r'\g<1>' + v["site"] + r'\2', html, count=1)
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
    # keep the root meta description count in sync with the catalogue:
    # it is hand-written ("現收錄 N 款") and drifts after every listing
    # batch unless a build step refreshes it. Other languages' descs
    # carry no count, so only zh-Hant needs this.
    _gm = re.search(r"const GAMES\s*=\s*(\[.*?\]);", root_html, re.S)
    if _gm:
        _n = len(json.loads(_gm.group(1)))
        root_html = re.sub(r"(現收錄 )\d+( 款)", rf"\g<1>{_n}\g<2>",
                           root_html, count=1)
    with open(os.path.join(ROOT, "index.html"), "w", encoding="utf-8") as f:
        f.write(root_html)
    for code, v in LANGS.items():
        if not v["dir"]:
            continue
        d = os.path.join(ROOT, v["dir"])
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, "index.html"), "w", encoding="utf-8") as f:
            f.write(sub_meta(root_html, code))
    import datetime
    _today = datetime.date.today().isoformat()
    urls = "".join(
        f"<url><loc>{BASE}{v['path']}</loc><lastmod>{_today}</lastmod><changefreq>daily</changefreq>"
        f"<priority>{'1.0' if v['path']=='/' else '0.9'}</priority></url>\n"
        for v in LANGS.values())
    with open(os.path.join(ROOT, "sitemap.xml"), "w", encoding="utf-8") as f:
        f.write('<?xml version="1.0" encoding="UTF-8"?>\n'
                '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
                + urls + "</urlset>\n")
    print("generated:", [v["path"] for v in LANGS.values()])

if __name__ == "__main__":
    main()
