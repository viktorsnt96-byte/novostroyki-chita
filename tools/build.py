#!/usr/bin/env python3
"""Генератор статического сайта Виктора. Запуск: python3 tools/build.py ."""
import sys, os, html, re

OUT = sys.argv[1]
DOMAIN = "https://novostroyki-chita.ru"   # заменить после покупки домена
METRIKA_ID = "115156232"
PHONE_TXT = "+7 924 373-52-99"
PHONE_TEL = "tel:+79243735299"
CHECK = "22.12.2026"
DIR_NAME = "Стукова Оксана Яковлевна"
DIR_PHONE_TXT = "+7 914 491-65-40"
DIR_PHONE_TEL = "tel:+79144916540"
DMITRY_PHONE_TXT = "+7 924 387-58-42"
DMITRY_PHONE_TEL = "tel:+79243875842"
GIS = "https://go.2gis.com/75IxS"
YMAPS = "https://yandex.ru/maps/org/215051394780"
ADDR = "Чита, ул. Бутина, 8А, офис 805"
VK = "https://vk.com/nadezhny_vybor_chita"
AVITO = "https://www.avito.ru/user/cb010ef18bc68a65067e3b23fd7bda2c/profile"
ORG = "ООО «Надёжный выбор», ИНН 7536174851, КПП 753601001, ОГРН 1197536001244"

