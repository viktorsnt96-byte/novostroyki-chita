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
