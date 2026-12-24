#!/usr/bin/env python3
"""Sync the homepage <noscript> full game list and JSON-LD ItemList count.

The noscript list is the plain-HTML copy of the catalogue for crawlers and
AI search (SEO/GEO). It drifts whenever games are listed, because listing
only edits the GAMES array. Run after every listing batch, before
build_i18n.py / build_pages.py:

    python3 sync_noscript.py   # in repo-fresh
    python3 build_i18n.py
    python3 build_pages.py

Rules (match the 2026-12-22 original):
- one <li> per game in GAMES order (id ascending)
- games with a detail page (id in game-slugs.json) link to /game/<slug>/
- others link to /?game=<id>
- heading + intro counts = len(GAMES); JSON-LD numberOfItems = len(GAMES)
- the 100 ItemList elements are the ranking top-100 and are left untouched
"""
import html
import json
import os
import re

ROOT = os.path.dirname(os.path.abspath(__file__))


def main():
    p = os.path.join(ROOT, "index.html")
    s = open(p, encoding="utf-8").read()
    games = json.loads(
        re.search(r"const GAMES\s*=\s*(\[.*?\]);", s, re.S).group(1))
    slugs = json.load(
        open(os.path.join(ROOT, "game-slugs.json"), encoding="utf-8"))
    n = len(games)
    old_ns = re.search(r"<noscript>.*?</noscript>", s, re.S).group(0)
    old_n = len(re.findall(r"<li>", old_ns))
    old_detail = len(re.findall(r'href="/game/', old_ns))
    items = []
    for g in games:
        href = (f"/game/{slugs[str(g['id'])]}/" if str(g["id"]) in slugs
                else f"/?game={g['id']}")
        items.append(
            f"<li><a href=\"{href}\">{html.escape(g['title'], quote=True)}</a>"
            f" — {html.escape(g.get('category') or '', quote=True)} · "
            f"{html.escape(g.get('language') or '', quote=True)} — "
            f"{html.escape(g.get('tagline') or '', quote=True)}</li>")
    new_ns = (
        f"<noscript><section><h2>全部 AI 網頁遊戲（{n} 款）</h2>\n"
        f"<p>史萊姆的洞穴收錄 {n} 款 AI 協作開發的網頁遊戲，免下載、點開瀏覽器"
        f"就能玩。以下為完整清單（有原創評測的連結到評測頁）。</p><ul>\n"
        + "\n".join(items) +
        "\n</ul></section></noscript>")
    s = s.replace(old_ns, new_ns, 1)
    # JSON-LD ItemList count (elements stay the top-100 ranking list)
    s, cnt = re.subn(r'"numberOfItems":\s*\d+', f'"numberOfItems":{n}',
                     s, count=1)
    assert cnt == 1, "numberOfItems not found"
    open(p, "w", encoding="utf-8").write(s)
    detail = sum(1 for g in games if str(g["id"]) in slugs)
    print(f"noscript: {old_n} -> {n} items "
          f"({old_detail} -> {detail} detail links)")
    print(f"numberOfItems -> {n}")


if __name__ == "__main__":
    main()
