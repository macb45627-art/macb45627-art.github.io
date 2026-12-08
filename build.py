#!/usr/bin/env python3
"""Genera el sitio estático Pit y Diamante. Uso: SITE_URL=https://tu-dominio.com python3 build.py"""
import json, os, math, shutil, html
from pathlib import Path
from urllib.parse import quote
from PIL import Image, ImageDraw, ImageFont

R = Path(__file__).parent
OUT = R / "dist"
S = json.load(open(R/"site.json", encoding="utf-8"))
URL = os.environ.get("SITE_URL", S["url"]).rstrip("/")
D = json.load(open(R/"data/articles.json", encoding="utf-8"))
A = sorted(D["articles"], key=lambda a: a["iso"], reverse=True)
RES = json.load(open(R/"data/results.json", encoding="utf-8"))
RF, RM = RES["results_f1"], RES["results_motogp"]
for _a in A: _a["facts"] = [x.split("|", 1) if isinstance(x, str) else x for x in _a["facts"]]
CAT = {"f1": "Fórmula 1", "moto": "MotoGP", "mlb": "MLB"}
SLUG = {"f1": "f1", "moto": "motogp", "mlb": "mlb"}
MES = ["enero","febrero","marzo","abril","mayo","junio","julio","agosto","septiembre","octubre","noviembre","diciembre"]
e = html.escape

def dl(i):
    y, m = i[:4], int(i[5:7])
    return f"{int(i[8:10])} de {MES[m-1]} de {y}" if len(i) == 10 else f"{MES[m-1]} de {y}"
def words(a): return sum(len(b["p"].split()) for b in a["body"])
def mins(a): return max(1, math.ceil(words(a)/200))
def clip(t, n=158): return t if len(t) <= n else t[:n-1].rsplit(" ", 1)[0] + "…"
def img(a): return a["image"] and f"assets/img/{a['image']}" or f"assets/img/{a['id']}.svg"
def ogimg(a): return f"assets/og/{a['id']}.png"
def credit(a): return a["credit"] or "Ilustración generada para Pit y Diamante. No es una fotografía del acontecimiento."
GR = {"f1": ((230,132,110),(132,97,112)), "moto": ((112,146,156),(132,97,112)), "mlb": ((230,132,110),(142,132,133))}

def svg(a, n):
    c1, c2 = GR[a["sport"]]; k = "#121212"
    ang = 120 + (n*17) % 70
    x2 = 50 + 50*math.cos(math.radians(ang)); y2 = 50 + 50*math.sin(math.radians(ang))
    if a["sport"] == "f1":
        m = f'<path d="M20 128L64 118L112 100L152 94L196 102L256 112L300 120L300 130L20 130Z" fill="{k}"/><circle cx="82" cy="132" r="17" fill="{k}"/><circle cx="246" cy="132" r="17" fill="{k}"/><rect x="264" y="128" width="40" height="5" fill="{k}"/><rect x="18" y="96" width="28" height="6" fill="{k}"/><rect x="30" y="100" width="4" height="20" fill="{k}"/><path d="M0 154H320M20 164H220" stroke="{k}" stroke-opacity=".25" stroke-width="3"/>'
    elif a["sport"] == "moto":
        m = f'<g fill="none" stroke="{k}" stroke-width="7" stroke-linecap="round"><circle cx="92" cy="124" r="26"/><circle cx="244" cy="124" r="26"/><path d="M92 124L140 86H192L244 124M146 86L162 124H196M178 86L202 62L228 66"/></g><ellipse cx="168" cy="64" rx="24" ry="14" fill="{k}"/><path d="M0 158H320" stroke="{k}" stroke-opacity=".25" stroke-width="3"/>'
    else:
        m = f'<g transform="translate(55 6) scale(.92)"><path d="M160 28L252 100L160 172L68 100Z" fill="none" stroke="{k}" stroke-width="6"/><g fill="{k}"><rect x="150" y="18" width="20" height="20"/><rect x="242" y="90" width="20" height="20"/><rect x="58" y="90" width="20" height="20"/></g><circle cx="160" cy="100" r="16" fill="#fff"/><path d="M150 92q8 8 0 16M170 92q-8 8 0 16" stroke="#c0392b" stroke-width="2" fill="none"/></g>'
    fs = 30 if len(a["badge"]) > 4 else 46
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 320 180" width="640" height="360" role="img" aria-labelledby="t"><title id="t">{e(CAT[a["sport"]])}: {e(a["badge"])}</title>'
            f'<defs><linearGradient id="g" x1="{100-x2:.0f}%" y1="{100-y2:.0f}%" x2="{x2:.0f}%" y2="{y2:.0f}%"><stop offset="0" stop-color="rgb{c1}"/><stop offset="1" stop-color="rgb{c2}"/></linearGradient></defs>'
            f'<rect width="320" height="180" fill="url(#g)"/><text x="16" y="52" font-family="Arial,Helvetica,sans-serif" font-size="{fs}" font-weight="800" fill="{k}">{e(a["badge"])}</text>{m}</svg>')

