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
import ombor  # noqa: E402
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
        "tSpecs": "Характеристики", "tAbout": "Описание", "tDocs": "Документы", "tDelivery": "Доставка и оплата",
        "delivery": ["После заказа менеджер OSTIC перезванивает в рабочее время и подтверждает цену, наличие и срок.",
                     "Стоимость доставки зависит от объёма и адреса: её называем вместе с подтверждением заказа.",
                     "Способ оплаты и документы для юрлица менеджер согласует при подтверждении заказа.",
                     "Шоурум: Ташкент, ул. Нурафшон, 51 · Пн–Сб 09:00–18:00."],
        "quickTitle": "Заказ в один клик", "quickHint": "Оставьте телефон: менеджер перезвонит и оформит заказ.", "quickSend": "Заказать",
        "quickDone": "Заказ принят. Менеджер позвонит в рабочее время.", "quickComment": "Заказ в один клик", "phone": "Телефон",
        "needPhoneQ": "Введите номер телефона: по нему менеджер подтвердит заказ.", "failed": "Не отправилось: нет связи с сервером. Попробуйте через минуту или позвоните.",
        "needTitle": "Не нашли нужный товар?", "needText": "Напишите артикул или что нужно: если этого нет на складе, привезём под заказ.",
        "needPh": "Например: Simon 82, белая розетка, 20 шт.", "needSend": "Отправить в WhatsApp", "needMsg": "Здравствуйте! Ищу на ostic.uz:",
        "sticker": "сум", "toShop": "Весь магазин",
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
        "tSpecs": "Xususiyatlar", "tAbout": "Tavsif", "tDocs": "Hujjatlar", "tDelivery": "Yetkazish va to'lov",
        "delivery": ["Buyurtmadan keyin OSTIC menejeri ish vaqtida qo'ng'iroq qilib, narx, mavjudlik va muddatni tasdiqlaydi.",
                     "Yetkazish narxi hajm va manzilga bog'liq: uni buyurtmani tasdiqlashda aytamiz.",
                     "To'lov usuli va yuridik shaxs uchun hujjatlarni menejer buyurtmani tasdiqlashda kelishadi.",
                     "Shourum: Toshkent, Nurafshon ko'chasi, 51 · Du–Sha 09:00–18:00."],
        "quickTitle": "Bir klikda buyurtma", "quickHint": "Telefon raqamingizni qoldiring: menejer qo'ng'iroq qilib, buyurtmani rasmiylashtiradi.", "quickSend": "Buyurtma berish",
        "quickDone": "Buyurtma qabul qilindi. Menejer ish vaqtida qo'ng'iroq qiladi.", "quickComment": "Bir klikda buyurtma", "phone": "Telefon",
        "needPhoneQ": "Telefon raqamini yozing: menejer shu raqam orqali buyurtmani tasdiqlaydi.", "failed": "Yuborilmadi: server bilan aloqa yo'q. Bir daqiqadan so'ng urinib ko'ring yoki qo'ng'iroq qiling.",
        "needTitle": "Kerakli mahsulot topilmadimi?", "needText": "Artikul yoki nima kerakligini yozing: omborda bo'lmasa, buyurtma asosida olib kelamiz.",
        "needPh": "Masalan: Simon 82, oq rozetka, 20 dona", "needSend": "WhatsApp'ga yuborish", "needMsg": "Assalomu alaykum! ostic.uz saytida qidiryapman:",
        "sticker": "so'm", "toShop": "Butun do'kon",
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
        "tSpecs": "Specifications", "tAbout": "Description", "tDocs": "Documents", "tDelivery": "Delivery and payment",
        "delivery": ["After you order, an OSTIC manager calls back during working hours to confirm the price, availability and lead time.",
                     "Delivery cost depends on volume and address: we give it when we confirm the order.",
                     "The manager agrees the payment method and company paperwork when confirming the order.",
                     "Showroom: 51 Nurafshon St, Tashkent · Mon–Sat 09:00–18:00."],
        "quickTitle": "One-click order", "quickHint": "Leave your phone number: a manager calls back and places the order.", "quickSend": "Order",
        "quickDone": "Order received. A manager calls you during working hours.", "quickComment": "One-click order", "phone": "Phone",
        "needPhoneQ": "Enter a phone number: a manager calls it to confirm the order.", "failed": "Not sent: the server could not be reached. Try again in a minute or call us.",
        "needTitle": "Can't find what you need?", "needText": "Write the article or what you need: if it is not in stock, we bring it in to order.",
        "needPh": "For example: Simon 82, white socket, 20 pcs", "needSend": "Send via WhatsApp", "needMsg": "Hello! I am looking on ostic.uz for:",
        "sticker": "UZS", "toShop": "Whole shop",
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
main .wrap{max-width:var(--wrap)}
.sec-head{background:var(--blue);color:#fff;margin:-30px 0 26px;padding:24px 0 28px;position:relative;overflow:hidden}
.sec-head::after{content:"";position:absolute;right:-120px;top:-150px;width:380px;height:380px;border-radius:50%;background:var(--sun)}
.sec-head .wrap{position:relative;z-index:1}
.sec-head h1{color:#fff;max-width:20ch}.sec-head .lead{color:rgba(255,255,255,.88)}
.sec-head .crumbs,.sec-head .crumbs a{color:rgba(255,255,255,.85)}
.secnav{display:flex;flex-wrap:wrap;gap:8px;margin:16px 0 0}
.secnav a{background:rgba(255,255,255,.16);color:#fff;border-radius:999px;padding:7px 14px;text-decoration:none;font-weight:600;font-size:14px;display:inline-flex;align-items:center;gap:7px;transition:background .15s}
.secnav .si{width:17px;height:17px;flex:none}
.secnav a:hover .si{animation:o-wig .4s ease}
@keyframes o-wig{50%{transform:rotate(-14deg) scale(1.15)}}
.secnav a:hover{background:rgba(255,255,255,.28);color:#fff}
.secnav a[aria-current]{background:#fff;color:var(--deep)}
.secnav.light a{background:var(--pale);color:var(--deep)}.secnav.light a[aria-current]{background:var(--deep);color:#fff}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(210px,1fr));gap:14px;margin:18px 0}
.pc{display:flex;flex-direction:column;background:var(--pale);border-radius:var(--r-l);padding:10px;text-decoration:none;color:inherit;position:relative;transition:transform .18s}
.pc:hover{transform:translateY(-3px)}
.pc img,.pc .ph{width:100%;aspect-ratio:1/1;object-fit:contain;background:#fff;border-radius:var(--r-m);display:block;padding:8px}
.pc .ph{display:grid;place-items:center;font:800 28px/1 var(--disp);color:#c9d6ea}
.pc div{padding:10px 4px 4px;display:flex;flex-direction:column;gap:4px;flex:1}.pc b{font-size:15px;font-weight:600;line-height:1.35}
.pc small{display:block;color:var(--mute);font-size:13px}
.pc .pr{align-self:flex-start;margin-top:auto;font:800 clamp(13px,3.6vw,15px)/1.1 var(--disp);background:var(--sun);border-radius:10px;padding:6px 9px;white-space:nowrap}
.pc .pr.ask{white-space:normal}
.pc .pr.ask{background:none;padding:0;font:600 13px var(--text);color:var(--mute)}
.pc:hover b{color:var(--blue)}
.fbar{margin:6px 0 4px;display:grid;gap:12px}
.fchips{display:flex;flex-wrap:wrap;gap:8px}
.fchip{border:1.5px solid var(--line);background:#fff;color:var(--deep);border-radius:999px;padding:8px 14px;font:600 14px/1 var(--text);cursor:pointer;display:inline-flex;gap:6px;align-items:center}
.fchip i{font-style:normal;color:var(--mute);font-weight:500}
.fchip:hover{border-color:var(--blue)}
.fchip[aria-pressed=true]{background:var(--deep);border-color:var(--deep);color:#fff}.fchip[aria-pressed=true] i{color:rgba(255,255,255,.7)}
.frow{display:flex;flex-wrap:wrap;gap:10px 18px;align-items:center;background:var(--pale);border-radius:var(--r-m);padding:10px 12px}
.ffind{flex:1 1 260px}.ffind input{width:100%;border:1.5px solid var(--line);border-radius:10px;padding:10px 12px;font:15px var(--text);background:#fff}
.ffind input:focus,.fsort select:focus{outline:2px solid var(--blue);outline-offset:1px}
.fstock{display:inline-flex;gap:8px;align-items:center;font-weight:600;font-size:14px;cursor:pointer}.fstock input{width:18px;height:18px;accent-color:var(--blue)}
.fsort{display:inline-flex;gap:8px;align-items:center;font-size:14px;color:var(--mute)}
.fsort select{border:1.5px solid var(--line);border-radius:10px;padding:9px 10px;font:600 14px var(--text);color:var(--deep);background:#fff}
.fnone{background:var(--pale);border-radius:var(--r-m);padding:18px;font-weight:600}
.fclear{margin-left:8px;border:0;background:none;color:var(--blue);font:600 15px var(--text);cursor:pointer;text-decoration:underline}
.pc[hidden]{display:none}
@media (max-width:720px){.fchips{flex-wrap:nowrap;overflow-x:auto;margin:0 -16px;padding:0 16px 4px;scrollbar-width:none}.fchip{white-space:nowrap;padding:8px 12px}
.frow{padding:10px;gap:10px}.ffind{flex-basis:100%}.fstock{font-size:13px}.fsort{flex:1;min-width:0}.fsort span{display:none}.fsort select{flex:1;min-width:0}}
.prod{display:grid;grid-template-columns:minmax(0,1.05fr) minmax(0,1fr);gap:36px;align-items:start;margin-top:6px}
.prod .pic{background:var(--pale);border-radius:var(--r-xl);aspect-ratio:1/1;display:grid;place-items:center;overflow:hidden}
.prod .pic img{width:100%;height:100%;object-fit:contain}
.chip{display:inline-block;background:var(--pale);color:var(--blue);border-radius:999px;padding:6px 12px;font-size:13px;font-weight:700;margin:0 0 12px}
.prod h1{font-size:clamp(26px,3.4vw,38px)}
.pricebox{display:flex;align-items:center;gap:16px;flex-wrap:wrap;margin:14px 0 4px}
.price{position:relative;font:800 clamp(24px,3vw,32px)/1 var(--disp);background:var(--sun);border-radius:18px;padding:14px 18px;margin:0;transform:rotate(-1.5deg)}
.price small{display:block;font:600 12px/1.3 var(--text);margin-top:6px;transform:none}
.price.ask{background:var(--pale);font:700 18px var(--text);transform:none}
.stock{font-weight:700;color:var(--ok);display:flex;align-items:center;gap:8px;margin:0}.stock::before{content:"";width:9px;height:9px;border-radius:50%;background:currentColor}
.stock.out{color:#8A5A00}
.prod .cta .o-btn{padding:15px 24px}
.quick{margin-top:16px;background:var(--pale);border-radius:var(--r-l);padding:16px}
.quick b{display:block;font-weight:700}.quick p{margin:4px 0 10px;font-size:14px;color:var(--mute)}
.quick .q-row{display:grid;grid-template-columns:1fr auto;gap:8px}
.quick input{border:2px solid transparent;border-radius:999px;padding:12px 16px;font-size:16px;background:#fff;min-width:0;color:var(--deep)}
.quick input:focus{outline:none;border-color:var(--blue)}.quick input[aria-invalid="true"]{border-color:var(--err)}
.quick button{border:0;border-radius:999px;background:var(--deep);color:#fff;font-weight:700;padding:0 18px;cursor:pointer}
.quick button:hover{background:var(--blue)}.quick button[disabled]{opacity:.6}
.quick .q-err{color:var(--err);font-size:13px;font-weight:600;margin:6px 0 0}
.quick.ok{background:var(--t3)}
dl.facts{display:grid;grid-template-columns:auto 1fr;gap:8px 18px;margin:0 0 18px;font-size:15px}dl.facts dt{color:var(--mute)}dl.facts dd{margin:0;font-weight:600}
.gal{min-width:0}.gal-track{display:flex;overflow-x:auto;scroll-snap-type:x mandatory;scrollbar-width:none;border-radius:var(--r-xl);background:var(--pale)}
.gal-track::-webkit-scrollbar{display:none}.gal-track figure{flex:0 0 100%;margin:0;aspect-ratio:1/1;scroll-snap-align:center;display:grid;place-items:center}
.gal-track img{width:100%;height:100%;object-fit:contain;mix-blend-mode:multiply}
.gal-th{display:flex;gap:8px;margin-top:10px;overflow-x:auto}.gal-th button{flex:0 0 66px;height:66px;padding:0;border:2px solid transparent;border-radius:14px;background:var(--pale);cursor:pointer;overflow:hidden}
.gal-th button[aria-current]{border-color:var(--blue)}.gal-th img{width:100%;height:100%;object-fit:contain;mix-blend-mode:multiply}
.trust{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:10px;margin:18px 0 0}
.trust div{border-radius:var(--r-m);padding:12px 14px;background:var(--t2)}.trust div:nth-child(2){background:var(--t3)}.trust div:nth-child(3){background:var(--t1)}.trust div:nth-child(4){background:var(--t5)}
.trust b{display:block;font-size:14px}.trust span{font-size:13px;color:#33415e}
.tabs{margin:44px 0 0}
.tablist{display:flex;gap:6px;flex-wrap:wrap;border-bottom:2px solid var(--line);margin-bottom:20px}
.tablist button{border:0;background:none;padding:12px 16px;font:700 16px var(--text);color:var(--mute);cursor:pointer;border-bottom:3px solid transparent;margin-bottom:-2px}
.tablist button[aria-selected="true"]{color:var(--deep);border-color:var(--sun)}
.tablist button:hover{color:var(--deep)}
.tabs .panel{max-width:900px}
.tabs .panel > h2{font-size:22px;margin:28px 0 10px}
.js .tabs .panel > h2.tabh{position:absolute;left:-9999px}
table.spec{width:100%;border-collapse:collapse;margin:0 0 6px;font-size:15px;background:#fff}table.spec th,table.spec td{text-align:left;padding:10px 12px;border-bottom:1px solid var(--line);vertical-align:top}
table.spec th{width:46%;font-weight:600;color:var(--mute)}table.spec tr:nth-child(odd){background:var(--pale)}
.src{font-size:13px;color:var(--mute)}.docs{list-style:none;padding:0;margin:8px 0;display:grid;gap:8px}
.docs li{background:var(--pale);border-radius:var(--r-m);padding:12px 14px}.docs a{font-weight:700}
ul.deliv{padding:0;list-style:none;display:grid;gap:10px}ul.deliv li{background:var(--pale);border-radius:var(--r-m);padding:12px 16px;font-size:16px}
.need{margin:48px 0 8px;background:var(--t1);border-radius:var(--r-xl);padding:26px;display:grid;grid-template-columns:1fr 1.3fr;gap:24px;align-items:center}
.need h2{margin:0;font-size:clamp(21px,2.4vw,28px)}.need p{margin:8px 0 0;color:#4a3a12;font-size:16px}
.need form{display:grid;grid-template-columns:1fr 200px;gap:10px}
.need input{border:0;border-radius:14px;padding:14px;font-size:16px;background:#fff;color:var(--deep);min-width:0}
.need .acts{grid-column:1/-1;display:flex;flex-wrap:wrap;gap:10px}
.series{grid-template-columns:96px 1fr}
.buybar{display:none}
@media (max-width:860px){.prod{grid-template-columns:1fr;gap:20px}.need{grid-template-columns:1fr;padding:20px}.need form{grid-template-columns:1fr}}
@media (max-width:720px){.grid{grid-template-columns:repeat(2,minmax(0,1fr));gap:10px}.pc{padding:7px;border-radius:16px}.pc b{font-size:14px}
.sec-head{margin-top:-30px;padding:18px 0 22px}.sec-head::after{width:240px;height:240px;right:-120px;top:-120px}
.tablist{flex-wrap:nowrap;overflow-x:auto}.tablist button{white-space:nowrap;padding:10px 12px;font-size:15px}
.buybar{display:flex;position:fixed;left:0;right:0;bottom:0;z-index:95;gap:10px;align-items:center;justify-content:space-between;padding:10px 14px calc(10px + env(safe-area-inset-bottom));background:#fff;box-shadow:0 -8px 24px rgba(3,17,58,.12)}
.buybar b{font:800 17px/1.2 var(--disp)}body.has-bar{padding-bottom:76px}}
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
    """Interra and Simon names in the warehouse are English abbreviations ("10A 1P NO LIGHTABLE PUSH BUTTON CLA");
    when product_info.json describes the item, the title is built from its type, series, rating and colour there."""
    if p["brand"].lower() in ("interra", "simon"):
        t = spec_title(p, lang)
        if t:
            code = (p.get("code") or "").strip()
            return f"{t} · {code}" if code and (lang, t) in TITLE_DUPES else t
    return nice(p, lang)[0]


TITLE_DUPES = set()  # (lang, title) shared by several products: main() fills it, title_of adds the article to those


def find_title_dupes(products):
    from collections import Counter
    for lang in LANGS:
        c = Counter(spec_title(p, lang) for p in products if p["brand"].lower() in ("interra", "simon"))
        TITLE_DUPES.update((lang, t) for t, n in c.items() if t and n > 1)


def spec_title(p, lang):
    info = info_of(p)
    if not info:
        return None
    sp = {x["label"]["en"]: x["value"] for x in info.get("specs", []) if isinstance(x.get("label"), dict)}
    kind = tr(sp.get("Type"), lang) if sp.get("Type") else ""
    if not kind:
        return None
    parts = [kind[:1].upper() + kind[1:]]
    series = tr(sp.get("Series"), lang) if sp.get("Series") else ""
    for k in ("Series", "Rated current", "Colour"):
        if sp.get(k):
            v = tr(sp[k], lang)
            if k == "Colour" and series:  # "kulrang Tekla" in a Tekla S44 title: the series is already named
                v = " ".join(w for w in v.split() if w.lower() not in series.lower().split()) or v
            if v and v.lower() not in parts[0].lower():
                parts.append(v)
    if not sp.get("Colour"):
        # Simon names carry the finish after the article: "2420610 Babyskin black, 5V, 1 Gang Frame PC"
        m = re.match(r"^\S+\s+([A-Za-z][A-Za-z ]{1,22}?)\s*,", p["name"])
        if m:
            parts.append(m.group(1).strip())
    return ", ".join(parts)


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


def secnav(lang, current, light=False):
    links = [f'<a href="/shop/?lang={lang}">{ombor.icon("box", "si")}<span>{esc(T[lang]["all"])}</span></a>']
    for s in SECTIONS:
        cur = ' aria-current="page"' if s == current else ""
        links.append(f'<a href="/shop/{lang}/{s}.html"{cur}>{ombor.icon(ombor.SEC_ICON[s], "si")}<span>{esc(T[lang]["sec"][s][1])}</span></a>')
    return f'<nav class="secnav{" light" if light else ""}" aria-label="{esc(T[lang]["shop"])}">{"".join(links)}</nav>'


def crumbs(lang, *parts):
    items = [f'<a href="{ombor.HOME[lang]}">OSTIC</a>', f'<a href="{ombor.shop_url(lang)}">{esc(T[lang]["shop"])}</a>']
    items += [f'<a href="{href}">{esc(name)}</a>' if href else esc(name) for name, href in parts]
    return f'<p class="crumbs">{" › ".join(items)}</p>'


def card(p, lang):
    name = title_of(p, lang)
    pic = f'<img src="{esc(img_url(p, "thumb"))}" alt="{esc(name)}" width="320" height="320" loading="lazy" decoding="async">' if p["images"] else f'<span class="ph" aria-hidden="true">{esc(p["brand"][:2].upper())}</span>'
    price = (f'<span class="pr">{esc(money(p["price"], lang))}</span>' if p.get("price")
             else f'<span class="pr ask">{esc(T[lang]["onRequest"])}</span>')
    q = " ".join(x for x in (name, p.get("code") or "", p["brand"], group_of(p, lang)) if x).lower()
    data = (f' data-g="{esc(group_of(p, lang))}" data-p="{int(p["price"]) if p.get("price") else 0}"'
            f' data-s="{1 if p.get("in_stock") else 0}" data-q="{esc(q)}"')
    return (f'<a class="pc" data-reveal{data} href="/shop/{lang}/p/{slug_of(p)}.html">{pic}<div><small>{esc(p["brand"])} · {esc(group_of(p, lang))}</small>'
            f'<b>{esc(name)}</b><small>{esc(stock_text(p, lang))}</small>{price}</div></a>')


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


def info_tabs(info, lang, facts_html, p):
    """Tabs: specifications (the facts and the manufacturer's table), description, documents, delivery and payment.
    Without a script every panel shows, one after another, each with its heading."""
    u = T[lang]
    tabs = []
    specs = facts_html
    if info.get("specs"):
        rows = "".join(f'<tr><th>{esc(tr(r["label"], lang))}</th><td>{esc(tr(r["value"], lang))}</td></tr>' for r in info["specs"])
        specs += f'<table class="spec">{rows}</table>'
    src = info.get("source")
    note = ""
    if src and (info.get("specs") or info.get("summary")):
        if info.get("level") == "series":
            note += f'<p class="src">{esc(u["srcSeries"].format(s=tr(info.get("series_name"), lang) or ""))}</p>'
        elif info.get("level") == "designation":
            note += f'<p class="src">{esc(u["srcDesig"])}</p>'
        title = esc(tr(src.get("title"), lang))
        link = f'<a href="{esc(src["url"])}" rel="nofollow noopener" target="_blank">{title}</a>' if src.get("url") else title
        note += f'<p class="src">{u["src"].format(s=link)}</p>'
    tabs.append(("specs", u["tSpecs"], specs + note))
    about = tr(info.get("summary"), lang)
    if about:
        tabs.append(("about", u["tAbout"], f"<p>{esc(about)}</p>"))
    if info.get("docs"):
        items = "".join(f'<li><a href="{esc(d["url"])}" rel="nofollow noopener" target="_blank">{esc(tr(d["title"], lang))}</a>'
                        + (f' · PDF, {d["mb"]} MB' if d.get("mb") else "") + "</li>" for d in info["docs"])
        tabs.append(("docs", u["tDocs"], f'<ul class="docs">{items}</ul>'))
    deliv = "".join(f"<li>{esc(x)}</li>" for x in u["delivery"])
    tabs.append(("delivery", u["tDelivery"], f'<p>{esc(u["orderText"])}</p><ul class="deliv">{deliv}</ul>'))
    btns = "".join(f'<button type="button" role="tab" id="tab-{k}" aria-controls="pn-{k}" aria-selected="{str(i == 0).lower()}"'
                   f'{"" if i == 0 else " tabindex=\"-1\""}>{esc(label)}</button>' for i, (k, label, _) in enumerate(tabs))
    panels = "".join(f'<section class="panel" role="tabpanel" id="pn-{k}" aria-labelledby="tab-{k}"><h2 class="tabh">{esc(label)}</h2>{body}</section>'
                     for k, label, body in tabs)
    return f'<div class="tabs"><div class="tablist" role="tablist">{btns}</div>{panels}</div>'


def quick_html(lang):
    u = T[lang]
    return (f'<form class="quick" id="quick" novalidate><b>{esc(u["quickTitle"])}</b><p>{esc(u["quickHint"])}</p>'
            f'<div class="q-row"><input type="tel" autocomplete="tel" value="+998 " aria-label="{esc(u["phone"])}">'
            f'<button type="submit">{esc(u["quickSend"])}</button></div><p class="q-err" role="alert"></p></form>')


def need_html(lang):
    u = T[lang]
    return (f'<section class="need" aria-labelledby="needT"><div><h2 id="needT">{esc(u["needTitle"])}</h2><p>{esc(u["needText"])}</p></div>'
            f'<form id="needForm" data-msg="{esc(u["needMsg"])}" data-phone="{esc(u["phone"])}" novalidate>'
            f'<input id="needWhat" autocomplete="off" placeholder="{esc(u["needPh"])}" aria-label="{esc(u["needTitle"])}">'
            f'<input id="needPhone" type="tel" autocomplete="tel" value="+998 " aria-label="{esc(u["phone"])}">'
            f'<div class="acts"><button class="o-btn" type="submit">{esc(u["needSend"])}</button>'
            f'<a class="o-btn line" href="https://t.me/OSTIC_uz" target="_blank" rel="noopener">Telegram</a>'
            f'<a class="o-btn line" href="tel:+998980078824">+998 98 007 88 24</a></div></form></section>')


PAGE_JS = """<script>
document.documentElement.classList.add('js');
(function(){var tl=document.querySelector('.tablist');if(tl){var bs=[].slice.call(tl.querySelectorAll('[role=tab]'));
function pick(b,focus){bs.forEach(function(x){var on=x===b;x.setAttribute('aria-selected',on);x.tabIndex=on?0:-1;document.getElementById(x.getAttribute('aria-controls')).hidden=!on;});if(focus)b.focus();}
bs.forEach(function(b,i){b.addEventListener('click',function(){pick(b);});b.addEventListener('keydown',function(e){var d=e.key==='ArrowRight'?1:e.key==='ArrowLeft'?-1:0;if(d){e.preventDefault();pick(bs[(i+d+bs.length)%%bs.length],true);}});});
pick(bs[0]);}
var q=document.getElementById('quick');if(q){q.addEventListener('submit',function(e){e.preventDefault();var inp=q.querySelector('input'),btn=q.querySelector('button'),err=q.querySelector('.q-err'),ph=inp.value.trim();
if((ph.match(/\\d/g)||[]).length<9){inp.setAttribute('aria-invalid','true');err.textContent=q.getAttribute('data-need');inp.focus();return;}
inp.removeAttribute('aria-invalid');btn.disabled=true;err.textContent='';
fetch('%s/orders',{method:'POST',headers:{'Content-Type':'text/plain;charset=UTF-8'},body:JSON.stringify({phone:ph,comment:q.getAttribute('data-comment'),lang:document.documentElement.lang,website:'',items:[{product_id:document.body.getAttribute('data-id'),qty:1}]})})
.then(function(r){return r.json().catch(function(){return {};}).then(function(b){return {s:r.status,b:b};});})
.then(function(r){btn.disabled=false;if(r.s===201||(r.b&&r.b.duplicate)){q.className='quick ok';q.innerHTML='<b role=status></b>';q.firstChild.textContent=q.getAttribute('data-done');return;}err.textContent=q.getAttribute('data-fail');})
.catch(function(){btn.disabled=false;err.textContent=q.getAttribute('data-fail');});});}
var n=document.getElementById('needForm');if(n){n.addEventListener('submit',function(e){e.preventDefault();var w=document.getElementById('needWhat'),ph=document.getElementById('needPhone').value.trim();
if(!w.value.trim()){w.focus();return;}var t=n.getAttribute('data-msg')+'\\n'+w.value.trim()+((ph.match(/\\d/g)||[]).length>=9?'\\n'+n.getAttribute('data-phone')+': '+ph:'');
window.open('https://wa.me/998980078824?text='+encodeURIComponent(t),'_blank','noopener');});}
})();
</script>""" % API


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
            {"@type": "ListItem", "position": 1, "name": "OSTIC", "item": f"{SITE}{ombor.HOME[lang]}"},
            {"@type": "ListItem", "position": 2, "name": u["shop"], "item": f"{SITE}/shop/?lang={lang}"},
            {"@type": "ListItem", "position": 3, "name": u["sec"][sec][1], "item": f"{SITE}/shop/{lang}/{sec}.html"},
            {"@type": "ListItem", "position": 4, "name": name, "item": f"{SITE}{path}"}]},
        product_ld]}
    pic = gallery_html(pics, name, lang) if pics else f'<div class="pic"><span class="ph" style="font:800 56px var(--disp);color:#c9d6ea">{esc(p["brand"][:2].upper())}</span></div>'
    price_html = (f'<p class="price" data-live="price" data-sum="{esc(u["sum"])}">{esc(money(p["price"], lang))}<small>{esc(u["priceNote"])}</small></p>'
                  if p.get("price") else f'<p class="price ask">{esc(u["onRequest"])}</p>')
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
    tabs_html = info_tabs(info, lang, f'<dl class="facts">{facts}</dl>', p)
    quick = quick_html(lang).replace('<form class="quick" id="quick" novalidate>',
                                     f'<form class="quick" id="quick" novalidate data-need="{esc(u["needPhoneQ"])}" data-comment="{esc(u["quickComment"])}" '
                                     f'data-done="{esc(u["quickDone"])}" data-fail="{esc(u["failed"])}">')
    bar_price = money(p["price"], lang) if p.get("price") else u["onRequest"]
    buybar = f'<div class="buybar"><b>{esc(bar_price)}</b><a class="o-btn sun" href="{add}" rel="nofollow">{esc(u["add"])}</a></div>'
    body = f"""<body class="has-bar" data-id="{esc(p['id'])}">
{ombor.header(lang, "shop", alternates)}
<main id="main"><div class="wrap">
{crumbs(lang, (u["sec"][sec][1], f"/shop/{lang}/{sec}.html"), (name, None))}
<div class="prod">{pic}<div>
<p class="chip">{esc(p["brand"])} · {esc(group_of(p, lang))}</p><h1>{esc(name)}</h1>
<div class="pricebox">{price_html}{stock_html}</div>
<div class="cta"><a class="o-btn sun" href="{add}" rel="nofollow">{esc(u["add"])}</a><a class="o-btn line" href="tel:{TEL}">{esc(u["call"])}: {B.PHONES.split(" · ")[0]}</a></div>
{quick}
{trust_html}
</div></div>
{tabs_html}
{rel_html}
{need_html(lang)}
{secnav(lang, sec, light=True)}
</div></main>
{ombor.footer(lang)}
{buybar}
{LIVE_JS}{GALLERY_JS if len(pics) > 1 else ""}{PAGE_JS}
</body>
</html>
"""
    return path, alternates, page_head(lang, title, desc, path, alternates, jsonld, full) + body


# Filter bar on a section page: one chip per product group (with its count), "in stock only", a search box inside the
# section and sorting by price. The page works without it (all products listed); SECTION_JS wires it up.
FILTER = {
    "ru": {"all": "Все", "stock": "Только в наличии", "find": "Поиск в разделе", "sort": "Сортировка", "none": "Ничего не найдено.",
           "clear": "Сбросить фильтры", "groups": "Тип товара",
           "sorts": [("rec", "Рекомендуемые"), ("cheap", "Сначала дешёвые"), ("dear", "Сначала дорогие"), ("name", "По названию")]},
    "uz": {"all": "Hammasi", "stock": "Faqat omborda bor", "find": "Bo‘lim ichida qidirish", "sort": "Saralash", "none": "Hech narsa topilmadi.",
           "clear": "Filtrlarni tozalash", "groups": "Mahsulot turi",
           "sorts": [("rec", "Tavsiya etilgan"), ("cheap", "Avval arzonlari"), ("dear", "Avval qimmatlari"), ("name", "Nomi bo‘yicha")]},
    "en": {"all": "All", "stock": "In stock only", "find": "Search this section", "sort": "Sort", "none": "Nothing found.",
           "clear": "Clear filters", "groups": "Product type",
           "sorts": [("rec", "Recommended"), ("cheap", "Cheapest first"), ("dear", "Most expensive first"), ("name", "By name")]},
}


def filter_bar(lang, products):
    f, u = FILTER[lang], T[lang]
    groups = {}
    for p in products:
        g = group_of(p, lang)
        groups[g] = groups.get(g, 0) + 1
    chips = [f'<button type="button" class="fchip" aria-pressed="true" data-g="">{esc(f["all"])} <i>{len(products)}</i></button>']
    if len(groups) > 1:
        chips += [f'<button type="button" class="fchip" aria-pressed="false" data-g="{esc(g)}">{esc(g)} <i>{n}</i></button>'
                  for g, n in sorted(groups.items(), key=lambda x: -x[1])]
    sorts = "".join(f'<option value="{k}">{esc(v)}</option>' for k, v in f["sorts"])
    return (f'<div class="fbar" hidden data-count="{esc(u["count"])}">'
            f'<div class="fchips" role="group" aria-label="{esc(f["groups"])}">{"".join(chips)}</div>'
            f'<div class="frow"><label class="ffind"><span class="o-sr">{esc(f["find"])}</span>'
            f'<input type="search" placeholder="{esc(f["find"])}" autocomplete="off"></label>'
            f'<label class="fstock"><input type="checkbox"> {esc(f["stock"])}</label>'
            f'<label class="fsort"><span>{esc(f["sort"])}</span><select aria-label="{esc(f["sort"])}">{sorts}</select></label></div></div>'
            f'<p class="fnone" hidden>{esc(f["none"])} <button type="button" class="fclear">{esc(f["clear"])}</button></p>')


SECTION_JS = """<script>
(function(){var bar=document.querySelector('.fbar'),grid=document.querySelector('.grid');if(!bar||!grid)return;
var cards=[].slice.call(grid.querySelectorAll('.pc')),chips=[].slice.call(bar.querySelectorAll('.fchip')),
find=bar.querySelector('input[type=search]'),stock=bar.querySelector('input[type=checkbox]'),sort=bar.querySelector('select'),
note=document.querySelector('.note'),none=document.querySelector('.fnone'),tpl=bar.getAttribute('data-count'),g='';
cards.forEach(function(c,i){c._i=i;});
function apply(push){var q=find.value.trim().toLowerCase(),only=stock.checked,n=0,words=q?q.split(/\\s+/):[];
cards.forEach(function(c){var ok=(!g||c.getAttribute('data-g')===g)&&(!only||c.getAttribute('data-s')==='1');
if(ok&&words.length){var t=c.getAttribute('data-q');for(var k=0;k<words.length;k++){if(t.indexOf(words[k])<0){ok=false;break;}}}
c.hidden=!ok;if(ok){n++;c.classList.add('o-in');}});
var s=sort.value,list=cards.slice();
if(s==='cheap'||s==='dear'){list.sort(function(a,b){var x=+a.getAttribute('data-p'),y=+b.getAttribute('data-p');
if(!x!==!y)return x?-1:1;return s==='cheap'?x-y:y-x||a._i-b._i;});}
else if(s==='name'){list.sort(function(a,b){return a.querySelector('b').textContent.localeCompare(b.querySelector('b').textContent);});}
else{list.sort(function(a,b){return a._i-b._i;});}
list.forEach(function(c){grid.appendChild(c);});
if(note)note.textContent=tpl.replace('{n}',n);none.hidden=n>0;
if(push!==false&&history.replaceState){var u=new URL(location.href);
[['t',g],['q',find.value.trim()],['s',s==='rec'?'':s],['stock',only?'1':'']].forEach(function(kv){if(kv[1])u.searchParams.set(kv[0],kv[1]);else u.searchParams.delete(kv[0]);});
history.replaceState(null,'',u);}}
function pick(v){g=v;chips.forEach(function(b){b.setAttribute('aria-pressed',b.getAttribute('data-g')===g?'true':'false');});}
chips.forEach(function(b){b.addEventListener('click',function(){pick(b.getAttribute('data-g'));apply();});});
var tm;find.addEventListener('input',function(){clearTimeout(tm);tm=setTimeout(apply,120);});
stock.addEventListener('change',apply);sort.addEventListener('change',apply);
document.querySelector('.fclear').addEventListener('click',function(){pick('');find.value='';stock.checked=false;sort.value='rec';apply();});
var P=new URLSearchParams(location.search);
if(P.get('t')&&chips.some(function(b){return b.getAttribute('data-g')===P.get('t');}))pick(P.get('t'));
if(P.get('q'))find.value=P.get('q');if(P.get('stock')==='1')stock.checked=true;
if(P.get('s')&&sort.querySelector('option[value="'+P.get('s')+'"]'))sort.value=P.get('s');
bar.hidden=false;apply(false);})();
</script>"""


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
                        f'<div class="cta"><a class="btn primary" href="{ombor.HOME[lang]}#ariza">{esc(u["request"])}</a>'
                        f'<a class="btn" href="tel:{TEL}">{esc(u["call"])}: {B.PHONES.split(" · ")[0]}</a></div>')
    else:
        for i, p in enumerate(products, 1):
            items_ld.append({"@type": "ListItem", "position": i, "url": f'{SITE}/shop/{lang}/p/{slug_of(p)}.html', "name": f'{p["brand"]} {title_of(p, lang)}'})
    jsonld = {"@context": "https://schema.org", "@graph": [
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "OSTIC", "item": f"{SITE}{ombor.HOME[lang]}"},
            {"@type": "ListItem", "position": 2, "name": u["shop"], "item": f"{SITE}/shop/?lang={lang}"},
            {"@type": "ListItem", "position": 3, "name": h1, "item": f"{SITE}{path}"}]},
        {"@type": "CollectionPage", "url": f"{SITE}{path}", "name": title, "inLanguage": lang, "description": lead,
         "mainEntity": {"@type": "ItemList", "numberOfItems": len(items_ld), "itemListElement": items_ld}}]}
    grid = (f'{filter_bar(lang, products)}<p class="note" aria-live="polite">{esc(u["count"].format(n=len(products)))}</p>'
            f'<div class="grid">{"".join(card(p, lang) for p in products)}</div>') if products else ""
    body = f"""<body>
{ombor.header(lang, "shop", alternates)}
<main id="main"><div class="sec-head"><div class="wrap">
{crumbs(lang, (h1, None))}
<h1>{esc(h1)}</h1><p class="lead">{esc(lead)}</p>
{secnav(lang, sec)}
</div></div><div class="wrap">
{chiller_html}{grid}
{need_html(lang)}
</div></main>
{ombor.footer(lang)}
{PAGE_JS}
{SECTION_JS if products else ""}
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
    find_title_dupes(catalog["products"])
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
    # The shared header, footer and their translations (tools/ombor.py), so the shop changes with the rest of the site.
    chrome = json.dumps({l: {"nav": ombor.nav_links(l, "shop"), "foot": ombor.footer_inner(l), "app": ombor.appbar_inner(l), "home": ombor.HOME[l]} for l in LANGS},
                        ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    top = ombor.header("ru", "shop", search_id="q", lang_buttons=True, cart_button_id="openCart").replace(
        f'<a class="o-skip" href="#main">{ombor.TXT["ru"]["skip"]}</a>', '<a class="o-skip" id="skip" href="#grid">Перейти к товарам</a>')
    for mark, html_part in (("o-top", top), ("o-foot", ombor.footer("ru"))):
        text, n = re.subn(f"<!--{mark}-->.*?<!--/{mark}-->", lambda _m: f"<!--{mark}-->{html_part}<!--/{mark}-->", text, flags=re.S)
        if n != 1:
            raise SystemExit(f"shop/index.html has no {mark} block")
    titles = json.dumps({p["id"]: {l: title_of(p, l) for l in LANGS} for p in products
                         if p["brand"].lower() in ("interra", "simon") and spec_title(p, "ru")},
                        ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    for block, data in (("chrome", chrome), ("slugs", slugs), ("naming", naming), ("imgfit", imgfit), ("photos", photos), ("titles", titles)):
        text, n = re.subn(f'<script type="application/json" id="{block}">.*?</script>',
                          lambda _m: f'<script type="application/json" id="{block}">{data}</script>', text, flags=re.S)
        if n != 1:
            raise SystemExit(f"shop/index.html has no {block} block")
    shop.write_text(text, encoding="utf-8")
    print(f"{len(products)} products, {len(SECTIONS)} sections, {len(pages)} URLs in shop/sitemap.xml")


if __name__ == "__main__":
    main()
