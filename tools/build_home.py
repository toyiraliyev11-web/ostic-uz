"""Builds the ostic.uz home page in the "Ombor" design, one static page per language:

    dist/index.html      Russian (and the address old ?lang=uz / ?lang=en links arrive at: a script sends them on)
    dist/uz/index.html   Uzbek
    dist/en/index.html   English

Content: search over the shop, collection tiles with live counts, popular products with showroom prices, official dealer
status, directions, calculators linked to shop products, a "send us your specification" form with a file, projects,
clients, how we work, the showroom with a visit booking, and the contact form.

Texts of the earlier home page sections come from tools/home_copy.json; products from the platform's public catalogue.
Requests go where the earlier home page sent them (the Telegram chat it used, read from the published page in
zz-seo.zip, and LEAD_WEBHOOK when set); the visitor can also send the same text to WhatsApp.

Run from the repo root:  python tools/build_home.py   (then repack zz-seo.zip)
"""
import json
import re
import sys
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_brand_pages as B  # noqa: E402
import build_shop_pages as S  # noqa: E402
import ombor  # noqa: E402
from ombor import esc  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
DIST, SITE, LANGS = B.DIST, B.SITE, B.LANGS
COPY = json.loads((Path(__file__).resolve().parent / "home_copy.json").read_text(encoding="utf-8"))
PROJECTS = json.loads((Path(__file__).resolve().parent / "projects.json").read_text(encoding="utf-8"))["projects"]


def lead_config():
    """The Telegram chat and webhook the published home page sends requests to (never printed)."""
    with zipfile.ZipFile(ROOT / "zz-seo.zip") as z:
        page = z.read("index.html").decode("utf-8")
    cfg = re.search(r'<script type="application/json" id="home-cfg">(.*?)</script>', page, flags=re.S)
    if cfg:  # a home page this script built
        c = json.loads(cfg.group(1))
        return c.get("tg", ""), c.get("chat", ""), c.get("hook", "")
    tok = re.search(r"TG_TOKEN\s*[=:]\s*'([^']*)'", page)
    chat = re.search(r"TG_CHAT\s*[=:]\s*'([^']*)'", page)
    hook = re.search(r"LEAD_WEBHOOK\s*[=:]\s*'([^']*)'", page)
    return (tok.group(1) if tok else ""), (chat.group(1) if chat else ""), (hook.group(1) if hook else "")


