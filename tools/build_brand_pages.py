"""Builds static, crawlable catalogue pages for ostic.uz.

Reads the catalogue data from tools/site_catalog.json and the
brand descriptions out of the existing SEO pages, then writes:

    dist/catalog/<lang>/index.html          hub, one per language
    dist/catalog/<lang>/<brand>.html        brand page, 5 brands x 3 languages
    dist/sitemap.xml, dist/llms.txt         updated with the new pages
    brand links appended to about.html / o-kompanii.html / ostic-haqida.html

Run from the repo root:  python tools/build_brand_pages.py
No prices are written anywhere: the site quotes on request.
"""
import html
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ombor  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"
SITE = "https://ostic.uz"
TODAY = "2026-11-25"
LANGS = ["ru", "uz", "en"]
BRANDS = ["tica", "osram", "simon", "salto"]
SEO_PAGE = {"ru": "o-kompanii.html", "uz": "ostic-haqida.html", "en": "about.html"}
PHONES = "+998 88 066 97 22 · +998 98 007 88 24"

UI = {
    "ru": {
        "assortment": "Ассортимент", "articles": "Артикулы и модели", "colCode": "Артикул", "colModel": "Модель",
        "colPower": "Мощность", "colSpec": "Параметры", "order": "Как заказать", "allBrands": "Все бренды",
        "openCatalog": "Открыть каталог на сайте", "request": "Запросить коммерческое предложение",
        "price": "Цены указываются в коммерческом предложении под проект и объём.",
        "orderText": "Пришлите спецификацию или задачу — подберём оборудование, посчитаем и согласуем сроки поставки. Поставка со склада в Ташкенте и напрямую от производителя.",
        "catalogue": "Каталог", "title": "{b} в Ташкенте — {cat}: каталог и поставка | OSTIC",
        "h1": "{b} — {cat}: каталог OSTIC в Ташкенте", "hubTitle": "Каталог оборудования по брендам, Ташкент | OSTIC",
        "hubH1": "Каталог OSTIC: оборудование по брендам", "hubLead": "Четыре направления инженерных систем с единой точкой ответственности: климат, освещение, электрика и контроль доступа.",
        "series": "серий", "contacts": "Контакты", "hours": "Пн–Сб 09:00–18:00, воскресенье — выходной",
        "address": "г. Ташкент, Алмазарский район, ул. Нурафшон, 51", "home": "OSTIC",
        "suffix": " Каталог серий, артикулы и поставка в Ташкенте.",
        "salto": "OSTIC — официальный партнёр SALTO в Республике Узбекистан, сертифицирован для платформ Salto (сертификат выдан 23.11.2026, срок — два года).",
    },
    "uz": {
        "assortment": "Assortiment", "articles": "Artikullar va modellar", "colCode": "Artikul", "colModel": "Model",
        "colPower": "Quvvat", "colSpec": "Parametrlar", "order": "Qanday buyurtma qilinadi", "allBrands": "Barcha brendlar",
        "openCatalog": "Katalogni saytda ochish", "request": "Tijoriy taklif so‘rash",
        "price": "Narxlar loyiha va hajmga qarab tijoriy taklifda ko‘rsatiladi.",
        "orderText": "Spetsifikatsiya yoki vazifani yuboring: uskunani tanlaymiz, hisoblaymiz va yetkazib berish muddatini kelishamiz. Toshkentdagi ombordan va to‘g‘ridan-to‘g‘ri ishlab chiqaruvchidan yetkazamiz.",
        "catalogue": "Katalog", "title": "{b} Toshkentda — {cat}: katalog va yetkazib berish | OSTIC",
        "h1": "{b} — {cat}: OSTIC katalogi, Toshkent", "hubTitle": "Brendlar bo‘yicha uskunalar katalogi, Toshkent | OSTIC",
        "hubH1": "OSTIC katalogi: brendlar bo‘yicha uskunalar", "hubLead": "Muhandislik tizimlarining to‘rt yo‘nalishi, javobgarlik bitta nuqtada: iqlim, yoritish, elektrika va kirish nazorati.",
        "series": "seriya", "contacts": "Aloqa", "hours": "Du–Sha 09:00–18:00, yakshanba — dam olish kuni",
        "address": "Toshkent sh., Olmazor tumani, Nurafshon ko‘chasi, 51", "home": "OSTIC",
        "suffix": " Seriyalar katalogi, artikullar va Toshkentga yetkazib berish.",
        "salto": "OSTIC — SALTO ning O‘zbekiston Respublikasidagi rasmiy hamkori, Salto platformalari bo‘yicha sertifikatlangan (sertifikat 23.11.2026 da berilgan, muddati ikki yil).",
    },
    "en": {
        "assortment": "Product ranges", "articles": "Article numbers and models", "colCode": "Article", "colModel": "Model",
        "colPower": "Power", "colSpec": "Specs", "order": "How to order", "allBrands": "All brands",
        "openCatalog": "Open the catalogue on the site", "request": "Request a commercial proposal",
        "price": "Prices are given in a commercial proposal for the project and volume.",
        "orderText": "Send a specification or a brief: we select the equipment, price it and agree delivery times. Supply from the Tashkent warehouse and directly from the manufacturer.",
        "catalogue": "Catalogue", "title": "{b} in Tashkent — {cat}: catalogue and supply | OSTIC",
        "h1": "{b} — {cat}: OSTIC catalogue, Tashkent", "hubTitle": "Equipment catalogue by brand, Tashkent | OSTIC",
        "hubH1": "OSTIC catalogue: equipment by brand", "hubLead": "Four engineering-system lines with a single point of responsibility: climate, lighting, wiring devices and access control.",
        "series": "ranges", "contacts": "Contacts", "hours": "Mon–Sat 09:00–18:00, Sunday closed",
        "address": "51 Nurafshon Street, Olmazor District, Tashkent, Uzbekistan", "home": "OSTIC",
        "suffix": " Product ranges, article numbers and supply in Tashkent.",
        "salto": "OSTIC is an official Salto partner in the Republic of Uzbekistan, certified for Salto platforms (certificate issued 23.11.2026, valid for two years).",
    },
}