# Источник цен: сайт застройщика (src="dev") или Циан (src="cian"), checked = дата проверки.
# rows: цены по типам квартир для страницы ЖК (тип, цена от, площадь).
ZHK = [
    dict(slug="kenon-riviera-park", name="Кенон Ривьера Парк", dev="ТрансСтройДевелопмент",
         addr="просп. Маршала Жукова", district="Черновский район", term="2026–2028",
         price="студии от 4,77 млн ₽ (от 22,7 м²)", src="dev", srcurl="kenon-park.ru", checked="24.12.2026",
         rows=[("Студии", "от 4,77 млн ₽", "от 22,7 м²"),
               ("1-комнатные", "от 6,99 млн ₽", "от 35,3 м²"),
               ("2-комнатные", "от 7,53 млн ₽", "от 37,85 м²"),
               ("3-комнатные", "от 8,59 млн ₽", "от 54,7 м²"),
               ("4-комнатные", "от 13,37 млн ₽", "81–92 м²")],
         views=[("fasad.jpg", "ЖК «Кенон Ривьера Парк», высотный дом, визуализация"),
                ("fasad-kirpich.jpg", "Кирпичный фасад ЖК «Кенон Ривьера Парк», визуализация"),
                ("terrasa.jpg", "Терраса в новом доме ЖК «Кенон Ривьера Парк», визуализация"),
                ("vhod.jpg", "Вход в дом и газон в ЖК «Кенон Ривьера Парк»")],
         flats=[("Студии", "от 22,7 м², в новом доме от 27 м² с балконом или лоджией 4,7 м²"),
                ("Компактная квартира с кухней-нишей", "31,9 м², потолки 3,9 м"),
                ("1-комнатные с гардеробной", "33,4 и 35,3 м², потолки 3,9 м"),
                ("Евро-2 (кухня-гостиная и спальня)", "38,2 м², лоджия 2,4 м², потолки 3,9 м"),
                ("Евро-3 (кухня-гостиная и 2 спальни)", "60,9 м² с лоджией и потолками 3,9 м; 64,9 м² с балконом"),
                ("3-комнатная с отдельной кухней", "83,7 м²: 2 спальни, гостиная, 2 санузла, 2 лоджии, окна на обе стороны дома, часть смотрит на озеро Кенон")],
         facts=["Сроки у домов разные: дом на просп. Маршала Жукова, 6 сдаётся в июне 2027 года, а новый дом на просп. Маршала Жукова, 8а в марте 2028 года.",
                "Студия 22,7 м² за 4,77 млн ₽ осталась одна, в доме со сдачей в июне 2027 года. В новом доме студии стоят от 5,57 млн ₽ за 27,15 м².",
                "В готовом доме на просп. Маршала Жукова, 7 есть 3-комнатная квартира 54,7 м² за 8,59 млн ₽.",
                "В отдельных квартирах потолки 3,9 м: высоту можно использовать под второй ярус.",
                "В новом доме есть квартиры с собственными террасами.",
                "Закрытый двор без посторонних машин, детская площадка, качели и скалодром. В местах общего пользования круглосуточное видеонаблюдение.",
                "Можно купить кладовую от 2,6 до 9 м².",
                "В рекламе ЖК заявлена рассрочка на первый взнос. Действует ли она сейчас и на каких условиях, уточним у застройщика."],
         photos=[("plan-studiya-27-25.jpg", "Студия 27,25 м² в ЖК «Кенон Ривьера Парк», планировка"),
                 ("plan-31-9.jpg", "Квартира с кухней-нишей 31,9 м² в ЖК «Кенон Ривьера Парк», планировка"),
                 ("plan-1k-33-4.jpg", "1-комнатная 33,4 м² в ЖК «Кенон Ривьера Парк», планировка"),
                 ("plan-1k-35-3.jpg", "1-комнатная 35,3 м² в ЖК «Кенон Ривьера Парк», планировка"),
                 ("plan-evro-3-64-9.jpg", "Евро-3 64,9 м² в ЖК «Кенон Ривьера Парк», планировка"),
                 ("plan-3k-83-7.jpg", "3-комнатная 83,7 м² в ЖК «Кенон Ривьера Парк», планировка")],
         note="ЖК в Черновском районе, дома сдаются с 2026 по 2028 год. Подскажем, какие дома сдаются раньше, где остались нужные планировки и сколько стоит конкретная квартира."),
    dict(slug="serebryany-bor", name="Серебряный бор", dev="СЗ ДСК",
         addr="ул. Богдана Хмельницкого", district="Ингодинский район", term="дома с 4 кв. 2025 по 4 кв. 2027",
         price="1-комнатные от 5,26 млн ₽ (27,1 м²)", src="dev", srcurl="borserebro.ru", checked=CHECK,
         rows=[("1-комнатные", "от 5,26 млн ₽", "27,1 м²"),
               ("2-комнатные", "от 7,6 млн ₽", "42,75–60,04 м²"),
               ("3-комнатные", "от 10,7 млн ₽", "67,09–77,04 м²"),
               ("4-комнатная", "16,2 млн ₽", "92,97 м²"),
               ("Двухуровневые", "от 21,93 млн ₽", "125,34–177,97 м²")],
         note="Здесь один из самых низких порогов входа среди ЖК, с которыми мы работаем: 1-комнатные квартиры по 27 м². Подходит, если нужна первая квартира или квартира для сдачи. Есть варианты с базовой отделкой и с готовым ремонтом."),
    dict(slug="sensaciya", name="Сенсация", dev="ГК Основа",
         addr="4-й Амурский пер.", district="Центральный район", term="3–4 кв. 2027",
         price="1-комнатные от 6,91 млн ₽ (от 28,65 м²)", src="dev", srcurl="zk-sensation.ru", checked=CHECK,
         rows=[("1-комнатные", "от 6,91 млн ₽", "28,65–44,53 м²"),
               ("Евро-2 (кухня-гостиная и спальня)", "от 8,75 млн ₽", "42,56–58,71 м²"),
               ("2-комнатные", "от 10,85 млн ₽", "57,77–58,83 м²"),
               ("Евро-3", "от 12,35 млн ₽", "63,72–65,97 м²")],
         views=[("s-vysoty.jpg", "ЖК «Сенсация» у реки, визуализация"),
                ("naberezhnaya.jpg", "ЖК «Сенсация», вид с набережной, визуализация"),
                ("dvor.jpg", "Двор ЖК «Сенсация», визуализация"),
                ("stroyka-iyun-2026-1.jpg", "Стройка ЖК «Сенсация», июнь 2026 года"),
                ("stroyka-iyun-2026-2.jpg", "Монолитные работы в ЖК «Сенсация», июнь 2026 года")],
         facts=["Дома строят на набережной реки Читинки. Всего в проекте 6 корпусов, в первой очереди 3 корпуса по 15 этажей.",
                "Монолит первого корпуса закончили 18 ноября 2026 года.",
                "Потолки до 3,5 м, в подъездах от 2 до 3 лифтов, дизайнерские лобби.",
                "Кладовые на минус первом этаже, на первых этажах магазины и сервисы, рядом с домами парковка.",
                "В первой очереди запланирована встроенно-пристроенная поликлиника, во второй спортивный зал. Школа во дворе.",
                "Пешком 5 минут до парка «Победы» и до конечной остановки маршрута №47. На машине 8 минут до ТЦ «Макси» и 15 минут до центра.",
                "На часть квартир застройщик даёт скидку 6–8%. Например, 1-комнатная 37,27 м² стоит 7,61 млн ₽ вместо 8,27 млн ₽ (на 22.12.2026)."],
         photos=[("1k-28-65.jpg", "1-комнатная 28,65 м² в ЖК «Сенсация», планировка"),
                 ("1k-37-27.jpg", "1-комнатная 37,27 м² в ЖК «Сенсация», планировка"),
                 ("e2-44-85.jpg", "Евро-2 44,85 м² в ЖК «Сенсация», планировка"),
                 ("2k-58-75.jpg", "2-комнатная 58,75 м² в ЖК «Сенсация», планировка"),
                 ("e3-63-72.jpg", "Евро-3 63,72 м² в ЖК «Сенсация», планировка")],
         note="ЖК у реки в Центральном районе, первые корпуса сдаются в 2027 году. Подскажем, на какие квартиры сейчас действует скидка, и посчитаем платёж по семейной и дальневосточной ипотеке."),
    dict(slug="romanovsky", name="Романовский", dev="Энергожилстрой",
         addr="Романовский мкр", district="Железнодорожный район", term="4 кв. 2027 – 4 кв. 2028",
         price="студии от 5,48 млн ₽ (от 31,3 м²)", src="dev", srcurl="skejs.ru", checked=CHECK,
         rows=[("Студии", "от 5,48 млн ₽", "31,3–34,2 м²"),
               ("1-комнатные", "от 5,59 млн ₽", "32–49,2 м²"),
               ("2-комнатные", "от 8,34 млн ₽", "48,2–69,1 м²"),
               ("3-комнатные", "от 11,45 млн ₽", "73,2–85,9 м²")],
         views=[("dvor-dom-32.jpg", "Двор дома №32 в микрорайоне Романовский, дом построен"),
                ("dom-24-vid.jpg", "Дом №24 вдоль Романовского тракта, визуализация"),
                ("dom-36-genplan.jpg", "Дом №36 на плане микрорайона Романовский, отмечен красным")],
         facts=["Сроки по домам: №25 сдаётся в 4 квартале 2027 года, №35 в 1 квартале 2028 года, №24 в 3 квартале 2028 года, №36 в 4 квартале 2028 года.",
                "В доме №32 на сайте застройщика осталась одна квартира: 85,9 м² за 13,74 млн ₽.",
                "Новая школа на 1100 мест строится в двух минутах ходьбы от дома №36, открытие обещают в сентябре 2027 года.",
                "От офиса продаж у дома №30 до троллейбусного депо ходит бесплатный автобус: каждый час с понедельника по субботу, с 7:00 до 19:00.",
                "Дворы без машин, 3 км велодорожек и городской парк."],
         photos=[("dom-24.jpg", "Дом №24 в микрорайоне Романовский, старт продаж"),
                 ("dom-35-2e-41-1.jpg", "Дом №35, евро-2 41,1 м², планировка"),
                 ("dom-35-3e-66.jpg", "Дом №35, евро-3 66 м², планировка")],
         promo=["<b>Дом №36: продажи открыты.</b> Сейчас в продаже 79 квартир: 1-комнатные от 5,62 млн ₽, 2-комнатные от 8,6 млн ₽, 3-комнатные от 11,45 млн ₽. Есть компактные квартиры с кухней-гостиной и двумя спальнями от 49,4 м². Окна увеличенные.",
                "<b>Дом №24:</b> студии 31,3 м² от 5,48 млн ₽, 1-комнатные от 5,59 млн ₽, 2-комнатные 48,2 м² от 8,34 млн ₽, 3-комнатные 73,2 м² от 11,86 млн ₽. Две секции по 9 этажей, между ними стилобат с коммерческими помещениями (магазин, аптека, кофейня). Первая линия вдоль Романовского тракта, окна на восток и запад.",
                "<b>Дом №35:</b> студии от 5,95 млн ₽, 1-комнатные от 6,18 млн ₽, 2-комнатные от 11,09 млн ₽. Евро-2 от 41,1 до 46,7 м² и евро-3 от 65,7 до 67,9 м². Новая школа в двух минутах ходьбы. Это аналог дома №32, квартиры в котором почти все продали ещё до сдачи."],
         note="Микрорайон строится очередями, поэтому сроки у домов разные. Подберём дом под ваш срок переезда и сравним цены в домах №24, №35 и №36."),
    dict(slug="panamasiti", name="Панамасити", dev="СЗ Энергожилстрой",
         addr="мкр. Северный, 69 (ул. Шилова)", district="Центральный район", term="1 кв. 2028",
         price="1-комнатные от 8,46 млн ₽ (от 37,6 м²)", src="dev", srcurl="skejs.ru", checked=CHECK,
         rows=[("1-комнатные", "от 8,46 млн ₽", "37,6–49 м²"),
               ("2-комнатные", "от 12,57 млн ₽", "64,8–76,4 м²"),
               ("3-комнатные", "18,22 млн ₽", "96,3 м²")],
         views=[("vid.jpg", "ЖК «Панамасити» зимним вечером, визуализация"),
                ("lobbi.jpg", "Лобби в ЖК «Панамасити», визуализация")],
         photos=[("2e-49-1.jpg", "Евро-2 49,1 м² в ЖК «Панамасити», планировка"),
                 ("2k-49-9.jpg", "2-комнатная 49,9 м² в ЖК «Панамасити», планировка"),
                 ("3e-64-8.jpg", "Евро-3 64,8 м² в ЖК «Панамасити», планировка"),
                 ("3e-65-5.jpg", "Евро-3 65,5 м² в ЖК «Панамасити», планировка"),
                 ("3e-67-5.jpg", "Евро-3 67,5 м² в ЖК «Панамасити», планировка"),
                 ("3e-76-4.jpg", "Евро-3 76,4 м² в ЖК «Панамасити», планировка")],
         promo=["<b>Новогодняя акция до 30 декабря 2026 года.</b> Скидка 3% на квартиры.",
                "На квартиры 49, 64,8, 65,5 и 67,5 м² дополнительно сертификат на 50 000 ₽ на покупку кладовой в своей секции.",
                "На семейные квартиры 76 м² кладовая в комплекте, без доплаты.",
                "Скидка действует до 30 декабря 2026 года. Позвоните, проверим, свободна ли нужная квартира."],
         note="Дом уровня «ПРО» в мкр. Северном: закрытая территория, двор без машин, подземный паркинг, кладовые на цокольном этаже, коммерция на первых этажах, тёплые колясочные, 7–8 квартир на этаже. Квартиры от 37 до 96,2 м², студий нет, только полноценные планировки. Можем вместе съездить на экскурсию на стройплощадку: застройщик проводит их по вторникам и четвергам."),
    dict(slug="solnechny-gorod", name="Солнечный город", dev="Экодевелопер Природа",
         addr="Каштакский мкр", district="Центральный район, Каштак", term="первая очередь 4 кв. 2026, ключи до 30 июня 2027 года; вторая очередь 2 кв. 2029", years={2026, 2027, 2029},
         price="студии от 5,21 млн ₽ (от 22,5 м²)", src="dev", srcurl="sg.priroda.dev", checked="22.12.2026",
         rows=[("Студии", "от 5,21 млн ₽", "22,5–40,5 м²"),
               ("Евро-2 (кухня-гостиная и спальня)", "от 7,29 млн ₽", "38,3–50,8 м²"),
               ("Евро-3 (кухня-гостиная и 2 спальни)", "от 8,31 млн ₽", "46,4–85,3 м²"),
               ("4-комнатные", "от 13,83 млн ₽", "72,8–126,3 м²")],
         facts=["Вторая очередь, сдача во 2 квартале 2029 года: 230 свободных квартир, от студий до 4-комнатных. Минимальные цены ниже относятся к ней.",
                "Первая очередь, ключи до 30 июня 2027 года: 27 свободных квартир. 2-комнатные 63,5 м² от 14,26 млн ₽, евро-3 65,7 м² за 12,89 млн ₽, 4-комнатные от 14,57 млн ₽.",
                "Квартиры продают с предчистовой отделкой.",
                "На первом этаже второй очереди есть квартиры с террасами, например студия 38,5 м² за 8,15 млн ₽.",
                "Тёплый паркинг: на лифте из дома, видеонаблюдение, место 13,25 м² от 2,3 млн ₽. Паркинг и кладовую можно купить, даже если вы живёте в другом доме.",
                "Закрытый двор. На территории комплекса школа на 800 мест и детский сад с яслями."],
         views=[("vid-1.jpg", "ЖК «Солнечный город»: новая очередь, вид с дороги, визуализация застройщика"),
                ("vid-2.jpg", "ЖК «Солнечный город»: зелёная секция, визуализация застройщика"),
                ("vid-3.jpg", "ЖК «Солнечный город»: бульвар перед домами, визуализация застройщика"),
                ("vid-4.jpg", "ЖК «Солнечный город»: прогулочная дорожка у дома, визуализация застройщика")],
         photos=[("studiya-22-5.jpg", "Студия 22,5 м² в ЖК «Солнечный город», планировка"),
                 ("studiya-terrasa-38-5.jpg", "Студия 38,5 м² с террасой в ЖК «Солнечный город», планировка"),
                 ("evro-2-38-3.jpg", "Евро-2 38,3 м² в ЖК «Солнечный город», планировка"),
                 ("evro-2-42.jpg", "Евро-2 42 м² в ЖК «Солнечный город», планировка"),
                 ("evro-2-50-8.jpg", "Евро-2 50,8 м² в ЖК «Солнечный город», планировка"),
                 ("3k-55-4.jpg", "3-комнатная квартира 55,4 м² в ЖК «Солнечный город», планировка"),
                 ("4k-72-8.jpg", "4-комнатная квартира 72,8 м² в ЖК «Солнечный город», планировка"),
                 ("4k-76-7-pervaya-ochered.jpg", "4-комнатная квартира 76,7 м² в первой очереди ЖК «Солнечный город», планировка")],
         note="Если переехать нужно скоро, смотрите первую очередь. Если важнее цена и выбор, смотрите вторую: она дешевле, но ждать до 2029 года. Подберём очередь под ваш срок переезда и бюджет."),
    dict(slug="horoshiy", name="Хороший", dev="Атолл",
         addr="ул. Магистральная", district="Железнодорожный район", term="2026–2027",
         price="1-комнатные от 6,78 млн ₽ (от 33,1 м²)", src="cian", checked="17.12.2026", rows=[],
         note="Микрорайон строится очередями, часть домов уже сдана. Можно выбрать квартиру в готовом доме или в строящемся, если нужна цена ниже. Подскажем, в каких домах остались нужные планировки."),
    dict(slug="bagulnik", name="Багульник", dev="СЗ Радченко",
         addr="ул. Кайдаловская", district="Центральный район", term="4 кв. 2026",
         price="1-комнатные от 9,72 млн ₽ (от 51,2 м²)", src="cian", checked="17.12.2026", rows=[],
         note="Центральный район, просторные квартиры: даже 1-комнатные здесь от 51 м². Сдача в конце 2026 года, поэтому подходит тем, кто хочет переехать скоро."),
    dict(slug="tayozhny", name="Таёжный", dev="Экодевелопер Природа",
         addr="ул. Кочеткова, 76", district="Центральный район", term="первая очередь 3 кв. 2026 (по сайту застройщика)",
         price=None, src="dev", srcurl="t.priroda.dev", checked=CHECK, rows=[],
         soldout="На сайте застройщика сейчас нет свободных квартир",
         note="На сайте застройщика свободных квартир сейчас нет. Позвоните: узнаем у застройщика, появятся ли квартиры, и подберу похожий вариант рядом с лесом, например в «Солнечном городе» того же застройщика."),
    dict(slug="dom-na-zabvo", name="Дом на ЗабВО", dev="Экодевелопер Природа (СЗ «ЗАБВО»)",
         addr="ул. Токмакова, 30", district="Центральный район", term="дом сдан (по сайту застройщика)",
         price="2-комнатная 17,34 млн ₽ (86,9 м²)", src="dev", srcurl="zabvo.priroda.dev", checked="22.12.2026",
         rows=[("2-комнатная", "17,34 млн ₽", "86,9 м²"),
               ("3-комнатная двухуровневая", "32,53 млн ₽", "154,3 м²")],
         facts=["Дом бизнес-класса рядом с сосновым лесом, 5 минут до парка СибВО.",
                "Свободны 2 квартиры: 2-комнатная с лоджией на 1 этаже и двухуровневая на 9 этаже.",
                "Предчистовая отделка: стяжка с шумо- и гидроизоляцией, разводка отопления, ровные стены.",
                "Тёплый паркинг: на лифте из дома, видеонаблюдение, место 13,25 м² от 3,3 млн ₽. Место можно купить, даже если вы живёте в другом доме."],
         photos=[("dvuhurovnevaya-154-3.jpg", "Двухуровневая квартира 154,3 м² в «Доме на ЗабВО», планировка")],
         note="Большие квартиры в центре для тех, кто не хочет ждать стройку. Свободных квартир осталось две, поэтому наличие лучше уточнить по телефону перед просмотром."),
]

exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "dev_data.py"), encoding="utf-8").read())

MAIN = [z for z in ZHK if not z.get("other")]

def e(s): return html.escape(s, quote=True)

# ЖК с настоящим видом: фото на первом экране img/hero/<slug>.jpg и превью ссылки img/og/<slug>.jpg
ZHK_VIEW = {"solnechny-gorod", "serebryany-bor", "kenon-riviera-park", "panamasiti", "romanovsky", "sensaciya"}

def hero_photo(name, alt, ai=False):
    note = "ИИ" if ai else "Визуализация застройщика"
    return f'<div class="hero-img"><img src="/img/hero/{name}.jpg" alt="{e(alt)}" fetchpriority="high"><span>{note}</span></div>'

CSS = """
:root{--blue:#05415E;--red:#983231;--red2:#c2423f;--ink:#02141d;--text:#e6eef3;--muted:#a3b9c7;--link:#8fd3f2;--glass:rgba(255,255,255,.06);--glass2:rgba(255,255,255,.1);--line:rgba(255,255,255,.12)}
*{box-sizing:border-box}html{-webkit-text-size-adjust:100%;background:var(--ink);scroll-behavior:smooth}
body{margin:0;font:17px/1.6 "Segoe UI",-apple-system,Roboto,Arial,sans-serif;color:var(--text);background:transparent;padding-bottom:84px;position:relative;min-height:100vh}
body::before{content:"";position:fixed;inset:0;z-index:-2;background:radial-gradient(900px 600px at 85% -10%,rgba(152,50,49,.45),transparent 60%),radial-gradient(800px 700px at -10% 30%,rgba(5,65,94,.9),transparent 65%),radial-gradient(700px 500px at 110% 85%,rgba(5,65,94,.7),transparent 60%),linear-gradient(180deg,#04273a 0%,#021722 55%,#02121b 100%)}
a{color:var(--link);text-underline-offset:3px;text-decoration-color:rgba(143,211,242,.45)}a:hover{color:#fff}
img{max-width:100%;height:auto;display:block}
.wrap{max-width:1760px;margin:0 auto;padding:0 clamp(16px,3.5vw,64px)}
header.top{position:sticky;top:0;z-index:20;background:rgba(2,20,29,.55);-webkit-backdrop-filter:blur(14px) saturate(140%);backdrop-filter:blur(14px) saturate(140%);border-bottom:1px solid var(--line)}
header.top .wrap{display:flex;align-items:center;justify-content:space-between;gap:12px;padding-top:10px;padding-bottom:10px}
header.top img{width:140px}
.phone-top{font-weight:800;text-decoration:none;white-space:nowrap;color:#fff;padding:8px 14px;border-radius:999px;background:var(--glass2);border:1px solid var(--line);font-size:16px}
.phone-top:hover{background:var(--red)}
h1,h2,h3{line-height:1.2;overflow-wrap:break-word;font-weight:800;margin:0 0 .5em;color:#fff;letter-spacing:-.01em}
h1{font-size:30px;text-shadow:0 2px 24px rgba(0,0,0,.45)}
h2{font-size:26px;margin-top:2em;display:flex;align-items:center;gap:12px}
h2::before{content:"";flex:0 0 6px;height:26px;border-radius:3px;background:linear-gradient(180deg,var(--red2),var(--red))}
h3{font-size:19px}
main.wrap>p,main.wrap>ul,main.wrap>ol{max-width:860px}
.hero{padding:22px 0 8px}
.hero-grid{display:grid;gap:20px;background:linear-gradient(135deg,rgba(255,255,255,.1),rgba(255,255,255,.03));border:1px solid var(--line);border-radius:24px;padding:24px 20px;-webkit-backdrop-filter:blur(16px);backdrop-filter:blur(8px);box-shadow:0 30px 60px -20px rgba(0,0,0,.6)}
.hero>h1,.hero>.lead,.hero>.btn,.hero>.btn-line,.hero>.hours,.hero>.card{position:relative}
.hero .lead{font-size:17px;color:#d3e1ea;margin:0 0 18px}
.hero .meta li{padding:4px 0}
.has-photo{position:relative;overflow:hidden;background:#05263a!important;padding-top:0!important}
.has-photo>*{position:relative}
.has-photo .hero-img{margin:0 -20px 20px;height:220px}
.hero-img img{width:100%;height:100%;object-fit:cover;object-position:75% 50%}
.hero-img span{position:absolute;right:10px;bottom:8px;font-size:12px;line-height:1.3;color:#fff;background:rgba(3,38,57,.7);padding:3px 8px;border-radius:6px}
@media(min-width:800px){.hero-grid.has-photo{display:block;padding:44px 44px 36px!important}.hero.solo.has-photo{padding-top:44px!important}
.has-photo .hero-img{position:absolute;inset:0 0 0 auto;width:66%;height:auto;margin:0}
.has-photo .hero-img::after{content:"";position:absolute;inset:0;background:linear-gradient(90deg,#05263a 0,rgba(5,38,58,.82) 22%,rgba(5,38,58,0) 58%)}
.hero-img span{z-index:1}.hero-grid .hero-img img{object-position:97% 50%}
.has-photo .hero-txt,.hero.solo.has-photo>:not(.hero-img){max-width:540px}}
.hero-photo{max-width:260px;justify-self:center;filter:drop-shadow(0 8px 30px rgba(0,0,0,.5))}
.btn{display:inline-block;background:linear-gradient(135deg,var(--red2),var(--red));color:#fff;font-weight:800;text-decoration:none;padding:15px 24px;border-radius:14px;font-size:18px;box-shadow:0 10px 30px -8px rgba(194,66,63,.7),inset 0 1px 0 rgba(255,255,255,.25);transition:transform .15s,box-shadow .15s}
.btn:hover{color:#fff;transform:translateY(-2px);box-shadow:0 14px 36px -8px rgba(194,66,63,.9),inset 0 1px 0 rgba(255,255,255,.25)}
.btn-line{display:block;margin-top:10px;font-size:24px;font-weight:800;text-decoration:none;color:#fff}
.hours{color:var(--muted);font-size:15px}
.cards{display:grid;gap:16px;grid-template-columns:1fr}
.ofis-gal{display:grid;gap:10px;grid-template-columns:repeat(2,1fr);margin:12px 0}.ofis-gal figure{margin:0}.ofis-gal img{width:100%;height:220px;object-fit:cover;border-radius:10px;display:block}.ofis-gal figcaption{font-size:13px;opacity:.7;margin-top:4px}
@media(min-width:800px){.ofis-gal{grid-template-columns:repeat(3,1fr)}}
.card,details,.tw,main.wrap>ol.steps{background:var(--glass);border:1px solid var(--line);border-radius:18px;-webkit-backdrop-filter:blur(12px);backdrop-filter:blur(12px);box-shadow:0 20px 40px -24px rgba(0,0,0,.7)}
.card{padding:18px;transition:transform .2s,border-color .2s,background .2s}
.card:hover{transform:translateY(-3px);border-color:rgba(194,66,63,.55);background:var(--glass2)}
.card.zhk{position:relative;display:flex;padding:0;overflow:hidden}
.zhk .pic{position:relative;flex:0 0 40%;overflow:hidden;background:var(--blue)}
.zhk .pic img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;transition:transform .4s}
.card.zhk:hover .pic img{transform:scale(1.04)}
.zhk .nopic{background:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 240 160' fill='none' stroke='%238fd3f2' stroke-opacity='.5' stroke-width='1.5'%3E%3Cpath d='M20 140h200M50 140V70h45v70M95 140V38h50v102M145 140V84h45v56M60 84h8m9 0h8M60 100h8m9 0h8M60 116h8m9 0h8M106 54h10m8 0h10M106 72h10m8 0h10M106 90h10m8 0h10M106 108h10m8 0h10M155 98h8m9 0h8M155 114h8m9 0h8M114 140v-14h12v14'/%3E%3C/svg%3E") center 65%/min(80%,260px) no-repeat,linear-gradient(160deg,#0a5a80,#05314a)}
.zhk .srok{position:absolute;left:6px;top:6px;white-space:nowrap;padding:3px 8px;border-radius:999px;background:#fff;color:var(--blue);font-size:11px;font-weight:700;line-height:1.4;box-shadow:0 2px 8px rgba(0,0,0,.35)}
.zhk .txt{flex:1;min-width:0;display:flex;flex-direction:column;padding:14px}
.zhk .txt h3{font-size:17px;margin-bottom:6px}
.zhk .meta{font-size:14px;line-height:1.4;color:var(--muted)}
.card.zhk .meta li+li{border-top:0}
.zhk .cena{margin:auto 0 0;padding-top:10px}
.zhk .cena b{display:block;font-size:21px;line-height:1.25;color:#fff}.zhk .cena span{font-size:14px;line-height:1.4;display:block}
@media(min-width:600px),(max-width:359px){.card.zhk{flex-direction:column}.zhk .pic{flex:none;aspect-ratio:3/2}.zhk .srok{left:12px;top:12px;font-size:13px;padding:5px 11px}.zhk .txt{padding:16px 18px 18px}.zhk .txt h3{font-size:19px}.zhk .cena b{font-size:23px}}
@media(min-width:600px) and (max-width:759px){.zhk-list{grid-template-columns:1fr 1fr}}
.card.zhk h3 a::after{content:"";position:absolute;inset:0;border-radius:18px}
.card.zhk:hover h3 a{color:var(--link)}.card.zhk h3 a:focus-visible{outline:0}
.card.zhk:focus-within{border-color:var(--link)}
.card.zhk .more{padding-top:8px;color:var(--link);font-weight:700;font-size:15px}
.card.zhk .more::after{content:" →"}
.card h3 a{text-decoration:none;color:#fff}.card h3 a:hover{color:var(--link)}
.card p{color:#cddbe4}
.meta{margin:0;padding:0;list-style:none;font-size:15px;color:#cddbe4}
.meta li{padding:3px 0}
.card .meta li+li{border-top:1px solid rgba(255,255,255,.06)}
.small{font-size:13px;color:var(--muted)}
.crumbs{margin:14px 0 0}
.gallery{display:grid;grid-template-columns:repeat(2,1fr);gap:12px}
@media(min-width:760px){.gallery{grid-template-columns:repeat(4,1fr)}}
.ph{margin:0}.ph img{width:100%;height:auto;border-radius:12px}
.promo{border-color:rgba(220,70,70,.55)}
.ph figcaption{font-size:13px;margin-top:6px;opacity:.85}
.menu{display:none}
.menu a{display:block;color:#fff;text-decoration:none;font-weight:600;font-size:15px;line-height:1.3;text-align:center;padding:9px 16px;border-radius:10px;background:var(--glass2);border:1px solid rgba(255,255,255,.18);transition:background .15s,border-color .15s}
.menu a:hover,.menu a:focus-visible{background:var(--red);border-color:var(--red2);color:#fff}
.menu.menu-m{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;padding-top:12px}.menu-m a{padding:10px 6px}
.navig{margin-top:44px;padding:24px 18px;border-radius:24px;background:linear-gradient(135deg,rgba(5,65,94,.85),rgba(5,65,94,.4));border:1px solid rgba(143,211,242,.35)}
.navig h2{margin-top:0}
.nav-main{display:grid;gap:12px}
.nav-main a{display:block;padding:16px 18px;border-radius:14px;background:linear-gradient(135deg,var(--red2),var(--red));color:#fff;text-decoration:none;transition:transform .15s}
.nav-main a:hover{transform:translateY(-2px)}
.nav-main b{display:block;font-size:19px;line-height:1.25}.nav-main span{display:block;margin-top:4px;font-size:15px;line-height:1.4;color:#fff}
.nav-groups{display:grid;gap:20px 32px;margin-top:24px}
.nav-groups h3{font-size:16px;margin:0 0 10px}
.chips{display:flex;flex-wrap:wrap;gap:8px;margin:0}
.chips a{padding:8px 14px;border-radius:10px;background:var(--glass2);border:1px solid rgba(255,255,255,.2);color:#fff;text-decoration:none;font-size:15px;line-height:1.35}
.chips a:hover,.chips a:focus-visible{background:#fff;color:var(--blue)}
@media(min-width:760px){.navig{padding:32px}.nav-main,.nav-groups{grid-template-columns:1fr 1fr}}
@media(min-width:1200px){.nav-main{grid-template-columns:repeat(4,1fr)}.nav-groups{grid-template-columns:repeat(3,1fr)}}
#map{height:400px;border-radius:18px;border:1px solid var(--line);background:#dfe6ea;z-index:0;overflow:hidden}
@media(min-width:1000px){#map{height:620px}}
#map.mini{height:360px}@media(min-width:1000px){#map.mini{height:440px}}
.calc{display:grid;grid-template-columns:minmax(0,1fr);gap:12px;max-width:640px}.calc select,.calc input{width:100%;min-width:0;box-sizing:border-box}.calc label{display:grid;gap:4px;font-size:15px;color:var(--muted)}.calc select{font:inherit;font-size:15px;color:var(--text);background:#0b2a3a;border:1px solid var(--line);border-radius:10px;padding:10px 12px}.calc .c-big span{display:flex;gap:8px;align-items:center;color:var(--text)}.calc input{font:inherit;color:var(--text);background:rgba(255,255,255,.08);border:1px solid var(--line);border-radius:10px;padding:10px 12px}.calc-out{font-size:20px;margin:4px 0}.calc-out b{color:#fff}
@media(hover:hover){.touch{display:none}}
#map .pin{width:0!important;height:0!important}
#map .pin a{position:absolute;display:block;white-space:nowrap;text-decoration:none;font:700 13px/1.25 "Segoe UI",Roboto,Arial,sans-serif;color:#fff;background:var(--blue);border:2px solid #fff;border-radius:10px;padding:5px 9px;box-shadow:0 3px 10px rgba(0,0,0,.4)}
#map .pin small{display:block;font-weight:400;font-size:11px}
#map .pin a:hover,#map .pin a:focus-visible{background:#0a6a98;color:#fff}
#map .pin::before{content:"";position:absolute;left:-7px;top:-7px;width:14px;height:14px;box-sizing:border-box;border-radius:50%;background:var(--blue);border:3px solid #fff;box-shadow:0 1px 5px rgba(0,0,0,.5)}
#map .pin.r a{left:12px;top:0;transform:translateY(-50%)}#map .pin.l a{right:12px;top:0;transform:translateY(-50%)}
#map .pin.t a{left:0;bottom:12px;transform:translateX(-50%)}#map .pin.b a{left:0;top:12px;transform:translateX(-50%)}
#map .pin.nash a{background:var(--red2);font-size:16px;padding:9px 14px;border-width:3px;border-radius:12px;box-shadow:0 6px 20px rgba(152,50,49,.7)}
#map .pin.nash a:hover{background:var(--red)}#map .pin.nash small{font-size:12px}
#map .pin.nash::before{width:24px;height:24px;left:-12px;top:-12px;background:var(--red2);border-width:4px}
#map .pin.nash.b a{top:18px}#map .pin.nash.bl a{top:18px;right:-14px}
#map .leaflet-tile{width:256.5px!important;height:256.5px!important;mix-blend-mode:normal}#map .pin.nash.t a{bottom:18px}#map .pin.nash.r a{left:18px}#map .pin.nash.l a{right:18px}
@media(max-width:599px){#map .pin a{font-size:12px;padding:1px 6px;border-width:1px;border-radius:7px}#map .pin:not(.nash) small{display:none}#map .pin.nash a{font-size:14px;padding:4px 9px}}
[id]{scroll-margin-top:96px}
.faq,.blks{display:grid;grid-template-columns:minmax(0,1fr)}
.person{display:grid;grid-template-columns:104px 1fr;column-gap:16px;grid-template-rows:auto 1fr auto;align-items:start}
.person img{grid-row:1/4;width:100%;height:132px;object-fit:cover;object-position:top;border-radius:14px;background:#fff;box-shadow:0 12px 30px -10px rgba(0,0,0,.6);border:1px solid var(--line)}
.person p{margin:0 0 14px;font-size:16px;line-height:1.5}
.person .btn{justify-self:start;padding:12px 16px;font-size:17px;white-space:nowrap}
@media(max-width:379px){h1{font-size:26px}.person{grid-template-columns:72px 1fr;column-gap:12px}.person img{height:92px}.person .btn{padding:11px 12px;font-size:15px}}
.tw{overflow-x:auto;padding:0}
table.t{width:100%;min-width:620px;border-collapse:collapse;font-size:15px}
table.t td[rowspan]{border-right:1px solid var(--line)}
table.t th,table.t td{border-bottom:1px solid var(--line);padding:10px 12px;text-align:left;vertical-align:top}
table.t th{background:rgba(5,65,94,.55);color:#fff}
table.t tr:hover td{background:rgba(255,255,255,.04)}
table.t tr:last-child td{border-bottom:0}
main.wrap>ol.steps{padding:16px 20px 16px 44px}
ol.steps li{margin:8px 0}ol.steps li::marker{color:var(--red2);font-weight:800}
details{border-radius:14px;padding:14px 18px;margin:10px 0}
details[open]{background:var(--glass2)}
summary{font-weight:700;cursor:pointer;color:#fff;list-style:none;display:flex;justify-content:space-between;gap:12px}summary::-webkit-details-marker{display:none}
summary::after{content:"+";flex:0 0 26px;height:26px;border-radius:50%;background:rgba(194,66,63,.85);color:#fff;display:grid;place-items:center;font-weight:700;line-height:1;transition:transform .2s}
details[open] summary::after{transform:rotate(45deg)}
details p{color:#cddbe4;margin-bottom:0}
footer{margin-top:56px;background:rgba(1,12,18,.7);-webkit-backdrop-filter:blur(12px);backdrop-filter:blur(12px);border-top:1px solid var(--line);color:#b9cad5;padding:28px 0;font-size:14px}
footer b{color:#fff}footer a{color:#fff}
.sticky{position:fixed;left:0;right:0;bottom:0;background:rgba(2,20,29,.6);-webkit-backdrop-filter:blur(14px);backdrop-filter:blur(14px);border-top:1px solid var(--line);padding:10px 14px;display:flex;justify-content:center;z-index:10}
.sticky .btn{width:100%;max-width:520px;text-align:center}
.cookie{position:fixed;left:10px;right:10px;bottom:80px;background:rgba(5,65,94,.75);-webkit-backdrop-filter:blur(14px);backdrop-filter:blur(14px);border:1px solid var(--line);color:#fff;padding:12px 14px;border-radius:14px;font-size:14px;display:none;z-index:11}
.cookie button{margin-left:8px;background:#fff;color:var(--blue);border:0;border-radius:8px;padding:6px 12px;font-weight:700;cursor:pointer}
.cookie a{color:#fff}
.hero.solo{margin-top:18px;padding:26px 22px;background:linear-gradient(135deg,rgba(255,255,255,.1),rgba(255,255,255,.03));border:1px solid var(--line);border-radius:24px;-webkit-backdrop-filter:blur(8px);backdrop-filter:blur(8px);box-shadow:0 30px 60px -20px rgba(0,0,0,.6)}
@media(min-width:760px){.hero.solo{padding:40px}}
::selection{background:var(--red);color:#fff}
@media(min-width:760px){
 .hero .lead{font-size:18px}
 body{padding-bottom:0}.sticky{display:none}.cookie{bottom:16px;max-width:560px}
 header.top img{width:160px}
 h1{font-size:44px}.hero{padding-top:40px}
 .hero-grid{grid-template-columns:1fr 280px;align-items:center;padding:40px 40px}
 .cards{grid-template-columns:1fr 1fr}
}
@media(min-width:1000px){.cards{grid-template-columns:1fr 1fr 1fr}.cards:has(>.card:nth-child(4):last-child){grid-template-columns:repeat(4,1fr)}}
@media(min-width:760px) and (max-width:1099px){.team{grid-template-columns:1fr}}
@media(min-width:1000px) and (max-width:1359px){.zhk-list>.card:last-child:nth-child(3n+1){grid-column:1/-1;flex-direction:row}.zhk-list>.card:last-child:nth-child(3n+1) .pic{flex:0 0 32%}}
@media(min-width:1000px){
 .menu{display:flex;gap:8px;margin:0 auto}.menu.menu-m{display:none}
 .faq{grid-template-columns:1fr 1fr;column-gap:16px;align-items:start}
 .blks{grid-template-columns:1fr 1fr;column-gap:20px}
 .blks>section{display:flex;flex-direction:column}.blks>section>.card{flex:1}
 .blks>section:last-child:nth-child(odd){grid-column:1/-1}
}
@media(min-width:1200px){
 h1{font-size:54px}h2{font-size:30px}
 main.wrap>p,main.wrap>ul,main.wrap>ol{max-width:1100px}
 .hero-grid.has-photo{padding:64px 64px 52px!important}
 .hero.solo.has-photo{padding:64px!important;min-height:460px}
 .has-photo .hero-txt,.hero.solo.has-photo>:not(.hero-img){max-width:640px}
 .person{grid-template-columns:130px 1fr;column-gap:18px}.person img{height:164px}
 .ofis-gal{grid-template-columns:repeat(6,1fr)}.ofis-gal img{height:300px}
 .gallery{grid-template-columns:repeat(auto-fit,minmax(250px,1fr))}.gallery .ph{max-width:420px}
 main.wrap>ol.steps{max-width:none;padding:0;background:none;border:0;box-shadow:none;-webkit-backdrop-filter:none;backdrop-filter:none;display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:16px;list-style:none;counter-reset:s}
 ol.steps li{margin:0;padding:18px;background:var(--glass);border:1px solid var(--line);border-radius:18px;counter-increment:s}
 ol.steps li::before{content:counter(s);display:block;font-size:30px;line-height:1.1;font-weight:800;color:var(--red2);margin-bottom:8px}
 footer p{max-width:1300px}
}
@media(min-width:1500px){.person{grid-template-columns:170px 1fr;column-gap:20px}.person img{height:214px}}
@media(min-width:1360px){.zhk-list{grid-template-columns:repeat(5,1fr)}}
@media(prefers-reduced-motion:reduce){*{transition:none!important;scroll-behavior:auto!important}}
"""

