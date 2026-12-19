"""Shared page chrome of the "Ombor" design: <head> links, header, footer and messenger buttons.

Every generator (home, shop, brand, project, article, landing pages) builds its header and footer here, so the whole site
changes in one place. The styles live in dist/assets/ombor.css, the small script in dist/assets/ombor.js.
"""

import html
import re

SITE = "https://ostic.uz"
LANGS = ["ru", "uz", "en"]
ASSET_V = "4"  # bump when ombor.css / ombor.js change, so browsers fetch them again
HOME = {"ru": "/", "uz": "/uz/", "en": "/en/"}
PHONES = [("+998880669722", "+998 88 066 97 22"), ("+998980078824", "+998 98 007 88 24")]
EMAIL = "info@eightdoors.uz"
TG = "https://t.me/OSTIC_uz"
WA = "https://wa.me/998980078824"


def esc(s):
    return html.escape(str(s), quote=True)


def shop_url(lang):
    return "/shop/" if lang == "ru" else f"/shop/?lang={lang}"


TXT = {
    "ru": {
        "catalog": "Каталог", "allGoods": "Все товары", "allBrands": "Все бренды", "homeTab": "Главная", "call": "Позвонить",
        "skip": "Перейти к содержанию", "home": "OSTIC — на главную", "menu": "Меню", "cart": "Корзина",
        "search": "Поиск по каталогу", "searchPh": "Артикул, название или бренд", "find": "Найти",
        "nav": [("shop", "Магазин"), ("brands", "Бренды"), ("projects", "Проекты"), ("calc", "Калькулятор"),
                ("showroom", "Шоурум"), ("articles", "Статьи")],
        "about": "Официальный дилер TICA, OSRAM / LEDVANCE и SIMON, официальный партнёр SALTO. Склад и шоурум в Ташкенте.",
        "fCat": "Каталог", "fCo": "Компания", "fContact": "Контакты",
        "cat": [("/shop/ru/led.html", "LED-освещение"), ("/shop/ru/tica.html", "Фанкойлы TICA"),
                ("/shop/ru/chillers.html", "Чиллеры TICA"), ("/shop/ru/simon.html", "Розетки и выключатели Simon"),
                ("/shop/ru/interra.html", "Interra KNX")],
        "co": [("/projects/ru/", "Проекты"), ("/articles/ru/", "Статьи"), ("/downloads/ru/", "Документы"),
               ("/catalog/ru/", "Бренды"), ("/o-kompanii.html", "О компании"), ("/voprosy.html", "Частые вопросы")],
        "addr": "Ташкент, ул. Нурафшон, 51", "hours": "Пн–Сб 09:00–18:00",
        "legal": "OSTIC · EIGHT DOORS MCHJ", "legal2": "Цены шоурума указаны с НДС. Цены и сроки подтверждает менеджер.",
    },
    "uz": {
        "catalog": "Katalog", "allGoods": "Barcha mahsulotlar", "allBrands": "Barcha brendlar", "homeTab": "Bosh sahifa", "call": "Qo‘ng‘iroq",
        "skip": "Asosiy qismga o‘tish", "home": "OSTIC — bosh sahifa", "menu": "Menyu", "cart": "Savat",
        "search": "Katalogdan qidirish", "searchPh": "Artikul, nom yoki brend", "find": "Topish",
        "nav": [("shop", "Do‘kon"), ("brands", "Brendlar"), ("projects", "Loyihalar"), ("calc", "Kalkulyator"),
                ("showroom", "Shourum"), ("articles", "Maqolalar")],
        "about": "TICA, OSRAM / LEDVANCE va SIMON rasmiy dileri, SALTO rasmiy hamkori. Toshkentda ombor va shourum.",
        "fCat": "Katalog", "fCo": "Kompaniya", "fContact": "Aloqa",
        "cat": [("/shop/uz/led.html", "LED yoritish"), ("/shop/uz/tica.html", "TICA fankoyllari"),
                ("/shop/uz/chillers.html", "TICA chillerlari"), ("/shop/uz/simon.html", "Simon rozetka va o‘chirgichlari"),
                ("/shop/uz/interra.html", "Interra KNX")],
        "co": [("/projects/uz/", "Loyihalar"), ("/articles/uz/", "Maqolalar"), ("/downloads/uz/", "Hujjatlar"),
               ("/catalog/uz/", "Brendlar"), ("/ostic-haqida.html", "OSTIC haqida"), ("/savollar.html", "Savol-javob")],
        "addr": "Toshkent, Nurafshon ko‘chasi, 51", "hours": "Du–Sha 09:00–18:00",
        "legal": "OSTIC · EIGHT DOORS MCHJ", "legal2": "Shourum narxlari QQS bilan. Narx va muddatni menejer tasdiqlaydi.",
    },
    "en": {
        "catalog": "Catalogue", "allGoods": "All products", "allBrands": "All brands", "homeTab": "Home", "call": "Call",
        "skip": "Skip to content", "home": "OSTIC — home", "menu": "Menu", "cart": "Cart",
        "search": "Search the catalogue", "searchPh": "Article, name or brand", "find": "Search",
        "nav": [("shop", "Shop"), ("brands", "Brands"), ("projects", "Projects"), ("calc", "Calculator"),
                ("showroom", "Showroom"), ("articles", "Articles")],
        "about": "Official dealer of TICA, OSRAM / LEDVANCE and SIMON, official SALTO partner. Warehouse and showroom in Tashkent.",
        "fCat": "Catalogue", "fCo": "Company", "fContact": "Contacts",
        "cat": [("/shop/en/led.html", "LED lighting"), ("/shop/en/tica.html", "TICA fan coils"),
                ("/shop/en/chillers.html", "TICA chillers"), ("/shop/en/simon.html", "Simon sockets and switches"),
                ("/shop/en/interra.html", "Interra KNX")],
        "co": [("/projects/en/", "Projects"), ("/articles/en/", "Articles"), ("/downloads/en/", "Documents"),
               ("/catalog/en/", "Brands"), ("/about.html", "About OSTIC"), ("/faq.html", "FAQ")],
        "addr": "51 Nurafshon St, Tashkent", "hours": "Mon–Sat 09:00–18:00",
        "legal": "OSTIC · EIGHT DOORS LLC", "legal2": "Showroom prices include VAT. A manager confirms prices and lead times.",
    },
}


