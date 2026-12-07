"""Builds the solution landing pages for ostic.uz (RU / UZ / EN).

    dist/solutions/<lang>/index.html                 hub
    dist/solutions/<lang>/tica-fan-coils.html        TICA fan coils
    dist/solutions/<lang>/salto-hotel-locks.html     SALTO locks for hotels
    dist/solutions/index.html                        language redirect
    dist/sitemap.xml, dist/llms.txt                  solution entries replaced

Run from the repo root:  python tools/build_landing_pages.py
Every fact comes from the site catalogue (dist/index.html, via tools/dump_catalog.js)
and the guides in build_extra_pages.ART. No prices here: the shop shows the showroom
price of what is in stock, and project quotes are made per specification.
"""
import json
import re
import sys
from pathlib import Path
from urllib.parse import quote

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_brand_pages as B  # noqa: E402
import build_extra_pages as E  # noqa: E402

DIST, SITE, LANGS = B.DIST, B.SITE, B.LANGS
LASTMOD = "2026-12-07"
esc = B.esc
WA = "https://wa.me/998980078824"
TG = "https://t.me/OSTIC_uz"

UI = {
    "ru": {"request": "Отправить запрос", "tg": "Написать в Telegram", "wa": "Написать в WhatsApp",
           "what": "Что мы делаем", "range": "Линейка", "faq": "Частые вопросы", "related": "Полезно знать",
           "catalog": "Каталог", "shop": "Магазин", "projects": "Проекты", "hub": "Решения",
           "hubTitle": "Решения OSTIC для объектов | Ташкент", "hubLead": "Отдельные страницы по задачам: оборудование, подбор и поставка под проект.",
           "ctaHead": "Пришлите проект или перечень помещений", "ctaText": "Ответим в рабочее время: подберём оборудование и посчитаем спецификацию."},
    "uz": {"request": "So‘rov yuborish", "tg": "Telegram’da yozish", "wa": "WhatsApp’da yozish",
           "what": "Nima qilamiz", "range": "Assortiment", "faq": "Ko‘p beriladigan savollar", "related": "Foydali ma‘lumot",
           "catalog": "Katalog", "shop": "Do‘kon", "projects": "Loyihalar", "hub": "Yechimlar",
           "hubTitle": "Obyektlar uchun OSTIC yechimlari | Toshkent", "hubLead": "Vazifalar bo‘yicha alohida sahifalar: uskuna, tanlash va loyihaga yetkazib berish.",
           "ctaHead": "Loyiha yoki xonalar ro‘yxatini yuboring", "ctaText": "Ish vaqtida javob beramiz: uskunani tanlab, spetsifikatsiyani hisoblaymiz."},
    "en": {"request": "Send a request", "tg": "Message on Telegram", "wa": "Message on WhatsApp",
           "what": "What we do", "range": "Range", "faq": "Frequently asked questions", "related": "Further reading",
           "catalog": "Catalogue", "shop": "Shop", "projects": "Projects", "hub": "Solutions",
           "hubTitle": "OSTIC solutions for facilities | Tashkent", "hubLead": "One page per task: equipment, selection and supply for the project.",
           "ctaHead": "Send the project or a list of rooms", "ctaText": "We reply during working hours: we select the equipment and price the specification."},
}

SHOP = {"ru": "/shop/ru/tica.html", "uz": "/shop/uz/tica.html", "en": "/shop/en/tica.html"}

