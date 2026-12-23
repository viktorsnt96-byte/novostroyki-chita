# Карта внизу главной: офис агентства и ЖК. Выполняется из build.py.
# Точки: (широта, долгота, сторона подписи на ПК, сторона на телефоне: r, l, t, b, bl). Источник координат указан рядом.
# ЖК без подтверждённой точки сюда не добавляем: на карте его не будет.
OFFICE_GEO = (52.031197, 113.497456, "b", "bl")  # Яндекс Карты, ул. Бутина, 8А
GEO = {
    "kenon-riviera-park": (52.063633, 113.387207, "t", "t"),  # Яндекс Карты, просп. Маршала Жукова, 7
    "serebryany-bor": (52.031509, 113.544487, "b", "b"),      # Яндекс Карты, ул. Богдана Хмельницкого
    "sensaciya": (52.058735, 113.469582, "l", "l"),           # Яндекс Карты, 4-й Амурский пер.
    "horoshiy": (52.026566, 113.400688, "b", "t"),            # Яндекс Карты, ул. Магистральная
    "bagulnik": (52.045910, 113.527901, "r", "r"),            # Яндекс Карты, ул. Кайдаловская
    "solnechny-gorod": (52.084176, 113.479822, "t", "r"),     # sg.priroda.dev, Каштакский мкр, 1
    "panamasiti": (52.079349, 113.483263, "r", "b"),          # skejs.ru, мкр. Северный, 69
    "romanovsky": (52.090372, 113.450453, "l", "l"),          # skejs.ru, мкр. Романовский
    "tayozhny": (52.054293, 113.501016, "r", "r"),            # t.priroda.dev, ул. Кочеткова, 76
    "dom-na-zabvo": (52.043333, 113.521628, "l", "l"),        # zabvo.priroda.dev, ул. Токмакова, 30
}

def _karta():
    import json
    pts = [dict(la=la, lo=lo, s=s, sm=sm, n="ЖК «" + z["name"] + "»" if not z["name"].startswith("Дом ") else z["name"],
                d=z["dev"].split(" (")[0], u="zhk/" + z["slug"] + ".html")
           for z in ZHK if z["slug"] in GEO for la, lo, s, sm in [GEO[z["slug"]]]]
    if OFFICE_GEO:
        la, lo, s, sm = OFFICE_GEO
        pts.append(dict(la=la, lo=lo, s=s, sm=sm, n="Надёжный выбор", d="Наш офис: ул. Бутина, 8А", u=YMAPS, o=1))
    data = json.dumps(pts, ensure_ascii=False).replace("<", "\\u003c")
    links = " · ".join(f'<a href="/{p["u"]}">{e(p["n"])}</a>' for p in pts if not p.get("o"))
    return f"""<h2 id="karta">Мы и новостройки на карте</h2>
<p>Нажмите на ЖК, чтобы открыть его страницу с ценами и сроками. Красная метка: наш офис, {ADDR}.<span class="touch"> На телефоне двигайте карту двумя пальцами.</span></p>
<div id="map" role="region" aria-label="Карта Читы: офис агентства и ЖК"></div>
<p class="small">На карте: {links}.</p>
<script>
(function(){{
var P={data},box=document.getElementById('map');
function draw(){{
 var w=box.clientWidth<600,m=L.map(box,{{scrollWheelZoom:false,dragging:!L.Browser.mobile,touchZoom:true,zoomSnap:w?0:.25}});
 m.attributionControl.setPrefix('');
 L.tileLayer('https://tile.openstreetmap.org/{{z}}/{{x}}/{{y}}.png',{{maxZoom:19,attribution:'© <a href="https://www.openstreetmap.org/copyright" target="_blank" rel="noopener">OpenStreetMap</a>'}}).addTo(m);
 P.forEach(function(p){{
  var a=document.createElement('a'),d=document.createElement('small');
  a.href=p.u;if(p.o){{a.target='_blank';a.rel='noopener'}}
  a.textContent=w?p.n.replace(/^ЖК «(.*)»$/,'$1'):p.n;d.textContent=p.d;a.appendChild(d);
  var i=document.createElement('div');i.appendChild(a);
  L.marker([p.la,p.lo],{{keyboard:false,zIndexOffset:p.o?1000:0,icon:L.divIcon({{className:'pin '+(w?p.sm:p.s)+(p.o?' nash':''),iconSize:[0,0],html:i.firstChild}})}}).addTo(m);
 }});
 m.fitBounds(P.map(function(p){{return[p.la,p.lo]}}),{{paddingTopLeft:[w?71:90,w?40:60],paddingBottomRight:[w?74:120,w?80:90]}});
}}
function load(){{
 var c=document.createElement('link');c.rel='stylesheet';c.href='vendor/leaflet/leaflet.css';
 document.head.insertBefore(c,document.head.firstChild);
 var s=document.createElement('script');s.src='vendor/leaflet/leaflet.js';
 var n=2,go=function(){{if(!--n)draw()}};c.onload=go;s.onload=go;document.head.appendChild(s);
}}
if('IntersectionObserver'in window){{var o=new IntersectionObserver(function(x){{if(x[0].isIntersecting){{o.disconnect();load()}}}},{{rootMargin:'600px'}});o.observe(box)}}else load();
}})();
</script>"""

KARTA = _karta()

