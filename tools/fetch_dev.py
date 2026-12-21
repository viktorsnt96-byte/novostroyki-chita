#!/usr/bin/env python3
"""Сборщик данных с сайтов застройщиков. Запуск: python3 tools/fetch_dev.py data/dev.json

Берёт свободные квартиры из открытых API сайтов застройщиков и сводит их в data/dev.json:
по каждому ЖК — дома (корпуса, очереди) со сроком сдачи, типы квартир с минимальной ценой,
площадями, отделкой и (если застройщик считает) ипотечным платежом и первым взносом.

Если сайт застройщика не ответил или вернул подозрительный результат (0 квартир там,
где раньше были десятки, или цены упали больше чем вдвое), данные этого ЖК не меняются:
в файле остаются прошлые, а в поле errors пишется причина. Так сайт не сломается от сбоя у застройщика.
"""
import json, sys, os, re, ssl, datetime, urllib.request

OUT = sys.argv[1] if len(sys.argv) > 1 else "data/dev.json"
UA = "Mozilla/5.0 (compatible; novostroyki-chita.ru price check)"
TODAY = datetime.date.today()
CTX = ssl.create_default_context()

def get(url, data=None, headers=None):
    h = {"User-Agent": UA, "Accept": "application/json"}
    h.update(headers or {})
    body = json.dumps(data).encode() if data is not None else None
    if body:
        h["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=body, headers=h)
    with urllib.request.urlopen(req, timeout=40, context=CTX) as r:
        return json.loads(r.read().decode("utf-8"))

QUARTER = {"I": 1, "II": 2, "III": 3, "IV": 4}

def quarter_label(y, q):
    return f"{q} кв. {y}" if y and q else None

def parse_quarter(s):
    """'IV квартал 2027 года' / '2 кв. 2029' -> (2027, 4)"""
    if not s:
        return None
    m = re.search(r"\b(IV|III|II|I|[1-4])\s*(?:кв|квартал)\S*\s*(\d{4})", s)
    if not m:
        return None
    q = QUARTER.get(m.group(1)) or int(m.group(1))
    return int(m.group(2)), q

# ---------- Типы квартир ----------
def kind(rooms, euro=False, duplex=False):
    """Единые подписи типов. Порядок сортировки — второй элемент."""
    if duplex:
        return ("Двухуровневые", 9)
    if rooms == 0:
        return ("Студии", 0)
    if euro:
        if rooms == 1:
            return ("Студии", 0)  # у Энергожилстроя евро-1 — это студия с нишей под кухню
        return (f"Евро-{rooms} (кухня-гостиная и {'спальня' if rooms == 2 else str(rooms - 1) + ' спальни'})", rooms * 2 - 1)
    return (f"{rooms}-комнатные", rooms * 2)

class Lots:
    """Копит квартиры и сводит их по домам и типам."""
    def __init__(self):
        self.items = []
    def add(self, house, completion, rooms, euro, area, price, finishing=None, monthly=None, initial=None, duplex=False):
        if not price or not area:
            return
        self.items.append(dict(house=house, completion=completion, kind=kind(rooms, euro, duplex),
                               area=float(area), price=float(price), finishing=finishing,
                               monthly=monthly, initial=initial))
    def summary(self):
        houses = {}
        for x in self.items:
            h = houses.setdefault(x["house"], {"house": x["house"], "completion": x["completion"], "count": 0, "types": {}})
            h["count"] += 1
            t = h["types"].setdefault(x["kind"][0], {"type": x["kind"][0], "order": x["kind"][1], "count": 0,
                                                    "price_min": 9e12, "area_min": 9e9, "area_max": 0, "finishing": set(),
                                                    "monthly_min": None, "initial_min": None})
            t["count"] += 1
            if x["price"] < t["price_min"]:
                t["price_min"] = x["price"]
                t["initial_min"] = x["initial"]
            t["area_min"] = min(t["area_min"], x["area"])
            t["area_max"] = max(t["area_max"], x["area"])
            if x["finishing"]:
                t["finishing"].add(x["finishing"])
            if x["monthly"]:
                t["monthly_min"] = min(t["monthly_min"] or 9e12, x["monthly"])
        out = []
        for h in houses.values():
            types = sorted(h["types"].values(), key=lambda t: t["order"])
            for t in types:
                t["finishing"] = sorted(t["finishing"])
                del t["order"]
            h["types"] = types
            out.append(h)
        return sorted(out, key=lambda h: (parse_quarter(h["completion"] or "") or (9999, 9), str(h["house"])))

FIN = {"pre_fine": "предчистовая", "fine": "чистовая", "rough": "черновая", "design": "дизайнерский ремонт",
       "base": "базовая (предчистовая)", "without": "без отделки"}

# ---------- Энергожилстрой (skejs.ru): Романовский, Панамасити ----------
def fetch_skejs(project):
    url, items = f"https://skejs.ru/api/flats/?limit=100&project={project}", []
    while url:
        j = get(url.replace("http://", "https://"))
        items += j["results"]
        url = j.get("next")
    lots, promos = Lots(), set()
    for x in items:
        if x.get("status") != "free":
            continue
        house = x["building_name"].replace("мкр.", "мкр. ").replace("д.", "д. ").replace("  ", " ").strip()
        if house.startswith("мкр. Романовский, д. "):
            house = "дом №" + house.split("д. ")[-1]
        lots.add(house, quarter_label(x.get("completion_year"), x.get("completion_quarter")),
                 x["rooms"], x.get("euro"), x["area"], x["price"],
                 monthly=float(x["mortgage_min_monthly_payment"]) if x.get("mortgage_min_monthly_payment") else None,
                 initial=float(x["mortgage_min_initial_payment"]) if x.get("mortgage_min_initial_payment") else None)
        if x.get("promotion_description"):
            promos.add(x["promotion_description"].strip())
    return dict(source="skejs.ru", houses=lots.summary(), promos=sorted(promos),
                purchase=["ипотека", "рассрочка от застройщика", "оплата наличными"])

# ---------- ГК Основа (zk-sensation.ru): Сенсация ----------
def fetch_gkosnova(obj_id):
    items = get(f"https://api.gkosnova.tech/public/api/v1/building-objects/{obj_id}/properties")["data"]
    lots = Lots()
    for x in items:
        if x.get("status") != "available" or x["layout"]["type"] != "flat":
            continue
        rc = str(x["layout"]["room_count"])
        props = x["properties"] if isinstance(x.get("properties"), dict) else {}
        euro = rc.upper().startswith("E") or props.get("euroformat")
        rooms = int(re.sub(r"\D", "", rc) or 0)
        lots.add(f"корпус {x['building']}", None, rooms, euro and rooms > 1, x["layout"]["area"], x.get("discount_cost") or x["cost"])
    return dict(source="zk-sensation.ru", houses=lots.summary(), promos=[], purchase=[])

# ---------- СЗ ДСК (borserebro.ru): Серебряный бор ----------
def fetch_borserebro():
    items = get("https://borserebro.ru/api/apartments")
    lots = Lots()
    for x in items:
        if x.get("status") not in ("available", "construction"):
            continue
        if x.get("isDuplex") and float(x["area"]) < 80:
            continue  # у двухуровневых квартир отдельной строкой идёт площадь одного уровня
        pq = parse_quarter(x.get("completionDate") or "")
        lots.add(f"дом №{x['house']}", None if not pq else f"{pq[1]} кв. {pq[0]}", x["rooms"], False,
                 x["area"], float(x["price"]) * 1e6 if float(x["price"]) < 1000 else x["price"],
                 finishing=FIN.get(x.get("finishing"), x.get("finishing")), duplex=bool(x.get("isDuplex")))
    houses = lots.summary()
    # срок сдачи указан не у каждой квартиры: берём его у соседних квартир того же дома
    for h in houses:
        if not h["completion"]:
            cs = {parse_quarter(x.get("completionDate") or "") for x in items if f"дом №{x['house']}" == h["house"]} - {None}
            if cs:
                y, q = max(cs)
                h["completion"] = f"{q} кв. {y}"
    banks = {}
    try:
        for m in get("https://borserebro.ru/api/mortgage-offers"):
            banks.setdefault(m["programName"], set()).add(m["bankName"].split(" (")[0])
    except Exception:
        pass
    reports = []
    try:
        for r in get("https://borserebro.ru/api/construction-reports")["data"]:
            reports.append(dict(date=r["date"][:10], title=r["title"], house=r.get("houseNumber")))
    except Exception:
        pass
    promos = []
    try:
        for p in get("https://borserebro.ru/api/promotions"):
            promos.append(f"{p['title']}: {p['description']}")
    except Exception:
        pass
    return dict(source="borserebro.ru", houses=houses, promos=promos, purchase=[],
                banks={k: sorted(v) for k, v in banks.items()}, reports=reports[:12])

# ---------- Природа (sg.priroda.dev, zabvo.priroda.dev, t.priroda.dev) ----------
def fetch_priroda(host, project_id):
    items, off = [], 0
    while True:
        page = get(f"https://{host}/api/realty-filter/custom/real-estates",
                   data={"project_id": project_id, "filters": [{"id": "status", "type": "system", "filter_type": "select", "value": ["free"]}],
                         "order_by": None, "limit": 100, "offset": off}, headers={"X-Host": host})
        items += page
        off += 100
        if len(page) < 100 or off > 3000:
            break
    lots = Lots()
    for x in items:
        if x.get("status") != "free" or (x.get("type") and x["type"] != "flat"):
            continue
        house = x.get("building_number") or "первая очередь"
        lots.add(house, x.get("completion_title"), int(x.get("rooms") or 0), bool(x.get("is_euro")),
                 x["total_area"], x["price"], finishing=FIN.get(x.get("finishing_type")),
                 monthly=x.get("mortgage_payment"))
    return dict(source=host, houses=lots.summary(), promos=[], purchase=["ипотека", "беспроцентная рассрочка от застройщика", "сертификаты и субсидии", "оплата наличными"])

SOURCES = {
    "romanovsky": lambda: fetch_skejs("mkr-romanovskii"),
    "panamasiti": lambda: fetch_skejs("panamasiti"),
    "sensaciya": lambda: fetch_gkosnova(20),
    "serebryany-bor": fetch_borserebro,
    "solnechny-gorod": lambda: fetch_priroda("sg.priroda.dev", "1340f591-6fc2-4b17-9ec8-9a90cb10d5fd"),
    "dom-na-zabvo": lambda: fetch_priroda("zabvo.priroda.dev", "21513f6c-0186-4478-bb23-00dfaa0e716e"),
    "tayozhny": lambda: fetch_priroda("t.priroda.dev", "1f155869-5a8e-4783-a1db-f5e56a9098a9"),
}

def total(d):
    return sum(h["count"] for h in d.get("houses", []))

def min_price(d):
    return min((t["price_min"] for h in d.get("houses", []) for t in h["types"]), default=None)

def main():
    old = {}
    if os.path.exists(OUT):
        old = json.load(open(OUT, encoding="utf-8")).get("zhk", {})
    res, errors = {}, {}
    only = sys.argv[2:]  # можно передать слаги ЖК, чтобы обновить только их
    for slug, fn in SOURCES.items():
        if only and slug not in only:
            if slug in old:
                res[slug] = old[slug]
            continue
        try:
            d = fn()
            prev = old.get(slug)
            if prev and total(prev) >= 10 and total(d) == 0:
                raise ValueError(f"0 квартир, а в прошлый раз было {total(prev)}")
            if prev and min_price(prev) and min_price(d) and min_price(d) < min_price(prev) / 2:
                raise ValueError(f"минимальная цена упала больше чем вдвое: {min_price(prev):.0f} → {min_price(d):.0f}")
            d["checked"] = TODAY.strftime("%d.%m.%Y")
            res[slug] = d
            print(f"{slug}: {total(d)} квартир, от {min_price(d) or 0:,.0f} ₽")
        except Exception as ex:
            errors[slug] = f"{type(ex).__name__}: {ex}"[:300]
            if slug in old:
                res[slug] = old[slug]
            print(f"{slug}: ОШИБКА {errors[slug]}, оставляю прошлые данные")
    os.makedirs(os.path.dirname(OUT) or ".", exist_ok=True)
    json.dump({"zhk": res, "errors": errors}, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1, sort_keys=True)
    if len(errors) == len(SOURCES):
        sys.exit("Не ответил ни один сайт застройщика")

if __name__ == "__main__":
    main()
