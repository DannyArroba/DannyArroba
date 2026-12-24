"""Builds every static graphic in assets/. Run: python scripts/build_assets.py"""
import math
import random

from svgkit import DARK, THEMES, Doc, width




# ---------------------------------------------------------------- 3D figure
def icosahedron():
    """Vertices with a vertex on the Y axis, so a 72 degree turn loops perfectly."""
    v = [(0, 1, 0), (0, -1, 0)]
    r, h = 2 / 5 ** .5, 1 / 5 ** .5
    for i in range(5):
        a = math.radians(72 * i)
        v.append((r * math.cos(a), h, r * math.sin(a)))
        v.append((r * math.cos(a + math.radians(36)), -h, r * math.sin(a + math.radians(36))))
    return v


def edges(v):
    d = lambda a, b: math.dist(v[a], v[b])
    short = min(d(0, i) for i in range(1, len(v)))
    return [(a, b) for a in range(len(v)) for b in range(a) if d(a, b) < short * 1.01]


def project(p, turn, tilt, cx, cy, r):
    x, y, z = p
    a = math.radians(turn)
    x, z = x * math.cos(a) - z * math.sin(a), x * math.sin(a) + z * math.cos(a)
    t = math.radians(tilt)
    y, z = y * math.cos(t) - z * math.sin(t), y * math.sin(t) + z * math.cos(t)
    x, y = x * math.cos(.3) - y * math.sin(.3), x * math.sin(.3) + y * math.cos(.3)
    k = 3.6 / (3.6 + z)
    return cx + x * r * k, cy - y * r * k


def spin(doc, cx, cy, r, direction, dur, stroke, sw, animated, dots=False):
    v = icosahedron()
    e = edges(v)
    frames = []
    for i in range(13):
        p = [project(q, direction * 6 * i, 24, cx, cy, r) for q in v]
        if dots:
            frames.append("".join(f"M{x:.1f} {y:.1f}h.01" for x, y in p))
        else:
            frames.append("".join(f"M{p[a][0]:.1f} {p[a][1]:.1f}L{p[b][0]:.1f} {p[b][1]:.1f}" for a, b in e))
    anim = f'<animate attributeName="d" dur="{dur}s" repeatCount="indefinite" values="{";".join(frames)}"/>' if animated else ""
    doc.add(f'<path d="{frames[0]}" fill="none" stroke="{stroke}" stroke-width="{sw}" stroke-linecap="round">{anim}</path>')


# ------------------------------------------------------------------- banner
BANNER = {
    "en": ("Full Stack Developer", "Information Technology Engineer · Ecuador", "Available for remote work & freelance projects"),
    "es": ("Desarrollador Full Stack", "Ingeniero en Tecnologías de la Información · Ecuador", "Disponible para trabajo remoto y proyectos freelance"),
}