def nav_url(key, lang):
    return {
        "shop": shop_url(lang), "brands": f"/catalog/{lang}/", "projects": f"/projects/{lang}/",
        "calc": HOME[lang] + "#kalkulyator", "showroom": HOME[lang] + "#shourum", "articles": f"/articles/{lang}/",
    }[key]


def head_links():
    """Fonts, the shared stylesheet and script (deferred). Put inside <head>."""
    return ('<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
            '<link href="https://fonts.googleapis.com/css2?family=Geologica:wght@600;700;800&family=Golos+Text:wght@400;500;600;700&display=swap" rel="stylesheet">'
            f'<link rel="stylesheet" href="/assets/ombor.css?v={ASSET_V}">'
            f'<script src="/assets/ombor.js?v={ASSET_V}" defer></script>'
            '<link rel="icon" href="/assets/ostic-icon.png">')


SEARCH_SVG = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/></svg>'
CART_SVG = ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M3 4h2l2.4 11.2a2 2 0 0 0 2 1.6h7.7a2 2 0 0 0 2-1.5L21 8H6.2"/>'
            '<circle cx="10" cy="20.5" r="1.3"/><circle cx="17" cy="20.5" r="1.3"/></svg>')
CHAT_SVG = ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round" aria-hidden="true">'
            '<path d="M4 5h16v11H9l-5 4z"/><path d="M8 9.5h8M8 12.5h5"/></svg>')