def og(a, path):
    W, H = 1200, 630; c1, c2 = GR[a["sport"]]
    im = Image.new("RGB", (W, H)); d = ImageDraw.Draw(im)
    for x in range(W):
        t = x/W; d.line([(x, 0), (x, H)], fill=tuple(int(c1[i]+(c2[i]-c1[i])*t) for i in range(3)))
    FT = str(R/"fonts/LiberationSans-Bold.ttf")
    f1 = ImageFont.truetype(FT, 200 if len(a["badge"]) <= 4 else 110); f2 = ImageFont.truetype(FT, 40); f3 = ImageFont.truetype(FT, 34)
    d.text((60, 50), a["badge"], font=f1, fill=(18,18,18))
    d.text((60, 470), CAT[a["sport"]].upper(), font=f2, fill=(18,18,18))
    d.text((60, 530), clip(a["title"], 62), font=f3, fill=(18,18,18))
    d.text((W-330, 570), "Pit y Diamante", font=f2, fill=(18,18,18))
    im.save(path, optimize=True)

def P(depth): return "../"*depth or "./"

def layout(title, desc, body, depth, path, active="", image=None, ld=None, typ="website", robots=""):
    p = P(depth); can = f"{URL}/{path}"
    im = f"{URL}/{image}" if image else ""
    nav = [("Inicio", "", ""), ("MLB", "mlb/", "mlb"), ("MotoGP", "motogp/", "moto"), ("Fórmula 1", "f1/", "f1"), ("Análisis", "analisis/", "analisis")]
    nv = "".join(f'<li><a href="{p}{h}"{" aria-current=\"page\"" if (k==active and (k!="" or path=="")) else ""}>{n}</a></li>' for n, h, k in nav)
    soc = "".join(f'<a href="{e(u)}" rel="noopener">{n}</a>' for n, u in S["social"].items() if u)
    tags = (f'<meta property="og:image" content="{e(im)}"><meta name="twitter:card" content="summary_large_image">' if im else '<meta name="twitter:card" content="summary">')
    jl = f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>' if ld else ""
    return f'''<!DOCTYPE html>
<html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title><meta name="description" content="{e(desc)}"><link rel="canonical" href="{can}">{('<meta name="robots" content="'+robots+'">') if robots else ""}
<meta property="og:site_name" content="{S['name']}"><meta property="og:locale" content="es_ES"><meta property="og:type" content="{typ}"><meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><meta property="og:url" content="{can}">{tags}
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns=%27http://www.w3.org/2000/svg%27 viewBox=%270 0 100 100%27%3E%3Ctext y=%27.9em%27 font-size=%2790%27%3E%F0%9F%8F%81%3C/text%3E%3C/svg%3E">
<script>try{{var t=localStorage.getItem("pyd-theme");if(t)document.documentElement.dataset.theme=t}}catch(e){{}}</script>
<link rel="stylesheet" href="{p}assets/css/site.css">{jl}</head><body>
<a class="skip" href="#main">Saltar al contenido</a>
<header class="top"><div class="wrap bar"><a class="brand" href="{p}">Pit y Diamante</a><nav aria-label="Principal"><ul>{nv}</ul></nav>
<form class="sf" action="{p}buscar/" role="search"><input type="search" name="q" placeholder="Buscar noticias" aria-label="Buscar noticias"><button type="submit">Buscar</button></form>
<button class="tg" id="theme" type="button" aria-label="Cambiar entre modo claro y oscuro">Claro / Oscuro</button><div class="soc">{soc}</div></div></header>
<main id="main">{body}</main>
<footer><div class="wrap"><div class="cols"><div><h2>Pit y Diamante</h2><p>{e(S['description'])}</p></div>
<div><h2>Secciones</h2><ul><li><a href="{p}mlb/">MLB</a></li><li><a href="{p}motogp/">MotoGP</a></li><li><a href="{p}f1/">Fórmula 1</a></li><li><a href="{p}analisis/">Análisis</a></li></ul></div>
<div><h2>El medio</h2><ul><li><a href="{p}sobre-nosotros/">Sobre nosotros</a></li><li><a href="{p}contacto/">Contacto</a></li><li><a href="{p}privacidad/">Privacidad y cookies</a></li><li><a href="{p}favoritos/">Mis favoritos</a></li><li><a href="{p}sitemap.xml">Mapa del sitio</a></li></ul></div></div>
<p>© 2026 Pit y Diamante. Datos y fuentes enlazados en cada noticia.</p></div></footer>
<script src="{p}assets/js/site.js" defer></script></body></html>'''

