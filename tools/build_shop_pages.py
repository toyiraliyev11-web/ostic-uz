"""Builds the search-engine pages of the ostic.uz shop (RU / UZ / EN) from the platform's live catalogue.

    dist/shop/<lang>/<section>.html     one page per section: led, tica (fan coils), chillers, simon, interra
    dist/shop/<lang>/p/<slug>.html      one page per product (name, article, brand, photo, showroom price where
                                        the platform publishes one, stock, schema.org Product)
    dist/shop/sitemap.xml               every page above, with hreflang

The shop itself (dist/shop/index.html) stays the interactive page; these are plain HTML a crawler reads without
running scripts. Each product page refreshes its price and stock from the platform when a visitor opens it.

Run from the repo root:  python tools/build_shop_pages.py   (then repack zz-shop.zip)
Nothing here ever shows a cost or an agent price: the platform does not send them.
"""
import json
import re
import sys
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_brand_pages as B  # noqa: E402
from shop_naming import NAMING, nice, slug_text  # noqa: E402
from shop_image_fit import fit_for  # noqa: E402

API = "https://cloud.osticlinks.uz/api/v1/public"
DIST, SITE, LANGS, esc = B.DIST, B.SITE, B.LANGS, B.esc
OUT = DIST / "shop"
TODAY = __import__("datetime").date.today().isoformat()
TEL = "+998880669722"

