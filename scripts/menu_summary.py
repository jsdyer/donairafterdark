"""Render a reproducible comparison of the public menu observations."""
from html import escape
import json


def menu_summary(stage):
    shops = json.loads((stage / "data/shops.json").read_text())
    rows = []
    for shop in shops:
        price = shop["prices"]["entry"]
        source = escape(shop["menu"], quote=True)
        label = escape(f"{shop['name']} · {shop['community']} · {shop['area']}")
        sauce = next((s for s in shop["sauces"] if s.get("oz") == 4), None)
        order = f"${(2 * price + sauce['cents']) / 100:.2f}" if sauce else "4 oz price unlisted"
        observed = escape(shop["checked"])
        if shop.get("menuDate"):
            observed += " (menu dated " + escape(shop["menuDate"]) + ")"
        rows.append(f'<tr><th scope="row"><a href="{source}">{label}</a></th>'
                    f'<td>{escape(shop["entryLabel"])} · ${price / 100:.2f}</td><td>{order}</td><td>{observed}</td></tr>')
    return """<section class="wrap menu-summary"><h2>Halifax donair menu prices by counter</h2>
<p>The first price buys one entry-size donair. The order column prices two entry-size donairs and one extra
4 oz sauce where the menu gives that exact size. Figures are Canadian dollars before tax, tips and delivery.</p>
<div class="menu-scroll"><table><caption>Published pickup menu observations</caption><thead><tr>
<th scope="col">Branch and menu</th><th scope="col">One donair</th><th scope="col">Two with extra sauce</th>
<th scope="col">Menu checked</th></tr></thead><tbody>""" + "".join(rows) + """</tbody></table></div>
<p><a href="./donairs-under-15/">Which Halifax-area donairs fit $15 with tax?</a> · <a href="#planner">Change the order or pickup time</a> · <a href="./clamcounter/">Compare Halifax clams and chips menus</a>
 · <a href="/inspectiontrail/">Find a Nova Scotia restaurant inspection</a></p></section>"""


def budget_guide(stage):
    """Find the largest listed plain donair within a $15 tax-inclusive budget."""
    from urllib.parse import urlencode

    shops = json.loads((stage / 'data/shops.json').read_text())
    path = 'donairs-under-15/'
    base = 'https://coolcode.ca/donairafterdark/'
    rows = []
    for shop in sorted(shops, key=lambda s: (s['community'], s['name'], s['area'])):
        label = escape(shop['name'] + ' · ' + shop['address'])
        best = None
        for size in ('large', 'medium', 'entry'):
            cents = shop['prices'][size]
            total = cents + (cents * 14 + 50) // 100
            if total <= 1500:
                best = (size, total)
                break
        if best:
            size, total = best
            display = shop['entryLabel'] if size == 'entry' else size.title()
            query = urlencode(dict(size=size, qty=1, cups=0, sauce='smallest', tax=1,
                                   budget=15, community=shop['community']))
            result = f'<a href="../?{escape(query, quote=True)}#planner">{escape(display)} · ${total / 100:.2f}</a>'
        else:
            result = 'No listed size fits'
        rows.append(f'<tr><th scope="row"><a href="{escape(shop["menu"], quote=True)}">{label}</a></th>'
                    f'<td>{escape(shop["community"])}</td><td>{result}</td><td>{escape(shop["checked"])}</td></tr>')
    title = 'Which Halifax-area donairs fit $15 with tax?'
    page = f'''<!doctype html><html lang="en-CA"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title} · Donair After Dark</title><meta name="description" content="Compare the largest plain donair size that fits $15 with estimated HST at Halifax, Dartmouth, Bedford and Lower Sackville pickup counters.">
<link rel="canonical" href="{base}{path}"><link rel="stylesheet" href="../style.css"></head><body>
<header><div class="wrap nav"><a href="/">CoolCode</a><a href="../">Donair After Dark</a></div></header>
<main class="wrap menu-summary budget-guide"><h1>{title}</h1><p>With $15 to spend on one plain pickup donair, a menu price of $13.16 or less fits after estimated Nova Scotia HST. The table shows the biggest of the three sizes compared at each address. Select a size and price to open that order in the planner for its community.</p>
<div class="menu-scroll"><table><caption>One donair, sauce on the wrap, no extra cup, in Canadian dollars</caption><thead><tr><th scope="col">Counter and source menu</th><th scope="col">Community</th><th scope="col">Size and total with HST</th><th scope="col">Menu checked</th></tr></thead><tbody>{''.join(rows)}</tbody></table></div>
<h2>What does the same $15 buy?</h2><p>Size names come from each restaurant. A medium at one counter can contain a different amount of meat from a medium at another. PZZA.CO lists one menu across its five addresses here. King of Donair links the same PDF, dated October 2024, for both Halifax branches.</p>
<p>These totals use the manually checked menu prices and round 14% HST to the nearest cent. Extra cups, tips, delivery fees and app markups are outside this order. Branch prices and holiday hours can change. <a href="https://www.canada.ca/en/revenue-agency/services/tax/businesses/topics/gst-hst-businesses/charge-collect-which-rate.html">CRA tax rates</a></p>
<p><a href="../?size=entry&amp;qty=1&amp;cups=0&amp;sauce=smallest&amp;tax=1&amp;budget=15#planner">Compare a single donair with $15</a> · <a href="../#sources">How menus are checked</a></p></main></body></html>'''
    directory = stage / path
    directory.mkdir()
    (directory / 'index.html').write_text(page, encoding='utf-8')
    urls = ''.join(f'<url><loc>{base}{p}</loc></url>' for p in ('', path))
    (stage / 'sitemap.xml').write_text(f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>\n')