# ------------------------------------------------------------------ TICA fan coils
FC = {
    "brand": "tica", "slug": "tica-fan-coils", "article": "fan-coil-types", "img": "fancoil-room",
    "series": ["TCR", "TCR-DC", "TFM", "TKM", "TC", "TA / TE", "Valves"],
    "ru": {
        "title": "Фанкойлы TICA в Ташкенте: канальные, кассетные, напольно-потолочные | OSTIC",
        "desc": "Фанкойлы TICA для отелей, офисов и общественных зданий: подбор по нагрузкам, поставка со склада в Ташкенте, шефмонтаж и пусконаладка. Канальные TCR и TFM, кассетные TKM, напольно-потолочные TC.",
        "kicker": "TICA · Фанкойлы", "h1": "Фанкойлы TICA для объектов в Ташкенте",
        "lead": "Подбираем фанкойлы по нагрузкам и схеме (2 или 4 трубы), поставляем их вместе с термостатами и клапанами и проводим шефмонтаж и пусконаладку. OSTIC — официальный дилер TICA.",
        "facts": ["Официальный дилер TICA", "Склад в Ташкенте", "Подбор, поставка, шефмонтаж"],
        "what": [("Расчёт нагрузок", "Теплопотери, кратности воздухообмена и режимы под назначение помещений."),
                 ("Подбор оборудования", "Тип фанкойла, мощность, схема 2 или 4 трубы, термостаты и клапаны под проект и бюджет."),
                 ("Шефмонтаж и наладка", "Шефмонтаж, балансировка и запуск системы."),
                 ("Сервис", "Регламентное обслуживание и запчасти.")],
        "choose": "Как выбрать тип",
        "shopHead": "Модели со склада", "shopText": "Кассетные и напольно-потолочные фанкойлы, которые есть на складе в Ташкенте, продаются в магазине OSTIC по цене шоурума с НДС. Для проекта стоимость считаем по спецификации после подбора.",
        "shopBtn": "Фанкойлы в магазине",
        "wa": "Здравствуйте, OSTIC! Интересуют фанкойлы TICA.",
        "faq": [("Какой фанкойл подойдёт для гостиничного номера?",
                 "Там, где важна тишина, — версии на DC-моторе: TCR-DC работает от 20 дБ(А), а на малой нагрузке потребляет 6–8 Вт. При подшивном потолке ставят канальный TCR, без запотолочного пространства — напольно-потолочный TC."),
                ("Чем 2-трубная схема отличается от 4-трубной?",
                 "В 2-трубной схеме к фанкойлу подходит один контур: зимой он греет, летом охлаждает. В 4-трубной холодная и горячая вода идут по отдельным контурам, и разные помещения могут одновременно охлаждаться и обогреваться. TICA выпускает фанкойлы и термостаты для обеих схем."),
                ("Можно ли подключить фанкойлы к диспетчеризации?",
                 "Да. Термостаты TA и TE имеют опциональный интерфейс RS485, у инверторных TCR-DC есть RS485 и Modbus."),
                ("Сколько стоят фанкойлы?",
                 "Модели со склада с ценой шоурума показаны в магазине OSTIC. Для объекта стоимость зависит от типов, мощностей и комплектации — считаем по спецификации после подбора."),
                ("Вы монтируете оборудование?",
                 "Проводим шефмонтаж, балансировку и запуск системы, а после запуска — регламентное обслуживание и поставку запчастей.")],
    },
    "uz": {
        "title": "TICA fankoyllari Toshkentda: kanalli, kassetali, pol-shift | OSTIC",
        "desc": "Mehmonxona, ofis va jamoat binolari uchun TICA fankoyllari: yuklama bo‘yicha tanlash, Toshkentdagi ombordan yetkazib berish, shef-montaj va ishga tushirish. Kanalli TCR va TFM, kassetali TKM, pol-shift TC.",
        "kicker": "TICA · Fankoyllar", "h1": "Toshkentdagi obyektlar uchun TICA fankoyllari",
        "lead": "Fankoyllarni yuklama va sxema (2 yoki 4 quvur) bo‘yicha tanlaymiz, termostat va klapanlar bilan birga yetkazib beramiz, shef-montaj va ishga tushirishni o‘tkazamiz. OSTIC — TICA ning rasmiy dileri.",
        "facts": ["TICA rasmiy dileri", "Toshkentda ombor", "Tanlash, yetkazish, shef-montaj"],
        "what": [("Yuklamalarni hisoblash", "Issiqlik yo‘qotishlari, havo almashinuvi karrali va xonalar vazifasiga mos rejimlar."),
                 ("Uskunani tanlash", "Fankoyl turi, quvvati, 2 yoki 4 quvurli sxema, termostat va klapanlar — loyiha va byudjetga mos."),
                 ("Shef-montaj va sozlash", "Shef-montaj, balanslash va tizimni ishga tushirish."),
                 ("Servis", "Reglament bo‘yicha xizmat ko‘rsatish va ehtiyot qismlar.")],
        "choose": "Turini qanday tanlash kerak",
        "shopHead": "Ombordagi modellar", "shopText": "Toshkentdagi omborda bor kassetali va pol-shift fankoyllar OSTIC do‘konida shourum narxida, QQS bilan sotiladi. Loyiha uchun narxni tanlovdan keyin spetsifikatsiya bo‘yicha hisoblaymiz.",
        "shopBtn": "Do‘kondagi fankoyllar",
        "wa": "Assalomu alaykum, OSTIC! TICA fankoyllari qiziqtiradi.",
        "faq": [("Mehmonxona xonasi uchun qaysi fankoyl mos?",
                 "Jimjitlik muhim bo‘lgan joyda DC motorli versiyalar: TCR-DC 20 dB(A) dan ishlaydi, past yuklamada esa 6–8 Vt iste’mol qiladi. Osma shift bo‘lsa kanalli TCR, shift ostida bo‘sh joy bo‘lmasa pol-shift TC qo‘yiladi."),
                ("2 quvurli sxema 4 quvurlidan nimasi bilan farq qiladi?",
                 "2 quvurli sxemada fankoylga bitta kontur keladi: qishda isitadi, yozda sovutadi. 4 quvurli sxemada sovuq va issiq suv alohida konturlardan keladi va turli xonalar bir vaqtning o‘zida sovutilishi va isitilishi mumkin. TICA ikkala sxema uchun ham fankoyl va termostatlar ishlab chiqaradi."),
                ("Fankoyllarni dispetcherlashga ulash mumkinmi?",
                 "Ha. TA va TE termostatlarida ixtiyoriy RS485 interfeysi bor, invertorli TCR-DC da RS485 va Modbus mavjud."),
                ("Fankoyllar qancha turadi?",
                 "Ombordagi modellar shourum narxi bilan OSTIC do‘konida ko‘rsatilgan. Obyekt uchun narx turlar, quvvatlar va komplektatsiyaga bog‘liq — tanlovdan keyin spetsifikatsiya bo‘yicha hisoblaymiz."),
                ("Uskunani o‘rnatasizmi?",
                 "Shef-montaj, balanslash va tizimni ishga tushirishni o‘tkazamiz, keyin esa reglament bo‘yicha xizmat ko‘rsatamiz va ehtiyot qismlarni yetkazib beramiz.")],
    },
    "en": {
        "title": "TICA fan coil units in Tashkent: ducted, cassette, floor-and-ceiling | OSTIC",
        "desc": "TICA fan coils for hotels, offices and public buildings: selection by load, supply from stock in Tashkent, supervised installation and commissioning. Ducted TCR and TFM, cassette TKM, floor-and-ceiling TC.",
        "kicker": "TICA · Fan coils", "h1": "TICA fan coil units for projects in Tashkent",
        "lead": "We select fan coils by load and system (2- or 4-pipe), supply them with thermostats and valves, and supervise installation and commissioning. OSTIC is an official TICA dealer.",
        "facts": ["Official TICA dealer", "Stock in Tashkent", "Selection, supply, supervision"],
        "what": [("Load calculation", "Heat loss, air-change rates and modes matched to room use."),
                 ("Equipment selection", "Fan coil type, capacity, 2- or 4-pipe system, thermostats and valves to fit project and budget."),
                 ("Supervision and commissioning", "Supervised installation, balancing and start-up."),
                 ("Service", "Scheduled maintenance and spare parts.")],
        "choose": "How to choose the type",
        "shopHead": "Models in stock", "shopText": "Cassette and floor-and-ceiling fan coils held in our Tashkent warehouse are sold in the OSTIC shop at the showroom price with VAT. For a project, we price the specification after selection.",
        "shopBtn": "Fan coils in the shop",
        "wa": "Hello, OSTIC! I am interested in TICA fan coils.",
        "faq": [("Which fan coil suits a hotel room?",
                 "Where quiet matters, the DC-motor versions: TCR-DC runs from 20 dB(A) and draws 6–8 W at low load. With a suspended ceiling the ducted TCR is used; with no ceiling void, the floor-and-ceiling TC."),
                ("How does a 2-pipe system differ from a 4-pipe one?",
                 "In a 2-pipe system one circuit feeds the fan coil: it heats in winter and cools in summer. In a 4-pipe system chilled and hot water run in separate circuits, so different rooms can be cooled and heated at the same time. TICA makes fan coils and thermostats for both."),
                ("Can the fan coils connect to building management?",
                 "Yes. The TA and TE thermostats have an optional RS485 interface, and the inverter TCR-DC has RS485 and Modbus."),
                ("How much do fan coils cost?",
                 "Models in stock are listed with the showroom price in the OSTIC shop. For a project the cost depends on types, capacities and accessories, so we price the specification after selection."),
                ("Do you install the equipment?",
                 "We supervise installation, balance and start up the system, and after start-up provide scheduled maintenance and spare parts.")],
    },
}

