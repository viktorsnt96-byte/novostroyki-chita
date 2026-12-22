# Страницы ЖК под узкие запросы: «планировки ЖК …», «сроки сдачи ЖК …», «ипотека в ЖК …».
# Подключается из build.py (exec) после extra.py. Данные берутся из data/dev.json (tools/fetch_dev.py),
# поэтому страницы делаются только для ЖК, у которых есть свежие данные с сайта застройщика.
# Ставки и лимиты ипотечных программ не пишем: они часто меняются.

EXTRA3 = []
SUB = [("planirovki", "Планировки"), ("sroki-sdachi", "Сроки сдачи"), ("ipoteka", "Ипотека")]

def sub_path(z, key):
    return f"zhk/{z['slug']}-{key}.html"

def has_sub(z):
    d = z.get("dev_data")
    return bool(d and d["houses"])

def sub_nav(z, cur):
    links = [f'<a href="/zhk/{z["slug"]}.html">Цены и обзор</a>'] + [
        (f"<b>{n}</b>" if k == cur else f'<a href="/{sub_path(z, k)}">{n}</a>') for k, n in SUB]
    return f'<p class="small">ЖК «{e(z["name"])}»: ' + " · ".join(links) + "</p>"

def _quarter_passed(c):
    import re as _re
    m = _re.match(r"(\d) кв\. (\d{4})", c or "")
    if not m:
        return False
    q, y = int(m.group(1)), int(m.group(2))
    t = _dt.date.today()
    return (y, q) < (t.year, (t.month - 1) // 3 + 1)

def _fin(t):
    return ", ".join(t["finishing"]) if t["finishing"] else "уточняем"

def _sub_page(z, key, title, desc, h1, lead, content, faq):
    path = sub_path(z, key)
    name = dict(SUB)[key]
    items = [("Новостройки Читы", ""), ("ЖК «" + z["name"] + "»", "zhk/" + z["slug"] + ".html"), (name, path)]
    d = z["dev_data"]
    src = (f'<p class="small">Данные с сайта застройщика {e(d["source"])} на {d["checked"]}: свободные квартиры, без забронированных. '
           "Обновляем автоматически раз в неделю. Перед сделкой сверяем всё с проектной декларацией на наш.дом.рф. Это не официальный сайт застройщика.</p>")
    others = "".join(f'<li><a href="/{sub_path(o, key)}">{e(name)}: ЖК «{e(o["name"])}»</a></li>' for o in ZHK if o is not z and has_sub(o))
    body = (crumbs_html(items) + _hero(h1, lead) + sub_nav(z, key) + content + src + faq_html(faq) +
            f"<h2>{e(name)} в других ЖК Читы</h2><ul>{others}</ul>" + HOW + CALL)
    page(path, title, desc, body, faq_schema(faq) + crumbs_schema(items))
    EXTRA3.append(path)

for z in ZHK:
    if not has_sub(z):
        continue
    d = z["dev_data"]
    n = z["name"]
    types = dev_types(d)
    total = dev_total(d)
    multi = len(d["houses"]) > 1

    # ---------- Планировки ----------
    trs = "".join(f"<tr><td>{e(t['type'])}</td><td>{area_txt(t['area_min'], t['area_max'])}</td><td>{t['count']}</td>"
                  f"<td>{('от ' if t['count'] > 1 else '') + mln(t['price_min'])}</td><td>{e(_fin(t))}</td></tr>" for t in types)
    table = f'<div class="tw"><table class="t"><tr><th>Тип квартиры</th><th>Площадь</th><th>Свободно</th><th>Цена</th><th>Отделка</th></tr>{trs}</table></div>'
    by_house = ""
    if multi:
        rows_h = ""
        for h in d["houses"]:
            for i, t in enumerate(h["types"]):
                first = f'<td rowspan="{len(h["types"])}">{e(h["house"])}<br><span class="small">сдача {e(h["completion"] or "уточняем")}</span></td>' if i == 0 else ""
                rows_h += f"<tr>{first}<td>{e(t['type'])}</td><td>{area_txt(t['area_min'], t['area_max'])}</td><td>{t['count']}</td><td>{('от ' if t['count'] > 1 else '') + mln(t['price_min'])}</td></tr>"
        by_house = f'<h2>Планировки по домам</h2><p>В разных домах набор планировок отличается: в одном остались только 1-комнатные, в другом есть семейные квартиры. Вот что свободно в каждом доме.</p><div class="tw"><table class="t"><tr><th>Дом</th><th>Тип</th><th>Площадь</th><th>Свободно</th><th>Цена</th></tr>{rows_h}</table></div>'
    gallery = ""
    if z.get("photos"):
        figs = "".join(f'<figure class="ph"><img src="/img/zhk/{z["slug"]}/{f}" alt="{e(alt)}" loading="lazy" width="720"><figcaption>{e(alt.rsplit(", планировка", 1)[0])}</figcaption></figure>' for f, alt in z["photos"] if "планировка" in alt)
        if figs:
            gallery = f'<h2>Примеры планировок</h2><div class="gallery">{figs}</div>'
    smallest = min(types, key=lambda t: t["area_min"])
    largest = max(types, key=lambda t: t["area_max"])
    euro = [t for t in types if t["type"].startswith("Евро")]
    tips = ['<li><b>Сравнивайте не только метры.</b> Квартира той же площади может быть удобнее: меньше коридоров, кухня с окном, кладовая или гардероб.</li>']
    if euro:
        tips.append('<li><b>Евро-формат.</b> В евро-2 и евро-3 кухня объединена с гостиной, поэтому такая квартира дешевле классической с тем же числом спален. Если нужна отдельная кухня, смотрите классические планировки.</li>')
    tips.append('<li><b>Этаж и окна.</b> Одна и та же планировка на разных этажах и сторонах дома стоит по-разному. Подберём вариант, где солнце и вид важнее, или где цена ниже.</li>')
    content = f"""
<p>Сейчас в ЖК «{e(n)}» свободно {total} квартир. Самая компактная: {e(smallest['type'].split(' (')[0].lower())} от {num(smallest['area_min'])} м², самая большая: {e(largest['type'].split(' (')[0].lower())} до {num(largest['area_max'])} м².</p>
<h2>Какие планировки есть в ЖК «{e(n)}»</h2>
{table}
{by_house}
{gallery}
<h2>Как выбрать планировку</h2>
<ul>{''.join(tips)}</ul>
<p>Пришлём планировки нужных квартир в мессенджер и расскажем, чем они отличаются: <a href="{PHONE_TEL}">позвоните в агентство</a>.</p>
"""
    faq = [(f"Какие планировки есть в ЖК «{n}»?", "В продаже: " + "; ".join(f"{t['type'].split(' (')[0].lower()} {area_txt(t['area_min'], t['area_max'])}" for t in types) + f". Данные на {d['checked']}."),
           (f"Есть ли студии в ЖК «{n}»?", (f"Да, студии от {num(types[0]['area_min'])} м², от {mln(types[0]['price_min'])}." if types[0]["type"].startswith("Студи") else "Сейчас студий в свободной продаже нет. Самый компактный вариант: " + smallest["type"].split(" (")[0].lower() + f" от {num(smallest['area_min'])} м².")),
           (f"Какая отделка в квартирах ЖК «{n}»?", ("По данным застройщика: " + ", ".join(sorted({f for t in types for f in t['finishing']})) + ". Состав отделки уточним под конкретную квартиру.") if any(t["finishing"] for t in types) else "Застройщик не указывает отделку в карточках квартир. Уточним под конкретную квартиру."),
           ("Сколько стоит помощь с выбором?", "Подбор квартиры и сопровождение сделки под ключ без комиссии: покупатель нам ничего не платит.")]
    _sub_page(z, "planirovki", f"Планировки ЖК «{n}» в Чите: площади и цены квартир",
              f"Планировки ЖК «{n}»: {', '.join(t['type'].split(' (')[0].lower() for t in types[:4])}. Площади, цены и свободные квартиры на {d['checked']} по данным застройщика.",
              f"Планировки ЖК «{n}»", f"Все свободные планировки ЖК «{n}» с площадями и ценами. Поможем выбрать квартиру под семью и бюджет, без комиссии.",
              content, faq)

    # ---------- Сроки сдачи ----------
    rows_s = ""
    for h in d["houses"]:
        c = h["completion"]
        status = "срок наступил, уточняем, сдан ли дом" if c and _quarter_passed(c) else "строится"
        mins = min(t["price_min"] for t in h["types"])
        rows_s += f"<tr><td>{e(h['house'])}</td><td>{e(c or 'застройщик не указал')}</td><td>{status}</td><td>{h['count']}</td><td>от {mln(mins)}</td></tr>"
    known = [h for h in d["houses"] if h["completion"]]
    soon = min(known, key=lambda h: (int(h["completion"][-4:]), h["completion"][0])) if known else None
    later = max(known, key=lambda h: (int(h["completion"][-4:]), h["completion"][0])) if known else None
    reports = ""
    if d.get("reports"):
        lis = "".join(f"<li>{r['date'][8:10]}.{r['date'][5:7]}.{r['date'][:4]}: {e(r['title'])}</li>" for r in d["reports"][:8])
        reports = f"<h2>Ход строительства</h2><p>Застройщик публикует фотоотчёты со стройки. Последние:</p><ul>{lis}</ul><p>Свежие фото покажем на просмотре или пришлём в мессенджер.</p>"
    lead_s = (f"Дома ЖК «{n}» сдаются с {soon['completion']} по {later['completion']} (по данным застройщика)." if multi and soon and later and soon is not later
              else f"Срок сдачи ЖК «{n}»: {z['term']}.")
    content = f"""
<p>{e(lead_s)} В нашей карточке ЖК указан срок {e(z['term'])}. Сроки в договоре долевого участия и в проектной декларации на наш.дом.рф главнее сайта: перед сделкой сверяем их по документам.</p>
<h2>Срок сдачи по домам</h2>
<div class="tw"><table class="t"><tr><th>Дом</th><th>Срок сдачи</th><th>Статус</th><th>Свободно квартир</th><th>Цены</th></tr>{rows_s}</table></div>
{reports}
<h2>Что важно знать про сроки</h2>
<ul>
<li><b>Срок сдачи и ключи — разные даты.</b> Сначала дом вводят в эксплуатацию, затем застройщик передаёт квартиры по акту. Срок передачи ключей прописан в договоре.</li>
<li><b>Деньги защищены эскроу-счётом.</b> Застройщик получит оплату только после сдачи дома. Если дом не сдадут, деньги вернут покупателю.</li>
<li><b>Ранний дом дороже, поздний дешевле.</b> Квартиры в домах с поздним сроком обычно стоят меньше, но ждать переезда дольше, а ипотеку или аренду платить параллельно.</li>
</ul>
<p>Подберём дом под ваш срок переезда: <a href="{PHONE_TEL}">позвоните в агентство</a>.</p>
"""
    faq = [(f"Когда сдача ЖК «{n}»?", (f"По данным застройщика на {d['checked']}: " + "; ".join(f"{h['house']} — {h['completion']}" for h in known) + ".") if known else f"Срок по нашей карточке: {z['term']}. Точный срок по каждому дому уточним по проектной декларации."),
           ("Что будет, если срок сдачи перенесут?", "Деньги на эскроу-счёте застройщик не получит, пока дом не сдан. Права покупателя при переносе срока прописаны в договоре долевого участия и в законе 214-ФЗ. Проверим договор до подписания."),
           (f"В каком доме ЖК «{n}» можно получить ключи раньше?", (f"Ближайший срок по данным застройщика: {soon['house']}, {soon['completion']}. Свободно {soon['count']} квартир." if soon else "Уточним у застройщика и скажем на звонке.")),
           ("Сколько стоит ваша помощь?", "Подбор квартиры и сопровождение сделки под ключ без комиссии: покупатель нам ничего не платит.")]
    _sub_page(z, "sroki-sdachi", f"Сроки сдачи ЖК «{n}» в Чите по домам",
              f"Когда сдача ЖК «{n}»: сроки по каждому дому по данным застройщика на {d['checked']}, сколько квартир свободно и почём. Подбор без комиссии.",
              f"Сроки сдачи ЖК «{n}»", f"Когда сдаётся каждый дом ЖК «{n}» и где ещё есть квартиры. Подберём дом под ваш срок переезда.",
              content, faq)

    # ---------- Ипотека ----------
    has_monthly = any(t["monthly_min"] for t in types)
    head = "<th>Тип квартиры</th><th>Цена от</th><th>Первый взнос 20%</th>" + ("<th>Платёж по расчёту застройщика</th>" if has_monthly else "")
    trs = "".join(f"<tr><td>{e(t['type'])}</td><td>{mln(t['price_min'])}</td><td>от {rub(round(t['price_min'] * 0.2, -3))}</td>"
                  + (f"<td>{('от ' + rub(round(t['monthly_min'], -1)) + ' в месяц') if t['monthly_min'] else '—'}</td>" if has_monthly else "") + "</tr>" for t in types)
    banks = ""
    if d.get("banks"):
        lis = "".join(f"<li><b>{e(p)}</b>: {e(', '.join(b))}</li>" for p, b in sorted(d["banks"].items()))
        banks = f"<h2>Банки и программы в ЖК «{e(n)}»</h2><p>По данным застройщика, квартиры в ЖК можно купить в ипотеку по таким программам:</p><ul>{lis}</ul><p>Подаём заявки сразу в несколько банков, чтобы выбрать лучшее одобрение.</p>"
    ways = ""
    if d.get("purchase"):
        ways = "<h2>Способы покупки у застройщика</h2><ul>" + "".join(f"<li>{e(w.capitalize())}</li>" for w in d["purchase"]) + "</ul><p>Если ипотека не подходит, сравним её с рассрочкой: что выйдет дешевле с учётом первого взноса и срока сдачи.</p>"
    cheapest = min(types, key=lambda t: t["price_min"])
    content = f"""
<p>Самая доступная квартира в ЖК «{e(n)}» сейчас: {e(cheapest['type'].split(' (')[0].lower())} за {mln(cheapest['price_min'])}. Минимальный первый взнос по большинству программ от 20%, это около {rub(round(cheapest['price_min'] * 0.2, -3))}. Первый взнос можно закрыть материнским капиталом.</p>
<h2>Сколько нужно на первый взнос</h2>
<div class="tw"><table class="t"><tr>{head}</tr>{trs}</table></div>
<p class="small">Первый взнос посчитан как 20% от минимальной цены. У льготных программ есть лимит суммы кредита: если квартира дороже, разницу вносят сверху. {'Платёж застройщик считает на своём сайте по своим условиям, ваш зависит от программы, банка и срока.' if has_monthly else ''}</p>
{banks}
<h2>Какие программы подходят</h2>
<ul>
<li><a href="/semeynaya-ipoteka-chita.html">Семейная ипотека</a>: для семей с детьми, ставка ниже базовой.</li>
<li><a href="/dalnevostochnaya-ipoteka-chita.html">Дальневосточная ипотека</a>: действует в Чите, потому что Забайкалье входит в ДФО.</li>
<li><a href="/voennaya-ipoteka-chita.html">Военная ипотека</a>: для участников НИС.</li>
<li>Базовая ипотека: если льготные программы не подходят.</li>
<li><a href="/matkapital-novostroyka-chita.html">Материнский капитал</a> и жилищные сертификаты: на первый взнос или погашение.</li>
</ul>
{ways}
<h2>Как мы помогаем с ипотекой</h2>
<ol class="steps">
<li>Проверяем, под какие программы вы подходите.</li>
<li>Подбираем квартиру в ЖК «{e(n)}», которую банк примет под нужную программу.</li>
<li>Готовим документы и подаём заявки в несколько банков.</li>
<li>Сопровождаем сделку под ключ: договор, регистрация, ключи.</li>
</ol>
<p class="small">Ставки и условия программ меняются, актуальные проверяем в день обращения. Решение по ипотеке принимает банк.</p>
"""
    faq = [(f"Можно ли купить квартиру в ЖК «{n}» в ипотеку?", "Да. Работаем с семейной, дальневосточной, военной и базовой ипотекой, помогаем получить одобрение."),
           (f"Какой первый взнос нужен в ЖК «{n}»?", f"Обычно от 20% цены. Для самой доступной квартиры ({cheapest['type'].split(' (')[0].lower()} за {mln(cheapest['price_min'])}) это около {rub(round(cheapest['price_min'] * 0.2, -3))}. Первый взнос можно внести материнским капиталом."),
           (f"Какие банки дают ипотеку в ЖК «{n}»?", ("По данным застройщика: " + ", ".join(sorted({b for v in d['banks'].values() for b in v})) + ". Подаём заявки сразу в несколько банков.") if d.get("banks") else "Застройщик аккредитован в крупных банках. Подаём заявки сразу в несколько, чтобы выбрать лучшее одобрение."),
           ("Сколько стоит помощь с одобрением ипотеки?", "Нисколько: подбор квартиры, помощь с одобрением и сопровождение сделки без комиссии, покупатель нам ничего не платит.")]
    _sub_page(z, "ipoteka", f"Ипотека в ЖК «{n}» (Чита): первый взнос, программы, банки",
              f"Ипотека в ЖК «{n}»: первый взнос от {rub(round(cheapest['price_min'] * 0.2, -3))}, семейная, дальневосточная, военная ипотека, маткапитал. Поможем получить одобрение без комиссии.",
              f"Ипотека в ЖК «{n}»", f"Посчитаем первый взнос, подберём программу и банк, поможем получить одобрение на квартиру в ЖК «{n}». Без комиссии.",
              content, faq)