# ---------------------------------------------------------------- texts written for this page
H = {
    "ru": {
        "title": "OSTIC — свет, климат и электрика со склада в Ташкенте | OSRAM, TICA, Simon, SALTO",
        "desc": "Официальный дилер TICA, OSRAM / LEDVANCE и SIMON, партнёр SALTO. Склад и шоурум в Ташкенте: цены шоурума, наличие, заказ с обратным звонком, расчёт освещения и климата по проекту.",
        "h1": "Свет, климат и электрика — со склада в Ташкенте",
        "lead": "Официальный дилер TICA, OSRAM / LEDVANCE и SIMON, партнёр SALTO.",
        "searchPh": "Артикул, название или бренд", "find": "Найти",
        "chips": ["LED-панель", "Фанкойл", "Даунлайт", "Simon", "KNX", "Прожектор"],
        "tiles": [("Есть на складе", "{n} товаров"), ("Освещение", "{n} товаров OSRAM"), ("Климат", "{n} фанкойлов TICA"),
                  ("Розетки и выключатели", "{n} товаров Simon"), ("Умное здание", "{n} товаров Interra и KNX")],
        "popTitle": "Популярное со склада", "popLead": "Цены шоурума с НДС. Остальное — по запросу.", "popAll": "Весь магазин",
        "add": "В корзину", "inStock": "На складе", "askPrice": "Цена по запросу",
        "dirTitle": "Направления", "dirLead": "Четыре бренда, с которыми у нас прямые соглашения.",
        "calcTitle": "Посчитайте до звонка", "calcLead": "Оценка за минуту — и сразу товары из магазина под неё. Точный расчёт делаем по проекту.",
        "calcFor": "Под эту оценку", "calcAdd": "Положить {n} шт. в корзину", "calcSum": "≈ {s} по цене шоурума", "calcShop": "Фанкойлы TICA в магазине",
        "specTitle": "Пришлите спецификацию — посчитаем цену",
        "specLead": "Для проектировщиков, подрядчиков и закупщиков: приложите спецификацию (PDF, Excel, Word, DWG или фото), мы подберём позиции и пришлём коммерческое предложение.",
        "specFile": "Файл спецификации", "specHint": "PDF, XLS(X), DOC(X), DWG, JPG, PNG · до 20 МБ", "specNote": "Комментарий (необязательно)",
        "specNotePh": "Объект, сроки, аналоги допустимы или нет", "specSend": "Отправить спецификацию",
        "specDone": "Спецификация отправлена. Менеджер свяжется с вами в рабочее время.", "specBig": "Файл больше 20 МБ: отправьте его в Telegram или на почту.",
        "projTitle": "Объекты, куда мы поставляли", "projAll": "Все проекты",
        "clientsTitle": "Кому поставляли",
        "procTitle": "Как мы работаем",
        "contactTitle": "Обсудим ваш объект", "contactLead": "Оставьте имя и телефон — менеджер OSTIC перезвонит и уточнит задачу.",
        "dirs": ["Климат (TICA)", "Освещение (OSRAM / LEDVANCE)", "Электроустановка (SIMON)", "Контроль доступа (SALTO)", "Умное здание (KNX)", "Другое"],
        "sent": "Заявка отправлена", "sentBody": "Спасибо! Менеджер свяжется с вами в рабочее время.", "wa": "Продублировать в WhatsApp",
        "needName": "Напишите имя и телефон — по ним менеджер свяжется с вами.", "failed": "Не отправилось. Позвоните нам или напишите в WhatsApp.",
        "certOpen": "Сертификат", "brandPage": "Каталог бренда", "visitNote": "Фото — визуализации проекта интерьера шоурума.",
        "time": "Время", "langName": "Русский",
    },
    "uz": {
        "title": "OSTIC — yorug‘lik, iqlim va elektrika Toshkentdagi ombordan | OSRAM, TICA, Simon, SALTO",
        "desc": "TICA, OSRAM / LEDVANCE va SIMON rasmiy dileri, SALTO hamkori. Toshkentda ombor va shourum: shourum narxlari, mavjudlik, qayta qo‘ng‘iroq bilan buyurtma, loyiha bo‘yicha yoritish va iqlim hisobi.",
        "h1": "Yorug‘lik, iqlim va elektrika — Toshkentdagi ombordan",
        "lead": "TICA, OSRAM / LEDVANCE va SIMON rasmiy dileri, SALTO hamkori.",
        "searchPh": "Artikul, nom yoki brend", "find": "Qidirish",
        "chips": ["LED panel", "Fankoyl", "Downlight", "Simon", "KNX", "Projektor"],
        "tiles": [("Omborda bor", "{n} ta mahsulot"), ("Yoritish", "{n} ta OSRAM mahsuloti"), ("Iqlim", "{n} ta TICA fankoyli"),
                  ("Rozetka va o‘chirgich", "{n} ta Simon mahsuloti"), ("Aqlli bino", "{n} ta Interra va KNX mahsuloti")],
        "popTitle": "Ombordan mashhurlari", "popLead": "Shourum narxlari QQS bilan. Qolganlari so‘rov bo‘yicha.", "popAll": "Butun do‘kon",
        "add": "Savatga", "inStock": "Omborda", "askPrice": "Narxi so‘rov bo‘yicha",
        "dirTitle": "Yo‘nalishlar", "dirLead": "To‘g‘ridan-to‘g‘ri shartnomamiz bor to‘rt brend.",
        "calcTitle": "Qo‘ng‘iroqdan oldin hisoblang", "calcLead": "Bir daqiqada baho — va unga mos do‘kondagi mahsulotlar. Aniq hisobni loyiha bo‘yicha qilamiz.",
        "calcFor": "Shu baho uchun", "calcAdd": "{n} donani savatga solish", "calcSum": "≈ {s} shourum narxida", "calcShop": "Do‘kondagi TICA fankoyllari",
        "specTitle": "Spetsifikatsiya yuboring — narxini hisoblaymiz",
        "specLead": "Loyihachilar, pudratchilar va xaridorlar uchun: spetsifikatsiyani biriktiring (PDF, Excel, Word, DWG yoki rasm), pozitsiyalarni tanlab, tijorat taklifini yuboramiz.",
        "specFile": "Spetsifikatsiya fayli", "specHint": "PDF, XLS(X), DOC(X), DWG, JPG, PNG · 20 MB gacha", "specNote": "Izoh (ixtiyoriy)",
        "specNotePh": "Obyekt, muddat, analoglar mumkinmi", "specSend": "Spetsifikatsiyani yuborish",
        "specDone": "Spetsifikatsiya yuborildi. Menejer ish vaqtida bog‘lanadi.", "specBig": "Fayl 20 MB dan katta: uni Telegram yoki pochta orqali yuboring.",
        "projTitle": "Biz yetkazib bergan obyektlar", "projAll": "Barcha loyihalar",
        "clientsTitle": "Kimlarga yetkazganmiz",
        "procTitle": "Qanday ishlaymiz",
        "contactTitle": "Obyektingizni muhokama qilamiz", "contactLead": "Ism va telefoningizni qoldiring — OSTIC menejeri qo‘ng‘iroq qilib, vazifani aniqlashtiradi.",
        "dirs": ["Iqlim (TICA)", "Yoritish (OSRAM / LEDVANCE)", "Elektr furnitura (SIMON)", "Kirish nazorati (SALTO)", "Aqlli bino (KNX)", "Boshqa"],
        "sent": "So‘rov yuborildi", "sentBody": "Rahmat! Menejer ish vaqtida siz bilan bog‘lanadi.", "wa": "WhatsApp’ga ham yuborish",
        "needName": "Ism va telefonni yozing — menejer shu orqali bog‘lanadi.", "failed": "Yuborilmadi. Bizga qo‘ng‘iroq qiling yoki WhatsApp’ga yozing.",
        "certOpen": "Sertifikat", "brandPage": "Brend katalogi", "visitNote": "Rasmlar — shourum interyeri loyihasining vizualizatsiyalari.",
        "time": "Vaqt", "langName": "O‘zbekcha",
    },
    "en": {
        "title": "OSTIC — lighting, climate and wiring from stock in Tashkent | OSRAM, TICA, Simon, SALTO",
        "desc": "Official dealer of TICA, OSRAM / LEDVANCE and SIMON, SALTO partner. Warehouse and showroom in Tashkent: showroom prices, stock, order with a call back, lighting and climate calculations per project.",
        "h1": "Lighting, climate and wiring — from stock in Tashkent",
        "lead": "Official dealer of TICA, OSRAM / LEDVANCE and SIMON, SALTO partner.",
        "searchPh": "Article, name or brand", "find": "Search",
        "chips": ["LED panel", "Fan coil", "Downlight", "Simon", "KNX", "Floodlight"],
        "tiles": [("In stock", "{n} products"), ("Lighting", "{n} OSRAM products"), ("Climate", "{n} TICA fan coils"),
                  ("Sockets and switches", "{n} Simon products"), ("Smart building", "{n} Interra and KNX products")],
        "popTitle": "Popular from stock", "popLead": "Showroom prices with VAT. The rest on request.", "popAll": "Whole shop",
        "add": "Add to cart", "inStock": "In stock", "askPrice": "Price on request",
        "dirTitle": "Directions", "dirLead": "Four brands we hold direct agreements with.",
        "calcTitle": "Work it out before you call", "calcLead": "An estimate in a minute — and the shop products that fit it. We do the exact calculation per project.",
        "calcFor": "For this estimate", "calcAdd": "Put {n} pcs in the cart", "calcSum": "≈ {s} at showroom prices", "calcShop": "TICA fan coils in the shop",
        "specTitle": "Send your specification — we price it",
        "specLead": "For designers, contractors and buyers: attach the specification (PDF, Excel, Word, DWG or a photo); we match the items and send a quotation.",
        "specFile": "Specification file", "specHint": "PDF, XLS(X), DOC(X), DWG, JPG, PNG · up to 20 MB", "specNote": "Note (optional)",
        "specNotePh": "Site, deadline, are alternatives acceptable", "specSend": "Send the specification",
        "specDone": "Specification sent. A manager contacts you during working hours.", "specBig": "The file is over 20 MB: send it via Telegram or by email.",
        "projTitle": "Sites we have supplied", "projAll": "All projects",
        "clientsTitle": "Who we supplied",
        "procTitle": "How we work",
        "contactTitle": "Let's talk about your site", "contactLead": "Leave your name and phone — an OSTIC manager calls back to clarify the task.",
        "dirs": ["Climate (TICA)", "Lighting (OSRAM / LEDVANCE)", "Wiring devices (SIMON)", "Access control (SALTO)", "Smart building (KNX)", "Other"],
        "sent": "Request sent", "sentBody": "Thank you! A manager contacts you during working hours.", "wa": "Also send to WhatsApp",
        "needName": "Enter your name and phone so a manager can reach you.", "failed": "Not sent. Call us or write on WhatsApp.",
        "certOpen": "Certificate", "brandPage": "Brand catalogue", "visitNote": "Images are visualisations of the showroom interior design.",
        "time": "Time", "langName": "English",
    },
}

HOME_V = "5"  # bump when assets/home.css or home.js change (ombor.ASSET_V covers ombor.css / ombor.js)
ICON, icon = ombor.ICON, ombor.icon