COOKIE_JS = """
<div class="cookie" id="ck">Сайт использует cookie и Яндекс Метрику, чтобы понимать, откуда приходят посетители. Подробнее в <a href="/politika.html">политике</a>.<button onclick="localStorage.setItem('ck','1');this.parentNode.style.display='none'">Понятно</button></div>
<script>
if(!localStorage.getItem('ck'))document.getElementById('ck').style.display='block';
document.addEventListener('click',function(ev){var a=ev.target.closest('a[href^="tel:"]');if(a&&window.ym)ym(%s,'reachGoal','phone_click');});
</script>
""" % METRIKA_ID

METRIKA = """<!-- Yandex.Metrika counter -->
<script type="text/javascript">
(function(m,e,t,r,i,k,a){m[i]=m[i]||function(){(m[i].a=m[i].a||[]).push(arguments)};
m[i].l=1*new Date();
for (var j = 0; j < document.scripts.length; j++) {if (document.scripts[j].src === r) { return; }}
k=e.createElement(t),a=e.getElementsByTagName(t)[0],k.async=1,k.src=r,a.parentNode.insertBefore(k,a)})
(window, document,'script','https://mc.yandex.ru/metrika/tag.js?id=ID', 'ym');
ym(ID, 'init', {ssr:true, webvisor:true, clickmap:true, accurateTrackBounce:true, trackLinks:true});
</script>
<noscript><div><img src="https://mc.yandex.ru/watch/ID" style="position:absolute; left:-9999px;" alt="" /></div></noscript>
<!-- /Yandex.Metrika counter -->""".replace("ID", METRIKA_ID)

