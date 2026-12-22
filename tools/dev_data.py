# Подключается из build.py (exec) сразу после списка ZHK.
# Читает data/dev.json (его пишет tools/fetch_dev.py с сайтов застройщиков) и подставляет свежие
# цены и площади в ZHK. Тексты, акции и сроки сдачи в ZHK остаются ручными.
import json as _json, datetime as _dt

DEV_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "dev.json")
DEV = _json.load(open(DEV_PATH, encoding="utf-8"))["zhk"] if os.path.exists(DEV_PATH) else {}

def mln(v):
    s = f"{v / 1e6:.2f}".rstrip("0").rstrip(".")
    return s.replace(".", ",") + " млн ₽"

def rub(v):
    return f"{v:,.0f}".replace(",", " ") + " ₽"

def num(v):
    return (f"{v:.2f}".rstrip("0").rstrip(".")).replace(".", ",")

def area_txt(a0, a1):
    return f"{num(a0)} м²" if abs(a0 - a1) < 0.01 else f"{num(a0)}–{num(a1)} м²"

def dev_types(d):
    """Типы квартир по всему ЖК: тип -> сводка по всем домам."""
    out = {}
    order = []
    for h in d["houses"]:
        for t in h["types"]:
            o = out.get(t["type"])
            if not o:
                o = out[t["type"]] = dict(t, houses=[], finishing=list(t["finishing"]))
                order.append(t["type"])
            else:
                o["count"] += t["count"]
                if t["price_min"] < o["price_min"]:
                    o["price_min"], o["initial_min"] = t["price_min"], t["initial_min"]
                o["area_min"] = min(o["area_min"], t["area_min"])
                o["area_max"] = max(o["area_max"], t["area_max"])
                if t["monthly_min"]:
                    o["monthly_min"] = min(o["monthly_min"] or 9e12, t["monthly_min"])
                o["finishing"] = sorted(set(o["finishing"]) | set(t["finishing"]))
            o["houses"].append(h["house"])
    def key(n):
        if n.startswith("Студи"): return 0
        if n.startswith("Двух"): return 99
        d0 = int("".join(c for c in n if c.isdigit())[:1] or 9)
        return d0 * 2 - (1 if n.startswith("Евро") else 0)
    return [out[n] for n in sorted(order, key=key)]

def dev_total(d):
    return sum(h["count"] for h in d["houses"])

_latest = None
for z in ZHK:
    d = DEV.get(z["slug"])
    if not d:
        continue
    z["dev_data"] = d
    if not d["houses"]:
        continue
    types = dev_types(d)
    z["rows"] = [(t["type"], ("от " if t["count"] > 1 else "") + mln(t["price_min"]), area_txt(t["area_min"], t["area_max"])) for t in types]
    cheap = min(types, key=lambda t: t["price_min"])
    z["price"] = f"{cheap['type'].split(' (')[0].lower()} от {mln(cheap['price_min'])} (от {num(cheap['area_min'])} м²)"
    z["checked"] = d["checked"]
    z["src"], z["srcurl"] = "dev", d["source"]
    z.pop("soldout", None)
    dt = _dt.datetime.strptime(d["checked"], "%d.%m.%Y").date()
    _latest = max(_latest or dt, dt)

if _latest and _latest > _dt.datetime.strptime(CHECK, "%d.%m.%Y").date():
    CHECK = _latest.strftime("%d.%m.%Y")