# The banner slider under the search: one slide per thing a visitor comes for. Facts only: the counts come from the
# shop catalogue, the texts name what the shop sections hold.
# (theme, photo in assets/hero, product picture or None, link, count key or None)
SLIDE_ART = [
    ("sun", "hvac-ducted", "/shop/img/info/af60ed9261.jpg", "/shop/{l}/tica.html", "tica"),
    ("sky", "led-sconces", "/shop/img/frameless-round.jpg", "/shop/{l}/led.html", "led"),
    ("night", "simon-panel", "/assets/hero/knx-ix4.jpg?v=2", "/shop/{l}/interra.html", "smart"),
    ("mint", "hotel-corridor", None, "{home}#kalkulyator", None),
]
SLIDES = {
    "ru": {"label": "Предложения OSTIC", "prev": "Предыдущий слайд", "next": "Следующий слайд", "go": "Слайд", "items": [
        ("TICA · официальный дилер", "Фанкойлы TICA со склада в Ташкенте", "Кассетные, канальные и напольно-потолочные: {n} моделей по цене шоурума с НДС.", "Смотреть фанкойлы"),
        ("OSRAM · LEDVANCE", "LED-свет для офиса, склада и дома", "Панели, даунлайты, лампы и прожекторы: {n} товаров на складе.", "В раздел «Освещение»"),
        ("Interra · Simon", "Умное здание на KNX", "Сенсорные панели Interra, выключатели и розетки Simon: {n} товаров.", "Смотреть KNX"),
        ("Бесплатно", "Посчитаем свет и климат", "Укажите площадь: калькулятор подберёт число светильников и мощность охлаждения и положит товар в корзину.", "Открыть калькулятор"),
    ]},
    "uz": {"label": "OSTIC takliflari", "prev": "Oldingi slayd", "next": "Keyingi slayd", "go": "Slayd", "items": [
        ("TICA · rasmiy diler", "TICA fankoyllari Toshkentdagi ombordan", "Kassetali, kanalli va pol-shift fankoyllar: {n} ta model, shourum narxi QQS bilan.", "Fankoyllarni ko‘rish"),
        ("OSRAM · LEDVANCE", "Ofis, ombor va uy uchun LED yorug‘lik", "Panellar, daunlaytlar, lampalar va projektorlar: omborda {n} ta mahsulot.", "Yoritish bo‘limi"),
        ("Interra · Simon", "KNX asosidagi aqlli bino", "Interra sensorli panellari, Simon rozetka va o‘chirgichlari: {n} ta mahsulot.", "KNX mahsulotlari"),
        ("Bepul", "Yorug‘lik va iqlimni hisoblaymiz", "Maydonni kiriting: kalkulyator chiroqlar sonini va sovutish quvvatini topadi, mahsulotni savatga qo‘shadi.", "Kalkulyatorni ochish"),
    ]},
    "en": {"label": "OSTIC offers", "prev": "Previous slide", "next": "Next slide", "go": "Slide", "items": [
        ("TICA · official dealer", "TICA fan coils from stock in Tashkent", "Cassette, ducted and floor-ceiling units: {n} models at showroom prices with VAT.", "See fan coils"),
        ("OSRAM · LEDVANCE", "LED light for offices, warehouses and homes", "Panels, downlights, lamps and floodlights: {n} products in stock.", "Lighting section"),
        ("Interra · Simon", "Smart building on KNX", "Interra touch panels, Simon switches and sockets: {n} products.", "KNX products"),
        ("Free", "We work out light and climate", "Enter the area: the calculator finds the number of fittings and the cooling power, and puts the products in the cart.", "Open calculator"),
    ]},
}


def slider(lang, counts):
    t = SLIDES[lang]
    n = len(t["items"])
    slides, dots = [], []
    for i, ((kicker, title, text, cta), (theme, photo, prod, href, ck)) in enumerate(zip(t["items"], SLIDE_ART)):
        num = counts.get("simon", 0) + counts.get("interra", 0) if ck == "smart" else counts.get(ck, 0)
        first = i == 0
        load = ' fetchpriority="high"' if first else ' loading="lazy"'
        hd = "h2"
        card = (f'<figure class="hs-prod"><img src="{prod}" alt="" width="400" height="400"{load} decoding="async"></figure>' if prod else "")
        slides.append(
            f'<div class="hs-slide th-{theme}" role="group" aria-roledescription="slide" aria-label="{i + 1} / {n}"{"" if first else " aria-hidden=\"true\""}>'
            f'<div class="hs-copy"><span class="hs-k">{esc(kicker)}</span><{hd} class="hs-t">{esc(title)}</{hd}>'
            f'<p>{esc(text.replace("{n}", str(num)))}</p>'
            f'<a class="hs-cta" href="{esc(href.format(l=lang, home=ombor.HOME[lang]))}"{"" if first else " tabindex=\"-1\""}>{esc(cta)} {icon("arrow", "si")}</a></div>'
            f'<div class="hs-art"><img class="hs-photo" src="/assets/hero/{photo}.jpg?v=1" alt="" width="1600" height="1066"{load} decoding="async">'
            f'<span class="hs-sun" aria-hidden="true"></span>{card}</div></div>')
        dots.append(f'<button type="button" class="hs-dot" aria-label="{esc(t["go"])} {i + 1}"{" aria-current=\"true\"" if first else ""}></button>')
    return (f'<section class="hs" aria-roledescription="carousel" aria-label="{esc(t["label"])}">'
            f'<div class="hs-track" tabindex="-1">{"".join(slides)}</div>'
            f'<div class="hs-nav"><button type="button" class="hs-arr prev" aria-label="{esc(t["prev"])}">{icon("arrow", "si")}</button>'
            f'<div class="hs-dots">{"".join(dots)}</div>'
            f'<button type="button" class="hs-arr next" aria-label="{esc(t["next"])}">{icon("arrow", "si")}</button></div></section>')