# ------------------------------------------------------------------ SALTO hotel locks
SL = {
    "brand": "salto", "slug": "salto-hotel-locks", "article": "hotel-access-and-room-control", "img": "salto-door",
    "series": ["XS4 Original+", "XS4 One", "Neo Cylinder", "XS Readers"],
    "ru": {
        "title": "Электронные замки SALTO для гостиниц в Ташкенте | OSTIC",
        "desc": "Гостиничные электронные замки SALTO: накладки XS4 на двери номеров, цилиндры Neo для техдверей, считыватели для лифтов, мобильные ключи. OSTIC — официальный партнёр SALTO в Узбекистане.",
        "kicker": "SALTO · Гостиницы", "h1": "Электронные замки SALTO для гостиниц",
        "lead": "OSTIC — официальный партнёр SALTO в Узбекистане. Подбираем замки и считыватели под номерной фонд: двери номеров, служебные помещения, лифты и проходы работают в одной системе с правами доступа, расписаниями и журналом событий.",
        "facts": ["Официальный партнёр SALTO", "Без штробления и проводки", "Мобильные ключи"],
        "what": [("Электронные замки", "Автономные и онлайн-замки для номеров и служебных зон."),
                 ("Считыватели и цилиндры", "Настенные считыватели для лифтов и проходов, электронные цилиндры для техдверей."),
                 ("Цифровые ключи", "Мобильный доступ и временные ключи для гостей и персонала."),
                 ("Платформа управления", "Роли, расписания и журнал событий.")],
        "choose": "Что куда ставят",
        "room": ("Номер целиком: SIMON", "Свет, климат и статус номера закрывает беспроводная система управления номером SIMON Wireless RCU: Zigbee-шлюз, термостат, кнопочные панели, дверной звонок и датчики без прокладки шины управления."),
        "wa": "Здравствуйте, OSTIC! Интересуют замки SALTO для гостиницы.",
        "faq": [("Нужно ли менять двери и тянуть провода?",
                 "Нет. Накладка XS4 Original+ ставится на существующую дверь без штробления и проводки. Есть версии с механическим ключом, приватностью и двусторонним считывателем."),
                ("Что ставить на технические двери и шкафы?",
                 "Электронный цилиндр Neo: его ставят там, где накладку установить нельзя, — техдвери, щитовые, шкафы. Меняется только цилиндр."),
                ("Чем гости открывают дверь?",
                 "Картой или мобильным ключом. Накладка XS4 One имеет встроенный считыватель BLE/NFC и версию с клавиатурой для PIN-доступа."),
                ("Можно ли ограничить доступ к лифтам и паркингу?",
                 "Да. Настенные считыватели XS Readers ставят у лифтов, турникетов, шлагбаумов и раздвижных дверей — там, где автономный замок неприменим."),
                ("Сколько стоит система?",
                 "Стоимость зависит от числа дверей, моделей и состава системы. Пришлите количество номеров и служебных дверей — посчитаем спецификацию.")],
    },
    "uz": {
        "title": "Mehmonxonalar uchun SALTO elektron qulflari Toshkentda | OSTIC",
        "desc": "Mehmonxona uchun SALTO elektron qulflari: xona eshiklari uchun XS4 nakladkalari, texnik eshiklar uchun Neo silindrlari, liftlar uchun o‘quvchilar, mobil kalitlar. OSTIC — SALTO ning O‘zbekistondagi rasmiy hamkori.",
        "kicker": "SALTO · Mehmonxonalar", "h1": "Mehmonxonalar uchun SALTO elektron qulflari",
        "lead": "OSTIC — SALTO ning O‘zbekistondagi rasmiy hamkori. Qulf va o‘quvchilarni xonalar soniga qarab tanlaymiz: xona eshiklari, xizmat xonalari, liftlar va o‘tish joylari kirish huquqlari, jadvallar va hodisalar jurnali bilan bitta tizimda ishlaydi.",
        "facts": ["SALTO rasmiy hamkori", "Devor o‘yilmaydi, sim tortilmaydi", "Mobil kalitlar"],
        "what": [("Elektron qulflar", "Xonalar va xizmat zonalari uchun avtonom va onlayn qulflar."),
                 ("O‘quvchilar va silindrlar", "Liftlar va o‘tish joylari uchun devor o‘quvchilari, texnik eshiklar uchun elektron silindrlar."),
                 ("Raqamli kalitlar", "Mehmonlar va xodimlar uchun mobil kirish va vaqtinchalik kalitlar."),
                 ("Boshqaruv platformasi", "Rollar, jadvallar va hodisalar jurnali.")],
        "choose": "Qayerga nima qo‘yiladi",
        "room": ("Xona to‘liq: SIMON", "Yoritish, iqlim va xona holatini SIMON Wireless RCU simsiz xona boshqaruv tizimi hal qiladi: Zigbee shlyuzi, termostat, tugmali panellar, eshik qo‘ng‘irog‘i va datchiklar — boshqaruv shinasini tortmasdan."),
        "wa": "Assalomu alaykum, OSTIC! Mehmonxona uchun SALTO qulflari qiziqtiradi.",
        "faq": [("Eshiklarni almashtirish va sim tortish kerakmi?",
                 "Yo‘q. XS4 Original+ nakladkasi mavjud eshikka devorni o‘ymasdan va sim tortmasdan o‘rnatiladi. Mexanik kalitli, maxfiylik va ikki tomonlama o‘quvchili versiyalari bor."),
                ("Texnik eshiklar va shkaflarga nima qo‘yiladi?",
                 "Neo elektron silindri: u nakladka qo‘yib bo‘lmaydigan joylarga — texnik eshiklar, shitxonalar, shkaflarga qo‘yiladi. Faqat silindr almashtiriladi."),
                ("Mehmonlar eshikni nima bilan ochadi?",
                 "Karta yoki mobil kalit bilan. XS4 One nakladkasida ichki BLE/NFC o‘quvchi va PIN-kirish uchun klaviaturali versiya bor."),
                ("Lift va parkingga kirishni cheklash mumkinmi?",
                 "Ha. XS Readers devor o‘quvchilari liftlar, turniketlar, shlagbaumlar va surma eshiklarga — avtonom qulf ishlamaydigan joylarga qo‘yiladi."),
                ("Tizim qancha turadi?",
                 "Narx eshiklar soni, modellar va tizim tarkibiga bog‘liq. Xonalar va xizmat eshiklari sonini yuboring — spetsifikatsiyani hisoblaymiz.")],
    },
    "en": {
        "title": "SALTO electronic locks for hotels in Tashkent | OSTIC",
        "desc": "SALTO hotel locks: XS4 escutcheons for guest room doors, Neo cylinders for utility doors, readers for lifts, mobile keys. OSTIC is an official Salto partner in Uzbekistan.",
        "kicker": "SALTO · Hotels", "h1": "SALTO electronic locks for hotels",
        "lead": "OSTIC is an official Salto partner in Uzbekistan. We select locks and readers for the room count: guest room doors, back-of-house rooms, lifts and passages work in one system with access rights, schedules and an audit trail.",
        "facts": ["Official Salto partner", "No chasing or wiring", "Mobile keys"],
        "what": [("Electronic locks", "Standalone and online locks for guest rooms and service areas."),
                 ("Readers and cylinders", "Wall readers for lifts and passages, electronic cylinders for utility doors."),
                 ("Digital keys", "Mobile access and temporary keys for guests and staff."),
                 ("Management platform", "Roles, schedules and audit trail.")],
        "choose": "What goes where",
        "room": ("The whole room: SIMON", "Lighting, climate and room status are handled by the SIMON Wireless RCU room control system: Zigbee gateway, thermostat, button panels, doorbell and sensors, with no control bus to run."),
        "wa": "Hello, OSTIC! I am interested in SALTO locks for a hotel.",
        "faq": [("Do the doors need replacing or wiring?",
                 "No. The XS4 Original+ escutcheon fits an existing door with no chasing or wiring. There are versions with a mechanical key, privacy and a double reader."),
                ("What goes on utility doors and cabinets?",
                 "The Neo electronic cylinder, used where an escutcheon cannot be fitted: utility doors, switch rooms, cabinets. Only the cylinder changes."),
                ("How do guests open the door?",
                 "With a card or a mobile key. The XS4 One escutcheon has a built-in BLE/NFC reader and a keypad version for PIN access."),
                ("Can access to lifts and parking be restricted?",
                 "Yes. XS wall readers go at lifts, turnstiles, barriers and sliding doors, anywhere a standalone lock cannot go."),
                ("How much does the system cost?",
                 "It depends on the number of doors, the models and the system make-up. Send the number of guest rooms and service doors and we will price the specification.")],
    },
}