# What people type into Google / Yandex for each brand, and how OSTIC stands to it
# (dealer wording as the home page and the SALTO certificate already state it).
SEARCH = {
    "tica": {"ru": ("чиллеры, фанкойлы и VRF", "официальный дилер"),
             "uz": ("chillerlar, fankoyllar va VRF", "rasmiy diler"),
             "en": ("chillers, fan coils and VRF", "official dealer")},
    "osram": {"ru": ("LED-светильники и лампы", "официальный дилер"),
              "uz": ("LED yoritgichlar va lampalar", "rasmiy diler"),
              "en": ("LED luminaires and lamps", "official dealer")},
    "simon": {"ru": ("розетки и выключатели", "официальный дилер"),
              "uz": ("rozetka va o‘chirgichlar", "rasmiy diler"),
              "en": ("sockets and switches", "official dealer")},
    "salto": {"ru": ("электронные замки и контроль доступа", "официальный партнёр"),
              "uz": ("elektron qulflar va kirish nazorati", "rasmiy hamkor"),
              "en": ("electronic locks and access control", "official partner")},
}
SHOP_PAGE = {"tica": "tica", "osram": "led", "simon": "simon"}  # brand pages that exist in /shop/
SHOW_PRICES = {"tica", "osram"}  # showroom prices are published only for these two
FAQ = {
    "ru": {"title": "{b} в Ташкенте: {kw} — {dealer} | OSTIC", "h1": "{b} в Ташкенте: {kw}",
           "head": "Частые вопросы",
           "q1": "Где купить {b} в Ташкенте?",
           "a1": "В OSTIC — {dealer} {b}. Шоурум: {addr}. Телефоны: {phones}. Работаем {hours}.",
           "q2": "Есть ли {b} в наличии?",
           "a2": "Поставляем со склада в Ташкенте и напрямую от производителя.",
           "a2shop": " Остатки по моделям — в магазине OSTIC: {url}",
           "q3": "Сколько стоит {b}?",
           "a3": "Цены указываются в коммерческом предложении под проект и объём: пришлите спецификацию, и мы посчитаем.",
           "a3shop": " Цены шоурума по моделям опубликованы в магазине OSTIC.",
           "shop": "Магазин: {b} со склада"},
    "uz": {"title": "{b} Toshkentda: {kw} — {dealer} | OSTIC", "h1": "{b} Toshkentda: {kw}",
           "head": "Ko‘p beriladigan savollar",
           "q1": "Toshkentda {b} qayerdan sotib olish mumkin?",
           "a1": "OSTIC'da — {b} {dealer}i. Shourum: {addr}. Telefonlar: {phones}. Ish vaqti: {hours}.",
           "q2": "{b} omborda bormi?",
           "a2": "Toshkentdagi ombordan va to‘g‘ridan-to‘g‘ri ishlab chiqaruvchidan yetkazib beramiz.",
           "a2shop": " Modellar bo‘yicha qoldiq — OSTIC do‘konida: {url}",
           "q3": "{b} qancha turadi?",
           "a3": "Narxlar loyiha va hajmga qarab tijoriy taklifda beriladi: spetsifikatsiyani yuboring, hisoblab beramiz.",
           "a3shop": " Modellar bo‘yicha shourum narxlari OSTIC do‘konida e’lon qilingan.",
           "shop": "Do‘kon: ombordagi {b}"},
    "en": {"title": "{b} in Tashkent: {kw} — {dealer} | OSTIC", "h1": "{b} in Tashkent: {kw}",
           "head": "Frequently asked questions",
           "q1": "Where to buy {b} in Tashkent?",
           "a1": "From OSTIC, {dealer} for {b}. Showroom: {addr}. Phones: {phones}. Open {hours}.",
           "q2": "Is {b} in stock?",
           "a2": "We supply from the Tashkent warehouse and directly from the manufacturer.",
           "a2shop": " Stock by model is shown in the OSTIC shop: {url}",
           "q3": "How much does {b} cost?",
           "a3": "Prices are given in a commercial proposal for the project and volume: send the specification and we will price it.",
           "a3shop": " Showroom prices by model are published in the OSTIC shop.",
           "shop": "Shop: {b} from stock"},
}