# One hotel room drawn in section. Scrolling past it switches its four systems on one by one: the ceiling
# light, the fan coil in the ceiling void, the KNX panel by the bed and the card lock on the door. It replaces the
# four "directions" photo cards: OSTIC's offer is that one warehouse supplies all four systems of the same room.
# (system key, count key or None, link)
ROOM_ART = [
    ("light", "led", "/catalog/{l}/osram.html"),
    ("air", "tica", "/solutions/{l}/tica-fan-coils.html"),
    ("knx", "smart", "/shop/{l}/interra.html"),
    ("lock", None, "/solutions/{l}/salto-hotel-locks.html"),
]
ROOM = {
    "ru": {"title": "Номер отеля: свет, климат, управление и замок с одного склада",
           "lead": "Прокрутите вниз: системы номера включаются по очереди. Все четыре поставляет OSTIC.",
           "cta": "Отправить спецификацию объекта", "more": "Подробнее", "items": [
        ("OSRAM / LEDVANCE", "Свет в потолке", "Даунлайты и панели LEDVANCE. На складе {n} товаров."),
        ("TICA", "Фанкойл за подвесным потолком", "Кассетный фанкойл охлаждает и греет номер. {n} моделей TICA на складе."),
        ("Interra · Simon", "Панель KNX у кровати", "С одной панели гость управляет светом и климатом. {n} товаров Interra и Simon."),
        ("SALTO", "Замок на двери", "Электронный замок SALTO открывается картой гостя."),
    ]},
    "uz": {"title": "Mehmonxona xonasi: yorug‘lik, iqlim, boshqaruv va qulf bitta ombordan",
           "lead": "Pastga aylantiring: xonaning tizimlari navbatma-navbat yonadi. To‘rttasini ham OSTIC yetkazadi.",
           "cta": "Obyekt spetsifikatsiyasini yuborish", "more": "Batafsil", "items": [
        ("OSRAM / LEDVANCE", "Shiftdagi yorug‘lik", "LEDVANCE daunlaytlari va panellari. Omborda {n} ta mahsulot."),
        ("TICA", "Osma shift ortidagi fankoyl", "Kassetali fankoyl xonani sovutadi va isitadi. Omborda {n} ta TICA modeli."),
        ("Interra · Simon", "Karavot yonidagi KNX panel", "Mehmon bitta paneldan chiroq va iqlimni boshqaradi. {n} ta Interra va Simon mahsuloti."),
        ("SALTO", "Eshikdagi qulf", "SALTO elektron qulfi mehmon kartasi bilan ochiladi."),
    ]},
    "en": {"title": "A hotel room: light, climate, control and the lock from one warehouse",
           "lead": "Scroll down: the room's systems switch on one by one. OSTIC supplies all four.",
           "cta": "Send the project specification", "more": "More", "items": [
        ("OSRAM / LEDVANCE", "Light in the ceiling", "LEDVANCE downlights and panels. {n} products in stock."),
        ("TICA", "Fan coil above the false ceiling", "A cassette fan coil cools and heats the room. {n} TICA models in stock."),
        ("Interra · Simon", "KNX panel by the bed", "From one panel the guest runs the light and the climate. {n} Interra and Simon products."),
        ("SALTO", "The lock on the door", "The SALTO electronic lock opens with the guest's card."),
    ]},
}

# The drawing: a section through the room (slab, false ceiling, walls, floor) with the back wall seen behind it.
ROOM_SVG = """<svg viewBox="0 0 820 560" class="rm-svg" role="presentation" focusable="false">
<defs>
<pattern id="rmh" width="9" height="9" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><line x1="0" y1="0" x2="0" y2="9" stroke="#3A5BA8" stroke-width="1.4"/></pattern>
<linearGradient id="rmb" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFD873" stop-opacity=".62"/><stop offset="1" stop-color="#FFD873" stop-opacity="0"/></linearGradient>
<radialGradient id="rmg" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#3DDC84" stop-opacity=".9"/><stop offset="1" stop-color="#3DDC84" stop-opacity="0"/></radialGradient>
</defs>
<rect class="rm-wall" x="30" y="132" width="760" height="388"/>
<g class="rm-cut"><rect x="0" y="0" width="820" height="44" fill="url(#rmh)"/><rect x="0" y="44" width="30" height="476" fill="url(#rmh)"/><rect x="790" y="44" width="30" height="476" fill="url(#rmh)"/><rect x="0" y="520" width="820" height="40" fill="url(#rmh)"/>
<path d="M0 44H820M30 44V520M790 44V520M0 520H820"/></g>
<path class="rm-ln thick" d="M30 132H790"/>
<path class="rm-ln thin" d="M90 44V126M250 44V126M410 44V126M720 44V126"/>
<g class="sys s1">
<path class="beam" d="M136 136H164L262 520H38Z"/><path class="beam" d="M296 136H324L422 520H198Z"/><path class="beam" d="M456 136H484L582 520H358Z"/>
<path class="rm-ln fx" d="M134 128H166V136H134ZM294 128H326V136H294ZM454 128H486V136H454Z"/>
<path class="lens" d="M138 136H162M298 136H322M458 136H482"/>
</g>
<g class="sys s2">
<path class="rm-ln" d="M560 72H690V128H560ZM470 84H560V104H470ZM690 90H790M690 102H790"/>
<path class="rm-ln" d="M584 84H666V116H584Z"/><path class="rm-ln thin" d="M594 100A6 6 0 1 0 606 100A6 6 0 1 0 594 100M644 100A6 6 0 1 0 656 100A6 6 0 1 0 644 100"/>
<path class="rm-ln fx" d="M552 128H698V138H552Z"/><path class="rm-ln thin" d="M566 128V138M580 128V138M670 128V138M684 128V138"/>
<path class="air" d="M556 142C528 170 508 214 478 256"/><path class="air" d="M572 142C552 178 540 230 520 286"/><path class="air" d="M694 142C722 170 742 214 762 248"/><path class="air" d="M678 142C700 180 712 228 726 280"/>
</g>
<g class="rm-ln furn">
<path d="M640 300H724V520M640 300V520"/>
<path d="M176 372Q176 360 188 360H418Q430 360 430 372V444H176Z"/>
<path d="M160 444H446V484H160ZM170 484V506M436 484V506"/>
<path d="M190 432Q190 416 214 416H268Q290 416 290 432ZM304 432Q304 416 328 416H382Q404 416 404 432Z"/>
<path d="M460 456H512V506H460ZM460 476H512"/>
</g>
<g class="sys s3">
<path class="rm-ln" d="M466 322H506V362H466Z"/><path class="scr" d="M470 326H502V358H470Z"/>
<path class="tiles" d="M474 330H484V340H474ZM488 330H498V340H488ZM474 344H484V354H474ZM488 344H498V354H488Z"/>
</g>
<g class="sys s4">
<path class="leaf" d="M644 304H720V520H644Z"/>
<path class="rm-ln" d="M650 398H664V444H650ZM664 418H684"/>
<circle class="led-g" cx="657" cy="406" r="12" fill="url(#rmg)"/><circle class="led" cx="657" cy="406" r="3"/>
</g>
<g class="pings"><circle class="ping p1" cx="310" cy="140" r="22"/><circle class="ping p2" cx="625" cy="104" r="22"/><circle class="ping p3" cx="486" cy="342" r="22"/><circle class="ping p4" cx="657" cy="420" r="22"/></g>
</svg>"""