PAGES = [FC, SL]

CSS = """
.k{margin-top:4px}
.facts{display:flex;flex-wrap:wrap;gap:8px;margin:18px 0 0;padding:0;list-style:none}
.facts li{padding:7px 12px;border:1px solid var(--line);border-radius:999px;font:700 13px/1.2 Manrope,system-ui,sans-serif;color:var(--navy);background:var(--soft)}
.cta .btn.tg{background:#229ED9;border-color:#229ED9;color:#fff}.cta .btn.wa{background:#25D366;border-color:#25D366;color:#fff}
.what{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:14px;margin:0;padding:0;list-style:none}
.what li{padding:16px 18px;border:1px solid var(--line);border-radius:14px;background:#fff}
.what b{display:block;color:var(--navy);margin-bottom:4px}
.box{margin:36px 0 0;padding:22px 24px;border-radius:18px;background:var(--soft);border:1px solid var(--line)}
.box h2{margin-top:0}
.faq details{border-bottom:1px solid var(--line);padding:14px 0}
.faq summary{cursor:pointer;font-weight:700;color:var(--navy)}
.faq details p{margin:10px 0 0}
.hub a.card{padding:20px 0}
@media (max-width:640px){.what{grid-template-columns:1fr}}
.ost-msg{position:fixed;right:max(16px,env(safe-area-inset-right));bottom:max(16px,env(safe-area-inset-bottom));z-index:90;display:flex;flex-direction:column;gap:10px}
.ost-msg a{width:52px;height:52px;border-radius:50%;display:grid;place-items:center;color:#fff;box-shadow:0 8px 22px rgba(11,27,63,.22)}
.ost-msg a:focus-visible{outline:3px solid #F39A1E;outline-offset:3px}
.ost-msg .tg{background:#229ED9}.ost-msg .wa{background:#25D366}.ost-msg svg{width:26px;height:26px;display:block}
@media (max-width:560px){.ost-msg a{width:46px;height:46px}.ost-msg svg{width:23px;height:23px}}
@media print{.ost-msg{display:none}}
"""