SECTIONS = ["led", "tica", "chillers", "simon", "interra"]
T = {
    "ru": {
        "shop": "Магазин", "home": "OSTIC", "sum": "сум", "priceNote": "цена шоурума с НДС", "onRequest": "Цена по запросу",
        "inStock": "В наличии", "stockN": "На складе {n} {u}", "onOrder": "Под заказ", "add": "Добавить в корзину",
        "call": "Позвонить", "brand": "Бренд", "series": "Серия", "category": "Категория", "code": "Артикул", "unit": "Единица", "type": "Тип", "model": "Обозначение",
        "related": "Похожие товары", "all": "Все товары", "count": "{n} товаров", "units": {"dona": "шт", "pcs": "шт"},
        "pTitle": "{name} — купить в Ташкенте | OSTIC", "pDescPrice": "{brand} {name}, артикул {code}. Цена шоурума {price} сум с НДС. Наличие: {stock}. Склад OSTIC в Ташкенте, доставка по Узбекистану.",
        "pDesc": "{brand} {name}, артикул {code}. Наличие: {stock}. Склад OSTIC в Ташкенте, цена и доставка по запросу.",
        "order": "Как заказать", "orderText": "Добавьте товар в корзину и отправьте заказ: менеджер OSTIC перезвонит, подтвердит цену, сроки и доставку. Или позвоните нам.",
        "about": "Описание", "specs": "Характеристики", "docs": "Документы производителя", "photo": "Фото {n}",
        "src": "Источник: {s}", "srcSeries": "Это данные серии {s}. Характеристики конкретного исполнения уточните у менеджера OSTIC.",
        "srcDesig": "Характеристики прочитаны из обозначения артикула. Полный паспорт изделия запросите у менеджера OSTIC.",
        "trust": [("Склад в Ташкенте", "Отгрузка со склада OSTIC"), ("Доставка", "По Ташкенту и всему Узбекистану"),
                  ("Шоурум", "ул. Нурафшон, 51 · Пн–Сб 09:00–18:00")], "dealer": ("Официальный дилер", "{b} в Узбекистане"),
        "sec": {
            "led": ("LED-освещение OSRAM / LEDVANCE в Ташкенте: лампы, даунлайты, панели", "LED-освещение", "Светодиодные лампы, даунлайты, панели 600×600, линейные и промышленные светильники OSRAM / LEDVANCE и Simon со склада в Ташкенте. Цены шоурума с НДС."),
            "tica": ("Фанкойлы TICA в Ташкенте: кассетные и напольно-потолочные, цена", "Фанкойлы TICA", "Кассетные и напольно-потолочные фанкойлы TICA, панели, пульты и контроллеры со склада OSTIC в Ташкенте. Цены шоурума с НДС."),
            "chillers": ("Чиллеры TICA в Ташкенте: винтовые, модульные, центробежные", "Чиллеры TICA", "Винтовые, модульные и центробежные чиллеры TICA для объектов в Узбекистане. Подбор под тепловую нагрузку, поставка под заказ, цена по запросу."),
            "simon": ("Розетки и выключатели Simon в Ташкенте: серии и наличие", "Simon", "Розетки, выключатели, рамки и электроустановочные изделия Simon со склада OSTIC в Ташкенте."),
            "interra": ("KNX Interra в Ташкенте: актуаторы, панели, модули", "Interra KNX", "Оборудование KNX Interra для умного здания: актуаторы, интерфейсы, панели управления. Склад OSTIC в Ташкенте."),
        },
        "chillerLead": "Чиллеры не держим на складе: подбираем модель под тепловую нагрузку объекта и привозим под заказ. Пришлите задачу или спецификацию.",
        "request": "Запросить подбор чиллера",
    },
    "uz": {
        "shop": "Do'kon", "home": "OSTIC", "sum": "so'm", "priceNote": "shourum narxi, QQS bilan", "onRequest": "Narxi so'rov bo'yicha",
        "inStock": "Omborda bor", "stockN": "Omborda {n} {u}", "onOrder": "Buyurtma asosida", "add": "Savatga qo'shish",
        "call": "Qo'ng'iroq qilish", "brand": "Brend", "series": "Seriya", "category": "Kategoriya", "code": "Artikul", "unit": "O'lchov", "type": "Turi", "model": "Belgilanishi",
        "related": "O'xshash mahsulotlar", "all": "Barcha mahsulotlar", "count": "{n} ta mahsulot", "units": {"dona": "dona", "pcs": "dona"},
        "pTitle": "{name} — Toshkentda sotib olish | OSTIC", "pDescPrice": "{brand} {name}, artikul {code}. Shourum narxi {price} so'm, QQS bilan. Mavjudligi: {stock}. Toshkentdagi OSTIC ombori, O'zbekiston bo'ylab yetkazib berish.",
        "pDesc": "{brand} {name}, artikul {code}. Mavjudligi: {stock}. Toshkentdagi OSTIC ombori, narx va yetkazib berish so'rov bo'yicha.",
        "order": "Qanday buyurtma qilinadi", "orderText": "Mahsulotni savatga qo'shib, buyurtmani yuboring: OSTIC menejeri qo'ng'iroq qilib, narx, muddat va yetkazib berishni tasdiqlaydi. Yoki bizga qo'ng'iroq qiling.",
        "about": "Tavsif", "specs": "Xususiyatlar", "docs": "Ishlab chiqaruvchi hujjatlari", "photo": "Rasm {n}",
        "src": "Manba: {s}", "srcSeries": "Bu {s} seriyasining ma'lumotlari. Aynan shu variantning xususiyatlarini OSTIC menejeridan so'rang.",
        "srcDesig": "Xususiyatlar artikul belgisidan olingan. Mahsulotning to'liq pasportini OSTIC menejeridan so'rang.",
        "trust": [("Toshkentda ombor", "OSTIC omboridan jo'natiladi"), ("Yetkazib berish", "Toshkent va butun O'zbekiston bo'ylab"),
                  ("Shourum", "Nurafshon ko'chasi, 51 · Du–Sha 09:00–18:00")], "dealer": ("Rasmiy diler", "O'zbekistonda {b}"),
        "sec": {
            "led": ("OSRAM / LEDVANCE LED yoritish Toshkentda: lampalar, downlightlar, panellar", "LED yoritish", "OSRAM / LEDVANCE va Simon LED lampalari, downlightlar, 600×600 panellar, chiziqli va sanoat chiroqlari Toshkentdagi ombordan. QQS bilan shourum narxlari."),
            "tica": ("TICA fankoyllari Toshkentda: kasseta va pol-shift, narxi", "TICA fankoyllari", "TICA kasseta va pol-shift fankoyllari, panellar, pultlar va kontrollerlar Toshkentdagi OSTIC omboridan. QQS bilan shourum narxlari."),
            "chillers": ("TICA chillerlari Toshkentda: vintli, modulli, markazdan qochma", "TICA chillerlari", "O'zbekistondagi obyektlar uchun TICA vintli, modulli va markazdan qochma chillerlari. Issiqlik yuklamasiga qarab tanlash, buyurtma asosida yetkazib berish, narxi so'rov bo'yicha."),
            "simon": ("Simon rozetka va viklyuchatellari Toshkentda", "Simon", "Simon rozetkalari, viklyuchatellari, ramkalari va elektr aksessuarlari Toshkentdagi OSTIC omboridan."),
            "interra": ("Interra KNX Toshkentda: aktuatorlar, panellar, modullar", "Interra KNX", "Aqlli bino uchun Interra KNX uskunalari: aktuatorlar, interfeyslar, boshqaruv panellari. Toshkentdagi OSTIC ombori."),
        },
        "chillerLead": "Chillerlarni omborda saqlamaymiz: obyektning issiqlik yuklamasiga qarab model tanlaymiz va buyurtma asosida olib kelamiz. Vazifa yoki spetsifikatsiyani yuboring.",
        "request": "Chiller tanlashni so'rash",
    },
    "en": {
        "shop": "Shop", "home": "OSTIC", "sum": "UZS", "priceNote": "showroom price, VAT included", "onRequest": "Price on request",
        "inStock": "In stock", "stockN": "{n} {u} in stock", "onOrder": "Made to order", "add": "Add to cart",
        "call": "Call", "brand": "Brand", "series": "Series", "category": "Category", "code": "Article", "unit": "Unit", "type": "Type", "model": "Designation",
        "related": "Similar products", "all": "All products", "count": "{n} products", "units": {"dona": "pcs", "pcs": "pcs"},
        "pTitle": "{name} — buy in Tashkent | OSTIC", "pDescPrice": "{brand} {name}, article {code}. Showroom price {price} UZS incl. VAT. Availability: {stock}. OSTIC warehouse in Tashkent, delivery across Uzbekistan.",
        "pDesc": "{brand} {name}, article {code}. Availability: {stock}. OSTIC warehouse in Tashkent, price and delivery on request.",
        "order": "How to order", "orderText": "Add the product to the cart and send the order: an OSTIC manager calls back to confirm the price, lead time and delivery. Or call us.",
        "about": "Description", "specs": "Specifications", "docs": "Manufacturer documents", "photo": "Photo {n}",
        "src": "Source: {s}", "srcSeries": "These are {s} series data. Ask an OSTIC manager for the specifications of this exact version.",
        "srcDesig": "Specifications are read from the article designation. Ask an OSTIC manager for the full product datasheet.",
        "trust": [("Stock in Tashkent", "Shipped from the OSTIC warehouse"), ("Delivery", "Tashkent and all of Uzbekistan"),
                  ("Showroom", "51 Nurafshon St · Mon–Sat 09:00–18:00")], "dealer": ("Official dealer", "{b} in Uzbekistan"),
        "sec": {
            "led": ("OSRAM / LEDVANCE LED lighting in Tashkent: lamps, downlights, panels", "LED lighting", "OSRAM / LEDVANCE and Simon LED lamps, downlights, 600×600 panels, battens and high bays from stock in Tashkent. Showroom prices incl. VAT."),
            "tica": ("TICA fan coil units in Tashkent: cassette and floor-ceiling, prices", "TICA fan coils", "TICA cassette and floor-ceiling fan coil units, panels, remotes and controllers from the OSTIC warehouse in Tashkent. Showroom prices incl. VAT."),
            "chillers": ("TICA chillers in Tashkent: screw, modular, centrifugal", "TICA chillers", "TICA screw, modular and centrifugal chillers for projects in Uzbekistan. Selected for the cooling load, supplied to order, price on request."),
            "simon": ("Simon sockets and switches in Tashkent", "Simon", "Simon sockets, switches, frames and wiring accessories from the OSTIC warehouse in Tashkent."),
            "interra": ("Interra KNX in Tashkent: actuators, panels, modules", "Interra KNX", "Interra KNX equipment for smart buildings: actuators, interfaces and control panels. OSTIC warehouse in Tashkent."),
        },
        "chillerLead": "Chillers are not kept in stock: we select the model for the building's cooling load and bring it in to order. Send us the task or the specification.",
        "request": "Ask for a chiller selection",
    },
}
CHILLER_SERIES = ["TASFV", "TCA-XH / TCAV", "TASF / TASD", "TWSF / TWCF"]
CYR = dict(zip("абвгдеёжзийклмнопрстуфхцчшщъыьэюяўқғҳ", "a b v g d e yo zh z i y k l m n o p r s t u f kh ts ch sh sch  y  e yu ya o q g h".split(" ")))