def room(lang, counts):
    t = ROOM[lang]
    steps = []
    for i, ((brand, title, text), (key, ck, href)) in enumerate(zip(t["items"], ROOM_ART)):
        num = counts.get("simon", 0) + counts.get("interra", 0) if ck == "smart" else counts.get(ck, 0) if ck else 0
        steps.append(f'<li class="rm-step" data-i="{i + 1}"><span class="rm-b">{esc(brand)}</span><h3>{esc(title)}</h3>'
                     f'<p>{esc(text.replace("{n}", str(num)))}</p><a href="{esc(href.format(l=lang))}">{esc(t["more"])} {icon("arrow", "si")}</a></li>')
    return (f'<section class="rm" id="xona" data-step="4" aria-labelledby="rm-t"><div class="rm-pin"><div class="o-wrap rm-grid">'
            f'<div class="rm-copy"><h2 class="o-h2" id="rm-t">{esc(t["title"])}</h2><p class="o-lead">{esc(t["lead"])}</p>'
            f'<ol class="rm-steps">{"".join(steps)}</ol>'
            f'<a class="rm-cta" href="#ariza">{esc(t["cta"])} {icon("arrow", "si")}</a></div>'
            f'<figure class="rm-art" aria-hidden="true">{ROOM_SVG}<span class="rm-rail"><i></i></span></figure>'
            f'</div></div></section>')


# ---------------------------------------------------------------- calculator: luminaires as in the earlier page, linked to shop products
CALC_LUMS = [  # key, label, luminous flux (lm), power (W), how to find it in the shop (by warehouse name)
    ("panel", "Panel 600×600 40 W", 4800, 40, r"^LV PL 0606 40W"),
    ("frameless", "Frameless R190 24 W", 2160, 24, r"^LDVAL DL-FMLS R190 24W"),
    ("bulkhead", "Bulkhead R175 15 W", 1500, 15, r"^V BLKH R175 15W"),
    ("bulkrect", "Bulkhead RECT 18 W", 1800, 18, r"^V BLKH RECT 18W"),
    ("highbay", "High Bay 100 W", 15000, 100, r"^DOME HB VAL 100W"),
    ("lamp", "LED A60 9 W", 900, 9, r"^LDE A60 9W"),
]
CALC_ROOMS = {"office": 500, "corridor": 100, "hotel": 150, "retail": 300, "classroom": 300, "warehouse": 200, "parking": 75}
CALC_COOL = {"office": 120, "hotel": 100, "retail": 150, "restaurant": 200, "residential": 90}

CLIENTS = [("radisson", "Radisson"), ("korzinka", "Korzinka"), ("yutong", "Yutong"), ("trest12", "Trest 12"), ("azimut", "Azimut"), ("interra", "Interra")]
CERT_FILES = {"TICA": "tica", "LEDVANCE / OSRAM": "ledvance", "SIMON": "simon", "SALTO": "salto"}
CERT_BRAND = {"TICA": "tica", "LEDVANCE / OSRAM": "osram", "SIMON": "simon", "SALTO": "salto"}


def logo_src(slug, prefer_png=False):
    if prefer_png and (DIST / "assets" / "partners" / f"{slug}.png").is_file():
        return f"/assets/partners/{slug}.png"
    return f"/assets/partners/{slug}.svg" if (DIST / "assets" / "partners" / f"{slug}.svg").is_file() else f"/assets/partners/{slug}.png"


def product_card(p, lang):
    h = H[lang]
    name = S.title_of(p, lang)
    pic = (f'<img src="{esc(S.img_url(p, "thumb"))}" alt="{esc(name)}" width="320" height="320" loading="lazy" decoding="async">'
           if p["images"] else f'<span class="ph" aria-hidden="true">{esc(p["brand"][:2].upper())}</span>')
    tag = f'<span class="tag">{esc(h["inStock"])}</span>' if p.get("in_stock") else ""
    sticker = (f'<span class="o-sticker">{esc(f"{p["price"]:,}".replace(",", " "))}<small>{esc(S.T[lang]["sum"])}</small></span>'
               if p.get("price") else "")
    price = "" if p.get("price") else f'<span class="price ask">{esc(h["askPrice"])}</span>'
    return (f'<article class="o-card" data-reveal><div class="im">{tag}{pic}{sticker}</div>'
            f'<span class="br">{esc(p["brand"])} · {esc(S.group_of(p, lang))}</span>'
            f'<h3><a href="/shop/{lang}/p/{S.slug_of(p)}.html">{esc(name)}</a></h3>'
            f'<div class="foot">{price}<a class="add" href="/shop/?lang={lang}&amp;add={p["id"]}" rel="nofollow">{esc(h["add"])}</a></div></article>')


def popular(products):
    """Priced products in stock, one per type, the dearest first: a varied first shelf."""
    seen, out = set(), []
    for p in sorted((p for p in products if p.get("price") and p.get("in_stock")), key=lambda p: -p["price"]):
        g = (S.section_of(p), S.group_of(p, "en"))
        if g in seen:
            continue
        seen.add(g)
        out.append(p)
    return out[:8]


def calc_products(products):
    out = {}
    for key, _label, _lm, _w, pat in CALC_LUMS:
        m = [p for p in products if re.search(pat, p["name"])]
        if m:
            p = m[0]
            out[key] = {"id": p["id"], "price": p.get("price"), "slug": S.slug_of(p)}
    return out