TG_SVG = ('<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M21.4 4.2 2.9 11.3c-1.3.5-1.2 1.2-.2 1.5l4.7 1.5 1.8 5.5c.2.6.4.8.9.8.4 0 .6-.2.9-.4l2.3-2.2 4.7 3.5c.9.5 1.5.2 1.7-.8l3.1-14.6c.3-1.3-.5-1.9-1.4-1.5zM9.8 14.6l-.4 3.9-1.5-4.6 10-6.3c.5-.3.9-.1.5.2z"/></svg>')
WA_SVG = ('<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="none" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round" d="M12 3a9 9 0 0 0-7.7 13.6L3 21l4.5-1.2A9 9 0 1 0 12 3z"/>'
          '<path fill="currentColor" d="M8.7 7.6c.2-.4.4-.4.7-.4h.5c.2 0 .4 0 .6.5l.8 1.8c.1.2.1.4 0 .6l-.4.6c-.1.2-.3.3-.1.6.4.7 1 1.4 1.6 1.9.7.6 1.3.8 1.6.9.2.1.4.1.5-.1l.7-.8c.2-.2.3-.2.6-.1l1.7.8c.3.1.4.2.5.3 0 .2 0 .8-.2 1.3-.3.6-1.3 1.1-1.8 1.1-.5.1-1.1.1-1.8-.1-.4-.1-1-.3-1.7-.6-2.8-1.2-4.6-4-4.8-4.2-.1-.2-1.1-1.5-1.1-2.9s.7-2.1 1-2.4z"/></svg>')