EXTRA_CSS = """
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(190px,1fr));gap:14px;margin:18px 0}
.pc{display:block;background:#fff;border:1px solid var(--line);border-radius:14px;overflow:hidden;text-decoration:none;color:inherit}
.pc img,.pc .ph{width:100%;aspect-ratio:1/1;object-fit:contain;background:#f3f1ec;display:block}
.pc .ph{display:grid;place-items:center;font:800 26px/1 Manrope,system-ui,sans-serif;color:rgba(15,34,51,.25)}
.pc div{padding:10px 12px 12px}.pc b{display:block;font-size:14px;line-height:1.35}.pc small{display:block;color:var(--mute);margin-top:4px}
.pc .pr{font-weight:800;margin-top:6px}.pc:hover b{text-decoration:underline}
.prod{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:28px;align-items:start}
.prod .pic{background:#f3f1ec;border-radius:16px;aspect-ratio:1/1;display:grid;place-items:center;overflow:hidden}
.prod .pic img{width:100%;height:100%;object-fit:contain}
.price{font:800 28px/1.2 Manrope,system-ui,sans-serif;margin:10px 0 2px}.price small{display:block;font:600 13px/1.4 Manrope,system-ui,sans-serif;color:var(--mute)}
.stock{font-weight:700;color:#1F7A4D}.stock.out{color:#8A5A00}
dl.facts{display:grid;grid-template-columns:auto 1fr;gap:6px 16px;margin:16px 0}dl.facts dt{color:var(--mute)}dl.facts dd{margin:0;font-weight:600}
.secnav{display:flex;flex-wrap:wrap;gap:8px;margin:0 0 18px}.secnav a{border:1px solid var(--line);border-radius:999px;padding:6px 12px;text-decoration:none;font-weight:600;font-size:14px}
.secnav a[aria-current]{background:var(--navy);color:#fff;border-color:var(--navy)}
.gal{min-width:0}.gal-track{display:flex;overflow-x:auto;scroll-snap-type:x mandatory;scrollbar-width:none;border-radius:16px;background:#f3f1ec}
.gal-track::-webkit-scrollbar{display:none}.gal-track figure{flex:0 0 100%;margin:0;aspect-ratio:1/1;scroll-snap-align:center;display:grid;place-items:center}
.gal-track img{width:100%;height:100%;object-fit:contain}
.gal-th{display:flex;gap:8px;margin-top:10px;overflow-x:auto}.gal-th button{flex:0 0 64px;height:64px;padding:0;border:2px solid transparent;border-radius:10px;background:#f3f1ec;cursor:pointer;overflow:hidden}
.gal-th button[aria-current]{border-color:var(--navy)}.gal-th img{width:100%;height:100%;object-fit:contain}
.trust{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:10px;margin:18px 0}
.trust div{border:1px solid var(--line);border-radius:12px;padding:10px 12px;background:#fff}.trust b{display:block;font-size:14px}.trust span{font-size:13px;color:var(--mute)}
table.spec{width:100%;border-collapse:collapse;margin:8px 0 6px;font-size:15px}table.spec th,table.spec td{text-align:left;padding:9px 10px;border-bottom:1px solid var(--line);vertical-align:top}
table.spec th{width:46%;font-weight:600;color:var(--mute)}table.spec tr:nth-child(odd){background:rgba(15,34,51,.03)}
.src{font-size:13px;color:var(--mute)}.docs{list-style:none;padding:0;margin:8px 0}.docs li{margin:6px 0}.docs a{font-weight:600}
.info{max-width:860px}.buybar{display:none}
@media (max-width:720px){.prod{grid-template-columns:1fr}.grid{grid-template-columns:repeat(2,minmax(0,1fr))}
.buybar{display:flex;position:fixed;left:0;right:0;bottom:0;z-index:20;gap:10px;align-items:center;justify-content:space-between;padding:10px 14px calc(10px + env(safe-area-inset-bottom));background:#fff;border-top:1px solid var(--line);box-shadow:0 -6px 18px rgba(15,34,51,.08)}
.buybar b{font:800 17px/1.2 Manrope,system-ui,sans-serif}.buybar .btn{padding:12px 16px}body.has-bar{padding-bottom:76px}}
"""