def card(a, p):
    return (f'<article class="card {a["sport"]}"><a href="{p}noticias/{a["id"]}/" tabindex="-1" aria-hidden="true"><img src="{p}{img(a)}" alt="" width="640" height="360" loading="lazy"></a>'
            f'<div class="cb"><p class="meta"><span class="cat">{CAT[a["sport"]]}</span> · <time datetime="{a["iso"]}">{dl(a["iso"])}</time></p>'
            f'<h3><a href="{p}noticias/{a["id"]}/">{e(a["title"])}</a></h3><p>{e(a["lede"])}</p></div></article>')
def grid(L, p): return f'<div class="grid">{"".join(card(a, p) for a in L)}</div>'
def table(H, rows): return '<div class="scroll"><table><thead><tr>'+"".join(f"<th>{h}</th>" for h in H)+'</tr></thead><tbody>'+"".join("<tr>"+"".join(f"<td>{e(c)}</td>" for c in r)+"</tr>" for r in rows)+'</tbody></table></div>'
def write(path, content):
    f = OUT/path; f.parent.mkdir(parents=True, exist_ok=True); f.write_text(content, encoding="utf-8")

def newsletter(p):
    act = S["newsletter_action"]
    f = (f'<form action="{e(act)}" method="post"><label for="nle">Tu correo</label> <input id="nle" type="email" name="email" required> <button class="pill" type="submit">Suscribirme</button></form>' if act else '<p>El boletín estará disponible próximamente.</p>')
    return f'<section class="nl" aria-labelledby="nlh"><h2 id="nlh">Boletín de Pit y Diamante</h2><p>Las noticias más importantes de F1, MotoGP y MLB en tu correo.</p>{f}</section>'

# ---------- imágenes ----------
(OUT/"assets/img").mkdir(parents=True, exist_ok=True); (OUT/"assets/og").mkdir(parents=True, exist_ok=True)
for n, a in enumerate(A):
    write(f"assets/img/{a['id']}.svg", svg(a, n)); og(a, OUT/ogimg(a))
shutil.copytree(R/"assets/css", OUT/"assets/css", dirs_exist_ok=True); shutil.copytree(R/"assets/js", OUT/"assets/js", dirs_exist_ok=True)
if (R/"assets/img").exists(): shutil.copytree(R/"assets/img", OUT/"assets/img", dirs_exist_ok=True)