def page(path, title, desc, body, schema="", og="img/og-2.jpg"):
    R = "../" * path.count("/")
    body = body.replace('href="/', 'href="' + R).replace('src="/', 'src="' + R)
    canon = DOMAIN + "/" + (path if path != "index.html" else "")
    nav = f'''<nav class="menu" aria-label="Разделы сайта"><a href="{R}index.html#zhk">Все ЖК</a><a href="{R}ceny-novostroek.html">Цены</a><a href="{R}rayony.html">Районы</a><a href="{R}ipoteka.html">Ипотека</a><a href="{R}o-kompanii.html">О нас</a><a href="{R}kontakty.html">Контакты</a></nav>'''
    doc = f"""<!DOCTYPE html>
<html lang="ru"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Агентство недвижимости «Надёжный выбор»">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{canon}">
<meta property="og:image" content="{DOMAIN}/{og}">
<meta property="og:locale" content="ru_RU">
<link rel="canonical" href="{canon}">
<link rel="stylesheet" href="{R}style.css">
<link rel="icon" href="/favicon.ico" sizes="any">
<link rel="icon" type="image/svg+xml" href="/favicon.svg">
<link rel="icon" type="image/png" sizes="120x120" href="/favicon-120.png">
<link rel="icon" type="image/png" sizes="192x192" href="/favicon-192.png">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
{schema}
{METRIKA}
</head><body>
<header class="top"><div class="wrap"><a href="{R}index.html"><img src="{R}img/logo-light.png" alt="Надёжный выбор, агентство недвижимости" width="160" height="66"></a>
{nav}
<a class="phone-top" href="{PHONE_TEL}">{PHONE_TXT}</a></div></header>
{nav.replace('class="menu"', 'class="menu menu-m wrap"')}
<main class="wrap">
{body}
</main>
<footer><div class="wrap">
<p><b>Виктор Сенотрусов</b>, специалист по новостройкам, агентство недвижимости «Надёжный выбор», Чита.<br>
Телефон: <a href="{PHONE_TEL}">{PHONE_TXT}</a>, звонки с 8:00 до 21:00 по Чите.<br>
<b>{DIR_NAME}</b>, директор агентства: <a href="{DIR_PHONE_TEL}">{DIR_PHONE_TXT}</a>.<br>
Подбор квартиры без комиссии: покупатель нам ничего не платит. Офис: {ADDR}. <a href="{YMAPS}" rel="noopener" target="_blank">Мы на Яндекс Картах</a> · <a href="{GIS}" rel="noopener" target="_blank">Мы в 2ГИС: адрес и отзывы</a> · <a href="{VK}" rel="noopener" target="_blank">Мы ВКонтакте</a> · <a href="{AVITO}" rel="noopener" target="_blank">Мы на Авито</a></p>
<p>{ORG}</p>
<p>Не является официальным сайтом застройщика. Цены и сроки указаны справочно, актуальные условия уточняйте по телефону. Информация на сайте не является публичной офертой.</p>
<p><a href="{R}index.html">Новостройки Читы</a> · <a href="{R}index.html#zhk">Все ЖК</a> · <a href="{R}ceny-novostroek.html">Цены на новостройки</a> · <a href="{R}rayony.html">Новостройки по районам</a> · <a href="{R}ipoteka.html">Ипотека на новостройку</a> · <a href="{R}kak-kupit.html">Как купить квартиру в новостройке</a></p>
<p><a href="{R}studii-chita.html">Студии</a> · <a href="{R}odnokomnatnye-chita.html">1-комнатные</a> · <a href="{R}dvuhkomnatnye-chita.html">2-комнатные</a> · <a href="{R}trehkomnatnye-chita.html">3-комнатные</a> · <a href="{R}semeynaya-ipoteka-chita.html">Семейная ипотека</a> · <a href="{R}dalnevostochnaya-ipoteka-chita.html">Дальневосточная ипотека</a> · <a href="{R}voennaya-ipoteka-chita.html">Военная ипотека</a> · <a href="{R}matkapital-novostroyka-chita.html">Материнский капитал</a> · <a href="{R}novostroyki-centralnyy-rayon.html">Центральный район</a> · <a href="{R}novostroyki-zheleznodorozhnyy-rayon.html">Железнодорожный район</a> · <a href="{R}novostroyki-ingodinskiy-rayon.html">Ингодинский район</a> · <a href="{R}novostroyki-chernovskiy-rayon.html">Черновский район</a> · <a href="{R}pereezd-v-chitu.html">Переезд в Читу</a> · <a href="{R}dokumenty-dlya-ipoteki-chita.html">Документы для ипотеки</a> · <a href="{R}nalogovyy-vychet-kvartira-chita.html">Налоговый вычет</a> · <a href="{R}priemka-kvartiry-novostroyka-chita.html">Приёмка квартиры</a> · <a href="{R}novostroyki-chita-sdacha-2026.html">Сдача в 2026</a> · <a href="{R}novostroyki-chita-sdacha-2027.html">Сдача в 2027</a> · <a href="{R}novostroyki-chita-sdacha-2028.html">Сдача в 2028</a> · <a href="{R}kvartiry-chita-do-6-mln.html">До 6 млн</a> · <a href="{R}kvartiry-chita-do-8-mln.html">До 8 млн</a> · <a href="{R}kvartiry-chita-do-10-mln.html">До 10 млн</a> · <a href="{R}zastroyshchiki-chity.html">Застройщики Читы</a></p>
<p><a href="{R}stati.html">Статьи</a> · <a href="{R}doma-pod-chitoy.html">Дома под Читой</a> · <a href="{R}o-kompanii.html">О компании</a> · <a href="{R}kontakty.html">Контакты</a> · <a href="{R}politika.html">Политика обработки персональных данных</a></p>
</div></footer>
<div class="sticky"><a class="btn" href="{PHONE_TEL}">Позвонить в агентство</a></div>
{COOKIE_JS.replace('href="/politika.html"', 'href="' + R + 'politika.html"')}
</body></html>
"""
    # Ссылки на главную ведут на "/", а не на "/index.html": иначе Google видит дубль главной
    doc = doc.replace('href="index.html', 'href="./').replace('href="../index.html', 'href="../')
    full = os.path.join(OUT, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    open(full, "w", encoding="utf-8").write(doc)

def term_badge(z):
    """Короткий срок для ярлыка на фото. Полный срок остаётся строкой в карточке, если он длиннее."""
    t = z["term"]
    if t.startswith("дом сдан"):
        return "Дом сдан"
    if len(t) <= 14:
        return "Сдача " + t
    years = re.findall(r"20\d\d", t)
    a, b = min(years), max(years)
    return "Сдача " + (a if a == b else f"{a}–{b}")

def zhk_card(z):
    slug, badge = z["slug"], term_badge(z)
    # Картинка карточки: img/cards/<slug>.jpg, 720x480. Нет файла: рисованная заставка
    if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "img", "cards", slug + ".jpg")):
        pic = f'<img src="/img/cards/{slug}.jpg" alt="ЖК «{e(z["name"])}», визуализация" loading="lazy" width="720" height="480">'
    else:
        pic = ""
    if z["price"]:
        m = re.fullmatch(r"(\S+) ((?:от )?[\d,]+ млн ₽) \((.+)\)", z["price"])
        big, sub = (m[2], f"{m[1]}, {m[3]}") if m else (z["price"], "")
        price = f"<b>{e(big)}</b>" + (f"<span>{e(sub)}</span>" if sub else "")
    else:
        price = f"<span>{e(z.get('soldout') or 'Цену уточняем у застройщика')}</span>"
    term = "" if badge == "Сдача " + z["term"] else f"<li>Сдача: {e(z['term'])}</li>"
    return f"""<div class="card zhk"><div class="pic{'' if pic else ' nopic'}">{pic}<span class="srok">{e(badge)}</span></div><div class="txt"><h3><a href="/zhk/{slug}.html">ЖК «{e(z['name'])}»</a></h3>
<ul class="meta"><li>{e(z['district'])}, {e(z['addr'])}</li><li>Застройщик: {e(z['dev'])}</li>{term}</ul><p class="cena">{price}</p><span class="more" aria-hidden="true">Подробнее о ЖК</span></div></div>"""

