# -*- coding: utf-8 -*-
"""Генератор страниц продуктов: products/<slug>/index.html из products_1..3.py.
Запуск: python3 products/_src/build_pages.py (из корня репозитория landings)."""
import os, sys, html, re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))  # landings/
sys.path.insert(0, HERE)
from products_1 import PRODUCTS as P1
from products_2 import PRODUCTS as P2
from products_3 import PRODUCTS as P3
ALL = P1 + P2 + P3
BY = {p["slug"]: p for p in ALL}

# Google Analytics 4 — вставляется сразу после <head> на каждой странице продукта
GA = """<!-- Google tag (gtag.js) -->
<script async src="https://www.googletagmanager.com/gtag/js?id=G-N5QPPWBTS9"></script>
<script>
  window.dataLayer = window.dataLayer || [];
  function gtag(){dataLayer.push(arguments);}
  gtag('js', new Date());
  gtag('config', 'G-N5QPPWBTS9');
</script>"""

def e(s):
    return html.escape(s, quote=False)

CSS = """
:root{--bg:#FFFFFF;--ink:#101010;--sub:#6E6E6B;--orange:#FF5A00;--tint:#FFF3EC;--panel:#FAFAF8;--line:#ECECEA;--body:'Golos Text',-apple-system,sans-serif}
*{box-sizing:border-box;margin:0;padding:0}
html{scroll-behavior:smooth}
body{background:var(--bg);color:var(--ink);font-family:var(--body);font-size:19px;line-height:1.65;-webkit-font-smoothing:antialiased;overflow-x:hidden}
a{color:inherit;text-decoration:none}
.wrap{max-width:1200px;margin:0 auto;padding:0 32px}
header{position:sticky;top:0;background:rgba(255,255,255,.94);backdrop-filter:blur(10px);border-bottom:1px solid var(--line);z-index:20}
@media (max-width:1024px),(hover:none){header{backdrop-filter:none;-webkit-backdrop-filter:none;background:rgba(255,255,255,.98)}}
.nav{display:flex;align-items:center;justify-content:space-between;gap:32px;height:76px}
.logo img{height:44px;display:block}
.nav-links{display:flex;gap:32px;font-size:15px;color:var(--sub)}
.nav-links a:hover{color:var(--ink)}
.btn{display:inline-flex;align-items:center;justify-content:center;gap:10px;padding:16px 32px;border-radius:100px;font-weight:600;font-size:15.5px;border:1px solid transparent;white-space:nowrap;transition:transform .2s,box-shadow .25s}
.btn-acc{background:var(--orange);color:#fff}
.btn-acc:hover{box-shadow:0 16px 40px rgba(255,90,0,.32);transform:translateY(-2px)}
.btn-line{border-color:#DBDBD8;color:var(--ink)}
.btn-line:hover{border-color:var(--ink)}
.btn-sm{padding:11px 24px;font-size:14px}
.label{font-size:13px;font-weight:600;letter-spacing:.08em;text-transform:uppercase;color:var(--orange);display:block;margin-bottom:22px}
.crumbs{font-size:14px;color:var(--sub);padding-top:28px}
.crumbs a:hover{color:var(--ink)}
h1{font-weight:900;font-size:clamp(34px,4.8vw,64px);line-height:1.05;letter-spacing:0}
h2{font-weight:900;font-size:clamp(28px,3.4vw,46px);line-height:1.1;letter-spacing:0;margin-bottom:14px}
h3{font-weight:900;line-height:1.2;letter-spacing:0}
.hero{padding:40px 0 70px}
.hero .lead{font-size:21px;color:var(--sub);max-width:800px;margin-top:26px}
.hero .cta{display:flex;gap:14px;flex-wrap:wrap;margin-top:34px}
.stats{display:grid;grid-template-columns:repeat(3,1fr);gap:16px;margin-top:48px}
.stat{background:var(--panel);border-radius:20px;padding:24px 26px}
.stat b{display:block;font-weight:900;font-size:clamp(26px,2.6vw,36px);color:var(--orange);line-height:1;margin-bottom:8px}
.stat span{font-size:15.5px;color:#333;line-height:1.35;display:block}
.sec{padding:90px 0}
.sec.alt{background:var(--panel)}
.sec-sub{color:var(--sub);font-size:19px;max-width:720px;margin-bottom:44px}
.pains{display:grid;grid-template-columns:1fr 1fr;gap:18px}
.pain{background:#fff;border:1px solid var(--line);border-radius:22px;padding:28px 30px}
.pain .q{font-size:13px;font-weight:600;letter-spacing:.08em;text-transform:uppercase;color:var(--sub);margin-bottom:10px}
.pain b{display:block;font-size:20px;font-weight:900;line-height:1.25;margin-bottom:12px}
.pain p{font-size:17px;color:#333}
.pain p::before{content:"На самом деле: ";font-weight:700;color:var(--orange)}
.chips{display:flex;flex-wrap:wrap;gap:12px}
.chips span{background:#fff;border:1px solid var(--line);border-radius:100px;padding:12px 20px;font-size:16px;font-weight:600}
.money{background:var(--tint);border-radius:26px;padding:44px 48px;display:grid;grid-template-columns:1fr 1fr;gap:30px;align-items:center;margin-bottom:22px}
.money .big{font-weight:900;font-size:clamp(30px,3.6vw,52px);color:var(--orange);line-height:1.05}
.money .t{font-size:19px;color:#333;margin-top:8px}
.money p{font-size:17px;color:#333}
.vals{display:grid;grid-template-columns:repeat(3,1fr);gap:16px}
.val{background:#fff;border:1px solid var(--line);border-radius:20px;padding:26px 26px}
.val b{display:block;font-size:18px;font-weight:900;margin-bottom:8px}
.val p{font-size:16px;color:#333}
.feat{list-style:none;display:grid;grid-template-columns:1fr 1fr;gap:14px 28px}
.feat li{padding-left:26px;position:relative;font-size:17px;line-height:1.5;color:#222}
.feat li::before{content:"";position:absolute;left:0;top:11px;width:10px;height:10px;border-radius:50%;background:var(--orange)}
.steps{display:grid;grid-template-columns:repeat(5,1fr);gap:14px}
.step{background:#fff;border:1px solid var(--line);border-radius:20px;padding:24px 22px}
.step .k{font-weight:900;color:var(--orange);font-size:24px;line-height:1;margin-bottom:12px}
.step b{display:block;font-size:17px;font-weight:900;margin-bottom:6px}
.step p{font-size:15px;color:#333}
.story{background:#fff;border:1px solid var(--line);border-radius:26px;padding:40px 44px}
.story h3{font-size:clamp(22px,2.4vw,30px);margin-bottom:10px}
.story .ctx{color:var(--sub);font-size:17.5px;margin-bottom:26px}
.story .cols{display:grid;grid-template-columns:1fr 1fr 1fr;gap:18px}
.story .col b{display:block;font-size:13px;font-weight:600;letter-spacing:.08em;text-transform:uppercase;color:var(--sub);margin-bottom:10px}
.story .col p{font-size:16.5px;color:#222}
.story .col.now{background:var(--tint);border-radius:18px;padding:20px 22px}
.story .col.now b{color:var(--orange)}
.qa{display:grid;grid-template-columns:1fr 1fr;gap:16px}
.qa .card{background:#fff;border:1px solid var(--line);border-radius:20px;padding:26px 28px}
.qa .card b{display:block;font-size:18px;font-weight:900;margin-bottom:8px;line-height:1.25}
.qa .card p{font-size:16.5px;color:#333}
.limits{list-style:none;display:grid;gap:10px;max-width:860px}
.limits li{padding-left:26px;position:relative;font-size:17px;color:#333}
.limits li::before{content:"—";position:absolute;left:0;color:var(--orange);font-weight:900}
.proc{display:grid;grid-template-columns:repeat(4,1fr);gap:16px}
.proc .p{background:#fff;border-radius:20px;padding:26px 24px;border:1px solid var(--line)}
.proc .p .k{font-weight:900;color:var(--orange);font-size:24px;line-height:1;margin-bottom:12px}
.proc .p b{display:block;font-size:18px;font-weight:900;margin-bottom:6px}
.proc .p p{font-size:15.5px;color:#333}
.note{margin-top:28px;padding:30px 36px;border-radius:22px;background:var(--tint);font-size:18px;max-width:980px}
.note b{font-weight:900}
.rel{display:grid;grid-template-columns:repeat(3,1fr);gap:16px}
.rel a{display:block;background:var(--panel);border-radius:20px;padding:26px 26px;transition:transform .2s}
.rel a:hover{transform:translateY(-3px)}
.rel a .n{font-size:13px;font-weight:600;letter-spacing:.08em;text-transform:uppercase;color:var(--orange);display:block;margin-bottom:10px}
.rel a b{display:block;font-size:19px;font-weight:900;margin-bottom:8px;line-height:1.2}
.rel a p{font-size:15.5px;color:#333}
.rel a .go{display:inline-block;margin-top:14px;color:var(--orange);font-weight:600;font-size:15px;border-bottom:2px solid var(--orange)}
.plink{display:inline-block;color:var(--orange);font-weight:600;font-size:16px;border-bottom:2px solid var(--orange);line-height:1.3}
.final{background:var(--orange);color:#fff;text-align:center}
.final a.slab{display:block;padding:140px 0}
.final h2{font-size:clamp(32px,4.8vw,72px);text-transform:uppercase;margin-bottom:24px;line-height:1.08}
.final p{color:rgba(255,255,255,.85);font-size:18px;max-width:560px;margin:0 auto 40px}
.final .fakebtn{display:inline-flex;align-items:center;gap:10px;padding:21px 48px;border-radius:100px;font-weight:600;font-size:17px;background:#fff;color:var(--orange);box-shadow:0 24px 60px rgba(0,0,0,.18);transition:transform .2s}
.final a.slab:hover .fakebtn{transform:translateY(-3px) scale(1.03)}
.final .sig{margin-top:30px;color:rgba(255,255,255,.75);font-size:14px}
footer{padding:40px 0;font-size:14px;color:var(--sub)}
.foot{display:flex;justify-content:space-between;gap:16px;flex-wrap:wrap}
.foot a{color:var(--orange);font-weight:600}
.rv{opacity:0;transform:translateY(22px);transition:opacity .8s cubic-bezier(.19,.7,.22,1),transform .8s cubic-bezier(.19,.7,.22,1)}
.rv.on{opacity:1;transform:none}
@media(prefers-reduced-motion:reduce){.rv{opacity:1;transform:none;transition:none}}
@media(max-width:1024px){.steps{grid-template-columns:1fr 1fr}.vals{grid-template-columns:1fr 1fr}.proc{grid-template-columns:1fr 1fr}.story .cols{grid-template-columns:1fr}.feat{grid-template-columns:1fr}.rel{grid-template-columns:1fr}}
@media(max-width:680px){
  .wrap{padding:0 20px}.nav-links{display:none}.hero{padding:24px 0 48px}.hero .lead{font-size:18.5px}
  .stats{grid-template-columns:1fr;margin-top:32px}.sec{padding:56px 0}.pains{grid-template-columns:1fr}
  .money{grid-template-columns:1fr;padding:30px 26px}.vals{grid-template-columns:1fr}.steps{grid-template-columns:1fr}
  .qa{grid-template-columns:1fr}.proc{grid-template-columns:1fr}.story{padding:26px 22px}.final a.slab{padding:90px 0}
  .hero .cta .btn{width:100%}
}
"""