def fetch_catalog():
    req = urllib.request.Request(f"{API}/catalog.json", headers={"User-Agent": "ostic-site-build", "Origin": SITE})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)


def translit(s):
    return "".join(CYR.get(ch, ch) for ch in s.lower())


KNOWN_SLUGS = {}  # slugs already published (read from shop/index.html in main): a product keeps its URL


def slug_of(p):
    if p["id"] in KNOWN_SLUGS:
        return KNOWN_SLUGS[p["id"]]
    base = B.slugify(translit(slug_text(p)))[:70].strip("-") or "product"
    return f"{base}-{p['id'][:6]}"


def title_of(p, lang):
    return nice(p, lang)[0]


def group_of(p, lang):
    return nice(p, lang)[1]


def section_of(p):
    if (p.get("category") or "").strip().lower() == "led":
        return "led"
    return {"tica": "tica", "simon": "simon", "interra": "interra"}.get(p["brand"].lower(), p["brand"].lower())


def money(n, lang):
    return f"{n:,}".replace(",", " ") + " " + T[lang]["sum"]


def stock_text(p, lang):
    u = T[lang]
    if not p.get("in_stock"):
        return u["onOrder"]
    if p.get("qty"):
        return u["stockN"].format(n=f'{p["qty"]:,}'.replace(",", " "), u=u["units"].get((p["unit"] or "dona").lower(), p["unit"]))
    return u["inStock"]


INFO_FILE = Path(__file__).resolve().parent / "product_info.json"
INFO = json.loads(INFO_FILE.read_text(encoding="utf-8"))["items"] if INFO_FILE.is_file() else []
INFO_BY_NAME = {i["match"]["name"]: i for i in INFO if i["match"].get("name")}
INFO_BY_CODE = {i["match"]["code"].upper(): i for i in INFO if i["match"].get("code") and not i["match"].get("name")}
DEALER_BRANDS = {"tica": "TICA", "osram": "OSRAM / LEDVANCE", "simon": "SIMON"}


def info_of(p):
    """Manufacturer data for a product (tools/product_info.json): matched by the platform name, else by the article."""
    return INFO_BY_NAME.get(p["name"]) or INFO_BY_CODE.get((p.get("code") or "").strip().upper())


def tr(v, lang):
    return (v.get(lang) or v.get("ru") or "") if isinstance(v, dict) else (v or "")


def gallery_of(p):
    """Every photo of a product, full size: the shop's own or the platform's, then the manufacturer's (dist/shop/img/info/)."""
    if p.get("own"):
        pics = [f"{SITE}/shop/img/{n}?v={PHOTO_V}" for n in p["own"]]
    else:
        pics = [f"{API}/products/{p['id']}/images/{i}?size=full" for i in p["images"]]
    info = info_of(p) or {}
    return pics + [f"{SITE}/shop/img/info/{n}" for n in info.get("images", [])]


PHOTOS = json.loads((Path(__file__).resolve().parent / "shop_photos.json").read_text(encoding="utf-8"))["rules"]
PHOTO_V = 1  # bump when a file in dist/shop/img/ changes


def own_photos(p):
    """The shop's own photos for a product (tools/shop_photos.json), or None: then the platform's are used."""
    for rule in PHOTOS:
        if re.search(rule["match"], p["name"], flags=re.I):
            return rule["photos"]
    return None