HOW = """<h2 id="kak">Как мы работаем</h2>
<ol class="steps">
<li><b>Звонок.</b> Рассказываете, какую квартиру ищете, на какой бюджет и как планируете покупать.</li>
<li><b>Подбор.</b> Сравниваем ЖК и планировки под ваши условия, говорим честно о сроках и минусах.</li>
<li><b>Просмотр.</b> Едем в офис продаж или на объект, смотрим своими глазами.</li>
<li><b>Ипотека и сертификаты.</b> Помогаем получить одобрение ипотеки и оформить сертификаты.</li>
<li><b>Сделка под ключ.</b> Сопровождаем сделку под ключ: документы, договор, регистрация, приёмка квартиры и ключи.</li>
</ol>
<p><b>Без комиссии.</b> Покупатель нам ничего не платит.</p>"""

FAQ = [
 ("Сколько стоят ваши услуги?", "Подбор квартиры и сопровождение сделки под ключ без комиссии: покупатель нам ничего не платит."),
 ("Можно ли купить квартиру в ЖК, которого нет в списке?", "Да. Директор агентства Оксана Яковлевна Стукова и специалист Виктор Сенотрусов помогут выбрать квартиру в любом ЖК Читы. Позвоните и назовите ЖК, который вам интересен."),
 ("Можно ли купить в ипотеку: семейную, дальневосточную, военную?", "Да, мы работаем со всеми видами ипотеки и помогаем получить одобрение: подготовить документы, выбрать банк, подать заявки. Условия программ меняются, поэтому на звонке расскажем, какие действуют сейчас и какие ЖК под них подходят. Решение об одобрении принимает банк."),
 ("Можно ли купить по сертификату?", "Да, мы работаем со всеми видами сертификатов: материнский капитал, жилищные сертификаты для военных, молодых семей и переселенцев, региональные выплаты. Расскажем, как направить сертификат на покупку квартиры в новостройке."),
 ("Можно ли использовать материнский капитал?", "Да, материнский капитал можно направить на первый взнос или на погашение ипотеки. Расскажем, как это оформить при покупке в новостройке."),
 ("Что такое эскроу-счёт и зачем он нужен?", "При покупке по договору долевого участия деньги лежат на эскроу-счёте в банке. Застройщик получает их только после сдачи дома. Если дом не сдадут, деньги вернут покупателю."),
 ("Какие сроки сдачи у ЖК?", "Сроки разные: от конца 2026 до 2029 года. Они указаны в карточке каждого ЖК с датой проверки. Перед сделкой сверяем срок по проектной декларации на наш.дом.рф."),
 ("Какая отделка в квартирах?", "Зависит от ЖК и даже от дома: без отделки, предчистовая или чистовая. Уточняю у застройщика под конкретную квартиру."),
 ("Как проходит приёмка квартиры?", "Вы осматриваете квартиру до подписания акта. Найденные недостатки записываются в акт осмотра, застройщик обязан их устранить. Подскажем, на что смотреть."),
]

def faq_html(faq=None, title="Ответы на вопросы"):
    items = "".join(f"<details><summary>{e(q)}</summary><p>{e(a)}</p></details>" for q, a in (faq or FAQ))
    return f'<h2 id="voprosy">{e(title)}</h2><div class="faq">{items}</div>'

def faq_schema(faq=None):
    import json
    d = {"@context":"https://schema.org","@type":"FAQPage","mainEntity":[
        {"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":a}} for q,a in (faq or FAQ)]}
    return '<script type="application/ld+json">' + json.dumps(d, ensure_ascii=False) + '</script>'

def org_schema():
    import json
    d = {"@context":"https://schema.org","@type":"RealEstateAgent","name":"Агентство недвижимости «Надёжный выбор»",
         "telephone":"+79243735299","areaServed":"Чита","address":{"@type":"PostalAddress","streetAddress":"ул. Бутина, 8А, офис 805","addressLocality":"Чита","addressRegion":"Забайкальский край","addressCountry":"RU"},
         "openingHours":"Mo-Fr 10:00-18:00","url":DOMAIN+"/","sameAs":[YMAPS,GIS,VK,AVITO],
         "employee":[{"@type":"Person","name":"Виктор Сенотрусов","jobTitle":"Специалист по новостройкам","telephone":"+79243735299"},
                     {"@type":"Person","name":DIR_NAME,"jobTitle":"Директор агентства","telephone":"+79144916540"}]}
    return '<script type="application/ld+json">' + json.dumps(d, ensure_ascii=False) + '</script>'

def crumbs_schema(items):
    import json
    d = {"@context":"https://schema.org","@type":"BreadcrumbList","itemListElement":[
        {"@type":"ListItem","position":i+1,"name":n,"item":DOMAIN+"/"+u} for i,(n,u) in enumerate(items)]}
    return '<script type="application/ld+json">' + json.dumps(d, ensure_ascii=False) + '</script>'

def crumbs_html(items):
    parts = [f'<a href="/{u}">{e(n)}</a>' for n, u in items[:-1]] + [e(items[-1][0])]
    return '<p class="small crumbs">' + " / ".join(parts) + '</p>'

def zhk_faq(z):
    n = z["name"]
    f = []
    if z["rows"]:
        lst = "; ".join(f"{t.lower()} {c}" for t, c, a in z["rows"])
        f.append((f"Сколько стоит квартира в ЖК «{n}»?", f"На {z['checked']}: {lst}. Цены меняются, точную стоимость нужной квартиры назовём по телефону."))
        lst2 = "; ".join(f"{t.lower()} {a}" for t, c, a in z["rows"])
        f.append((f"Какие планировки и площади есть в ЖК «{n}»?", f"В продаже: {lst2}. Подберём планировку под состав семьи и бюджет."))
    elif z["price"]:
        if z.get("flats"):
            f.append((f"Какие планировки и площади есть в ЖК «{n}»?", "; ".join(f"{t}: {a}" for t, a in z["flats"]) + ". Подберём планировку под состав семьи и бюджет."))
        f.append((f"Сколько стоит квартира в ЖК «{n}»?", f"{z['price']} на {z['checked']}. Актуальную цену назовём по телефону."))
    f.append((f"Когда сдача ЖК «{n}»?", f"Срок сдачи: {z['term']}. Перед сделкой сверяем срок по проектной декларации на наш.дом.рф."))
    f.append((f"Кто застройщик ЖК «{n}»?", f"{z['dev']}. Подбор квартиры и сопровождение сделки под ключ для вас без комиссии."))
    f.append((f"Можно ли купить квартиру в ЖК «{n}» в ипотеку?", "Да. Мы работаем со всеми видами ипотеки (семейная, дальневосточная, военная, базовая) и со всеми видами сертификатов, включая материнский капитал, и помогаем получить одобрение банка. Какие программы подходят именно вам, разберём на звонке."))
    f.append((f"Где находится ЖК «{n}»?", f"Чита, {z['district']}, {z['addr']}. Покажем дом и окрестности на просмотре."))
    f.append((f"Можно ли купить квартиру в ЖК «{n}» с материнским капиталом?", "Да, маткапитал можно направить на первый взнос или погашение ипотеки. Также работаем с жилищными сертификатами и региональными выплатами."))
    f.append(("Сколько стоит ваша помощь?", "Подбор квартиры, помощь с одобрением ипотеки и сопровождение сделки под ключ без комиссии: покупатель нам ничего не платит."))
    return f