def banner(name, w, h, mobile, animated, lang):
    role, degree, status = BANNER[lang]
    d = Doc(w, h, f"Danny Arroba. {role}. {degree}. {status}.")
    c = d.c
    fx, fy, fr = (w / 2, 205, 128) if mobile else (1010, 208, 142)
    d.gradient()
    d.defs.append(
        f'<clipPath id="clip"><rect width="{w}" height="{h}" rx="24"/></clipPath>'
        f'<radialGradient id="halo"><stop stop-color="{c["blue"]}" stop-opacity=".34"/><stop offset=".5" stop-color="{c["violet"]}" stop-opacity=".13"/><stop offset="1" stop-color="{c["violet"]}" stop-opacity="0"/></radialGradient>'
        f'<linearGradient id="base" x2="1" y2="1"><stop stop-color="{c["bg"]}"/><stop offset="1" stop-color="{c["card"]}"/></linearGradient>'
        f'<linearGradient id="solid" x2="1" y2="1"><stop stop-color="{c["blue"]}"/><stop offset="1" stop-color="{c["violet"]}"/></linearGradient>')
    d.add('<g clip-path="url(#clip)">', f'<rect width="{w}" height="{h}" fill="url(#base)"/>')

    # Falling code: same motif as the portfolio hero.
    rnd = random.Random(7)
    if animated:
        d.css.append("@keyframes fall{from{transform:translateY(-240px)}to{transform:translateY(%dpx)}}" % (h + 40))
    cols = range(30, w, 62) if mobile else range(660, w, 46)
    for x in cols:
        dur, delay = rnd.uniform(16, 30), -rnd.uniform(0, 30)
        col = c["blue"] if rnd.random() < .5 else c["violet"]
        style = f'style="animation:fall {dur:.1f}s linear {delay:.1f}s infinite"' if animated else f'transform="translate(0 {rnd.uniform(-60, h-160):.0f})"'
        d.add(f'<g {style} opacity="{rnd.uniform(.10,.22):.2f}">')
        for i in range(rnd.randint(5, 10)):
            d.text(x, i * 22, rnd.choice("01{}<>/=;$#*+"), "headm", 15, col)
        d.add("</g>")

    d.add(f'<circle cx="{fx}" cy="{fy}" r="{fr*1.9:.0f}" fill="url(#halo)"/>')
    # Waves along the bottom edge; each path is two periods long and slides one.
    if animated:
        d.css.append("@keyframes wave{to{transform:translateX(-640px)}}")
    for i, (amp, off, op) in enumerate([(16, 34, .55), (22, 50, .35), (13, 20, .3)]):
        y = h - off
        path = f"M{-160*i} {y}" + "".join(f"q160 {-2*amp if k%2==0 else 2*amp} 320 0" for k in range(8))
        style = f'style="animation:wave {15+6*i}s linear infinite"' if animated else ""
        d.add(f'<path {style} d="{path}" fill="none" stroke="{c["violet"] if i%2 else c["blue"]}" stroke-opacity="{op}" stroke-width="1.5"/>')

    # Orbits, outer solid, counter-rotating core.
    for rx, ry, rot, op in [(1.5, .5, -18, .45), (1.42, .42, 38, .28)]:
        a = f"M{-fr*rx:.0f} 0a{fr*rx:.0f} {fr*ry:.0f} 0 1 1 {2*fr*rx:.0f} 0a{fr*rx:.0f} {fr*ry:.0f} 0 1 1 {-2*fr*rx:.0f} 0"
        move = f'<animateMotion dur="{14 if op>.3 else 20}s" repeatCount="indefinite" path="{a}"/>' if animated else ""
        pos = "" if animated else f'cx="{fr*rx:.0f}"'
        d.add(f'<g transform="translate({fx} {fy}) rotate({rot})"><path d="{a}" fill="none" stroke="{c["blue"]}" stroke-opacity="{op}" stroke-dasharray="2 7" stroke-linecap="round" stroke-width="1.5"/>'
              f'<circle r="5" {pos} fill="{c["violet"] if op>.3 else c["blue"]}">{move}</circle></g>')
    spin(d, fx, fy, fr, 1, 9, "url(#solid)", 1.8, animated)
    spin(d, fx, fy, fr, 1, 9, c["text"], 6, animated, dots=True)
    spin(d, fx, fy, fr * .46, -1, 6, c["violet"], 1.4, animated)

    if mobile:
        d.text(w/2, 462, "Danny Arroba", "head", 92, "gradient", "middle", -2)
        d.text(w/2, 522, role, "head", 44, anchor="middle")
        d.text(w/2, 568, degree, "body", 25, c["muted"], "middle")
        lines, size, y, x0 = [status], 23, 636, None
    else:
        d.text(64, 158, "Danny Arroba", "head", 92, "gradient", spacing=-2)
        d.text(66, 216, role, "head", 40)
        d.text(66, 256, degree, "body", 22, c["muted"])
        lines, size, y, x0 = [status], 18, 322, 66
    tw = width(lines[0], "bold", size)
    pw, ph = tw + size * 3.4, size * 2.4
    x0 = (w - pw) / 2 if x0 is None else x0
    if animated:
        d.css.append("@keyframes ping{0%{opacity:.7;transform:scale(1)}70%,to{opacity:0;transform:scale(2.6)}}")
    dx, dy = x0 + size * 1.25, y - size * .34
    d.add(f'<rect x="{x0:.1f}" y="{dy-ph/2:.1f}" width="{pw:.1f}" height="{ph:.1f}" rx="{ph/2:.1f}" fill="{c["bg"]}" fill-opacity=".72" stroke="url(#bv)" stroke-width="1.5"/>',
          f'<circle cx="{dx:.1f}" cy="{dy:.1f}" r="{size*.26:.1f}" fill="{c["blue"]}" {"style=%sanimation:ping 2.6s ease-out infinite;transform-origin:%.1fpx %.1fpx%s" % (chr(34),dx,dy,chr(34)) if animated else ""}/>',
          f'<circle cx="{dx:.1f}" cy="{dy:.1f}" r="{size*.26:.1f}" fill="{c["blue"]}"/>')
    d.text(x0 + size * 2.05, y, lines[0], "bold", size)
    d.add("</g>", f'<rect x="1" y="1" width="{w-2}" height="{h-2}" rx="23" fill="none" stroke="{c["border"]}" stroke-width="2"/>')
    d.save(name)