def img_url(p, size):
    if p.get("own"):
        return f"{SITE}/shop/img/{p['own'][0]}?v={PHOTO_V}"
    return f"{API}/products/{p['id']}/images/{p['images'][0]}?size={size}" if p["images"] else None


def page_head(lang, title, desc, path, alternates, jsonld, image=None):
    h = B.head(lang, title, desc, path, alternates, jsonld)
    if image:
        h = h.replace(f'<meta property="og:image" content="{SITE}/assets/og-cover.jpg">', f'<meta property="og:image" content="{esc(image)}">')
    return h.replace("</style>", EXTRA_CSS + "</style>", 1)


def secnav(lang, current):
    links = [f'<a href="/shop/?lang={lang}">{esc(T[lang]["all"])}</a>']
    for s in SECTIONS:
        cur = ' aria-current="page"' if s == current else ""
        links.append(f'<a href="/shop/{lang}/{s}.html"{cur}>{esc(T[lang]["sec"][s][1])}</a>')
    return f'<nav class="secnav" aria-label="{esc(T[lang]["shop"])}">{"".join(links)}</nav>'


def crumbs(lang, *parts):
    items = [f'<a href="{SITE}/?lang={lang}">OSTIC</a>', f'<a href="/shop/?lang={lang}">{esc(T[lang]["shop"])}</a>']
    items += [f'<a href="{href}">{esc(name)}</a>' if href else esc(name) for name, href in parts]
    return f'<p class="crumbs">{" › ".join(items)}</p>'


def card(p, lang):
    name = title_of(p, lang)
    pic = f'<img src="{esc(img_url(p, "thumb"))}" alt="{esc(name)}" width="320" height="320" loading="lazy" decoding="async">' if p["images"] else f'<span class="ph" aria-hidden="true">{esc(p["brand"][:2].upper())}</span>'
    price = money(p["price"], lang) if p.get("price") else T[lang]["onRequest"]
    return (f'<a class="pc" href="/shop/{lang}/p/{slug_of(p)}.html">{pic}<div><b>{esc(name)}</b>'
            f'<small>{esc(p["brand"])} · {esc(group_of(p, lang))}</small>'
            f'<span class="pr">{esc(price)}</span><small>{esc(stock_text(p, lang))}</small></div></a>')


LIVE_JS = """<script>
(function(){var id=document.body.getAttribute('data-id');if(!id||!window.fetch)return;
fetch('%s/catalog.json').then(function(r){return r.ok?r.json():null}).then(function(d){if(!d)return;
var p=(d.products||[]).filter(function(x){return x.id===id})[0];if(!p)return;
var pr=document.querySelector('[data-live=price]'),st=document.querySelector('[data-live=stock]');
if(pr&&p.price){pr.firstChild.textContent=Math.round(p.price).toLocaleString('ru-RU')+'\\u00a0'+pr.getAttribute('data-sum');}
if(st){st.textContent=!p.in_stock?st.getAttribute('data-out'):(p.qty?st.getAttribute('data-n').replace('{n}',p.qty.toLocaleString('ru-RU')):st.getAttribute('data-in'));st.className='stock'+(p.in_stock?'':' out');}
}).catch(function(){});})();
</script>""" % API


GALLERY_JS = """<script>
(function(){var t=document.querySelector('.gal-track');if(!t)return;var b=[].slice.call(document.querySelectorAll('.gal-th button'));
b.forEach(function(x,i){x.addEventListener('click',function(){t.scrollTo({left:t.clientWidth*i,behavior:'smooth'});});});
t.addEventListener('scroll',function(){var i=Math.round(t.scrollLeft/t.clientWidth);b.forEach(function(x,j){if(j===i)x.setAttribute('aria-current','true');else x.removeAttribute('aria-current');});},{passive:true});})();
</script>"""


def gallery_html(pics, name, lang):
    figs, thumbs = [], []
    for i, src in enumerate(pics):
        alt = name if i == 0 else f'{name} — {T[lang]["photo"].format(n=i + 1)}'
        load = 'fetchpriority="high"' if i == 0 else 'loading="lazy"'
        figs.append(f'<figure><img src="{esc(src)}" alt="{esc(alt)}" width="800" height="800" {load} decoding="async"></figure>')
        cur = ' aria-current="true"' if i == 0 else ""
        thumbs.append(f'<button type="button" aria-label="{esc(T[lang]["photo"].format(n=i + 1))}"{cur}><img src="{esc(src)}" alt="" width="64" height="64" loading="lazy"></button>')
    th = f'<div class="gal-th">{"".join(thumbs)}</div>' if len(pics) > 1 else ""
    return f'<div class="gal"><div class="gal-track">{"".join(figs)}</div>{th}</div>'