# Блок «Сравните новостройки»: четыре крупные плитки и группы коротких ссылок
NAVIG_MAIN = [("ceny-novostroek", "Цены в одной таблице", "Все ЖК Читы рядом: цена, площадь, срок сдачи"),
              ("rayony", "Новостройки по районам", "Что строят в каждом районе города"),
              ("ipoteka", "Ипотека на новостройку", "Программы, первый взнос, одобрение"),
              ("kak-kupit", "Как купить по шагам", "От выбора квартиры до ключей")]
NAVIG_GROUPS = [
    ("Район", [("novostroyki-centralnyy-rayon", "Центральный"), ("novostroyki-zheleznodorozhnyy-rayon", "Железнодорожный"),
               ("novostroyki-ingodinskiy-rayon", "Ингодинский"), ("novostroyki-chernovskiy-rayon", "Черновский")]),
    ("Тип квартиры", [("studii-chita", "Студии"), ("odnokomnatnye-chita", "1-комнатные"), ("dvuhkomnatnye-chita", "2-комнатные"), ("trehkomnatnye-chita", "3-комнатные")]),
    ("Бюджет", [("kvartiry-chita-do-6-mln", "До 6 млн ₽"), ("kvartiry-chita-do-8-mln", "До 8 млн ₽"), ("kvartiry-chita-do-10-mln", "До 10 млн ₽")]),
    ("Срок сдачи", [("novostroyki-chita-sdacha-2026", "2026"), ("novostroyki-chita-sdacha-2027", "2027"), ("novostroyki-chita-sdacha-2028", "2028")]),
    ("Способ покупки", [("semeynaya-ipoteka-chita", "Семейная ипотека"), ("dalnevostochnaya-ipoteka-chita", "Дальневосточная ипотека"),
                        ("voennaya-ipoteka-chita", "Военная ипотека"), ("matkapital-novostroyka-chita", "Материнский капитал")]),
    ("Полезное", [("dokumenty-dlya-ipoteki-chita", "Документы для ипотеки"), ("nalogovyy-vychet-kvartira-chita", "Налоговый вычет"),
                  ("priemka-kvartiry-novostroyka-chita", "Приёмка квартиры"), ("zastroyshchiki-chity", "Застройщики Читы"),
                  ("pereezd-v-chitu", "Переезд в Читу"), ("doma-pod-chitoy", "Дома с участком под Читой")]),
]
NAVIG = ('<section class="navig" aria-labelledby="sravnit"><h2 id="sravnit">Сравните новостройки</h2><div class="nav-main">'
         + "".join(f'<a href="/{u}.html"><b>{t}</b><span>{d}</span></a>' for u, t, d in NAVIG_MAIN)
         + '</div><div class="nav-groups">'
         + "".join(f'<div><h3>{g}</h3><p class="chips">' + "".join(f'<a href="/{u}.html">{t}</a>' for u, t in ls) + '</p></div>' for g, ls in NAVIG_GROUPS)
         + '</div></section>')

exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "karta.py"), encoding="utf-8").read())
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "stati.py"), encoding="utf-8").read())

# Главная
cards = "".join(zhk_card(z) for z in MAIN)
index_body = f"""
<section class="hero"><div class="hero-grid has-photo">{hero_photo("gostinaya", "Гостиная с видом на вечерний город, иллюстрация", True)}<div class="hero-txt">
<h1>Новостройки Читы: подбор квартиры без комиссии</h1>
<p class="lead">Агентство недвижимости «Надёжный выбор». Подберём ЖК и квартиру под ваш бюджет, поможем получить одобрение ипотеки, работаем со всеми видами сертификатов и сопроводим сделку под ключ. Покупатель нам ничего не платит.</p>
<ul class="meta" style="margin-bottom:16px"><li>✓ Поможем выбрать квартиру в любом ЖК города</li><li>✓ Все виды ипотеки: семейная, дальневосточная, военная, базовая</li><li>✓ Сопровождение сделки под ключ</li><li>✓ Материнский капитал и жилищные сертификаты</li></ul>
<a class="btn" href="{PHONE_TEL}">Позвонить в агентство</a>
<a class="btn-line" href="{PHONE_TEL}">{PHONE_TXT}</a>
<p class="hours">Звонки с 8:00 до 21:00 по Чите · <a href="{GIS}" rel="noopener" target="_blank">мы в 2ГИС</a> · <a href="{VK}" rel="noopener" target="_blank">мы ВКонтакте</a> · <a href="{AVITO}" rel="noopener" target="_blank">наши объявления на Авито</a></p>
</div></div></section>

<h2>Без комиссии для покупателя</h2>
<div class="cards">
<div class="card"><h3>0 ₽ за подбор</h3><p>Покупатель нам ничего не платит: подбор, просмотры и сопровождение сделки под ключ без комиссии.</p></div>
<div class="card"><h3>Все виды ипотеки</h3><p>Семейная, дальневосточная, военная, базовая. Помогаем получить одобрение: готовим документы, выбираем банк, подаём заявки. <a href="/ipoteka.html">Подробнее об ипотеке</a></p></div>
<div class="card"><h3>Все виды сертификатов</h3><p>Материнский капитал, жилищные сертификаты для военных, молодых семей и переселенцев, региональные выплаты. Подскажем, как направить сертификат на квартиру.</p></div>
<div class="card"><h3>Любой ЖК Читы</h3><p>Поможем выбрать квартиру в любом ЖК города. Назовите, какой вам интересен.</p></div>
</div>

<h2 id="zhk">ЖК, с которыми мы работаем</h2>
<p>Проведём вас от выбора квартиры до ключей: подбор, просмотр, ипотека и сопровождение сделки под ключ.</p>
<div class="cards zhk-list">{cards}</div>
<p class="small">На картинках визуализации застройщиков. Цены меняются, актуальную назовём по телефону.</p>
{NAVIG}
{stati_block()}
<h2 id="komanda">Кто вам поможет</h2>
<div class="cards team">
<div class="card person"><img src="/img/oksana.jpg" alt="{DIR_NAME}, директор агентства недвижимости «Надёжный выбор»" width="200" height="240">
<h3>{DIR_NAME}</h3><p>Директор агентства «Надёжный выбор», 15 лет в недвижимости. Поможет выбрать квартиру в любом ЖК города, провести просмотр, получить ипотеку и сопроводит сделку.</p>
<a class="btn" href="{DIR_PHONE_TEL}">{DIR_PHONE_TXT}</a></div>
<div class="card person"><img src="/img/viktor.jpg" alt="Виктор Сенотрусов, специалист по новостройкам" width="200" height="240">
<h3>Виктор Сенотрусов</h3><p>Специалист по новостройкам, 7 лет в недвижимости. Поможет выбрать квартиру в любом ЖК города, провести просмотр, получить ипотеку и сопроводит сделку.</p>
<a class="btn" href="{PHONE_TEL}">{PHONE_TXT}</a></div>
<div class="card person"><img src="/img/dmitry.jpg" alt="Дмитрий Лоншаков, специалист по новостройкам" width="200" height="240">
<h3>Дмитрий Лоншаков</h3><p>Специалист по новостройкам, 7 лет в недвижимости. Поможет выбрать квартиру в любом ЖК города, провести просмотр, получить ипотеку и сопроводит сделку.</p>
<a class="btn" href="{DMITRY_PHONE_TEL}">{DMITRY_PHONE_TXT}</a></div>
</div>
{HOW}
{faq_html()}
<h2>Позвоните, если</h2>
<ul><li>выбираете между несколькими ЖК и не понимаете, чем они отличаются;</li>
<li>хотите купить в семейную, дальневосточную или военную ипотеку;</li>
<li>переезжаете в Читу из другого города и не можете приехать на все просмотры.</li></ul>
<p><a class="btn" href="{PHONE_TEL}">Позвонить в агентство</a></p>

<h2 id="ofis">Наш офис и награды</h2>
<p>Приезжайте на консультацию в офис: {ADDR}. Офис работает по будням с 10:00 до 18:00, суббота и воскресенье выходные. Агентство «Надёжный выбор №1» — золотой партнёр Домклик (Сбер), лидер программы лояльности Сбербанка и партнёр Россельхозбанка по ипотеке.</p>
<div class="ofis-gal">
<figure><img src="/img/office/komanda-s.jpg" alt="Сотрудники агентства недвижимости «Надёжный выбор» в офисе на Бутина, 8А" loading="lazy" width="450" height="600"><figcaption>Наша команда за работой</figcaption></figure>
<figure><img src="/img/office/ofis-s.jpg" alt="Офис агентства недвижимости «Надёжный выбор», Чита" loading="lazy" width="450" height="600"><figcaption>Офис 805, 8 этаж</figcaption></figure>
<figure><img src="/img/office/vhod-s.jpg" alt="Вход в офис агентства «Надёжный выбор», ул. Бутина, 8А" loading="lazy" width="450" height="600"><figcaption>Вход в офис</figcaption></figure>
<figure><img src="/img/office/gramota-sber-2025-s.jpg" alt="Грамота Сбербанка агентству недвижимости «Надёжный выбор №1», 2025" loading="lazy" width="450" height="600"><figcaption>Грамота Сбербанка, 2025</figcaption></figure>
<figure><img src="/img/office/steny-diplomy-s.jpg" alt="Дипломы Домклик, Сбербанка и Россельхозбанка агентству «Надёжный выбор №1»" loading="lazy" width="600" height="450"><figcaption>Дипломы и свидетельства партнёра банков</figcaption></figure>
<figure><img src="/img/office/domklik-zolotoy-2022-4-s.jpg" alt="Диплом Домклик «Золотой партнёр» по итогам IV квартала 2022 года" loading="lazy" width="600" height="450"><figcaption>Домклик: золотой партнёр, IV квартал 2022</figcaption></figure>
</div>
<p>Офис агентства: {ADDR}. Отзывы клиентов: <a href="{YMAPS}" rel="noopener" target="_blank">на Яндекс Картах</a> и <a href="{GIS}" rel="noopener" target="_blank">в 2ГИС</a>. Наши объявления: <a href="{AVITO}" rel="noopener" target="_blank">профиль на Авито</a>.</p>
{KARTA}
"""
page("index.html", "Новостройки Читы: цены, ЖК, подбор квартиры бесплатно",
     "Подбор квартиры в новостройках Читы без комиссии: Кенон Ривьера Парк, Серебряный бор, Хороший, Багульник, Романовский и другие ЖК. Все виды ипотеки и сертификатов. +7 924 373-52-99.",
     index_body, org_schema() + faq_schema())