# ------------------------------------------------------------ illustrations
# Each one draws inside a 300 x 220 box. They are original artwork, not screenshots.
def art_face(d):
    c = d.c
    d.css.append("@keyframes scan{0%,to{transform:translateY(0)}50%{transform:translateY(142px)}}")
    d.add(f'<path d="M150 42c-34 0-52 24-51 58 1 40 22 76 51 76s50-36 51-76c1-34-17-58-51-58Z" fill="{c["blue"]}" fill-opacity=".08" stroke="{c["blue"]}" stroke-opacity=".6" stroke-width="1.5"/>')
    pts = [(112,92),(122,86),(134,88),(166,88),(178,86),(188,92),(118,103),(127,99),(136,103),(127,106),(164,103),(173,99),(182,103),(173,106),
           (150,100),(150,112),(150,124),(142,130),(150,133),(158,130),(132,148),(141,144),(150,146),(159,144),(168,148),(159,155),(150,157),(141,155),
           (102,118),(108,138),(119,157),(134,170),(150,175),(166,170),(181,157),(192,138),(198,118)]
    mesh = [(0,1),(1,2),(3,4),(4,5),(6,7),(7,8),(8,9),(9,6),(10,11),(11,12),(12,13),(13,10),(14,15),(15,16),(16,17),(17,18),(18,19),(19,16),(20,21),(21,22),(22,23),(23,24),(24,25),(25,26),(26,27),(27,20)] + [(i,i+1) for i in range(28,36)] + [(8,14),(14,10),(17,20),(19,24),(30,20),(34,24),(2,14),(14,3)]
    d.add(f'<path d="{"".join(f"M{pts[a][0]} {pts[a][1]}L{pts[b][0]} {pts[b][1]}" for a,b in mesh)}" stroke="{c["violet"]}" stroke-opacity=".65" fill="none"/>',
          f'<path d="{"".join(f"M{x} {y}h.01" for x,y in pts)}" stroke="{c["text"]}" stroke-width="4" stroke-linecap="round"/>')
    d.add(f'<path d="M70 60V34h26M204 34h26v26M230 164v26h-26M96 190H70v-26" fill="none" stroke="{c["blue"]}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>',
          f'<g style="animation:scan 6s ease-in-out infinite"><rect x="76" y="40" width="148" height="2" rx="1" fill="url(#bv)"/></g>')


def art_store(d):
    c = d.c
    d.css.append("@keyframes beam{0%,to{opacity:.35}50%{opacity:1}}")
    d.add(f'<rect x="30" y="26" width="176" height="126" rx="12" fill="{c["bg"]}" stroke="{c["border"]}" stroke-width="1.5"/>')
    for i, h in enumerate([30, 46, 38, 62, 54, 80]):
        d.add(f'<rect x="{48+i*25}" y="{138-h}" width="14" height="{h}" rx="4" fill="url(#bv)" opacity="{.4+i*.1:.1f}"/>')
    d.add(f'<path d="M48 88 73 74 98 82 123 58 148 64 187 40" fill="none" stroke="{c["text"]}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>')
    d.add(f'<rect x="150" y="104" width="122" height="88" rx="12" fill="{c["card"]}" stroke="{c["blue"]}" stroke-opacity=".7" stroke-width="1.5"/>')
    x = 166
    for i, wd in enumerate([3, 1.5, 4, 1.5, 2.5, 5, 1.5, 3, 1.5, 4, 2, 1.5, 4, 2.5]):
        d.add(f'<rect x="{x}" y="120" width="{wd}" height="56" fill="{c["text"]}"/>')
        x += wd + 3.7
    d.add(f'<rect x="158" y="147" width="106" height="2.5" rx="1" fill="{c["violet"]}" style="animation:beam 3s ease-in-out infinite"/>')