PROCESS = [
    ("01", "Разбор", "Смотрим ваш проект и считаем, сколько денег рутина забирает сейчас. План действий получаете в любом случае."),
    ("02", "Пилот", "Запускаем систему на части проекта параллельно с командой, в режиме проверки человеком."),
    ("03", "Запуск", "Разворачиваем на весь проект, настраиваю тексты и правила под ваш стиль."),
    ("04", "Передача", "Два месяца обучаю вашу команду, затем передаю систему полностью — она ваша."),
]

def render(p):
    stats = "".join(f'<div class="stat"><b>{e(v)}</b><span>{e(t)}</span></div>' for v, t in p["stats"])
    pains = "".join(f'<div class="pain"><div class="q">Вы думаете</div><b>{e(q)}</b><p>{e(a)}</p></div>' for q, a in p["pains"])
    chips = "".join(f"<span>{e(t)}</span>" for t in p["triggers"])
    vals = "".join(f'<div class="val"><b>{e(t)}</b><p>{e(d)}</p></div>' for t, d in p["values"])
    feats = "".join(f"<li>{e(f)}</li>" for f in p["features"])
    steps = "".join(f'<div class="step"><div class="k">{i+1:02d}</div><b>{e(t)}</b><p>{e(d)}</p></div>' for i, (t, d) in enumerate(p["how"]))
    s = p["story"]
    story = (f'<div class="story"><h3>{e(s["title"])}</h3><p class="ctx">{e(s["context"])}</p><div class="cols">'
             f'<div class="col"><b>Было</b><p>{e(s["was"])}</p></div>'
             f'<div class="col"><b>Что сделали</b><p>{e(s["did"])}</p></div>'
             f'<div class="col now"><b>Стало</b><p>{e(s["now"])}</p></div></div></div>')
    fears = "".join(f'<div class="card"><b>{e(q)}</b><p>{e(a)}</p></div>' for q, a in p["fears"])
    limits = "".join(f"<li>{e(t)}</li>" for t in p["limits"])
    proc = "".join(f'<div class="p"><div class="k">{k}</div><b>{e(t)}</b><p>{e(d)}</p></div>' for k, t, d in PROCESS)
    rel = ""
    for slug in p["related"]:
        r = BY[slug]
        rel += (f'<a href="../{slug}/"><span class="n">{e(r["n"])}</span><b>{e(r["name"])}</b>'
                f'<p>{e(r["money"][0])} — {e(r["money"][1])}</p><span class="go">Подробнее →</span></a>')
    extra = f'<a class="plink" href="{p["extra"][1]}">{e(p["extra"][0])}</a>' if p.get("extra") else ""
    money_t, money_s = p["money"]
    val_lead = p["values"][0][1]
    return f"""<!DOCTYPE html>
<html lang="ru">
<head>
{GA}
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{e(p["title"])}</title>
<meta name="description" content="{e(p["meta"])}">
<link rel="canonical" href="https://apilsen.com/products/{p["slug"]}/">
<link rel="icon" type="image/png" href="../../schools/assets/favicon.png">
<meta property="og:type" content="website">
<meta property="og:title" content="{e(p["name"])} — aipilsen">
<meta property="og:description" content="{e(p["meta"])}">
<meta property="og:image" content="https://apilsen.com/schools/assets/ivan.jpg">
<meta property="og:url" content="https://apilsen.com/products/{p["slug"]}/">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Golos+Text:wght@400;600;900&display=swap" rel="stylesheet">
<style>{CSS}</style>
</head>
<body>

<header>
  <div class="wrap nav">
    <a class="logo" href="../../schools/" aria-label="aipilsen"><img src="../../schools/assets/logo.png" alt="aipilsen"></a>
    <nav class="nav-links">
      <a href="../../schools/">Главная</a>
      <a href="../">Все продукты</a>
      <a href="../../md-curator/">Для поставщиков</a>
      <a href="../../marketplace/">Для брендов</a>
    </nav>
    <a class="btn btn-acc btn-sm" href="https://t.me/apilsen" target="_blank">Написать в Telegram</a>
  </div>
</header>

<section class="hero"><div class="wrap">
  <div class="crumbs"><a href="../">Продукты</a> · {e(p["group"])}</div>
  <span class="label" style="margin-top:34px">{e(p["n"])}</span>
  <h1>{e(p["name"])}</h1>
  <p class="lead">{e(p["lead"])}</p>
  <div class="cta"><a class="btn btn-acc" href="https://t.me/apilsen" target="_blank">{e(p["cta"])}</a><a class="btn btn-line" href="#value">Что получает собственник</a></div>
  <div class="stats">{stats}</div>
</div></section>

<section class="sec alt" id="why"><div class="wrap rv">
  <span class="label">Зачем это вам</span>
  <h2>Что обычно думают — и что происходит на самом деле</h2>
  <p class="sec-sub">Скрытая рутина выглядит нормой, пока её не посчитать. Четыре мысли, с которых начинается разговор почти с каждым руководителем.</p>
  <div class="pains">{pains}</div>
</div></section>

<section class="sec" id="when"><div class="wrap rv">
  <span class="label">Когда это нужно</span>
  <h2>Ситуации, в которых за этим приходят</h2>
  <p class="sec-sub">Если узнали хотя бы одну — самое время посмотреть систему вживую.</p>
  <div class="chips">{chips}</div>
</div></section>

<section class="sec alt" id="value"><div class="wrap rv">
  <span class="label">Что получает собственник</span>
  <h2>Ценность в деньгах, времени и контроле</h2>
  <div class="money"><div><div class="big">{e(money_t)}</div><div class="t">{e(money_s)}</div></div><p>{e(val_lead)}</p></div>
  <div class="vals">{vals}</div>
</div></section>

<section class="sec" id="what"><div class="wrap rv">
  <span class="label">Что делает система</span>
  <h2>Работающие функции — всё покажу вживую</h2>
  <ul class="feat">{feats}</ul>
</div></section>

<section class="sec alt" id="how"><div class="wrap rv">
  <span class="label">Как это работает</span>
  <h2>Пять шагов — от начала до результата</h2>
  <div class="steps">{steps}</div>
</div></section>

<section class="sec" id="story"><div class="wrap rv">
  <span class="label">История</span>
  <h2>Было → стало</h2>
  {story}
</div></section>

<section class="sec alt" id="fears"><div class="wrap rv">
  <span class="label">Говорим честно</span>
  <h2>Про то, чего все боятся</h2>
  <p class="sec-sub">Эти вопросы задаёт каждый руководитель. Отвечаю прямо.</p>
  <div class="qa">{fears}</div>
  <h3 style="font-size:20px;margin:44px 0 16px">Честные ограничения</h3>
  <ul class="limits">{limits}</ul>
</div></section>

<section class="sec" id="process"><div class="wrap rv">
  <span class="label">Как внедряем</span>
  <h2>Четыре шага — и система полностью ваша</h2>
  <div class="proc">{proc}</div>
  <div class="note"><b>Все системы — автономные.</b> Пульт и исходники остаются у вас, ваша команда управляет системой сама. Вы платите за систему один раз — работает она годами.</div>
</div></section>

<section class="sec alt" id="related"><div class="wrap rv">
  <span class="label">Другие части системы</span>
  <h2>С чем это работает вместе</h2>
  <div class="rel">{rel}</div>
  <p style="margin-top:28px">{extra}{" " if extra else ""}<a class="plink" href="../">Все 14 продуктов на одной странице →</a></p>
</div></section>

<section class="final" id="contact">
  <a class="slab" href="https://t.me/apilsen" target="_blank">
    <div class="wrap">
      <h2>Покажу вживую за 20 минут</h2>
      <p>Разбираем ваш проект, показываю живую систему и считаю, сколько денег она вернёт собственнику. Без обязательств.</p>
      <div><span class="fakebtn">Написать мне в Telegram →</span></div>
      <div class="sig">@apilsen · отвечаю лично, обычно в течение часа</div>
    </div>
  </a>
</section>

<footer>
  <div class="wrap foot">
    <div>© 2026 aipilsen · Иван Уманец — ИИ-системы для школ и бизнеса</div>
    <div><a href="../../schools/">Главная</a> · <a href="../">Все продукты</a> · Telegram: <a href="https://t.me/apilsen">@apilsen</a></div>
  </div>
</footer>

<script>
(function(){{
  var els=[].slice.call(document.querySelectorAll('.rv'));
  function on(el){{el.classList.add('on')}}
  if(!('IntersectionObserver' in window)){{els.forEach(on);return}}
  // верхний отступ огромный: блоки, которые пролистали слишком быстро, тоже проявятся
  var io=new IntersectionObserver(function(es){{es.forEach(function(e){{if(e.isIntersecting){{on(e.target);io.unobserve(e.target)}}}})}},{{rootMargin:'100000px 0px -10% 0px'}});
  els.forEach(function(el){{io.observe(el)}});
}})();
</script>
</body>
</html>
"""