# ---------- portada ----------
def home():
    p = P(0); H = next(a for a in A if a.get("hero")) if any(a.get("hero") for a in A) else A[0]
    rest = [a for a in A if a is not H]
    hero = (f'<section class="wrap hero {H["sport"]}"><div><p class="meta"><span class="cat">{CAT[H["sport"]]}</span> · <time datetime="{H["iso"]}">{dl(H["iso"])}</time> · {e(H["author"])}</p><h1>{e(H["title"])}</h1><p class="lede">{e(H["lede"])}</p><a class="pill" href="{p}noticias/{H["id"]}/">Leer noticia</a></div>'
            f'<img src="{p}{img(H)}" alt="Ilustración de la noticia: {e(H["title"])}" width="640" height="360"></section>')
    sec = "".join(f'<section class="wrap sec {k}"><div class="sh"><h2>{CAT[k]}</h2><a href="{p}{SLUG[k]}/">Ver toda la sección</a></div>{grid([a for a in rest if a["sport"]==k][:3], p)}</section>' for k in ("mlb", "moto", "f1"))
    dest = [a for a in rest if a["featured"]][:3]
    ana = [a for a in rest if a["analysis"]][:3]
    nxt = '<div class="two"><div class="box"><h3>MLB</h3><p>El cierre patronal iniciado el 2 de diciembre condiciona el mercado de agentes libres y amenaza la temporada 2027.</p></div><div class="box"><h3>MotoGP</h3><p>En 2027 llega una nueva generación de motos tras el final de la era de los 1000 cc, sin Márquez en pista.</p></div></div>'
    b = (hero + f'<section class="wrap sec"><h2>Últimas noticias</h2>{grid(rest[:6], p)}</section>' + sec +
         f'<section class="wrap sec"><h2>Destacadas de la redacción</h2>{grid(dest, p)}</section>'
         f'<section class="wrap sec"><div class="sh"><h2>Análisis</h2><a href="{p}analisis/">Ver todos</a></div>{grid(ana, p)}</section>'
         f'<section class="wrap sec"><h2>Lo que viene</h2>{nxt}</section><div class="wrap">{newsletter(p)}</div>')
    ld = {"@context": "https://schema.org", "@type": "WebSite", "name": S["name"], "url": URL, "inLanguage": "es", "potentialAction": {"@type": "SearchAction", "target": f"{URL}/buscar/?q={{q}}", "query-input": "required name=q"}}
    write("index.html", layout("Pit y Diamante · Noticias de F1, MotoGP y MLB", S["description"], b, 0, "", "", ogimg(H), ld))
home()

# ---------- secciones ----------
PRO = {"f1": [("Kimi Antonelli", "Campeón del mundo con 442 puntos y 10 victorias."), ("Max Verstappen", "Subcampeón con 341 puntos y 5 victorias."), ("George Russell", "Tercero con 292 puntos y 3 victorias."), ("Lando Norris", "Campeón de 2025; ganó en Hungría, Países Bajos y Brasil."), ("Lewis Hamilton y Charles Leclerc", "Una victoria cada uno: Barcelona y Silverstone."), ("Mercedes", "Campeón de constructores, el noveno título de su historia.")],
       "moto": [("Marc Márquez", "Octavo título de MotoGP con 459 puntos y 7 victorias; se retira."), ("Marco Bezzecchi", "Subcampeón con 419 puntos y 7 victorias."), ("Jorge Martín", "Tercero con 416 puntos; ganó en Francia."), ("Pedro Acosta", "Cuarto con 334 puntos; ganó en Austria."), ("Raúl Fernández", "Dos victorias, entre ellas la última de la era de 1000 cc."), ("Aprilia y Ducati", "Aprilia ganó el título de constructores; Ducati, el de pilotos.")],
       "mlb": [("Milwaukee Brewers", "Primera Serie Mundial de su historia."), ("Tampa Bay Rays", "Finalistas; perdieron 4-1 la serie."), ("Venezuela", "Primer Clásico Mundial, con MVP para Maikel García."), ("Eugenio Suárez", "Su doble en la novena decidió la final del Clásico."), ("Kaima Taira", "Líder de efectividad de la NPB, en el sistema de posteo."), ("MLBPA y la liga", "Enfrentadas por el tope salarial; hay cierre patronal.")]}