MENU_SVG = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" aria-hidden="true"><path d="M4 7h16M4 12h16M4 17h16"/></svg>'
TG_SVG = ('<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M21.4 4.2 2.9 11.3c-1.3.5-1.2 1.2-.2 1.5l4.7 1.5 1.8 5.5c.2.6.4.8.9.8.4 0 .6-.2.9-.4l2.3-2.2 4.7 3.5c.9.5 1.5.2 1.7-.8l3.1-14.6c.3-1.3-.5-1.9-1.4-1.5zM9.8 14.6l-.4 3.9-1.5-4.6 10-6.3c.5-.3.9-.1.5.2z"/></svg>')
WA_SVG = ('<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="none" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round" d="M12 3a9 9 0 0 0-7.7 13.6L3 21l4.5-1.2A9 9 0 1 0 12 3z"/>'
          '<path fill="currentColor" d="M8.6 7.9c.2-.4.4-.4.6-.4h.5c.2 0 .4 0 .5.4l.7 1.7c.1.2 0 .4-.1.6l-.5.6c-.1.1-.2.3 0 .5.4.8 1 1.5 1.7 2 .5.4 1.1.7 1.7.9.2.1.4 0 .5-.1l.7-.8c.2-.2.3-.2.5-.1l1.6.8c.2.1.4.2.4.4 0 .3 0 1-.4 1.5-.4.5-1.3.9-2 .9-1.2 0-2.9-.6-4.5-2.1-1.7-1.6-2.6-3.4-2.7-4.6 0-.9.3-1.6.8-2.2z"/></svg>')


def lang_links(lang, alternates, cls="o-langs"):
    """alternates: {lang: path} of this page in each language (missing language -> its home page)."""
    out = []
    for l in LANGS:
        if l == lang:
            out.append(f'<span aria-current="true">{l.upper()}</span>')
        else:
            out.append(f'<a href="{esc((alternates or {}).get(l) or HOME[l])}" hreflang="{l}" lang="{l}">{l.upper()}</a>')
    return f'<div class="{cls}" role="group" aria-label="Til / Язык / Language">{"".join(out)}</div>'


def lang_switch(lang, alternates, cls, buttons):
    if not buttons:
        return lang_links(lang, alternates, cls)
    btns = "".join(f'<button type="button" data-lang="{l}" aria-pressed="{str(l == lang).lower()}">{l.upper()}</button>' for l in LANGS)
    return f'<div class="{cls}" role="group" aria-label="Til / Язык / Language">{btns}</div>'


SECTION_KEYS = ["led", "tica", "chillers", "simon", "interra"]  # the order of TXT[lang]["cat"]


def catalog_menu(lang, active=None):
    """The "Catalogue" button and the panel it opens: shop sections with their drawings, and the brand pages."""
    t = TXT[lang]
    rows = [(shop_url(lang), "box", t["allGoods"])] + [(h, SEC_ICON[k], x) for (h, x), k in zip(t["cat"], SECTION_KEYS)]
    links = "".join(f'<a href="{h}"><span class="ci">{icon(ic, "si")}</span><span>{esc(x)}</span></a>' for h, ic, x in rows)
    links += f'<a class="more" href="/catalog/{lang}/">{esc(t["allBrands"])} →</a>'
    cur = ' aria-current="page"' if active == "shop" else ""
    return (f'<div class="o-cat"><button type="button" class="o-catbtn" aria-expanded="false"{cur}>{icon("grid", "si")}'
            f'<span>{esc(t["catalog"])}</span></button><div class="o-catmenu" hidden>{links}</div></div>')


def nav_links(lang, active=None):
    return catalog_menu(lang, active) + "".join(
        f'<a href="{esc(nav_url(k, lang))}"{" aria-current=\"page\"" if k == active else ""}>{esc(label)}</a>'
        for k, label in TXT[lang]["nav"] if k != "shop")