def float_buttons(wa_text):
    return (f'<nav class="ost-msg" aria-label="Telegram / WhatsApp">'
            f'<a class="tg" href="{TG}" target="_blank" rel="noopener" aria-label="Telegram: OSTIC" title="Telegram">{TG_SVG}</a>'
            f'<a class="wa" href="{WA}?text={quote(wa_text)}" target="_blank" rel="noopener" aria-label="WhatsApp: OSTIC" title="WhatsApp">{WA_SVG}</a></nav>')


def cta(lang, wa_text, extra=""):
    u = UI[lang]
    return (f'<div class="cta"><a class="btn primary" href="{SITE}/?lang={lang}#contact">{esc(u["request"])}</a>'
            f'<a class="btn tg" href="{TG}" target="_blank" rel="noopener">{esc(u["tg"])}</a>'
            f'<a class="btn wa" href="{WA}?text={quote(wa_text)}" target="_blank" rel="noopener">{esc(u["wa"])}</a>{extra}</div>')


def series_html(lang, brand, names, catalog):
    items = {it["series"]: it for b in catalog if b["slug"] == brand for it in b["items"]}
    out = []
    for name in names:
        it = items[name]  # KeyError here means the catalogue changed: fix the list above
        img = f'<img src="/assets/catalog/{it["img"]}.jpg?v=4" alt="{esc(it["title"][lang])}" loading="lazy" width="96" height="96">' if it.get("img") else ""
        out.append(f'<div class="series">{img}<div><p class="meta">{esc(it["series"])} · {esc(it["meta"])}</p>'
                   f'<h3>{esc(it["title"][lang])}</h3></div><p>{esc(it["desc"][lang])}</p></div>')
    return "".join(out)