def info_section(info, lang):
    """Description, specifications and documents from the manufacturer (tools/product_info.json); empty without data."""
    u = T[lang]
    parts = []
    about = tr(info.get("summary"), lang)
    if about:
        parts.append(f'<h2>{esc(u["about"])}</h2><p>{esc(about)}</p>')
    if info.get("specs"):
        rows = "".join(f'<tr><th>{esc(tr(r["label"], lang))}</th><td>{esc(tr(r["value"], lang))}</td></tr>' for r in info["specs"])
        parts.append(f'<h2>{esc(u["specs"])}</h2><table class="spec">{rows}</table>')
    src = info.get("source")
    if src and parts:
        if info.get("level") == "series":
            parts.append(f'<p class="src">{esc(u["srcSeries"].format(s=tr(info.get("series_name"), lang) or ""))}</p>')
        elif info.get("level") == "designation":
            parts.append(f'<p class="src">{esc(u["srcDesig"])}</p>')
        title = esc(tr(src.get("title"), lang))
        link = f'<a href="{esc(src["url"])}" rel="nofollow noopener" target="_blank">{title}</a>' if src.get("url") else title
        parts.append(f'<p class="src">{u["src"].format(s=link)}</p>')
    if info.get("docs"):
        items = "".join(f'<li><a href="{esc(d["url"])}" rel="nofollow noopener" target="_blank">{esc(tr(d["title"], lang))}</a>'
                        + (f' · PDF, {d["mb"]} MB' if d.get("mb") else "") + "</li>" for d in info["docs"])
        parts.append(f'<h2>{esc(u["docs"])}</h2><ul class="docs">{items}</ul>')
    return f'<section class="info">{"".join(parts)}</section>' if parts else ""


def product_page(p, lang, siblings):
    u = T[lang]
    sec = section_of(p)
    slug = slug_of(p)
    path = f"/shop/{lang}/p/{slug}.html"
    alternates = {l: f"/shop/{l}/p/{slug}.html" for l in LANGS}
    stock = stock_text(p, lang)
    code = p.get("code") or "—"
    name = title_of(p, lang)
    desc = (u["pDescPrice"] if p.get("price") else u["pDesc"]).format(brand=p["brand"], name=name, code=code, stock=stock,
                                                                    price=f'{p["price"]:,}'.replace(",", " ") if p.get("price") else "")
    named = name if p["brand"].lower() in name.lower() else f'{p["brand"]} {name}'
    if p.get("code") and p["code"].lower() not in named.lower():
        named += f' {p["code"]}'
    title = u["pTitle"].format(name=named)
    full = img_url(p, "full")
    info = info_of(p) or {}
    pics = gallery_of(p)
    about = tr(info.get("summary"), lang)
    product_ld = {"@type": "Product", "@id": f"{SITE}{path}#product", "name": named, "url": f"{SITE}{path}",
                  "brand": {"@type": "Brand", "name": p["brand"]}, "description": desc}
    if p["name"] != name:
        product_ld["alternateName"] = p["name"]
    if p.get("code"):
        product_ld["sku"] = product_ld["mpn"] = p["code"]
    if p.get("category"):
        product_ld["category"] = p["category"]
    if pics:
        product_ld["image"] = pics[:6]
    if about:
        product_ld["description"] = about
    if info.get("ean"):
        product_ld["gtin13"] = info["ean"]
    if info.get("order_code"):
        product_ld["mpn"] = info["order_code"]
    if info.get("specs"):
        product_ld["additionalProperty"] = [{"@type": "PropertyValue", "name": tr(r["label"], lang), "value": tr(r["value"], lang)}
                                            for r in info["specs"]]
    if p.get("price"):
        product_ld["offers"] = {"@type": "Offer", "price": p["price"], "priceCurrency": "UZS", "url": f"{SITE}{path}",
                                "availability": "https://schema.org/InStock" if p.get("in_stock") else "https://schema.org/PreOrder",
                                "itemCondition": "https://schema.org/NewCondition",
                                "seller": {"@type": "Organization", "name": "OSTIC", "url": SITE}}
    jsonld = {"@context": "https://schema.org", "@graph": [
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "OSTIC", "item": f"{SITE}/?lang={lang}"},
            {"@type": "ListItem", "position": 2, "name": u["shop"], "item": f"{SITE}/shop/?lang={lang}"},
            {"@type": "ListItem", "position": 3, "name": u["sec"][sec][1], "item": f"{SITE}/shop/{lang}/{sec}.html"},
            {"@type": "ListItem", "position": 4, "name": name, "item": f"{SITE}{path}"}]},
        product_ld]}
    pic = gallery_html(pics, name, lang) if pics else f'<div class="pic"><span class="ph" style="font:800 48px Manrope;color:rgba(15,34,51,.25)">{esc(p["brand"][:2].upper())}</span></div>'
    price_html = (f'<p class="price" data-live="price" data-sum="{esc(u["sum"])}">{esc(money(p["price"], lang))}<small>{esc(u["priceNote"])}</small></p>'
                  if p.get("price") else f'<p class="price">{esc(u["onRequest"])}</p>')
    unit_word = u["units"].get((p["unit"] or "dona").lower(), p["unit"])
    stock_html = (f'<p class="stock{"" if p.get("in_stock") else " out"}" data-live="stock" data-in="{esc(u["inStock"])}" '
                  f'data-out="{esc(u["onOrder"])}" data-n="{esc(u["stockN"].format(n="{n}", u=unit_word))}">{esc(stock)}</p>')
    facts = "".join(f"<dt>{esc(u[k])}</dt><dd>{esc(v)}</dd>" for k, v in
                    (("brand", p["brand"]), ("type", group_of(p, lang)), ("code", p.get("code")),
                     ("model", p["name"] if p["name"] != name else None), ("unit", unit_word)) if v)
    rel = [s for s in siblings if s["id"] != p["id"]][:8]
    rel_html = f'<h2>{esc(u["related"])}</h2><div class="grid">{"".join(card(s, lang) for s in rel)}</div>' if rel else ""
    add = f"/shop/?lang={lang}&add={p['id']}"
    trust = list(u["trust"])
    if p["brand"].lower() in DEALER_BRANDS:
        trust.insert(0, (u["dealer"][0], u["dealer"][1].format(b=DEALER_BRANDS[p["brand"].lower()])))
    trust_html = '<div class="trust">' + "".join(f"<div><b>{esc(a)}</b><span>{esc(b)}</span></div>" for a, b in trust) + "</div>"
    info_html = info_section(info, lang)
    bar_price = money(p["price"], lang) if p.get("price") else u["onRequest"]
    buybar = f'<div class="buybar"><b>{esc(bar_price)}</b><a class="btn primary" href="{add}" rel="nofollow">{esc(u["add"])}</a></div>'
    body = f"""<body class="has-bar" data-id="{esc(p['id'])}">
<main><div class="wrap">
{crumbs(lang, (u["sec"][sec][1], f"/shop/{lang}/{sec}.html"), (name, None))}
{secnav(lang, sec)}
<div class="prod">{pic}<div>
<p class="k">{esc(p["brand"])} · {esc(group_of(p, lang))}</p><h1>{esc(name)}</h1>
{price_html}{stock_html}
<div class="cta"><a class="btn primary" href="{add}" rel="nofollow">{esc(u["add"])}</a><a class="btn" href="tel:{TEL}">{esc(u["call"])}: {B.PHONES.split(" · ")[0]}</a></div>
{trust_html}
<dl class="facts">{facts}</dl>
</div></div>
{info_html}
<h2>{esc(u["order"])}</h2><p>{esc(u["orderText"])}</p>
{rel_html}
</div></main>
{B.footer_html(lang)}
{buybar}
{LIVE_JS}{GALLERY_JS if len(pics) > 1 else ""}
</body>
</html>
"""
    return path, alternates, page_head(lang, title, desc, path, alternates, jsonld, full) + body