def appbar_inner(lang):
    """The phone's bottom bar: home, catalogue, cart, call."""
    t = TXT[lang]
    cart = shop_url(lang) + ("&" if lang != "ru" else "?") + "cart=1"
    return (f'<a href="{HOME[lang]}">{icon("home", "si")}<span>{esc(t["homeTab"])}</span></a>'
            f'<a href="{shop_url(lang)}">{icon("grid", "si")}<span>{esc(t["catalog"])}</span></a>'
            f'<a href="{esc(cart)}" data-cart>{icon("cart", "si")}<span>{esc(t["cart"])}</span><b data-cart-count>0</b></a>'
            f'<a href="tel:{PHONES[0][0]}">{icon("phone", "si")}<span>{esc(t["call"])}</span></a>')


def header(lang, active=None, alternates=None, search=True, cart_href=None, cart_button_id=None, search_id="o-q", lang_buttons=False):
    """The blue header band. active: a nav key ('shop', 'brands', ...). cart_button_id: render the cart as a <button>
    with this id (the shop page opens its own cart dialog) instead of a link to the shop's cart. lang_buttons: language
    switches as <button data-lang> (the shop page changes language in place) instead of links."""
    t = TXT[lang]
    nav = nav_links(lang, active)
    form = (f'<form class="o-hsearch" role="search" action="/shop/" method="get"><label class="o-sr" for="{search_id}">{esc(t["search"])}</label>'
            f'<input id="{search_id}" name="q" type="search" autocomplete="off" placeholder="{esc(t["searchPh"])}" data-i18n-ph="searchPh">'
            f'<input type="hidden" name="lang" value="{lang}"><button type="submit" aria-label="{esc(t["find"])}">{SEARCH_SVG}</button></form>'
            if search else '<span class="o-sp"></span>')
    count_id = ' id="cartCount"' if cart_button_id else ""
    cart_inner = f'{CART_SVG}<span data-i18n="cart">{esc(t["cart"])}</span><b data-cart-count{count_id} aria-live="polite">0</b>'
    if cart_button_id:
        cart = f'<button type="button" class="o-cartbtn" id="{cart_button_id}">{cart_inner}</button>'
    else:
        cart = f'<a class="o-cartbtn" href="{esc(cart_href or shop_url(lang) + ("&" if lang != "ru" else "?") + "cart=1")}">{cart_inner}</a>'
    tels = "".join(f'<a class="tel" href="tel:{n}">{esc(s)}</a>' for n, s in PHONES[:1])
    return (f'<a class="o-skip" href="#main">{esc(t["skip"])}</a>'
            f'<header class="o-top"><div class="o-wrap">'
            f'<a class="o-logo" href="{HOME[lang]}" aria-label="{esc(t["home"])}"><img src="/assets/ostic-logo.png?v=3" alt="OSTIC" width="96" height="24"></a>'
            f'<nav class="o-nav" aria-label="{esc(t["menu"])}">{nav}</nav>{form}'
            f'{lang_switch(lang, alternates, "o-langs desk", lang_buttons)}{cart}'
            f'<button type="button" class="o-burger" aria-expanded="false" aria-controls="o-drawer" aria-label="{esc(t["menu"])}">{MENU_SVG}</button>'
            f'</div><div class="o-drawer" id="o-drawer"><div class="o-wrap"><nav aria-label="{esc(t["menu"])}">{nav}</nav>'
            f'{lang_switch(lang, alternates, "o-langs", lang_buttons)}{tels}</div></div></header>')