STAND = {"f1": ("Pilotos", ["Antonelli · 442", "Verstappen · 341", "Russell · 292"], "Constructores", ["Mercedes (campeón)", "Ferrari · 545", "Red Bull · 485", "McLaren · 484"]),
         "moto": ("Pilotos", ["Márquez · 459", "Bezzecchi · 419", "Martín · 416", "Acosta · 334"], "Constructores", ["Aprilia (campeón)", "Ducati"])}
def sport(k):
    p = P(1); L = [a for a in A if a["sport"] == k]
    top = (f'<section class="bandp {k}"><div class="wrap"><span class="tag">2026</span><h1>{CAT[k]}</h1><p>Noticias, resultados y análisis de {CAT[k]} en 2026.</p></div></section>')
    b = top + f'<section class="wrap sec"><h2>Últimas noticias</h2>{grid(L, p)}</section>'
    if k in STAND:
        s = STAND[k]
        b += f'<section class="wrap sec"><h2>Clasificación final 2026</h2><div class="two"><div class="box"><h3>{s[0]}</h3><ol>{"".join(f"<li>{e(x)}</li>" for x in s[1])}</ol></div><div class="box"><h3>{s[2]}</h3><ol>{"".join(f"<li>{e(x)}</li>" for x in s[3])}</ol></div></div></section>'
        H = ["Ronda","Gran Premio","Fecha","Ganador","Equipo","2.º","3.º"] if k == "f1" else ["Ronda","Gran Premio","Fecha","Ganador","Sprint","Pole"]
        nota = "No he podido confirmar el segundo y el tercer puesto del GP de Qatar. Bahréin se disputó en Sepang." if k == "f1" else "El GP de Australia se canceló."
        b += f'<section class="wrap sec"><h2>Calendario y resultados 2026</h2>{table(H, RF if k=="f1" else RM)}<p class="meta">{nota} Calendario de 2027: pendiente de publicarse en esta web.</p></section>'
    else:
        b += '<section class="wrap sec"><h2>Hitos de 2026</h2>' + table(["Fecha","Evento","Resultado"], [["17 mar","Clásico Mundial","Venezuela 3, Estados Unidos 2"],["28 oct","Serie Mundial","Brewers 4, Rays 1 (juego 5)"],["30 oct","Mercado japonés","Kaima Taira, en posteo"],["2 dic","Convenio colectivo","Cierre patronal de la MLB"]]) + '<p class="meta">Esta edición no incluye clasificaciones de la temporada regular de MLB.</p></section>'
    b += f'<section class="wrap sec"><h2>Protagonistas de 2026</h2><div class="two">{"".join(f"<div class=box><h3>{e(n)}</h3><p>{e(t)}</p></div>" for n, t in PRO[k])}</div></section>'
    an = [a for a in L if a["analysis"]]
    if an: b += f'<section class="wrap sec"><h2>Análisis</h2>{grid(an, p)}</section>'
    write(f"{SLUG[k]}/index.html", layout(f"{CAT[k]}: noticias, resultados y análisis | Pit y Diamante", f"Últimas noticias, resultados y análisis de {CAT[k]} en 2026.", b, 1, f"{SLUG[k]}/", k, ogimg(L[0])))
for k in CAT: sport(k)
def analisis():
    p = P(1); L = [a for a in A if a["analysis"]]
    b = f'<section class="bandp"><div class="wrap"><span class="tag">Análisis</span><h1>Análisis</h1><p>Balances de temporada y piezas de contexto. Todavía no publicamos artículos de opinión ni entrevistas.</p></div></section><section class="wrap sec">{grid(L, p)}</section>'
    write("analisis/index.html", layout("Análisis de F1, MotoGP y MLB | Pit y Diamante", "Balances de temporada y análisis de Fórmula 1, MotoGP y MLB.", b, 1, "analisis/", "analisis", ogimg(L[0])))
analisis()