def choose_table(lang, article):
    """The comparison table from the matching guide, so the two never disagree."""
    secs = E.ART[article][lang]["sections"]
    tables = [t for _, _, t in secs if t]
    return E.table(*tables[-1]) if article == "fan-coil-types" else E.table(*tables[0])


def landing(lang, P, catalog):
    T, u = P[lang], UI[lang]
    path_tpl = "/solutions/{lang}/" + P["slug"] + ".html"
    shop_btn = f'<a class="btn" href="{SHOP[lang]}">{esc(T["shopBtn"])}</a>' if "shopBtn" in T else ""
    parts = [f'<p class="crumbs"><a href="{SITE}/?lang={lang}">OSTIC</a> › <a href="/solutions/{lang}/">{esc(u["hub"])}</a> › {esc(T["kicker"])}</p>',
             f'<p class="k">{esc(T["kicker"])}</p><h1>{esc(T["h1"])}</h1><p class="lead">{esc(T["lead"])}</p>',
             '<ul class="facts">' + "".join(f"<li>{esc(f)}</li>" for f in T["facts"]) + "</ul>",
             cta(lang, T["wa"], shop_btn),
             E.hero_fig(lang, P["img"]),
             f'<h2>{esc(u["what"])}</h2><ul class="what">' + "".join(f"<li><b>{esc(h)}</b>{esc(d)}</li>" for h, d in T["what"]) + "</ul>",
             f'<h2>{esc(u["range"])}</h2>' + series_html(lang, P["brand"], P["series"], catalog),
             f'<h2>{esc(T["choose"])}</h2>' + choose_table(lang, P["article"])]
    if "shopHead" in T:
        parts.append(f'<div class="box"><h2>{esc(T["shopHead"])}</h2><p>{esc(T["shopText"])}</p>'
                     f'<div class="cta"><a class="btn primary" href="{SHOP[lang]}">{esc(T["shopBtn"])}</a></div></div>')
    if "room" in T:
        parts.append(f'<div class="box"><h2>{esc(T["room"][0])}</h2><p>{esc(T["room"][1])}</p>'
                     f'<div class="cta"><a class="btn" href="/catalog/{lang}/simon.html">SIMON</a></div></div>')
    parts.append(f'<h2>{esc(u["faq"])}</h2><div class="faq">' + "".join(
        f"<details><summary>{esc(q)}</summary><p>{esc(a)}</p></details>" for q, a in T["faq"]) + "</div>")
    art = E.ART[P["article"]][lang]["title"]
    rel = [(f"/articles/{lang}/{P['article']}.html", art),
           (f"/catalog/{lang}/{P['brand']}.html", f'{u["catalog"]}: {P["brand"].upper()}'),
           (f"/projects/{lang}/", u["projects"])]
    if "shopBtn" in T:
        rel.insert(2, (SHOP[lang], T["shopBtn"]))
    parts.append(f'<h2>{esc(u["related"])}</h2><ul>' + "".join(f'<li><a href="{h}">{esc(t)}</a></li>' for h, t in rel) + "</ul>")
    parts.append(f'<div class="box"><h2>{esc(u["ctaHead"])}</h2><p>{esc(u["ctaText"])}</p>{cta(lang, T["wa"])}</div>')

    url = SITE + path_tpl.format(lang=lang)
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "Service", "name": T["h1"], "description": T["desc"], "url": url, "inLanguage": lang,
         "provider": {"@id": f"{SITE}/#organization"}, "areaServed": {"@type": "Country", "name": "Uzbekistan"},
         "brand": {"@type": "Brand", "name": P["brand"].upper()}, "image": SITE + E.img_src(P["img"])},
        {"@type": "FAQPage", "inLanguage": lang, "url": url, "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in T["faq"]]},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "OSTIC", "item": f"{SITE}/?lang={lang}"},
            {"@type": "ListItem", "position": 2, "name": u["hub"], "item": f"{SITE}/solutions/{lang}/"},
            {"@type": "ListItem", "position": 3, "name": T["h1"], "item": url}]}]}
    path, alts, html_text = E.page(lang, "solutions", path_tpl, T["title"], T["desc"], ld, "".join(parts))
    return path, alts, finish(E.with_img(html_text, P["img"]), T["wa"])