def page(lang, products, counts, lead_cfg):
    h, c = H[lang], COPY[lang]
    home = ombor.HOME[lang]
    alternates = dict(ombor.HOME)
    t_tools, t_cert, t_proc, t_show, t_cont = c["tools"], c["certs"], c["process"], c["showroom"], c["contact"]

    # hero
    chips = "".join(f'<a href="/shop/?lang={lang}&amp;q={esc(q)}">{esc(q)}</a>' for q in h["chips"])
    hero = f"""<section class="o-hero home-hero">
<div class="o-wrap">
<h1 class="o-h1">{esc(h["h1"])}</h1>
<p class="o-lead">{esc(h["lead"].format(n=len(products)))}</p>
<form class="o-bigsearch" role="search" action="/shop/" method="get"><label class="o-sr" for="hq">{esc(h["searchPh"])}</label>
<input id="hq" name="q" type="search" autocomplete="off" placeholder="{esc(h["searchPh"])}"><input type="hidden" name="lang" value="{lang}">
<button type="submit">{esc(h["find"])}</button></form>
<div class="o-quick">{chips}</div>
{slider(lang, counts)}
</div></section>"""

    # tiles
    keys = [("all", "box", ombor.shop_url(lang)), ("led", "bulb", f"/shop/{lang}/led.html"), ("tica", "fan", f"/shop/{lang}/tica.html"),
            ("simon", "socket", f"/shop/{lang}/simon.html"), ("interra", "knx", f"/shop/{lang}/interra.html")]
    tiles = "".join(
        f'<a class="o-tile t{i + 1}" href="{href}" data-reveal><span class="tic">{icon(ic)}</span><b>{esc(h["tiles"][i][0])}</b>'
        f'<span>{esc(h["tiles"][i][1]).replace("{n}", f"<em data-count={counts[k]}>{counts[k]}</em>")}</span></a>'
        for i, (k, ic, href) in enumerate(keys))

    # popular shelf
    shelf = "".join(product_card(p, lang) for p in popular(products))

    # official status
    certs = ""
    for name, role, issuer, valid in t_cert["items"]:
        f = CERT_FILES.get(name)
        slug = CERT_BRAND.get(name)
        certs += (f'<article class="cert" data-reveal><img class="logo" src="{logo_src(slug, prefer_png=True)}" alt="{esc(name)}" height="34" loading="lazy">'
                  f'<b>{esc(role)}</b><span>{esc(issuer)} · {esc(valid)}</span><div class="links">'
                  + (f'<a href="/assets/certs/{f}.jpg" target="_blank" rel="noopener">{esc(h["certOpen"])}</a>' if f else "")
                  + f'<a href="/catalog/{lang}/{slug}.html">{esc(h["brandPage"])}</a></div></article>')

    # calculators
    room_opts = "".join(f'<option value="{k}">{esc(v)}</option>' for k, v in t_tools["rooms"].items())
    lum_opts = "".join(f'<option value="{k}">{esc(lbl)}</option>' for k, lbl, *_ in CALC_LUMS)
    cool_opts = "".join(f'<option value="{k}">{esc(v)}</option>' for k, v in t_tools["coolRooms"].items())
    calc = f"""<section class="o-sec pale" id="kalkulyator"><div class="o-wrap">
<div class="o-sechead"><div><h2 class="o-h2">{esc(h["calcTitle"])}</h2><p class="o-lead">{esc(h["calcLead"])}</p></div></div>
<div class="calcs">
<form class="calc" id="calcLight" data-reveal><span class="cic">{icon("bulb")}</span><h3 class="o-h3">{esc(t_tools["lightTitle"])}</h3>
<div class="o-form"><div class="row"><label>{esc(t_tools["area"])}<input name="area" type="number" min="1" max="100000" value="50" inputmode="decimal"></label>
<label>{esc(t_tools["room"])}<select name="room">{room_opts}</select></label></div>
<label>{esc(t_tools["lum"])}<select name="lum">{lum_opts}</select></label></div>
<div class="res"><div><b data-out="count">—</b><span>{esc(t_tools["pcs"])}</span></div><div><b data-out="watts">—</b><span>{esc(t_tools["power"])}, {"W" if lang == "en" else ("Вт" if lang == "ru" else "Vt")}</span></div></div>
<div class="buyline" data-out="buy" hidden><span>{esc(h["calcFor"])}: <a data-out="plink" href="#"></a></span><b data-out="sum"></b><a class="o-btn sun" data-out="add" href="#" rel="nofollow"></a></div>
<p class="small">{esc(t_tools["lightNote"])}</p>
<a class="o-btn line" href="#contact" data-dir="1">{esc(t_tools["lightCta"])}</a></form>
<form class="calc" id="calcCool" data-reveal><span class="cic">{icon("fan")}</span><h3 class="o-h3">{esc(t_tools["coolTitle"])}</h3>
<div class="o-form"><div class="row"><label>{esc(t_tools["area"])}<input name="area" type="number" min="1" max="100000" value="50" inputmode="decimal"></label>
<label>{esc(t_tools["height"])}<input name="h" type="number" min="2" max="20" step="0.1" value="3" inputmode="decimal"></label></div>
<label>{esc(t_tools["coolRoom"])}<select name="room">{cool_opts}</select></label></div>
<div class="res"><div><b data-out="kw">—</b><span>{esc(t_tools["kw"])}</span></div><div><b data-out="sol" class="sm">—</b><span>{esc(t_tools["solution"])}</span></div></div>
<p class="small" data-out="note"></p>
<div class="cta2"><a class="o-btn sun" href="/shop/{lang}/tica.html">{esc(h["calcShop"])}</a>
<a class="o-btn line" href="#contact" data-dir="0">{esc(t_tools["coolCta"])}</a></div></form>
</div></div></section>"""

    # specification form
    spec = f"""<section class="o-sec" id="ariza"><div class="o-wrap spec">
<div class="spec-art" data-reveal>{icon("doc", "big")}<div class="lines"><i></i><i></i><i></i><i></i></div></div>
<div><h2 class="o-h2">{esc(h["specTitle"])}</h2><p class="o-lead">{esc(h["specLead"])}</p>
<form class="o-form lead-form" id="specForm" data-kind="spec" novalidate>
<div class="row"><label>{esc(t_cont["name"])} *<input name="name" autocomplete="name" required></label>
<label>{esc(c["partners"]["phone"])} *<input name="phone" type="tel" autocomplete="tel" value="+998 " required></label></div>
<label>{esc(c["partners"]["company"])}<input name="company" autocomplete="organization" placeholder="{esc(c["partners"]["companyPh"])}"></label>
<label class="drop">{icon("upload")}<span><b>{esc(h["specFile"])}</b><small>{esc(h["specHint"])}</small><em data-file></em></span>
<input name="file" type="file" accept=".pdf,.xls,.xlsx,.doc,.docx,.dwg,.jpg,.jpeg,.png,.csv"></label>
<label>{esc(h["specNote"])}<textarea name="project" rows="3" placeholder="{esc(h["specNotePh"])}"></textarea></label>
<label class="hp" aria-hidden="true">Website<input name="website" tabindex="-1" autocomplete="off"></label>
<p class="err" role="alert"></p><button class="o-btn sun" type="submit">{esc(h["specSend"])}</button>
<p class="fine">{esc(t_cont["privacy"])}</p></form></div></div></section>"""

    # projects
    projs = "".join(f'<figure class="proj" data-reveal><img src="/assets/projects/{p["img"]}" alt="{esc(p["name"][lang])}" width="800" height="560" loading="lazy" decoding="async">'
                    f'<figcaption><b>{esc(p["name"][lang])}</b><span>{esc(p["type"][lang])}</span></figcaption></figure>' for p in PROJECTS)
    logos = "".join(f'<span class="lg"><img src="{logo_src(s)}" alt="{esc(n)}" height="40"></span>' for s, n in CLIENTS)
    logos_again = "".join(f'<span class="lg" aria-hidden="true"><img src="{logo_src(s)}" alt="" height="40"></span>' for s, _ in CLIENTS)

    # process (a real sequence: numbered)
    steps = "".join(f'<li data-reveal><span class="n">{i}</span><b>{esc(a)}</b><p>{esc(b)}</p></li>' for i, (a, b) in enumerate(t_proc["steps"], 1))

    # showroom
    pics = [("lounge", 0), ("simon", 1), ("tica", 2), ("access", 3)]
    show_pics = "".join(f'<figure data-reveal><img src="/assets/showroom/{f}.jpg" alt="{esc(t_show["items"][i][0])}" width="640" height="480" loading="lazy" decoding="async">'
                        f'<figcaption><b>{esc(t_show["items"][i][0])}</b> {esc(t_show["items"][i][1])}</figcaption></figure>' for f, i in pics)
    show = f"""<section class="o-sec deep" id="shourum"><div class="o-wrap showroom">
<div><h2 class="o-h2">{esc(t_show["title"])}</h2><p class="o-lead">{esc(t_show["lead"])}</p>
<p class="addr">{icon("pin")}<span><b>{esc(t_show["addr"])}</b><br>{esc(t_show["addrVal"])}</span></p>
<form class="o-form book lead-form" id="bookForm" data-kind="visit" data-req="{esc(t_show["bookReq"])}" data-sunday="{esc(t_show["errSunday"])}" data-nodate="{esc(t_show["errDate"])}" novalidate>
<div class="row"><label>{esc(t_show["bookDate"])}<input name="date" type="date" required></label>
<label>{esc(h["time"])}<select name="time">{"".join(f"<option>{x}:00</option>" for x in range(9, 18))}</select></label></div>
<div class="row"><label>{esc(t_show["bookName"])}<input name="name" autocomplete="name"></label>
<label>{esc(t_show["bookPhone"])} *<input name="phone" type="tel" autocomplete="tel" value="+998 " required></label></div>
<label class="hp" aria-hidden="true">Website<input name="website" tabindex="-1" autocomplete="off"></label>
<p class="err" role="alert"></p><button class="o-btn sun" type="submit">{esc(t_show["bookSend"])}</button></form></div>
<div><div class="sgrid">{show_pics}</div><p class="small">{esc(h["visitNote"])}</p></div>
</div></section>"""

    # contact
    dir_opts = "".join(f"<option>{esc(d)}</option>" for d in h["dirs"])
    contact = f"""<section class="o-sec" id="contact"><div class="o-wrap contact">
<div><h2 class="o-h2">{esc(h["contactTitle"])}</h2><p class="o-lead">{esc(h["contactLead"])}</p>
<ul class="ways"><li><a href="tel:+998880669722">+998 88 066 97 22</a></li><li><a href="tel:+998980078824">+998 98 007 88 24</a></li>
<li><a href="mailto:info@eightdoors.uz">info@eightdoors.uz</a></li><li><a href="https://t.me/OSTIC_uz" target="_blank" rel="noopener">Telegram</a> · <a href="https://wa.me/998980078824" target="_blank" rel="noopener">WhatsApp</a></li>
<li>{esc(t_cont["officeVal"])}</li></ul></div>
<form class="o-form lead-form card-form" id="contactForm" data-kind="contact" novalidate>
<div class="row"><label>{esc(t_cont["name"])} *<input name="name" autocomplete="name" placeholder="{esc(t_cont["namePh"])}" required></label>
<label>{esc(c["partners"]["phone"])} *<input name="phone" type="tel" autocomplete="tel" value="+998 " required></label></div>
<label>{esc(t_cont["dir"])}<select name="direction">{dir_opts}</select></label>
<label>{esc(t_cont["proj"])} <span class="opt">{esc(t_cont["optional"])}</span><textarea name="project" rows="4" placeholder="{esc(t_cont["projPh"])}"></textarea></label>
<div class="row"><label>{esc(c["partners"]["company"])}<input name="company" autocomplete="organization"></label>
<label>{esc(c["partners"]["loc"])}<input name="location" placeholder="{esc(c["partners"]["locPh"])}"></label></div>
<label class="hp" aria-hidden="true">Website<input name="website" tabindex="-1" autocomplete="off"></label>
<p class="err" role="alert"></p><button class="o-btn sun" type="submit">{esc(t_cont["submit"])}</button>
<p class="fine">{esc(t_cont["privacy"])}</p></form>
</div></section>"""

    tok, chat, hook = lead_cfg
    cfg = {
        "lang": lang, "tg": tok, "chat": chat, "hook": hook, "wa": "998980078824",
        "lums": {k: {"n": lbl, "lm": lm, "w": w} for k, lbl, lm, w, _ in CALC_LUMS},
        "prod": calc_products(products), "rooms": CALC_ROOMS, "cool": CALC_COOL,
        "sol": t_tools["sol"], "coolNote": t_tools["coolNote"], "sum": S.T[lang]["sum"],
        "t": {k: h[k] for k in ("calcAdd", "calcSum", "sent", "sentBody", "wa", "needName", "failed", "specDone", "specBig")},
        "dirs": h["dirs"], "head": {"ru": "Новая заявка с ostic.uz", "uz": "ostic.uz saytidan yangi ariza", "en": "New request from ostic.uz"}[lang],
        "label": {"name": t_cont["name"], "phone": c["partners"]["phone"], "company": c["partners"]["company"], "location": c["partners"]["loc"],
                  "direction": t_cont["dir"], "project": t_cont["proj"], "file": h["specFile"]},
        "kinds": {"contact": "contact-form", "spec": "specification", "visit": "showroom-visit"},
    }
    cfg_json = json.dumps(cfg, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")

    path = home
    jsonld = {"@context": "https://schema.org", "@graph": [
        {"@type": "Organization", "@id": f"{SITE}/#org", "name": "OSTIC", "legalName": "EIGHT DOORS", "url": f"{SITE}/",
         "logo": f"{SITE}/assets/ostic-logo.png", "email": "info@eightdoors.uz", "telephone": ["+998880669722", "+998980078824"],
         "sameAs": ["https://t.me/OSTIC_uz"]},
        {"@type": "Store", "@id": f"{SITE}/#store", "name": "OSTIC", "url": f"{SITE}{path}", "image": f"{SITE}/assets/og-cover.jpg",
         "telephone": "+998880669722", "priceRange": "$$",
         "address": {"@type": "PostalAddress", "streetAddress": "Nurafshon ko‘chasi, 51", "addressLocality": "Toshkent", "addressCountry": "UZ"},
         "openingHoursSpecification": [{"@type": "OpeningHoursSpecification", "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"],
                                        "opens": "09:00", "closes": "18:00"}]},
        {"@type": "WebSite", "@id": f"{SITE}/#site", "url": f"{SITE}/", "name": "OSTIC", "inLanguage": lang,
         "potentialAction": {"@type": "SearchAction", "target": f"{SITE}/shop/?lang={lang}&q={{q}}", "query-input": "required name=q"}}]}
    head = B.head(lang, h["title"], h["desc"], path, alternates, jsonld)
    head = head.replace("<style>", f'<link rel="stylesheet" href="/assets/home.css?v={HOME_V}">\n<style>', 1)
    redirect = ""
    if lang == "ru":  # old links: /?lang=uz, /?lang=en, /?brand=tica#catalog
        # old addresses of the one-page site: /?lang=uz, /?brand=tica#catalog, /#tools, /?lang=en#contact
        redirect = ("<script>(function(){var q=new URLSearchParams(location.search),l=q.get('lang'),b=q.get('brand'),h=location.hash,"
                    "A={'#tools':'#kalkulyator','#calc':'#kalkulyator','#showroom':'#shourum','#ost-book':'#shourum','#solutions':'','#partners':''};"
                    "if(l!=='uz'&&l!=='en')l='';"
                    "if(b&&/^(tica|osram|simon|salto)$/.test(b)){location.replace('/catalog/'+(l||'ru')+'/'+b+'.html');return;}"
                    "if(h==='#catalog'){location.replace('/shop/'+(l?'?lang='+l:''));return;}"
                    "if(A.hasOwnProperty(h))h=A[h];"
                    "if(l||h!==location.hash)location.replace('/'+(l?l+'/':'')+h);})();</script>\n")
    head = head.replace("</head>", redirect + "</head>", 1)
    h_ = H[lang]
    body = f"""<body class="home">
{ombor.header(lang, None, alternates)}
<main id="main">
{hero}
<div class="o-wrap"><nav class="o-tiles" aria-label="{esc(h_["popAll"])}">{tiles}</nav></div>
<section class="o-sec"><div class="o-wrap">
<div class="o-sechead"><div><h2 class="o-h2">{esc(h_["popTitle"])}</h2><p class="o-lead">{esc(h_["popLead"])}</p></div><a class="o-more" href="{ombor.shop_url(lang)}">{esc(h_["popAll"])} →</a></div>
<div class="o-grid">{shelf}</div></div></section>
<section class="o-sec pale"><div class="o-wrap">
<div class="o-sechead"><div><h2 class="o-h2">{esc(t_cert["title"])}</h2><p class="o-lead">{esc(t_cert["lead"])}</p></div></div>
<div class="certs">{certs}</div></div></section>
{room(lang, counts)}
{calc}
{spec}
<section class="o-sec pale"><div class="o-wrap">
<div class="o-sechead"><div><h2 class="o-h2">{esc(h_["projTitle"])}</h2></div><a class="o-more" href="/projects/{lang}/">{esc(h_["projAll"])} →</a></div>
<div class="projs">{projs}</div>
<p class="clients-label">{esc(h_["clientsTitle"])}</p>
<div class="marquee" aria-label="{esc(h_["clientsTitle"])}"><div class="track">{logos}{logos_again}</div></div>
</div></section>
<section class="o-sec"><div class="o-wrap">
<div class="o-sechead"><div><h2 class="o-h2">{esc(h_["procTitle"])}</h2><p class="o-lead">{esc(t_proc["lead"])}</p></div></div>
<ol class="steps">{steps}</ol></div></section>
{show}
{contact}
</main>
{ombor.footer(lang)}
<script type="application/json" id="home-cfg">{cfg_json}</script>
<script src="/assets/home.js?v={HOME_V}" defer></script>
</body>
</html>
"""
    return path, head + body