# Мини-карта на странице ЖК: сам ЖК и наш офис. Только для ЖК с точкой в GEO.
def mini_map(z):
    import json
    if z["slug"] not in GEO:
        return ""
    la, lo, s, sm = GEO[z["slug"]]
    n = "ЖК «" + z["name"] + "»" if not z["name"].startswith("Дом ") else z["name"]
    pts = [dict(la=la, lo=lo, s="t", sm="t", n=n, d=z["addr"], u="#karta")]
    ola, olo, os_, osm = OFFICE_GEO
    pts.append(dict(la=ola, lo=olo, s="b", sm="b", n="Надёжный выбор", d="Наш офис: ул. Бутина, 8А", u=YMAPS, o=1))
    data = json.dumps(pts, ensure_ascii=False).replace("<", "\\u003c")
    ya = f"https://yandex.ru/maps/?pt={lo},{la}&z=15&l=map"
    return f"""<h2 id="karta">Где находится ЖК «{e(z['name'])}»</h2>
<p>Чита, {e(z['district'])}, {e(z['addr'])}. Красная метка: наш офис, {ADDR}. <a href="{ya}" rel="noopener" target="_blank">Открыть точку на Яндекс Картах</a>, чтобы построить маршрут.</p>
<div id="map" class="mini" role="region" aria-label="Карта: ЖК «{e(z['name'])}» и офис агентства"></div>
<script>
(function(){{
var P={data},box=document.getElementById('map');
function draw(){{
 var m=L.map(box,{{scrollWheelZoom:false,dragging:!L.Browser.mobile,touchZoom:true}});
 m.attributionControl.setPrefix('');
 L.tileLayer('https://tile.openstreetmap.org/{{z}}/{{x}}/{{y}}.png',{{maxZoom:19,attribution:'© <a href="https://www.openstreetmap.org/copyright" target="_blank" rel="noopener">OpenStreetMap</a>'}}).addTo(m);
 P.forEach(function(p){{
  var a=document.createElement('a'),d=document.createElement('small');
  a.href=p.u;if(p.o){{a.target='_blank';a.rel='noopener'}}
  a.textContent=p.n;d.textContent=p.d;a.appendChild(d);
  L.marker([p.la,p.lo],{{keyboard:false,zIndexOffset:p.o?1000:0,icon:L.divIcon({{className:'pin '+p.s+(p.o?' nash':''),iconSize:[0,0],html:a}})}}).addTo(m);
 }});
 m.fitBounds(P.map(function(p){{return[p.la,p.lo]}}),{{padding:[70,70]}});
}}
function load(){{
 var c=document.createElement('link');c.rel='stylesheet';c.href='../vendor/leaflet/leaflet.css';
 document.head.insertBefore(c,document.head.firstChild);
 var s=document.createElement('script');s.src='../vendor/leaflet/leaflet.js';
 var n=2,go=function(){{if(!--n)draw()}};c.onload=go;s.onload=go;document.head.appendChild(s);
}}
if('IntersectionObserver'in window){{var o=new IntersectionObserver(function(x){{if(x[0].isIntersecting){{o.disconnect();load()}}}},{{rootMargin:'600px'}});o.observe(box)}}else load();
}})();
</script>"""

# Калькулятор платежа по ипотеке на странице ЖК
def calc_html(z):
    import re as _re
    src = (z["rows"][0][1] if z["rows"] else (z["price"] or ""))
    m = _re.search(r"([\d]+(?:,\d+)?) млн", src)
    price = int(float(m.group(1).replace(",", ".")) * 1_000_000) if m else 7_000_000
    src_note = f"Цена подставлена по минимальной цене в ЖК на {z['checked']}." if m else "Свободных квартир сейчас нет, поэтому цена для примера: впишите свою."
    return f"""<h2 id="raschet">Рассчитать платёж по ипотеке</h2>
<div class="card calc" data-price="{price}">
<label>Цена квартиры, ₽<input type="number" inputmode="numeric" name="p" value="{price}" step="10000" min="0"></label>
<label>Первый взнос, ₽<input type="number" inputmode="numeric" name="v" value="{round(price*0.2, -4):.0f}" step="10000" min="0"></label>
<label>Ставка, % годовых<input type="number" inputmode="decimal" name="r" value="6" step="0.1" min="0"></label>
<label>Срок, лет<input type="number" inputmode="numeric" name="t" value="20" step="1" min="1" max="30"></label>
<p class="calc-out">Платёж в месяц: <b>—</b></p>
<p class="small">Расчёт примерный. {src_note} Ставка зависит от программы (семейная, дальневосточная, базовая) и банка; одобрение и итоговые условия даёт банк. Позвоните, и мы подберём программу и посчитаем точно.</p>
<a class="btn" href="{PHONE_TEL}">Позвонить в агентство</a>
</div>
<script>
(function(){{
var c=document.querySelector('.calc');if(!c)return;
function f(n){{return parseFloat(c.querySelector('[name='+n+']').value.replace(',','.'))||0}}
function go(){{
 var s=Math.max(f('p')-f('v'),0),i=f('r')/1200,n=f('t')*12,pm;
 pm=i?s*i/(1-Math.pow(1+i,-n)):s/n;
 c.querySelector('.calc-out b').textContent=(n&&isFinite(pm))?Math.round(pm).toLocaleString('ru-RU')+' ₽':'—';
}}
c.addEventListener('input',go);go();
}})();
</script>"""