def esc(s):
    return html.escape(str(s), quote=True)


def strip_tags(s):
    return html.unescape(re.sub(r"<[^>]+>", "", s)).strip()


def slugify(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


def load_data():
    """Brand series and article numbers of the site catalogue. They lived in the one-page index.html until the home page
    was rebuilt (2026-12-19); tools/site_catalog.json is that data, taken out once with tools/dump_catalog.js."""
    return json.loads((ROOT / "tools" / "site_catalog.json").read_text(encoding="utf-8"))


def load_seo_blocks():
    """Brand blurb, category and dealer status as the owner already published them."""
    blocks = {}
    for lang, fname in SEO_PAGE.items():
        s = (DIST / fname).read_text(encoding="utf-8")
        blocks[lang] = {}
        for m in re.finditer(r'<div class="brand" id="([a-z]+)">(.*?)</div>', s, re.S):
            slug, body = m.group(1), m.group(2)
            if slug not in BRANDS:
                continue
            cat = re.search(r'<span class="cat">(.*?)</span>', body, re.S)
            name = re.search(r"<h3>(.*?)</h3>", body, re.S)
            desc = re.search(r"<p>(.*?)</p>", body, re.S)
            st = re.search(r'<p class="st">(.*?)</p>', body, re.S)
            blocks[lang][slug] = {
                "cat": strip_tags(cat.group(1)), "name": strip_tags(name.group(1)),
                "desc": strip_tags(desc.group(1)), "status": strip_tags(st.group(1)) if st else "",
            }
    return blocks


def base_css():
    """Page styles on top of /assets/ombor.css (the "Ombor" design): the classes the generated pages use."""
    return """
main{padding:0 0 64px}
main .wrap{max-width:980px;margin:0 auto;padding:0 var(--pad)}
main>.wrap:first-child{padding-top:30px}
.o-band{background:var(--blue);color:#fff;position:relative;overflow:hidden;padding:30px 0 40px;margin-bottom:34px}
.o-band::after{content:"";position:absolute;width:420px;height:420px;border-radius:50%;background:var(--sun);right:-150px;top:-210px;opacity:.95;pointer-events:none}
.o-band::before{content:"";position:absolute;width:150px;height:150px;border-radius:50%;border:26px solid rgba(255,255,255,.12);right:220px;bottom:-90px;pointer-events:none}
.o-band .wrap{position:relative;z-index:1}
.o-band h1{color:#fff;max-width:22ch;margin-bottom:12px;animation:o-rise .6s cubic-bezier(.2,.7,.2,1) both}
.o-band .lead{color:rgba(255,255,255,.9);margin:0;animation:o-rise .6s .08s cubic-bezier(.2,.7,.2,1) both}
.o-band .crumbs,.o-band .crumbs a{color:rgba(255,255,255,.78)}
.o-band .k{background:var(--sun);color:var(--deep)}
@keyframes o-rise{from{opacity:.001;transform:translateY(14px)}}
@media (prefers-reduced-motion:reduce){.o-band h1,.o-band .lead{animation:none}}
@media (max-width:640px){.o-band{padding:20px 0 28px;margin-bottom:24px}.o-band::after{width:240px;height:240px;right:-120px;top:-130px}.o-band::before{display:none}}
.pjs{display:grid;grid-template-columns:repeat(auto-fill,minmax(280px,1fr));gap:14px;margin:8px 0 10px}
.pj{margin:0;position:relative;border-radius:var(--r-l);overflow:hidden;aspect-ratio:4/3;background:var(--deep)}
.pj img{width:100%;height:100%;object-fit:cover;display:block;transition:transform .6s cubic-bezier(.2,.7,.2,1)}
.pj:hover img{transform:scale(1.05)}
.pj figcaption{position:absolute;left:10px;right:10px;bottom:10px;background:#fff;border-radius:var(--r-m);padding:10px 14px;display:grid;gap:2px}
.pj figcaption b{font-size:16px;line-height:1.3}.pj figcaption span{font-size:13px;color:var(--mute)}
.crumbs{font-size:14px;color:var(--mute);margin:0 0 16px}.crumbs a{color:var(--mute)}
.k{display:inline-block;font:700 13px/1 var(--text);color:var(--blue);background:var(--pale);border-radius:999px;padding:7px 12px;margin:0 0 14px}
h1{font:800 clamp(28px,4.4vw,46px)/1.06 var(--disp);letter-spacing:-.02em;color:var(--deep);margin:0 0 16px;text-wrap:balance}
h2{font:700 clamp(21px,2.6vw,28px)/1.18 var(--disp);letter-spacing:-.015em;color:var(--deep);margin:44px 0 14px}
h3{font:700 18px/1.3 var(--text);color:var(--deep);margin:0 0 4px}
p,li{font-size:17px;line-height:1.65}
.lead{font-size:19px;color:#33415e;max-width:64ch}
.note{background:var(--pale);border-radius:var(--r-m);padding:14px 16px;font-size:15px;color:#33415e}
table{width:100%;border-collapse:collapse;font-size:15px}
th,td{text-align:left;vertical-align:top;padding:10px 12px;border-bottom:1px solid var(--line)}
th{width:34%;color:var(--mute);font-weight:600}
.cta{display:flex;gap:10px;flex-wrap:wrap;margin:22px 0 0}
.btn{display:inline-flex;align-items:center;justify-content:center;padding:13px 20px;border-radius:999px;font:700 15px/1.1 var(--text);text-decoration:none;
  background:var(--pale);color:var(--deep);border:0}
.btn:hover{background:#dfe9f8;color:var(--deep)}
.btn.primary{background:var(--sun);color:var(--deep)}.btn.primary:hover{background:var(--sun-d)}
.btn.tg{background:#229ED9;color:#fff}.btn.wa{background:#25D366;color:#073}
.series{display:grid;grid-template-columns:96px 1fr;gap:6px 18px;padding:16px;margin:0 0 12px;background:var(--pale);border-radius:var(--r-l)}
.series img{width:96px;height:96px;object-fit:contain;background:#fff;border-radius:var(--r-m);grid-row:1 / span 2}
.series .meta{font:700 12px/1.4 var(--text);color:var(--blue)}
.series p{margin:4px 0 0}.series .tbl{grid-column:1 / -1;overflow-x:auto}
.series table{font-size:14px;margin-top:6px;background:#fff;border-radius:var(--r-s)}.series th{width:auto;font-size:13px}
.hub{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:14px;margin-top:18px}
.hub a.card{display:block;padding:18px;background:var(--pale);border-radius:var(--r-l);text-decoration:none;color:inherit;transition:transform .15s}
.hub a.card:hover{transform:translateY(-3px)}
.hub a.card:hover h3{color:var(--blue)}
.hub a.card img{width:100%;height:auto;aspect-ratio:16/10;object-fit:cover;border-radius:var(--r-m);margin-bottom:12px;display:block}
.hub a.card p{font-size:15px;color:#33415e;margin:6px 0 0}
.brand{padding:16px 0;border-bottom:1px solid var(--line)}
.brand .cat{font:700 12px/1 var(--text);color:var(--blue)}
.brand p{margin:6px 0 0}.brand .st{color:var(--deep);font-weight:600}
ol.steps{padding-left:22px}ol.steps li{margin:6px 0}
dl.faq dt{font:700 18px/1.35 var(--text);color:var(--deep);margin-top:26px}
dl.faq dd{margin:6px 0 0}
ul.facts{list-style:none;padding:0;display:flex;flex-wrap:wrap;gap:8px;margin:16px 0}
ul.facts li{background:var(--t3);border-radius:999px;padding:7px 14px;font-size:14px;font-weight:600}
.sr{position:absolute;left:-9999px}
.tbl{max-width:100%;overflow-x:auto}.tbl td,.tbl th{overflow-wrap:anywhere}
@media (max-width:560px){th{width:40%}.series{grid-template-columns:72px 1fr;padding:12px}.series img{width:72px;height:72px}}
"""


# Every generated page links to every section, so no page depends on the sitemap alone to be found.
SITE_LINKS = {
    "ru": [("/catalog/ru/", "Каталог"), ("/shop/", "Магазин"), ("/articles/ru/", "Статьи"), ("/projects/ru/", "Проекты"),
           ("/downloads/ru/", "Документы"), ("/o-kompanii.html", "О компании"), ("/voprosy.html", "Частые вопросы")],
    "uz": [("/catalog/uz/", "Katalog"), ("/shop/?lang=uz", "Do‘kon"), ("/articles/uz/", "Maqolalar"), ("/projects/uz/", "Loyihalar"),
           ("/downloads/uz/", "Hujjatlar"), ("/ostic-haqida.html", "OSTIC haqida"), ("/savollar.html", "Savol-javob")],
    "en": [("/catalog/en/", "Catalogue"), ("/shop/?lang=en", "Shop"), ("/articles/en/", "Articles"), ("/projects/en/", "Projects"),
           ("/downloads/en/", "Documents"), ("/about.html", "About OSTIC"), ("/faq.html", "FAQ")],
}
# Brand page -> the guide that explains how to choose that equipment (article slugs from build_extra_pages.ART).
BRAND_ARTICLE = {"osram": "choosing-led-lighting", "tica": "fan-coil-types",
                 "salto": "hotel-access-and-room-control", "simon": "hotel-access-and-room-control"}
# Brand page -> its solution landing page (slugs from build_landing_pages.PAGES).
BRAND_SOLUTION = {"tica": "tica-fan-coils", "salto": "salto-hotel-locks"}
RELATED = {"ru": "Полезно знать", "uz": "Foydali ma‘lumot", "en": "Further reading"}


def footer_html(lang):
    return ombor.footer(lang)


def related_html(lang, slug):
    """Links from a brand page to its guide and to the projects / documents pages."""
    from build_extra_pages import ART  # imported here: build_extra_pages imports this module
    links = []
    if slug in BRAND_SOLUTION:  # the landing page for the brand's main use comes first
        from build_landing_pages import PAGES
        P = next(x for x in PAGES if x["slug"] == BRAND_SOLUTION[slug])
        links.append(f'<a href="/solutions/{lang}/{P["slug"]}.html">{esc(P[lang]["h1"])}</a>')
    if slug in BRAND_ARTICLE:
        a = BRAND_ARTICLE[slug]
        links.append(f'<a href="/articles/{lang}/{a}.html">{esc(ART[a][lang]["title"])}</a>')
    nav = dict(SITE_LINKS[lang])
    links += [f'<a href="/projects/{lang}/">{esc(nav[f"/projects/{lang}/"])}</a>',
              f'<a href="/downloads/{lang}/">{esc(nav[f"/downloads/{lang}/"])}</a>']
    return f'<h2>{RELATED[lang]}</h2><ul>' + "".join(f"<li>{l}</li>" for l in links) + "</ul>"


def head(lang, title, desc, path, alternates, jsonld):
    alts = "".join(f'<link rel="alternate" hreflang="{l}" href="{SITE}{p}">' for l, p in alternates.items())
    alts += f'<link rel="alternate" hreflang="x-default" href="{SITE}{alternates["ru"]}">'
    return f"""<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{SITE}{path}">
{alts}
<meta property="og:type" content="website"><meta property="og:site_name" content="OSTIC">
<meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{SITE}{path}"><meta property="og:image" content="{SITE}/assets/og-cover.jpg">
{ombor.head_links()}
<style>{base_css()}</style>
<script type="application/ld+json">{json.dumps(jsonld, ensure_ascii=False, indent=1)}</script>
</head>
"""


def nav_html(lang, current_slug, blocks):
    alternates = {l: f"/catalog/{l}/{current_slug + '.html' if current_slug else ''}" for l in LANGS}
    return ombor.header(lang, "brands", alternates)


def article_table(lang, fams):
    u = UI[lang]
    pick = lambda v: v[lang] if isinstance(v, dict) else v
    rows = []
    for f in fams:
        rows.append(f'<tr><th colspan="4">{esc(pick(f["fam"]))} — {esc(pick(f["note"]))}</th></tr>')
        for code, model, watts, spec in f["rows"]:
            rows.append(f"<tr><td>{esc(code)}</td><td>{esc(model)}</td><td>{esc(watts)} W</td><td>{esc(pick(spec))}</td></tr>")
    head_row = (f'<tr><th>{u["colCode"]}</th><th>{u["colModel"]}</th><th>{u["colPower"]}</th><th>{u["colSpec"]}</th></tr>')
    return f'<div class="tbl"><table><caption class="sr">{u["articles"]}</caption>{head_row}{"".join(rows)}</table></div>'


def brand_page(lang, slug, data, blocks):
    u = UI[lang]
    b = next(x for x in data["catalog"] if x["slug"] == slug)
    blk = blocks[lang][slug]
    name, cat = blk["name"], blk["cat"]
    desc_plain = blk["desc"]
    status = blk["status"] or (u["salto"] if slug == "salto" else "")
    path = f"/catalog/{lang}/{slug}.html"
    alternates = {l: f"/catalog/{l}/{slug}.html" for l in LANGS}
    meta_desc = (desc_plain[:158].rsplit(" ", 1)[0] + "…" if len(desc_plain) > 160 else desc_plain) + u["suffix"]
    kw, dealer = SEARCH[slug][lang]
    F = FAQ[lang]
    title = F["title"].format(b=name, kw=kw, dealer=dealer)
    h1 = F["h1"].format(b=name, kw=kw)
    shop_url = f"{SITE}/shop/{lang}/{SHOP_PAGE[slug]}.html" if slug in SHOP_PAGE else ""
    faq = [(F["q1"].format(b=name), F["a1"].format(b=name, dealer=dealer, addr=u["address"], phones=PHONES, hours=u["hours"])),
           (F["q2"].format(b=name), F["a2"] + (F["a2shop"].format(url=shop_url) if shop_url else "")),
           (F["q3"].format(b=name), F["a3"] + (F["a3shop"] if slug in SHOW_PRICES else ""))]
    arts = data["articles"] if slug == "osram" else {}
    items_ld, series_html = [], []
    for i, it in enumerate(b["items"], 1):
        sid = "s-" + slugify(it["series"])
        t, d = it["title"][lang], it["desc"][lang]
        img = f'/assets/catalog/{it["img"]}.jpg'
        items_ld.append({"@type": "ListItem", "position": i, "name": f'{it["series"]} — {t}', "description": d,
                         "url": f"{SITE}{path}#{sid}", "image": f"{SITE}{img}"})
        table = article_table(lang, arts[it["series"]]) if it["series"] in arts else ""
        series_html.append(
            f'<article class="series" id="{sid}"><img src="{img}" alt="{esc(name + " " + it["series"] + " — " + t)}" '
            f'width="96" height="96" loading="lazy" decoding="async">'
            f'<div><h3>{esc(t)}</h3><span class="meta">{esc(name)} · {esc(it["series"])} · {esc(it["meta"])}</span><p>{esc(d)}</p></div>{table}</article>')
    jsonld = {
        "@context": "https://schema.org",
        "@graph": [
            {"@type": "BreadcrumbList", "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "OSTIC", "item": f"{SITE}/?lang={lang}"},
                {"@type": "ListItem", "position": 2, "name": u["catalogue"], "item": f"{SITE}/catalog/{lang}/"},
                {"@type": "ListItem", "position": 3, "name": name, "item": f"{SITE}{path}"}]},
            {"@type": "CollectionPage", "@id": f"{SITE}{path}#page", "url": f"{SITE}{path}", "name": title,
             "inLanguage": lang, "description": meta_desc, "isPartOf": {"@id": f"{SITE}/#organization"},
             "about": {"@type": "Brand", "name": name},
             "mainEntity": {"@type": "ItemList", "numberOfItems": len(items_ld), "itemListElement": items_ld}},
            {"@type": "FAQPage", "@id": f"{SITE}{path}#faq", "inLanguage": lang, "mainEntity": [
                {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]},
        ],
    }
    open_url = f"{ombor.HOME[lang]}#contact"
    body = f"""<body>
{nav_html(lang, slug, blocks)}
<main><div class="wrap">
<p class="crumbs"><a href="{ombor.HOME[lang]}">OSTIC</a> › <a href="/catalog/{lang}/">{u["catalogue"]}</a> › {esc(name)}</p>
<p class="k">{esc(cat)}</p><h1>{esc(h1)}</h1>
<p class="lead">{esc(desc_plain)}</p>{f'<p class="note">{esc(status)}</p>' if status else ''}
<div class="cta">{f'<a class="btn primary" href="{shop_url}">{esc(F["shop"].format(b=name))}</a>' if shop_url else f'<a class="btn primary" href="{open_url}">{u["request"]}</a>'}<a class="btn" href="tel:+998880669722">{PHONES.split(" · ")[0]}</a></div>
<h2>{u["assortment"]}: {esc(name)} ({len(items_ld)} {u["series"]})</h2>
{"".join(series_html)}
{related_html(lang, slug)}
<h2>{u["order"]}</h2><p>{u["orderText"]}</p><p class="note">{u["price"]}</p>
<div class="cta"><a class="btn primary" href="{open_url}">{u["request"]}</a><a class="btn" href="https://t.me/OSTIC_uz">Telegram @OSTIC_uz</a></div>
<h2>{F["head"]}</h2>{"".join(f'<h3>{esc(q)}</h3><p>{esc(a)}</p>' for q, a in faq)}
<h2>{u["contacts"]}</h2><p>{esc(u["address"])}<br>{PHONES}<br>info@eightdoors.uz<br>{u["hours"]}</p>
</div></main>
{footer_html(lang)}
</body>
</html>
"""
    return path, alternates, head(lang, title, meta_desc, path, alternates, jsonld) + body


def hub_page(lang, data, blocks):
    u = UI[lang]
    path = f"/catalog/{lang}/"
    alternates = {l: f"/catalog/{l}/" for l in LANGS}
    cards = []
    for s in BRANDS:
        b = next(x for x in data["catalog"] if x["slug"] == s)
        blk = blocks[lang][s]
        cards.append(f'<a class="card" href="/catalog/{lang}/{s}.html"><p class="k">{esc(blk["cat"])}</p>'
                     f'<h3>{esc(blk["name"])} — {len(b["items"])} {u["series"]}</h3><p>{esc(blk["desc"])}</p></a>')
    jsonld = {"@context": "https://schema.org", "@type": "CollectionPage", "@id": f"{SITE}{path}#page",
              "url": f"{SITE}{path}", "name": u["hubTitle"], "inLanguage": lang, "isPartOf": {"@id": f"{SITE}/#organization"},
              "mainEntity": {"@type": "ItemList", "itemListElement": [
                  {"@type": "ListItem", "position": i, "name": blocks[lang][s]["name"], "url": f"{SITE}/catalog/{lang}/{s}.html"}
                  for i, s in enumerate(BRANDS, 1)]}}
    body = f"""<body>
{nav_html(lang, "", blocks)}
<main><div class="wrap hub">
<p class="crumbs"><a href="{ombor.HOME[lang]}">OSTIC</a> › {u["catalogue"]}</p>
<h1>{esc(u["hubH1"])}</h1><p class="lead">{esc(u["hubLead"])}</p>
{"".join(cards)}
<p class="note">{u["price"]}</p>
</div></main>
{footer_html(lang)}
</body>
</html>
"""
    return path, head(lang, u["hubTitle"], u["hubLead"], path, alternates, jsonld) + body


def update_sitemap(pages):
    p = DIST / "sitemap.xml"
    s = p.read_text(encoding="utf-8")
    s = re.sub(r"\s*<url>\s*<loc>https://ostic\.uz/catalog/.*?</url>", "", s, flags=re.S)
    entries = []
    for path, alts, prio in pages:
        links = "".join(f'\n    <xhtml:link rel="alternate" hreflang="{l}" href="{SITE}{a}"/>' for l, a in alts.items())
        links += f'\n    <xhtml:link rel="alternate" hreflang="x-default" href="{SITE}{alts["ru"]}"/>'
        entries.append(f"  <url>\n    <loc>{SITE}{path}</loc>{links}\n    <lastmod>{TODAY}</lastmod>\n    <priority>{prio}</priority>\n  </url>")
    s = s.replace("</urlset>", "\n".join(entries) + "\n</urlset>")
    p.write_text(s, encoding="utf-8")


def update_llms(blocks):
    p = DIST / "llms.txt"
    s = p.read_text(encoding="utf-8")
    s = re.sub(r"\n## Catalogue pages.*", "", s, flags=re.S).rstrip("\n")
    lines = ["", "", "## Catalogue pages (no prices: quoted per project)"]
    for lang, label in (("en", "English"), ("ru", "Русский"), ("uz", "O‘zbekcha")):
        lines.append(f"- [Catalogue hub ({label})]({SITE}/catalog/{lang}/)")
        for slug in BRANDS:
            lines.append(f"  - [{blocks[lang][slug]['name']} ({label})]({SITE}/catalog/{lang}/{slug}.html)")
    p.write_text(s + "\n".join(lines) + "\n", encoding="utf-8")


def link_from_seo_pages(blocks):
    label = {"ru": "Каталог {n} →", "uz": "{n} katalogi →", "en": "{n} catalogue →"}
    for lang, fname in SEO_PAGE.items():
        p = DIST / fname
        s = p.read_text(encoding="utf-8")
        s = re.sub(r'<p class="cat-link">.*?</p>', "", s)
        for slug in BRANDS:
            n = blocks[lang][slug]["name"]
            link = f'<p class="cat-link"><a href="/catalog/{lang}/{slug}.html">{esc(label[lang].format(n=n))}</a></p>'
            pat = re.compile(r'(<div class="brand" id="' + slug + r'">.*?)(</div>)', re.S)
            s = pat.sub(lambda m: m.group(1) + link + m.group(2), s, count=1)
        p.write_text(s, encoding="utf-8")


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    data = load_data()
    blocks = load_seo_blocks()
    for lang in LANGS:
        missing = [s for s in BRANDS if s not in blocks[lang]]
        assert not missing, (lang, missing)
    sitemap_pages = []
    for lang in LANGS:
        out_dir = DIST / "catalog" / lang
        out_dir.mkdir(parents=True, exist_ok=True)
        path, page = hub_page(lang, data, blocks)
        (out_dir / "index.html").write_text(ombor.finish(page), encoding="utf-8")
        sitemap_pages.append((path, {l: f"/catalog/{l}/" for l in LANGS}, "0.8"))
        for slug in BRANDS:
            path, alts, page = brand_page(lang, slug, data, blocks)
            (out_dir / f"{slug}.html").write_text(ombor.finish(page), encoding="utf-8")
            sitemap_pages.append((path, alts, "0.8"))
    update_sitemap(sitemap_pages)
    update_llms(blocks)
    link_from_seo_pages(blocks)
    print("pages:", len(sitemap_pages))


if __name__ == "__main__":
    main()