def footer(lang):
    t = TXT[lang]
    cat = "".join(f'<li><a href="{h}">{esc(x)}</a></li>' for h, x in t["cat"])
    co = "".join(f'<li><a href="{h}">{esc(x)}</a></li>' for h, x in t["co"])
    tels = "".join(f'<a class="tel" href="tel:{n}">{esc(s)}</a>' for n, s in PHONES)
    return (f'<footer class="o-foot" id="o-footer"><div class="o-wrap"><div class="cols">'
            f'<div><a class="logo" href="{HOME[lang]}"><img src="/assets/ostic-logo.png?v=3" alt="OSTIC" width="96" height="24"></a>'
            f'<p>{esc(t["about"])}</p></div>'
            f'<div><h4>{esc(t["fCat"])}</h4><ul>{cat}</ul></div>'
            f'<div><h4>{esc(t["fCo"])}</h4><ul>{co}</ul></div>'
            f'<div><h4>{esc(t["fContact"])}</h4>{tels}<ul><li><a href="mailto:{EMAIL}">{EMAIL}</a></li>'
            f'<li>{esc(t["addr"])}</li><li>{esc(t["hours"])}</li><li><a href="{TG}" rel="noopener">Telegram</a> · <a href="{WA}" rel="noopener">WhatsApp</a></li></ul></div>'
            f'</div><div class="legal"><span>© 2026 {esc(t["legal"])}</span><span>{esc(t["legal2"])}</span></div></div></footer>'
            f'<nav class="o-appbar" aria-label="{esc(t["menu"])}">{appbar_inner(lang)}</nav>'
            f'<nav class="o-msg" aria-label="Telegram / WhatsApp"><button type="button" class="o-msgt" aria-expanded="false" aria-label="Telegram / WhatsApp">{CHAT_SVG}</button><a class="tg" href="{TG}" target="_blank" rel="noopener" aria-label="Telegram: OSTIC">{TG_SVG}</a>'
            f'<a class="wa" href="{WA}" target="_blank" rel="noopener" aria-label="WhatsApp: OSTIC">{WA_SVG}</a></nav>')


def footer_inner(lang):
    """The footer's content without its <footer> wrapper and messenger buttons (the shop swaps it on a language change)."""
    f = footer(lang)
    return f[f.index(">", f.index("<footer")) + 1:f.index("</footer>")]


# ---------------------------------------------------------------- drawings (stroke icons, drawn for this site)
ICON = {
    "grid": '<rect x="4" y="4" width="7" height="7" rx="2"/><rect x="13" y="4" width="7" height="7" rx="2"/><rect x="4" y="13" width="7" height="7" rx="2"/><rect x="13" y="13" width="7" height="7" rx="2"/>',
    "home": '<path d="M4 11 12 4l8 7"/><path d="M6 9.5V20h12V9.5"/><path d="M10 20v-5h4v5"/>',
    "phone": '<path d="M6.5 4h3l1.5 4-2 1.3a11 11 0 0 0 5.7 5.7L16 13l4 1.5v3a2 2 0 0 1-2 2A15 15 0 0 1 4.5 6a2 2 0 0 1 2-2z"/>',
    "cart": '<path d="M3 4h2l2.2 10.5a1.5 1.5 0 0 0 1.5 1.2h8.6a1.5 1.5 0 0 0 1.5-1.1L20.5 8H6.2"/><circle cx="9.5" cy="19.5" r="1.3"/><circle cx="17" cy="19.5" r="1.3"/>',
    "snow": '<path d="M12 3v18M4.2 7.5l15.6 9M4.2 16.5l15.6-9"/><path d="m9.5 4.5 2.5 2 2.5-2M9.5 19.5l2.5-2 2.5 2"/>',
    "box": '<path d="M4 8.5 12 4l8 4.5v7L12 20l-8-4.5z"/><path d="M4 8.5 12 13l8-4.5M12 13v7"/><path d="m8 6.3 8 4.5"/>',
    "bulb": '<path d="M9 17h6M10 20h4"/><path d="M12 3a6 6 0 0 0-3.6 10.8c.6.5 1 1.2 1 2V17h5.2v-1.2c0-.8.4-1.5 1-2A6 6 0 0 0 12 3z"/><path d="M12 7v3"/>',
    "fan": '<circle cx="12" cy="12" r="1.6"/><path d="M12 10.4C11 6 12.5 3.5 15 4c2 .4 1.5 3.6-1.3 6M13.6 12.4c4.4-.7 6.7 1 6 3.4-.5 1.9-3.6 1.2-5.8-1.6M10.8 13.2c-2.8 3.5-5.7 3.8-6.6 1.5-.7-1.9 2-3.3 5.3-2.7"/>',
    "socket": '<rect x="4" y="4" width="16" height="16" rx="4"/><circle cx="12" cy="12" r="4.6"/><path d="M10.2 11.4v1.2M13.8 11.4v1.2"/>',
    "knx": '<rect x="5" y="3.5" width="14" height="17" rx="3"/><path d="M8.5 8h7M8.5 12h7"/><circle cx="12" cy="16.5" r="1.2"/>',
    "doc": '<path d="M7 3h7l5 5v13H7z"/><path d="M14 3v5h5M10 13h6M10 17h6"/>',
    "pin": '<path d="M12 21s7-6.2 7-11.5A7 7 0 0 0 5 9.5C5 14.8 12 21 12 21z"/><circle cx="12" cy="9.5" r="2.5"/>',
    "calc": '<rect x="5" y="3" width="14" height="18" rx="3"/><path d="M8 7h8M8.5 11.5h1M12 11.5h0M15 11.5h.5M8.5 15h1M12 15h0M15 15h.5M8.5 18h7"/>',
    "check": '<path d="m5 12.5 4.5 4.5L19 7.5"/>',
    "arrow": '<path d="M5 12h14M13 6l6 6-6 6"/>',
    "upload": '<path d="M12 16V4M7 9l5-5 5 5"/><path d="M4 16v3a1 1 0 0 0 1 1h14a1 1 0 0 0 1-1v-3"/>',
}