# Страницы ЖК
for z in ZHK:
    srcname = f"сайта застройщика {z['srcurl']}" if z["src"] == "dev" else "Циан"
    if z["price"]:
        price = f"{e(z['price'])} на {z['checked']}"
    elif z.get("soldout"):
        price = f"{e(z['soldout'])} (проверено {z['checked']})"
    else:
        price = "уточняем у застройщика"
    rows = ""
    if z["rows"]:
        trs = "".join(f"<li>{e(t)}: {e(c)}, {e(a)}</li>" for t, c, a in z["rows"])
        rows = f"""<h2>Цены и площади</h2>
<div class="card"><ul class="meta">{trs}</ul>
<p class="small">Минимальные цены свободных квартир на {z['checked']}. Цены меняются, актуальную назовём по телефону.</p></div>"""
    promo = ""
    if z.get("promo"):
        promo = '<h2>Акции и новости</h2><div class="card promo"><ul class="meta">' + "".join(f"<li>{t}</li>" for t in z["promo"]) + '</ul></div>'
    gallery = ""
    if z.get("photos"):
        figs = "".join(f'<figure class="ph"><img src="/img/zhk/{z["slug"]}/{f}" alt="{e(alt)}" loading="lazy" width="720"><figcaption>{e(alt.rsplit(", планировка", 1)[0])}</figcaption></figure>' for f, alt in z["photos"])
        gallery = f'<h2>Планировки</h2><div class="gallery">{figs}</div>'
    views = ""
    if z.get("views"):
        figs = "".join(f'<figure class="ph"><img src="/img/zhk/{z["slug"]}/{f}" alt="{e(alt)}" loading="lazy" width="720"><figcaption>{e(alt)}</figcaption></figure>' for f, alt in z["views"])
        views = f'<h2>Как выглядит ЖК</h2><div class="gallery">{figs}</div>'
    facts = ""
    if z.get("facts"):
        facts = '<h2>Что важно знать</h2><div class="card"><ul class="meta">' + "".join(f"<li>{e(t)}</li>" for t in z["facts"]) + '</ul><p class="small">По рекламным материалам ЖК. Перед сделкой сверяем с застройщиком и проектной декларацией.</p></div>'
    flats = ""
    if z.get("flats"):
        flats = '<h2>Квартиры и площади</h2><div class="card"><ul class="meta">' + "".join(f"<li>{e(t)}: {e(a)}</li>" for t, a in z["flats"]) + '</ul><p class="small">Наличие и цену нужной квартиры уточним у застройщика и назовём по телефону.</p></div>'
    others = "".join(f'<li><a href="/zhk/{o["slug"]}.html">ЖК «{e(o["name"])}»</a>, {e(o["district"])}</li>' for o in ZHK if o is not z)
    subnav = ""
    if z.get("dev_data") and z["dev_data"]["houses"]:
        subnav = f"""<h2>Подробно о ЖК «{e(z['name'])}»</h2><div class="cards">
<div class="card"><h3><a href="/zhk/{z['slug']}-planirovki.html">Планировки</a></h3><p>Все свободные планировки с площадями и ценами, по домам.</p></div>
<div class="card"><h3><a href="/zhk/{z['slug']}-sroki-sdachi.html">Сроки сдачи</a></h3><p>Когда сдаётся каждый дом и где ещё есть квартиры.</p></div>
<div class="card"><h3><a href="/zhk/{z['slug']}-ipoteka.html">Ипотека</a></h3><p>Первый взнос, программы и банки для покупки в ипотеку.</p></div>
</div>"""
    body = f"""
{crumbs_html([("Новостройки Читы", ""), ("ЖК «" + z['name'] + "»", "zhk/" + z['slug'] + ".html")])}
<section class="hero solo{' has-photo' if z['slug'] in ZHK_VIEW else ''}">{hero_photo(z['slug'], "ЖК «" + z['name'] + "», визуализация застройщика") if z['slug'] in ZHK_VIEW else ''}
<h1>ЖК «{e(z['name'])}», Чита</h1>
<p class="lead">Поможем выбрать квартиру в ЖК «{e(z['name'])}», получить ипотеку и сопроводим сделку под ключ. Без комиссии: покупатель нам ничего не платит.</p>
<a class="btn" href="{PHONE_TEL}">Позвонить в агентство</a>
<a class="btn-line" href="{PHONE_TEL}">{PHONE_TXT}</a>
<p class="hours">Звонки с 8:00 до 21:00 по Чите</p>
</section>
<div class="blks"><section><h2>Коротко о ЖК</h2>
<div class="card"><ul class="meta">
<li>Застройщик: {e(z['dev'])}</li>
<li>Адрес: Чита, {e(z['district'])}, {e(z['addr'])}</li>
<li>Срок сдачи: {e(z['term'])}</li>
<li>Цена: {price}</li>
<li>Отделка, планировки и свободные квартиры: уточняем у застройщика под ваш запрос</li>
</ul></div></section>
{"".join(f"<section>{b}</section>" for b in (promo, facts, rows, flats) if b)}</div>
{views}{gallery}
{subnav}
<p>{e(z['note'])}</p>
{calc_html(z)}
{mini_map(z)}
<p class="small">Данные на {z['checked']}. Перед сделкой сверяем их с проектной декларацией на наш.дом.рф. Это не официальный сайт застройщика.</p>
{faq_html(zhk_faq(z), "Вопросы о ЖК «" + z['name'] + "»")}
{HOW}
<h2>Сравнить с другими ЖК</h2><ul>{others}</ul>
<p>Посмотрите также <a href="/ceny-novostroek.html">сравнение цен на новостройки Читы</a> и <a href="/rayony.html">новостройки по районам</a>. Перед покупкой пригодится: <a href="/dokumenty-dlya-ipoteki-chita.html">документы для ипотеки</a>, <a href="/priemka-kvartiry-novostroyka-chita.html">чек-лист приёмки квартиры</a>, <a href="/nalogovyy-vychet-kvartira-chita.html">налоговый вычет</a>.</p>
<p><a class="btn" href="{PHONE_TEL}">Позвонить в агентство</a></p>
"""
    page(f"zhk/{z['slug']}.html", f"ЖК «{z['name']}» в Чите: цены, сроки, помощь в покупке",
         f"ЖК «{z['name']}», {z['district']}, сдача {z['term'].split(';')[0]}. Подбор квартиры, ипотека и сопровождение сделки под ключ без комиссии.", body,
         faq_schema(zhk_faq(z)) + crumbs_schema([("Новостройки Читы", ""), ("ЖК «" + z['name'] + "»", "zhk/" + z['slug'] + ".html")]),
         og=f"img/og/{z['slug']}.jpg" if z['slug'] in ZHK_VIEW else "img/og-2.jpg")

# Политика
pol = f"""
<h1>Политика обработки персональных данных</h1>
<p class="small">Редакция от 23.12.2026</p>
<h2>1. Кто обрабатывает данные</h2>
<p>Оператор: {ORG}, г. Чита. Связь с оператором: {PHONE_TXT}.</p>
<h2>2. Какие данные собираются</h2>
<p>На сайте нет форм, и мы не просим вводить имя или телефон. При посещении сайта сервис Яндекс Метрика автоматически собирает обезличенные технические данные: cookie, IP-адрес, сведения о браузере и устройстве, страницы, которые вы открыли, источник перехода и действия на сайте, например нажатие на номер телефона. Включён Вебвизор: он записывает движения мыши, прокрутку и нажатия на страницах сайта в обезличенном виде, без содержимого полей ввода.</p>
<h2>3. Зачем</h2>
<p>Чтобы понимать, откуда приходят посетители, какие страницы полезны и какая реклама работает.</p>
<h2>4. Кому передаются</h2>
<p>Данные обрабатывает ООО «Яндекс» как поставщик сервиса Яндекс Метрика по своим правилам. На главной странице есть карта: её изображения загружаются с серверов OpenStreetMap, которые при этом получают IP-адрес и сведения о браузере. Другим лицам данные не передаются и не продаются.</p>
<h2>5. Как отказаться</h2>
<p>Вы можете запретить cookie в настройках браузера или установить блокировщик Метрики. Сайт продолжит работать.</p>
<h2>6. Срок хранения</h2>
<p>Данные хранятся в Яндекс Метрике в течение срока, установленного сервисом, и не дольше, чем нужно для указанных целей.</p>
<h2>7. Телефонный звонок</h2>
<p>Если вы позвонили, номер телефона и сведения из разговора используются только для консультации и подбора квартиры. Третьим лицам данные без вашего согласия не передаются.</p>
<h2>8. Ваши права</h2>
<p>Вы можете запросить сведения о ваших данных, их уточнение или удаление, позвонив по номеру {PHONE_TXT}.</p>
"""
page("politika.html", "Политика обработки персональных данных", "Политика обработки персональных данных сайта агентства недвижимости «Надёжный выбор».", pol)

exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "guides.py"), encoding="utf-8").read())
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "extra.py"), encoding="utf-8").read())
render_stati()
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "zhk_pages.py"), encoding="utf-8").read())

open(os.path.join(OUT, "style.css"), "w", encoding="utf-8").write(CSS)
LASTMOD = _dt.datetime.strptime(CHECK, "%d.%m.%Y").strftime("%Y-%m-%d")
urls = [""] + [f"zhk/{z['slug']}.html" for z in ZHK] + EXTRA + EXTRA2 + EXTRA3 + ["politika.html"]
sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + \
     "".join(f"<url><loc>{DOMAIN}/{u}</loc><lastmod>{LASTMOD}</lastmod></url>\n" for u in urls) + "</urlset>\n"
open(os.path.join(OUT, "sitemap.xml"), "w", encoding="utf-8").write(sm)
open(os.path.join(OUT, "robots.txt"), "w", encoding="utf-8").write(f"User-agent: *\nAllow: /\nSitemap: {DOMAIN}/sitemap.xml\n")
print("ok", len(urls))