def hub(lang):
    u = UI[lang]
    cards = "".join(f'<a class="card has-img" href="/solutions/{lang}/{P["slug"]}.html">{E.card_img(lang, P["img"])}'
                    f'<h3>{esc(P[lang]["h1"])}</h3><p>{esc(P[lang]["desc"])}</p></a>' for P in PAGES)
    inner = f'{E.crumbs(lang, u["hub"])}<h1>{esc(u["hub"])}</h1><p class="lead">{esc(u["hubLead"])}</p><div class="hub">{cards}</div>'
    ld = {"@context": "https://schema.org", "@type": "CollectionPage", "name": u["hubTitle"], "inLanguage": lang,
          "url": f"{SITE}/solutions/{lang}/", "isPartOf": {"@id": f"{SITE}/#organization"}}
    path, alts, html_text = E.page(lang, "solutions", "/solutions/{lang}/", u["hubTitle"], u["hubLead"], ld, inner)
    return path, alts, finish(E.with_img(html_text), {"ru": "Здравствуйте, OSTIC!", "uz": "Assalomu alaykum, OSTIC!", "en": "Hello, OSTIC!"}[lang])


def finish(html_text, wa_text):
    html_text = html_text.replace("</style>", CSS + "</style>", 1)
    return html_text.replace("</body>", float_buttons(wa_text) + "\n</body>", 1)


REDIRECT = """<!doctype html>
<html lang="ru">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>OSTIC — Решения · Yechimlar · Solutions</title>
<meta name="robots" content="noindex, follow">
<link rel="canonical" href="https://ostic.uz/solutions/ru/">
<script>
(function () {
  var ok = { ru: 1, uz: 1, en: 1 }, saved = null;
  try { saved = localStorage.getItem('ostic-lang'); } catch (e) {}
  var q = new URLSearchParams(location.search).get('lang');
  var nav = (navigator.language || '').slice(0, 2);
  var lang = [q, saved, nav].filter(function (l) { return l && ok[l]; })[0] || 'ru';
  location.replace('./' + lang + '/' + location.hash);
})();
</script>
<meta http-equiv="refresh" content="0; url=./ru/">
</head>
<body style="font:16px/1.6 system-ui,sans-serif;padding:32px">
<p><a href="./ru/">Русский</a> · <a href="./uz/">O‘zbekcha</a> · <a href="./en/">English</a></p>
</body>
</html>
"""


def update_sitemap(entries):
    p = DIST / "sitemap.xml"
    s = p.read_text(encoding="utf-8")
    s = re.sub(r"\s*<url>\s*<loc>https://ostic\.uz/solutions/.*?</url>", "", s, flags=re.S)
    chunks = []
    for path, alts in entries:
        links = "".join(f'\n    <xhtml:link rel="alternate" hreflang="{l}" href="{SITE}{a}"/>' for l, a in alts.items())
        links += f'\n    <xhtml:link rel="alternate" hreflang="x-default" href="{SITE}{alts["ru"]}"/>'
        prio = "0.6" if path.endswith("/") else "0.8"
        chunks.append(f"  <url>\n    <loc>{SITE}{path}</loc>{links}\n    <lastmod>{LASTMOD}</lastmod>\n    <priority>{prio}</priority>\n  </url>")
    p.write_text(s.replace("</urlset>", "\n".join(chunks) + "\n</urlset>"), encoding="utf-8")


def update_llms():
    """The section sits before "## Catalogue pages": the brand and extra-page builders
    rewrite everything from their own heading down, and this keeps it out of their way."""
    p = DIST / "llms.txt"
    s = re.sub(r"## Solution pages\n.*?\n\n(?=## )", "", p.read_text(encoding="utf-8"), flags=re.S)
    lines = ["## Solution pages"]
    for P in PAGES:
        lines.append(f"- [{P['en']['h1']}]({SITE}/solutions/en/{P['slug']}.html) · [RU]({SITE}/solutions/ru/{P['slug']}.html) · [UZ]({SITE}/solutions/uz/{P['slug']}.html)")
    block = "\n".join(lines) + "\n\n"
    if "## Catalogue pages" not in s:
        sys.exit("llms.txt: no '## Catalogue pages' heading to insert before")
    p.write_text(s.replace("## Catalogue pages", block + "## Catalogue pages", 1), encoding="utf-8")


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    catalog = B.load_data()["catalog"]
    entries = []
    for lang in LANGS:
        for path, alts, html_text in [hub(lang)] + [landing(lang, P, catalog) for P in PAGES]:
            E.write(path, html_text)
            entries.append((path, alts))
    (DIST / "solutions" / "index.html").write_text(REDIRECT, encoding="utf-8", newline="\n")
    update_sitemap(entries)
    update_llms()
    print("pages:", len(entries))


if __name__ == "__main__":
    main()