def build_pages():
    for p in ALL:
        d = os.path.join(ROOT, "products", p["slug"])
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, "index.html"), "w", encoding="utf-8") as f:
            f.write(render(p))
        print("page:", p["slug"])

def patch_catalogue():
    path = os.path.join(ROOT, "products", "index.html")
    s = open(path, encoding="utf-8").read()
    s = s.replace("владелец утверждает, а не пишет", "владелец только утверждает")
    for p in ALL:
        slug = p["slug"]
        marker = f'<article class="prod" id="{slug}">'
        i = s.find(marker)
        if i < 0:
            print("catalogue: no article for", slug); continue
        j = s.find("</aside>", i)
        block = s[i:j]
        link = f'<a class="plink" href="{slug}/">Отдельная страница: боли, ценности, история →</a>'
        if link in block:
            continue
        # вставляем ссылку перед первой уже имеющейся plink или перед </aside>
        k = block.find('<a class="plink"')
        if k >= 0:
            block = block[:k] + link + "\n      " + block[k:]
        else:
            block = block + "      " + link + "\n    "
        s = s[:i] + block + s[j:]
    open(path, "w", encoding="utf-8").write(s)
    print("catalogue patched")

def patch_main():
    path = os.path.join(ROOT, "schools", "index.html")
    s = open(path, encoding="utf-8").read()
    n = 0
    for p in ALL:
        old = f'href="../products/#{p["slug"]}"'
        new = f'href="../products/{p["slug"]}/"'
        n += s.count(old)
        s = s.replace(old, new)
    open(path, "w", encoding="utf-8").write(s)
    print("main patched, links:", n)

if __name__ == "__main__":
    build_pages()
    patch_catalogue()
    patch_main()