def icon(name, cls="ic"):
    return (f'<svg class="{cls}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" '
            f'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{ICON[name]}</svg>')



# the shop's sections, each with its drawing
SEC_ICON = {"all": "box", "led": "bulb", "tica": "fan", "chillers": "snow", "simon": "socket", "interra": "knx"}


# ---------------------------------------------------------------- finishing a generated content page
_BAND = re.compile(
    r'<main(?: id="main")?><div class="wrap( hub)?">\s*(<p class="crumbs">.*?</p>)?\s*(<p class="k">.*?</p>)?\s*'
    r'<h1>(.*?)</h1>\s*(<p class="lead">.*?</p>)?', re.S)
_OLD_HOME = re.compile(r'https://ostic\.uz/\?lang=(ru|uz|en)(?:&amp;|&)brand=(tica|osram|simon|salto)#catalog')
_OLD_ANCHOR = re.compile(r'https://ostic\.uz/\?lang=(ru|uz|en)(#[a-z-]+)?(?=")')
_ANCHOR = {"#tools": "#kalkulyator", "#calc": "#kalkulyator", "#showroom": "#shourum", "#ost-book": "#shourum", "#catalog": ""}


def finish(page):
    """Last touch for a generated content page: the blue head band, and links to the old one-page site pointed at the new pages."""
    page = _OLD_HOME.sub(lambda m: f"/catalog/{m.group(1)}/{m.group(2)}.html", page)
    page = _OLD_ANCHOR.sub(lambda m: HOME[m.group(1)] + _ANCHOR.get(m.group(2) or "", m.group(2) or ""), page)

    def band(m):
        hub, crumbs, k, h1, lead = (m.group(i) or "" for i in range(1, 6))
        return (f'<main id="main"><section class="o-band"><div class="wrap">{crumbs}{k}<h1>{h1}</h1>{lead}</div></section>'
                f'<div class="wrap{hub}">')
    if 'class="o-band"' not in page:
        page = _BAND.sub(band, page, count=1)
    return page