# ---------- artículos ----------
for a in A:
    p = P(2); pth = f"noticias/{a['id']}/"; u = f"{URL}/{pth}"
    rel = sorted([x for x in A if x is not a], key=lambda x: (-(x["sport"] == a["sport"]) * 10 - len(set(x["tags"]) & set(a["tags"])) * 3, x["iso"]), reverse=False)[:3]
    sh = [("X", f"https://twitter.com/intent/tweet?text={quote(a['title'])}&url={quote(u)}"), ("Facebook", f"https://www.facebook.com/sharer/sharer.php?u={quote(u)}"), ("WhatsApp", f"https://wa.me/?text={quote(a['title']+' '+u)}")]
    shb = "".join(f'<a class="pill ghost sm" href="{x}" rel="noopener">{n}</a>' for n, x in sh) + f'<button class="pill ghost sm" type="button" data-copy="{u}">Copiar enlace</button><button class="pill ghost sm" id="fav" type="button" data-id="{a["id"]}" aria-pressed="false">Guardar en favoritos</button>'
    facts = '<div class="facts">' + "".join(f"<div><small>{e(k)}</small><strong>{e(v)}</strong></div>" for k, v in a["facts"]) + "</div>"
    body = "".join(f'<h2>{e(s["h"])}</h2><p>{e(s["p"])}</p>' for s in a["body"])
    b = (f'<article class="art"><p class="meta"><a href="{p}{SLUG[a["sport"]]}/"><span class="cat">{CAT[a["sport"]]}</span></a>{" · <a href=%s>Análisis</a>" % (chr(34)+p+"analisis/"+chr(34)) if a["analysis"] else ""}</p>'
         f'<h1>{e(a["title"])}</h1><p class="sub">{e(a["lede"])}</p><div class="by"><span>Por {e(a["author"])}</span><time datetime="{a["iso"]}">{dl(a["iso"])}</time><span>{mins(a)} min de lectura</span></div>'
         f'<figure><img src="{p}{img(a)}" alt="Ilustración de la noticia: {e(a["title"])}" width="640" height="360"><figcaption>{e(credit(a))}</figcaption></figure>'
         f'<h2 style="margin-top:8px">Datos clave</h2>{facts}{body}<p class="src">Fuente: <a href="{e(a["source"]["url"])}" rel="noopener">{e(a["source"]["name"])}</a>. Texto elaborado con asistencia de IA a partir de las fuentes citadas.</p>'
         f'<div class="share" aria-label="Compartir">{shb}</div><p><a href="{p}{SLUG[a["sport"]]}/">← Volver a {CAT[a["sport"]]}</a></p></article>'
         f'<section class="wrap sec"><h2>Noticias relacionadas</h2>{grid(rel, p)}</section>')
    ld = {"@context": "https://schema.org", "@type": "NewsArticle", "headline": a["title"], "description": a["lede"], "datePublished": a["iso"], "dateModified": a["iso"], "inLanguage": "es", "articleSection": CAT[a["sport"]], "keywords": ", ".join(a["tags"]), "author": {"@type": "Organization", "name": a["author"]}, "publisher": {"@type": "Organization", "name": S["name"]}, "image": [f"{URL}/{ogimg(a)}"], "mainEntityOfPage": u}
    write(pth+"index.html", layout(f'{a["title"]} | Pit y Diamante', clip(a["lede"]), b, 2, pth, a["sport"] if False else "", ogimg(a), ld, "article"))

# ---------- búsqueda, favoritos y páginas legales ----------
def srch(path, title, mode, intro):
    p = P(1)
    fl = '' if mode == "fav" else f'<div class="flt"><input id="q" type="search" placeholder="Buscar" aria-label="Texto a buscar"><select id="sp" aria-label="Deporte"><option value="">Todos los deportes</option><option value="f1">Fórmula 1</option><option value="moto">MotoGP</option><option value="mlb">MLB</option></select><label>Desde <input id="fr" type="date"></label><label>Hasta <input id="to" type="date"></label></div>'
    b = f'<section class="lg" style="max-width:900px"><h1>{title}</h1><p>{intro}</p>{fl}<div id="results" data-base="{p}" data-mode="{mode}" aria-live="polite"></div></section>'
    write(path+"index.html", layout(f"{title} | Pit y Diamante", intro, b, 1, path, "", None, None, "website", "noindex"))