def section_page(lang, sec, products, site_catalog):
    u = T[lang]
    title, h1, lead = u["sec"][sec]
    path = f"/shop/{lang}/{sec}.html"
    alternates = {l: f"/shop/{l}/{sec}.html" for l in LANGS}
    items_ld, chiller_html = [], ""
    if sec == "chillers":
        tica = next(b for b in site_catalog["catalog"] if b["brand"] == "TICA")
        blocks = []
        for i, it in enumerate([x for x in tica["items"] if x["series"] in CHILLER_SERIES], 1):
            img = f'/assets/catalog/{it["img"]}.jpg'
            items_ld.append({"@type": "ListItem", "position": i, "item": {
                "@type": "Product", "name": f'TICA {it["series"]} — {it["title"][lang]}', "brand": {"@type": "Brand", "name": "TICA"},
                "description": it["desc"][lang], "image": f"{SITE}{img}"}})
            blocks.append(f'<article class="series"><img src="{img}" alt="{esc("TICA " + it["series"])}" width="96" height="96" loading="lazy">'
                          f'<div><h3>{esc(it["title"][lang])}</h3><span class="meta">TICA · {esc(it["series"])} · {esc(it["meta"])}</span>'
                          f'<p>{esc(it["desc"][lang])}</p><p class="note">{esc(u["onOrder"])}, {esc(u["onRequest"].lower())}</p></div></article>')
        chiller_html = (f'<p>{esc(u["chillerLead"])}</p>{"".join(blocks)}'
                        f'<div class="cta"><a class="btn primary" href="{SITE}/?lang={lang}#contact">{esc(u["request"])}</a>'
                        f'<a class="btn" href="tel:{TEL}">{esc(u["call"])}: {B.PHONES.split(" · ")[0]}</a></div>')
    else:
        for i, p in enumerate(products, 1):
            items_ld.append({"@type": "ListItem", "position": i, "url": f'{SITE}/shop/{lang}/p/{slug_of(p)}.html', "name": f'{p["brand"]} {title_of(p, lang)}'})
    jsonld = {"@context": "https://schema.org", "@graph": [
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "OSTIC", "item": f"{SITE}/?lang={lang}"},
            {"@type": "ListItem", "position": 2, "name": u["shop"], "item": f"{SITE}/shop/?lang={lang}"},
            {"@type": "ListItem", "position": 3, "name": h1, "item": f"{SITE}{path}"}]},
        {"@type": "CollectionPage", "url": f"{SITE}{path}", "name": title, "inLanguage": lang, "description": lead,
         "mainEntity": {"@type": "ItemList", "numberOfItems": len(items_ld), "itemListElement": items_ld}}]}
    grid = f'<p class="note">{esc(u["count"].format(n=len(products)))}</p><div class="grid">{"".join(card(p, lang) for p in products)}</div>' if products else ""
    body = f"""<body>
<main><div class="wrap">
{crumbs(lang, (h1, None))}
{secnav(lang, sec)}
<h1>{esc(h1)}</h1><p class="lead">{esc(lead)}</p>
{chiller_html}{grid}
</div></main>
{B.footer_html(lang)}
</body>
</html>
"""
    return path, alternates, page_head(lang, title + " | OSTIC", lead, path, alternates, jsonld) + body