def art_body(d):
    c = d.c
    d.css.append("@keyframes sweep{0%,to{transform:translateY(0)}50%{transform:translateY(96px)}}")
    rings = []
    def tube(x0, y0, x1, y1, radii):
        n = len(radii) - 1
        for i, r in enumerate(radii):
            t = i / n
            rings.append((x0 + (x1-x0)*t, y0 + (y1-y0)*t, r))
    tube(112, 16, 112, 42, [5, 11, 13, 12, 7])
    tube(112, 52, 112, 118, [10, 25, 30, 30, 27, 24, 22, 23, 27, 28])
    for s in (-1, 1):
        tube(112+s*36, 60, 112+s*50, 126, [6, 8, 8, 7, 6, 7, 6, 5, 4])
        tube(112+s*15, 124, 112+s*20, 208, [14, 14, 13, 11, 9, 8, 10, 9, 7, 6, 6])
    for x, y, r in rings:
        d.add(f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="{r}" ry="{r*.28:.1f}" fill="{c["blue"]}" fill-opacity=".07" stroke="{c["blue"]}" stroke-opacity=".75" stroke-width="1.2"/>')
    d.add(f'<ellipse cx="112" cy="62" rx="62" ry="11" fill="none" stroke="{c["violet"]}" stroke-width="2" stroke-dasharray="5 5" style="animation:sweep 8s ease-in-out infinite"/>')
    d.add(f'<rect x="196" y="58" width="92" height="104" rx="12" fill="{c["bg"]}" stroke="{c["border"]}" stroke-width="1.5"/>',
          f'<path d="M208 140 224 126 240 130 256 104 276 82" fill="none" stroke="url(#bv)" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>',
          f'<path d="M208 76h30M208 88h18" stroke="{c["muted"]}" stroke-opacity=".6" stroke-width="4" stroke-linecap="round"/>',
          f'<circle cx="276" cy="82" r="5" fill="{c["violet"]}"/>')


def art_repair(d):
    c = d.c
    d.add(f'<rect x="8" y="4" width="50" height="86" rx="10" fill="{c["bg"]}" stroke="{c["blue"]}" stroke-width="2"/><path d="M27 12h12" stroke="{c["muted"]}" stroke-width="2" stroke-linecap="round"/>'
          f'<path d="m24 48 7 8 13-17" fill="none" stroke="{c["violet"]}" stroke-width="3.5" stroke-linecap="round" stroke-linejoin="round"/>')


def art_score(d):
    c = d.c
    L = math.pi * 34
    d.add(f'<path d="M0 62a34 34 0 0 1 68 0" fill="none" stroke="{c["border"]}" stroke-width="8" stroke-linecap="round"/>'
          f'<path d="M0 62a34 34 0 0 1 68 0" fill="none" stroke="url(#bv)" stroke-width="8" stroke-linecap="round" stroke-dasharray="{L*.68:.0f} 200"/>'
          f'<path d="M34 62 50 42" stroke="{c["text"]}" stroke-width="3" stroke-linecap="round"/><circle cx="34" cy="62" r="4.5" fill="{c["text"]}"/><path d="M10 80h48M20 90h28" stroke="{c["muted"]}" stroke-opacity=".6" stroke-width="4" stroke-linecap="round"/>')


def art_mera(d):
    c = d.c
    d.add(f'<circle cx="52" cy="20" r="9" fill="{c["violet"]}" opacity=".8"/><path d="M-6 66 18 28 32 48 44 34 72 66Z" fill="{c["blue"]}" fill-opacity=".14" stroke="{c["blue"]}" stroke-width="2" stroke-linejoin="round"/>'
          f'<path d="M-6 76q10-6 20 0t20 0 20 0 20 0M4 86q10-6 20 0t20 0 20 0" fill="none" stroke="{c["violet"]}" stroke-width="2.5" stroke-linecap="round"/>')


def art_site(d):
    c = d.c
    d.add(f'<rect x="-14" y="14" width="84" height="66" rx="9" fill="{c["bg"]}" stroke="{c["blue"]}" stroke-width="2"/><path d="M-14 29h84" stroke="{c["border"]}" stroke-width="1.5"/>'
          f'<path d="M-5 21.5h.01M3 21.5h.01M11 21.5h.01" stroke="{c["violet"]}" stroke-width="4" stroke-linecap="round"/>'
          f'<path d="m18 45-10 9 10 9M38 45l10 9-10 9M31 42l-6 25" fill="none" stroke="url(#bv)" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>')


# ----------------------------------------------------------------- projects
FEATURED = {
    "asistencia-facial": dict(art=art_face, name="Asistencia Facial", tech=["React", "Node.js", "Express", "MySQL", "TensorFlow.js", "face-api", "Docker"],
        en=("Computer vision · Full stack", "Recognizes students from a classroom IP camera and records each one as present, late or absent, with photo evidence.", "Automates roll call. Degree project, deployed on a university server."),
        es=("Visión artificial · Full stack", "Reconoce a los estudiantes desde una cámara IP en el aula y registra si están presentes, atrasados o ausentes, con evidencia fotográfica.", "Automatiza el pase de lista. Proyecto de titulación desplegado en un servidor universitario.")),
    "tres-hermanos": dict(art=art_store, name="Tres Hermanos", tech=["React", "Vite", "Tailwind CSS", "PHP 8.2", "MySQL"],
        en=("Point of sale · Full stack", "Store platform with barcode checkout, stock and supplier control, a financial dashboard and staff permissions.", "Gives a local shop one place to sell, restock and follow its profit."),
        es=("Punto de venta · Full stack", "Sistema de tienda con cobro por código de barras, control de stock y proveedores, dashboard financiero y permisos del personal.", "Un negocio local vende, abastece y controla sus ganancias en un solo lugar.")),
    "fitbody3d": dict(art=art_body, name="FitBody3D", tech=["JavaScript", "WebGL", "Canvas", "SVG", "Python"],
        en=("3D visualization · Web app", "Coaching panel with client profiles, a calendar, measurement history and a 3D body viewer to pick the area to measure.", "Lets coaches track body measurements by area and show progress over time."),
        es=("Visualización 3D · Aplicación web", "Panel para coaches con perfiles de clientes, agenda, historial de medidas y un visor corporal 3D para elegir la zona a medir.", "Permite seguir las medidas por zona y mostrar el progreso en el tiempo.")),
}
COMPACT = {
    "servicio-tecnico": dict(art=art_repair, name="Repair Shop Manager", name_es="Servicio Técnico", tech=["React", "Node.js", "Express", "SQLite"],
        en=("Business system", "Repairs, point of sale, inventory, cash register and live alerts for phone repair shops.", "Follows a device from intake to delivery."),
        es=("Sistema de gestión", "Reparaciones, ventas, inventario, caja y alertas en vivo para locales de celulares.", "Sigue cada equipo desde que entra hasta la entrega.")),
    "checkia": dict(art=art_score, name="CheckIA", tech=["FastAPI", "React", "scikit-learn", "Ollama"],
        en=("AI prototype · Team project", "Explainable risk scores for insurance claims, with document OCR and a local AI agent.", "Helps analysts decide which claims to review first."),
        es=("Prototipo de IA · En equipo", "Puntaje de riesgo explicable para siniestros de seguros, con OCR y un agente de IA local.", "Ayuda al analista a priorizar qué casos revisar.")),
    "mera-ecuador": dict(art=art_mera, name="Mera Ecuador", tech=["WordPress", "Elementor"],
        en=("Tourism website", "Presents six places to visit in Mera, a canton in Pastaza, Ecuador.", "Gives local destinations an online presence."),
        es=("Sitio web de turismo", "Presenta seis lugares para visitar en el cantón Mera, en Pastaza, Ecuador.", "Da presencia en línea a los destinos locales.")),
    "portfolio": dict(art=art_site, name="Portfolio", name_es="Portafolio", tech=["HTML", "CSS", "JavaScript"],
        en=("Personal website", "Responsive site with an animated canvas hero and project filters, built without frameworks.", "Presents my work and how to reach me."),
        es=("Sitio personal", "Sitio responsivo con portada animada en canvas y filtros de proyectos, sin frameworks.", "Presenta mi trabajo y cómo contactarme.")),
}
GOAL = {"en": "What it solves", "es": "Qué resuelve"}


def featured(slug, p, lang, theme, mobile, h=None):
    fit = h is None  # first pass measures the content, second pass draws it
    kind, desc, goal = p[lang]
    w, h = (420 if mobile else 846), h or 600
    d = Doc(w, h, f'{p["name"]}. {desc} {goal}', THEMES[theme])
    c = d.c
    d.gradient()
    d.panel()
    ax, ay, aw, ah = (16, 16, 388, 224) if mobile else (520, 16, 310, h - 32)
    d.defs.append(f'<radialGradient id="h"><stop stop-color="{c["violet"]}" stop-opacity="{c["glow"]}"/><stop offset="1" stop-color="{c["violet"]}" stop-opacity="0"/></radialGradient>')
    d.add(f'<rect x="{ax}" y="{ay}" width="{aw}" height="{ah}" rx="12" fill="{c["bg"]}"/><ellipse cx="{ax+aw/2}" cy="{ay+ah/2}" rx="{aw/2}" ry="{ah/2}" fill="url(#h)"/>')
    d.add(f'<g transform="translate({ax+(aw-300)/2} {ay+(ah-220)/2})">')
    p["art"](d)
    d.add("</g>")
    x, y, lim = (24, 278, 372) if mobile else (32, 52, 456)
    d.text(x, y, kind, "bold", 14, c["violet"])
    d.text(x, y + 36, p["name"], "head", 31)
    y = d.para(x, y + 66, desc, lim, size=15.5, fill=c["muted"])
    d.text(x, y + 9, GOAL[lang], "bold", 13.5, c["blue"])
    y = d.para(x, y + 30, goal, lim, size=14.5, fill=c["text"], lead=1.42)
    end = d.chips(x, y - 4, p["tech"], lim, 12.5 if mobile else 12)
    if fit:
        return featured(slug, p, lang, theme, mobile, round(end + 28))
    d.save(f"projects/{slug}-{lang}-{theme}{'-mobile' if mobile else ''}")


def compact(slug, p, lang, theme):
    kind, desc, goal = p[lang]
    name = p.get("name_es", p["name"]) if lang == "es" else p["name"]
    d = Doc(416, 288, f"{name}. {desc} {goal}", THEMES[theme])
    c = d.c
    d.gradient()
    d.panel()
    d.text(24, 42, kind, "bold", 13.5, c["violet"])
    size = 25
    while width(name, "head", size) > 275:
        size -= .5
    d.text(24, 74, name, "head", size)
    d.add('<g transform="translate(320 18)">')
    p["art"](d)
    d.add("</g>")
    y = d.para(24, 130, desc, 368, size=15, fill=c["muted"])
    d.text(24, y + 6, GOAL[lang], "bold", 13, c["blue"])
    y = d.para(24, y + 27, goal, 368, size=14.5, lead=1.4)
    end = d.chips(24, 246, p["tech"], 372, 12)
    assert y - 20 < 246 and end <= 276, (slug, lang, y, end)
    d.save(f"projects/{slug}-{lang}-{theme}")


# -------------------------------------------------------------------- stack
BRAND = dict(html5="#E34F26", css="#663399", javascript="#F7DF1E", react="#61DAFB", tailwindcss="#06B6D4", vite="#8B7BFF", nodedotjs="#5FA04E",
             express=None, php="#777BB4", python="#3776AB", fastapi="#009688", mysql="#4479A1", sqlite="#0F80CC", firebase="#DD2C00", kotlin="#7F52FF",
             jetpackcompose="#4285F4", git="#F05032", github=None, docker="#2496ED", linux="#FCC624", nginx="#009639", tensorflow="#FF6F00",
             scikitlearn="#F7931E", ollama=None, shopify="#7AB55C", wordpress="#21759B")
ON_DARK = dict(css="#A06BD6", python="#5A9FD4", mysql="#6AA7D6", php="#9DA3E0", wordpress="#4FA3CC", sqlite="#4DA8E8", firebase="#FF6B3D")
ON_LIGHT = dict(javascript="#B89B00", react="#0E8FB3", linux="#A87B00")
STACK = {
    "frontend": ("Frontend", "Frontend", [("html5", "HTML5"), ("css", "CSS3"), ("javascript", "JavaScript"), ("react", "React"), ("tailwindcss", "Tailwind")]),
    "backend": ("Backend & APIs", "Backend y APIs", [("nodedotjs", "Node.js"), ("express", "Express"), ("php", "PHP"), ("python", "Python"), ("fastapi", "FastAPI")]),
    "data": ("Data & mobile", "Datos y móvil", [("mysql", "MySQL"), ("sqlite", "SQLite"), ("firebase", "Firebase"), ("kotlin", "Kotlin"), ("jetpackcompose", "Compose")]),
    "devops": ("DevOps & tools", "DevOps y herramientas", [("git", "Git"), ("docker", "Docker"), ("nginx", "Nginx"), ("linux", "Linux"), ("vite", "Vite")]),
    "ai": ("AI & computer vision", "IA y visión artificial", [("tensorflow", "TensorFlow.js"), (None, "face-api"), ("scikitlearn", "scikit-learn"), ("ollama", "Ollama")]),
    "commerce": ("Commerce & content", "Comercio y contenido", [("shopify", "Shopify"), ("wordpress", "WordPress")]),
}


def stack(slug, lang, theme):
    en, es, items = STACK[slug]
    title = en if lang == "en" else es
    d = Doc(416, 146, f'{title}: {", ".join(i[1] for i in items)}', THEMES[theme])
    c = d.c
    d.panel()
    d.text(22, 36, title, "head", 17)
    for i, (icon, label) in enumerate(items):
        cx = 22 + 74.4 * i + 37
        d.add(f'<rect x="{cx-23:.1f}" y="54" width="46" height="46" rx="12" fill="{c["bg"]}" stroke="{c["border"]}"/>')
        if icon:
            col = (ON_DARK if theme == "dark" else ON_LIGHT).get(icon) or BRAND[icon] or c["text"]
            d.icon(icon, cx - 13, 64, 26, col)
        else:  # face-api has no official logo: neutral face-detection mark
            d.add(f'<path transform="translate({cx-13:.1f} 64)" d="M1 7V1h6M19 1h6v6M25 19v6h-6M7 25H1v-6M9 10v1M17 10v1M8.500 16q4.500 4 9 0" fill="none" stroke="{c["blue"]}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>')
        d.text(cx, 121, label, "bold", 11.2, c["muted"], "middle")
    d.save(f"stack/{slug}-{lang}-{theme}")


# --------------------------------------------------------- buttons, rules
def button(name, label, theme, icon, primary=False, w=200, h=52, size=15.5):
    d = Doc(w, h, label, THEMES[theme])
    c = d.c
    d.gradient()
    d.gap = 3
    fg = c["ink"] if primary else c["text"]
    d.add(f'<rect x="1" y="1" width="{w-2}" height="{h-2}" rx="{h/2-1}" ' +
          ('fill="url(#bv)"/>' if primary else f'fill="{c["card"]}" stroke="{c["border"]}" stroke-width="1.5"/>'))
    ic = h * .38
    x = (w - (ic + 10 + width(label, "bold", size))) / 2
    y = (h - ic) / 2
    k = ic / 20
    line = f'fill="none" stroke="{fg if primary else c["blue"]}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"'
    shapes = {"globe": "M10 1a9 9 0 1 0 0 18a9 9 0 1 0 0-18M1 10h18M10 1c6 5 6 13 0 18M10 1c-6 5-6 13 0 18", "mail": "M2 3h16v14H2zM2 5l8 7 8-7",
              "play": "M5 2.500v15l12-7.500z", "code": "m6 4-5 6 5 6M14 4l5 6-5 6"}
    if icon == "in":
        d.add(f'<rect x="{x:.1f}" y="{y:.1f}" width="{ic:.1f}" height="{ic:.1f}" rx="4" fill="{c["blue"]}"/>')
        d.text(x + ic / 2, y + ic * .78, "in", "head", ic * .8, c["ink"], "middle")
    elif icon == "github":
        d.icon("github", x, y, ic, fg)
    else:
        d.add(f'<path transform="translate({x:.1f} {y:.1f}) scale({k:.3f})" d="{shapes[icon]}" {line}/>')
    d.text(x + ic + 10, h / 2 + size * .36, label, "bold", size, fg)
    d.save(f"buttons/{name}-{theme}")


def divider(theme):
    d = Doc(846, 20, "", THEMES[theme])
    c = d.c
    d.defs.append(f'<linearGradient id="l"><stop stop-color="{c["blue"]}" stop-opacity="0"/><stop offset=".3" stop-color="{c["blue"]}"/><stop offset=".7" stop-color="{c["violet"]}"/><stop offset="1" stop-color="{c["violet"]}" stop-opacity="0"/></linearGradient>')
    d.add('<path d="M0 10H400M446 10H846" stroke="url(#l)" stroke-width="0"/><rect y="9.300" width="402" height="1.400" fill="url(#l)"/><rect x="444" y="9.300" width="402" height="1.400" fill="url(#l)"/>'
          f'<path d="m417 4-6 6 6 6M429 4l6 6-6 6" fill="none" stroke="{c["blue"]}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>')
    d.save(f"divider-{theme}")


def footer():
    d = Doc(1280, 120, "")
    c = d.c
    d.css.append("@keyframes wave{to{transform:translateX(-640px)}}")
    d.defs.append(f'<clipPath id="clip"><rect width="1280" height="120" rx="24"/></clipPath><linearGradient id="base" x2="1"><stop stop-color="{c["bg"]}"/><stop offset="1" stop-color="{c["card"]}"/></linearGradient>')
    d.add('<g clip-path="url(#clip)"><rect width="1280" height="120" fill="url(#base)"/>')
    for i, (amp, y, op) in enumerate([(20, 60, .6), (28, 66, .4), (15, 54, .35), (34, 60, .2)]):
        path = f"M{-160*i} {y}" + "".join(f"q160 {-2*amp if k%2==0 else 2*amp} 320 0" for k in range(8))
        d.add(f'<path d="{path}" style="animation:wave {16+5*i}s linear infinite" fill="none" stroke="{c["violet"] if i%2 else c["blue"]}" stroke-opacity="{op}" stroke-width="2"/>')
    d.add("</g>")
    d.save("footer")


if __name__ == "__main__":
    for static in (False, True):
        s = "-static" if static else ""
        for lang in BANNER:
            banner(f"banner/{lang}{s}", 1280, 400, False, not static, lang)
            banner(f"banner/{lang}-mobile{s}", 720, 690, True, not static, lang)
    footer()
    for t in THEMES:
        divider(t)
        for lang in ("en", "es"):
            for slug, p in FEATURED.items():
                featured(slug, p, lang, t, False)
                featured(slug, p, lang, t, True)
            for slug, p in COMPACT.items():
                compact(slug, p, lang, t)
            for slug in STACK:
                stack(slug, lang, t)
        for lang, (pf, em, rp, src, demo) in {"en": ("Portfolio", "Email me", "Repositories", "Source code", "Live demo"),
                                              "es": ("Portafolio", "Escríbeme", "Repositorios", "Ver código", "Ver demo")}.items():
            button(f"portfolio-{lang}", pf, t, "globe", True)
            button(f"email-{lang}", em, t, "mail")
            button(f"github-{lang}", rp, t, "github")
            button(f"code-{lang}", src, t, "code", w=150, h=40, size=13.5)
            button(f"demo-{lang}", demo, t, "play", True, w=150, h=40, size=13.5)
        button("linkedin", "LinkedIn", t, "in")