srch("buscar/", "Buscador de noticias", "all", "Busca por texto y filtra por deporte y fecha.")
srch("favoritos/", "Mis favoritos", "fav", "Las noticias que has guardado en este navegador.")
def page(path, title, desc, inner):
    write(path+"index.html", layout(f"{title} | Pit y Diamante", desc, f'<section class="lg"><h1>{title}</h1>{inner}</section>', 1, path))
page("sobre-nosotros/", "Sobre nosotros", "Qué es Pit y Diamante y cómo trabajamos.", "<p>Pit y Diamante es un medio digital en español sobre Fórmula 1, MotoGP y MLB. Publicamos noticias, resultados y análisis, y enlazamos la fuente de cada información.</p><h2>Cómo trabajamos</h2><ul><li>Los textos se elaboran con asistencia de IA (Claude, de Anthropic) a partir de fuentes citadas en cada noticia.</li><li>No inventamos resultados, declaraciones ni fichajes. Si un dato no está confirmado, lo indicamos.</li><li>Las imágenes son ilustraciones generadas para el medio, no fotografías de agencia, salvo que el pie de foto indique otra cosa.</li></ul>")
fa = S["contact_form_action"]; em = S["email"]
ct = (f'<form action="{e(fa)}" method="post"><p><label>Nombre<br><input name="name" required></label></p><p><label>Correo<br><input type="email" name="email" required></label></p><p><label>Mensaje<br><textarea name="message" rows="5" required></textarea></label></p><button class="pill" type="submit">Enviar</button></form>' if fa else (f'<p>Escríbenos a <a href="mailto:{e(em)}">{e(em)}</a>.</p>' if em else "<p>El canal de contacto estará disponible próximamente.</p>"))
page("contacto/", "Contacto", "Cómo contactar con Pit y Diamante.", ct)
page("privacidad/", "Privacidad y cookies", "Política de privacidad y cookies de Pit y Diamante.", "<p>Esta web no utiliza cookies de seguimiento ni herramientas de analítica. Guarda en tu navegador, mediante almacenamiento local, tu preferencia de modo claro u oscuro y la lista de noticias favoritas. Esos datos no se envían a ningún servidor y puedes borrarlos desde los ajustes de tu navegador.</p><p>Si se activa el boletín o el formulario de contacto, tu correo y tu mensaje se envían al servicio configurado por el medio, que los usará solo para responderte o enviarte el boletín. Este texto es una plantilla y debe revisarse cuando se añadan servicios nuevos (analítica, publicidad, suscripciones).</p>")

# ---------- SEO: índice, sitemap, robots, 404 ----------
write("search-index.json", json.dumps([{"id": a["id"], "t": a["title"], "l": a["lede"], "s": a["sport"], "c": CAT[a["sport"]], "iso": a["iso"], "g": a["tags"]} for a in A], ensure_ascii=False))
urls = [""] + [f"{SLUG[k]}/" for k in CAT] + ["analisis/", "sobre-nosotros/", "contacto/", "privacidad/"] + [f"noticias/{a['id']}/" for a in A]
last = {a["id"]: a["iso"] for a in A}
write("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + "".join(f"<url><loc>{URL}/{u}</loc>" + (f"<lastmod>{last[u.split('/')[1]]}</lastmod>" if u.startswith("noticias/") else "") + "</url>" for u in urls) + "</urlset>")
write("robots.txt", f"User-agent: *\nAllow: /\nDisallow: /admin/\nSitemap: {URL}/sitemap.xml\n")
write("404.html", layout("Página no encontrada | Pit y Diamante", "La página que buscas no existe.", '<section class="lg"><h1>No hemos encontrado esa página</h1><p><a href="./">Volver a la portada</a></p></section>', 0, "404.html", "", None, None, "website", "noindex"))
(OUT/".nojekyll").write_text("")
if (R/"admin").exists(): shutil.copytree(R/"admin", OUT/"admin", dirs_exist_ok=True)
print("OK", len(A), "artículos →", OUT, "| URL base:", URL)