def write_sitemap(pages):
    urls = []
    for path, alternates in pages:
        alts = "".join(f'\n    <xhtml:link rel="alternate" hreflang="{l}" href="{SITE}{p}"/>' for l, p in alternates.items())
        urls.append(f"  <url>\n    <loc>{SITE}{path}</loc>{alts}\n    <lastmod>{TODAY}</lastmod>\n  </url>")
    (OUT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"\n'
                                     '        xmlns:xhtml="http://www.w3.org/1999/xhtml">\n' + "\n".join(urls) + "\n</urlset>\n", encoding="utf-8")


def main():
    shop = OUT / "index.html"
    text = shop.read_text(encoding="utf-8")
    m = re.search(r'<script type="application/json" id="slugs">(.*?)</script>', text, flags=re.S)
    if not m:
        raise SystemExit("shop/index.html has no slugs block")
    KNOWN_SLUGS.update(json.loads(m.group(1) or "{}"))
    catalog = fetch_catalog()
    for p in catalog["products"]:
        if own_photos(p):
            p["own"] = own_photos(p)
    site_catalog = B.load_data()
    products = sorted(catalog["products"], key=lambda p: (section_of(p), group_of(p, "en"), title_of(p, "en")))
    # Inside a section: priced products first (OSRAM, TICA), then by brand, group and title.
    first = lambda p: (0 if p.get("price") else 1, p["brand"].lower(), group_of(p, "en"), title_of(p, "en"))  # noqa: E731
    by_section = {s: sorted((p for p in products if section_of(p) == s), key=first) for s in SECTIONS}
    by_series = {}
    for p in products:
        by_series.setdefault((section_of(p), group_of(p, "en")), []).append(p)
    for lang in LANGS:
        for d in (OUT / lang / "p",):
            d.mkdir(parents=True, exist_ok=True)
            for old in d.glob("*.html"):
                old.unlink()  # a product that left the shop leaves no stale page behind
    pages = []
    for lang in LANGS:
        for sec in SECTIONS:
            path, alts, html = section_page(lang, sec, by_section[sec], site_catalog)
            (DIST / path.lstrip("/")).write_text(html, encoding="utf-8")
            if lang == "ru":
                pages.append((path, alts))
        for p in products:
            path, alts, html = product_page(p, lang, by_series[(section_of(p), group_of(p, "en"))])
            (DIST / path.lstrip("/")).write_text(html, encoding="utf-8")
            if lang == "ru":
                pages.append((path, alts))
    for lang in ("uz", "en"):  # every language version gets its own <url> entry too
        pages += [(a[lang], a) for _, a in list(pages[: len(SECTIONS) + len(products)])]
    write_sitemap(pages)
    # The interactive shop links each card to its page ({product id: slug}) and titles it with the same rules.
    slugs = json.dumps({p["id"]: slug_of(p) for p in products}, separators=(",", ":"))
    naming = json.dumps({k: v for k, v in NAMING.items() if not k.startswith("_")}, ensure_ascii=False, separators=(",", ":"))
    # ... and frames each photo on the product ({image id: box}, see tools/shop_image_fit.py).
    # Products with the shop's own photos show those instead of the platform's ({product id: [file]}).
    own = {p["id"]: p["own"] for p in products if p.get("own")}
    for name in {n for files in own.values() for n in files}:
        if not (OUT / "img" / name).is_file():
            raise SystemExit(f"tools/shop_photos.json names dist/shop/img/{name}, which does not exist")
    photos = json.dumps({"v": PHOTO_V, "by": own}, separators=(",", ":"))
    imgfit = json.dumps(fit_for([p for p in products if not p.get("own")], OUT / "img", sorted({n for f in own.values() for n in f})),
                        separators=(",", ":"))
    for block, data in (("slugs", slugs), ("naming", naming), ("imgfit", imgfit), ("photos", photos)):
        text, n = re.subn(f'<script type="application/json" id="{block}">.*?</script>',
                          lambda _m: f'<script type="application/json" id="{block}">{data}</script>', text, flags=re.S)
        if n != 1:
            raise SystemExit(f"shop/index.html has no {block} block")
    shop.write_text(text, encoding="utf-8")
    print(f"{len(products)} products, {len(SECTIONS)} sections, {len(pages)} URLs in shop/sitemap.xml")


if __name__ == "__main__":
    main()