def update_sitemap():
    """The three home pages, each naming the other two, in place of the single old entry for /."""
    p = DIST / "sitemap.xml"
    s = p.read_text(encoding="utf-8")
    s = re.sub(r"\s*<url>\s*<loc>https://ostic\.uz/(?:uz/|en/)?</loc>.*?</url>", "", s, flags=re.S)
    links = "".join(f'\n    <xhtml:link rel="alternate" hreflang="{l}" href="{SITE}{a}"/>' for l, a in ombor.HOME.items())
    links += f'\n    <xhtml:link rel="alternate" hreflang="x-default" href="{SITE}/"/>'
    entries = "".join(f"\n  <url>\n    <loc>{SITE}{ombor.HOME[l]}</loc>{links}\n    <lastmod>{S.TODAY}</lastmod>\n"
                      f"    <changefreq>weekly</changefreq>\n    <priority>1.0</priority>\n  </url>" for l in LANGS)
    s = re.sub(r"(<urlset[^>]*>)", lambda m: m.group(1) + entries, s, count=1)
    p.write_text(s, encoding="utf-8")


# Hand-written pages of the earlier site: their text stays, the header, footer and styles become the shared ones.
STATIC_PAGES = {
    ("about.html", "en"): {"ru": "/o-kompanii.html", "uz": "/ostic-haqida.html", "en": "/about.html"},
    ("o-kompanii.html", "ru"): {"ru": "/o-kompanii.html", "uz": "/ostic-haqida.html", "en": "/about.html"},
    ("ostic-haqida.html", "uz"): {"ru": "/o-kompanii.html", "uz": "/ostic-haqida.html", "en": "/about.html"},
    ("faq.html", "en"): {"ru": "/voprosy.html", "uz": "/savollar.html", "en": "/faq.html"},
    ("voprosy.html", "ru"): {"ru": "/voprosy.html", "uz": "/savollar.html", "en": "/faq.html"},
    ("savollar.html", "uz"): {"ru": "/voprosy.html", "uz": "/savollar.html", "en": "/faq.html"},
}


def swap(text, mark, first_pattern, new):
    """Put `new` between <!--mark--> markers: in place of the markers' block, or the first time of first_pattern."""
    block = f"<!--{mark}-->{new}<!--/{mark}-->"
    text, n = re.subn(f"<!--{mark}-->.*?<!--/{mark}-->", lambda _m: block, text, count=1, flags=re.S)
    if n == 0:
        text, n = re.subn(first_pattern, lambda _m: block, text, count=1, flags=re.S)
    if n != 1:
        raise SystemExit(f"no place for {mark}")
    return text


def restyle_static_pages():
    for (name, lang), alternates in STATIC_PAGES.items():
        p = DIST / name
        t = p.read_text(encoding="utf-8")
        t = swap(t, "o-head", r'<link rel="preconnect" href="https://fonts\.googleapis\.com">.*?</style>',
                 f"{ombor.head_links()}\n<style>{B.base_css()}</style>")
        t = swap(t, "o-top", r"<header>.*?</header>", ombor.header(lang, None, alternates))
        t = swap(t, "o-foot", r"<footer>.*?</footer>", ombor.footer(lang))
        t = ombor.finish(t.replace("<main>", '<main id="main">'))
        p.write_text(t, encoding="utf-8")


def main():
    restyle_static_pages()
    catalog = S.fetch_catalog()
    shop_index = (DIST / "shop" / "index.html").read_text(encoding="utf-8")
    m = re.search(r'<script type="application/json" id="slugs">(.*?)</script>', shop_index, flags=re.S)
    S.KNOWN_SLUGS.update(json.loads(m.group(1) or "{}"))
    products = catalog["products"]
    for p in products:
        if S.own_photos(p):
            p["own"] = S.own_photos(p)
    counts = {"all": sum(1 for p in products if p.get("in_stock"))}
    for sec in ("led", "tica", "simon", "interra"):
        counts[sec] = sum(1 for p in products if S.section_of(p) == sec)
    cfg = lead_config()
    for lang in LANGS:
        path, html_text = page(lang, products, counts, cfg)
        out = DIST / ("index.html" if lang == "ru" else f"{lang}/index.html")
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(html_text, encoding="utf-8")
    update_sitemap()
    print(f"home pages: {len(LANGS)} · products {len(products)} · tiles {counts}")


if __name__ == "__main__":
    main()
