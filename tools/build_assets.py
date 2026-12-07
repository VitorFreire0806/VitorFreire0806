"""Gera os SVG estáticos do perfil (assets/v1). Uso: python tools/build_assets.py"""
from __future__ import annotations

import math
import random

from vf_style import (ACC, ACC_D, ACC_L, BG, CARD, CARD2, COPPER, EDGE, EDGE2, GREEN, MONO, MUTED, SANS,
                      SERIF, SOFT, TXT, anim, card, chip, doc, esc, glow_defs, icon_path, icon_tile, n, pill, t,
                      text_w, tr, write)
import vf_style
from i18n import F1_LINE, WATER_TITLE

W = 1200


# ───────────────────────── utilidades geométricas ─────────────────────────
def iso(cx, cy, k, x, y, z):
    return (cx + (x - y) * 0.866 * k, cy + (x + y) * 0.5 * k - z * k)


def poly(pts, fill="none", stroke=ACC, sw=1.2, op=1.0, extra=""):
    d = " ".join(f"{n(a)},{n(b)}" for a, b in pts)
    return (f'<polygon points="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" '
            f'stroke-opacity="{op}" stroke-linejoin="round"{extra}/>')


def line(p, q, stroke=ACC, sw=1, op=1.0, extra=""):
    return (f'<line x1="{n(p[0])}" y1="{n(p[1])}" x2="{n(q[0])}" y2="{n(q[1])}" stroke="{stroke}" '
            f'stroke-width="{sw}" stroke-opacity="{op}" stroke-linecap="round"{extra}/>')


def stars(x0, y0, x1, y1, count, seed):
    rnd = random.Random(seed)
    out = []
    for i in range(count):
        x, y = rnd.uniform(x0, x1), rnd.uniform(y0, y1)
        r = rnd.choice([.7, .9, 1.1, 1.4])
        op = rnd.uniform(.25, .7)
        tw = anim("opacity", round(rnd.uniform(2.5, 5), 1), [op, op * .25, op], begin=round(rnd.uniform(0, 3), 1)) \
            if i % 3 == 0 else ""
        out.append(f'<circle cx="{n(x)}" cy="{n(y)}" r="{r}" fill="{ACC_L}" opacity="{op:.2f}">{tw}</circle>')
    return "".join(out)


def cubesat(cx, cy, k, uid="s"):
    """CubeSat isométrico com painéis solares, antena e sinal."""
    zb, zt = -1.6, 1.6
    P = lambda x, y, z: iso(cx, cy, k, x, y, z)  # noqa: E731
    out = [f'<defs><linearGradient id="{uid}top" x1="0" y1="0" x2="1" y2="1">'
           f'<stop offset="0" stop-color="#16303F"/><stop offset="1" stop-color="#0C1A23"/></linearGradient>'
           f'<linearGradient id="{uid}l" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#11202A"/>'
           f'<stop offset="1" stop-color="#081017"/></linearGradient>'
           f'<linearGradient id="{uid}r" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0D1922"/>'
           f'<stop offset="1" stop-color="#060C11"/></linearGradient>'
           f'<linearGradient id="{uid}p" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{ACC}" stop-opacity=".28"/>'
           f'<stop offset="1" stop-color="{ACC_D}" stop-opacity=".08"/></linearGradient></defs>']

    def wing(x0, x1):
        pts = [P(x0, 0, -1.35), P(x1, 0, -1.35), P(x1, 0, 1.35), P(x0, 0, 1.35)]
        g = [poly(pts, f"url(#{uid}p)", ACC, 1.1, .85)]
        steps = 4
        for i in range(1, steps):
            x = x0 + (x1 - x0) * i / steps
            g.append(line(P(x, 0, -1.35), P(x, 0, 1.35), ACC, .7, .45))
        for z in (-0.45, 0.45):
            g.append(line(P(x0, 0, z), P(x1, 0, z), ACC, .7, .45))
        g.append(line(P(x0 - .15 if x0 < 0 else x0, 0, 0), P(-1 if x0 < 0 else 1, 0, 0), SOFT, 1.4, .6))
        return "".join(g)

    out.append(wing(-4.3, -1.25))  # asa de trás
    # corpo
    top = [P(-1, -1, zt), P(1, -1, zt), P(1, 1, zt), P(-1, 1, zt)]
    right = [P(1, -1, zb), P(1, 1, zb), P(1, 1, zt), P(1, -1, zt)]
    left = [P(-1, 1, zb), P(1, 1, zb), P(1, 1, zt), P(-1, 1, zt)]
    out.append(poly(left, f"url(#{uid}l)", ACC, 1.2, .9))
    out.append(poly(right, f"url(#{uid}r)", ACC, 1.2, .9))
    out.append(poly(top, f"url(#{uid}top)", ACC_L, 1.2, .95))
    # células solares no topo
    for a in (-.5, .5):
        for b in (-.5, .5):
            c = [P(a - .38, b - .38, zt), P(a + .38, b - .38, zt), P(a + .38, b + .38, zt), P(a - .38, b + .38, zt)]
            out.append(poly(c, ACC, ACC, .6, .5, ' fill-opacity=".16"'))
    # divisões 1U nas faces
    for z in (-0.53, 0.53):
        out.append(line(P(-1, 1, z), P(1, 1, z), ACC, .8, .4))
        out.append(line(P(1, -1, z), P(1, 1, z), ACC, .8, .4))
    # trilhos
    for corner in ((1, 1), (1, -1), (-1, 1)):
        out.append(line(P(*corner, zb), P(*corner, zt), ACC_L, 1.6, .7))
    # detalhe de cobre (PCB) na face esquerda
    px, py = P(-.55, 1, .15)
    out.append(f'<circle cx="{n(px)}" cy="{n(py)}" r="3.2" fill="{COPPER}" opacity=".85"/>')
    qx, qy = P(.35, 1, -.05)
    out.append(line((px, py), (qx, qy), COPPER, 1.1, .7))
    out.append(line((qx, qy), P(.35, 1, -.35), COPPER, 1.1, .7))
    out.append(wing(1.25, 4.3))   # asa da frente
    # antena + sinal
    base = P(0, 0, zt)
    tip = P(-.55, -.55, zt + 1.55)
    out.append(line(base, tip, SOFT, 1.6, .85))
    out.append(f'<circle cx="{n(tip[0])}" cy="{n(tip[1])}" r="3.6" fill="{ACC_L}"/>')
    for i, r in enumerate((14, 26, 38)):
        d = (f"M {n(tip[0] - r * .7)} {n(tip[1] - r * .7)} A {r} {r} 0 0 1 {n(tip[0] + r * .7)} {n(tip[1] - r * .7)}")
        out.append(f'<path d="{d}" stroke="{ACC}" stroke-width="1.6" stroke-linecap="round" opacity="0">'
                   f'{anim("opacity", 2.4, [0, .9, 0], begin=i * .35)}</path>')
    return "".join(out)


# ───────────────────────── 3D (wireframes em rotação) ─────────────────────────
TAU = math.tau


def rotate(p, ax, ay, az=0.0):
    x, y, z = p
    c, s = math.cos(ax), math.sin(ax)
    y, z = y * c - z * s, y * s + z * c
    c, s = math.cos(ay), math.sin(ay)
    x, z = x * c + z * s, -x * s + z * c
    c, s = math.cos(az), math.sin(az)
    x, y = x * c - y * s, x * s + y * c
    return x, y, z


def project(p, cx, cy, scale, dist=4.0):
    x, y, z = p
    k = dist / (dist - z)
    return cx + x * scale * k, cy + y * scale * k, z


def icosahedron():
    phi = (1 + 5 ** 0.5) / 2
    v = []
    for a in (-1, 1):
        for b in (-phi, phi):
            v += [(0, a, b), (a, b, 0), (b, 0, a)]
    ln = math.sqrt(1 + phi * phi)
    v = [(x / ln, y / ln, z / ln) for x, y, z in v]
    e = [(i, j) for i in range(12) for j in range(i + 1, 12) if abs(math.dist(v[i], v[j]) - 2 / ln) < 1e-6]
    return v, e


def octahedron(s=0.5):
    v = [(s, 0, 0), (-s, 0, 0), (0, s, 0), (0, -s, 0), (0, 0, s), (0, 0, -s)]
    e = [(i, j) for i in range(6) for j in range(i + 1, 6) if abs(math.dist(v[i], v[j]) - s * 2 ** 0.5) < 1e-6]
    return v, e


def wireframe(verts, edges, cx, cy, scale, frames, dur, angles, color, width, op=(0.1, 1.0), dot_r=0.0):
    P = []
    for i in range(frames + 1):
        ax, ay, az = angles(i / frames)
        P.append([project(rotate(v, ax, ay, az), cx, cy, scale) for v in verts])

    def depth(z):
        return f"{op[0] + (op[1] - op[0]) * (z + 1) / 2:.2f}"

    out = []
    for a, b in edges:
        ds = [f"M{n(P[f][a][0])} {n(P[f][a][1])}L{n(P[f][b][0])} {n(P[f][b][1])}" for f in range(frames + 1)]
        os_ = [depth((P[f][a][2] + P[f][b][2]) / 2) for f in range(frames + 1)]
        out.append(f'<path d="{ds[0]}" stroke="{color}" stroke-width="{width}" stroke-linecap="round">'
                   f'{anim("d", dur, ds)}{anim("stroke-opacity", dur, os_)}</path>')
    if dot_r:
        for k in range(len(verts)):
            xs = [n(P[f][k][0]) for f in range(frames + 1)]
            ys = [n(P[f][k][1]) for f in range(frames + 1)]
            os_ = [depth(P[f][k][2]) for f in range(frames + 1)]
            out.append(f'<circle cx="{xs[0]}" cy="{ys[0]}" r="{dot_r}" fill="{ACC_L}">'
                       f'{anim("cx", dur, xs)}{anim("cy", dur, ys)}{anim("opacity", dur, os_)}</circle>')
    return "".join(out)


def orbit_lines(cx, cy, rings, seed=1):
    """Elipses finas com um ponto a percorrer cada uma."""
    rnd = random.Random(seed)
    out = []
    for rx, ry, rot, dur in rings:
        path = f"M{n(cx - rx)} {cy}a{rx} {ry} 0 1 0 {2 * rx} 0a{rx} {ry} 0 1 0 {-2 * rx} 0"
        b = rnd.uniform(0, dur)
        out.append(f'<g transform="rotate({rot} {cx} {cy})"><ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" '
                   f'stroke="#FFFFFF" stroke-opacity=".07"/>'
                   f'<circle r="9" fill="{ACC}" opacity=".14"><animateMotion dur="{dur}s" begin="-{b:.1f}s" '
                   f'repeatCount="indefinite" path="{path}"/></circle>'
                   f'<circle r="2.6" fill="{ACC_L}"><animateMotion dur="{dur}s" begin="-{b:.1f}s" '
                   f'repeatCount="indefinite" path="{path}"/></circle></g>')
    return "".join(out)


FADE = (".f{opacity:0;animation:in .9s cubic-bezier(.2,.7,.2,1) forwards}"
        "@keyframes in{from{opacity:0;transform:translateY(10px)}to{opacity:1;transform:none}}")


def fade(i: int, inner: str) -> str:
    return f'<g class="f" style="animation-delay:{0.12 * i:.2f}s">{inner}</g>'


# ───────────────────────── nome em blocos (fonte "ANSI Shadow" da versão anterior) ─────────────────────────
NAME_ART = [
    "██╗   ██╗██╗████████╗ ██████╗ ██████╗    ███████╗██████╗ ███████╗██╗██████╗ ███████╗",
    "██║   ██║██║╚══██╔══╝██╔═══██╗██╔══██╗   ██╔════╝██╔══██╗██╔════╝██║██╔══██╗██╔════╝",
    "██║   ██║██║   ██║   ██║   ██║██████╔╝   █████╗  ██████╔╝█████╗  ██║██████╔╝█████╗  ",
    "╚██╗ ██╔╝██║   ██║   ██║   ██║██╔══██╗   ██╔══╝  ██╔══██╗██╔══╝  ██║██╔══██╗██╔══╝  ",
    " ╚████╔╝ ██║   ██║   ╚██████╔╝██║  ██║   ██║     ██║  ██║███████╗██║██║  ██║███████╗",
    "  ╚═══╝  ╚═╝   ╚═╝    ╚═════╝ ╚═╝  ╚═╝   ╚═╝     ╚═╝  ╚═╝╚══════╝╚═╝╚═╝  ╚═╝╚══════╝",
]
# para cada carácter de moldura: segmentos a partir do centro da célula (E, D, C, B)
_BOX = {"═": "ED", "║": "CB", "╗": "EB", "╔": "DB", "╝": "EC", "╚": "DC"}


def name_art(x0, y0, cw, ch, fill=TXT, shadow=ACC):
    """Desenha o nome em blocos: '█' vira bloco cheio e a moldura vira a sombra em azul."""
    blocks, lines = [], []
    for r, row in enumerate(NAME_ART):
        for c, chv in enumerate(row):
            x, y = x0 + c * cw, y0 + r * ch
            if chv == "█":
                blocks.append(f"M{n(x)} {n(y)}h{n(cw + .3)}v{n(ch + .3)}h{n(-(cw + .3))}z")
            elif chv in _BOX:
                mx, my = x + cw / 2, y + ch / 2
                seg = {"E": (x, my), "D": (x + cw, my), "C": (mx, y), "B": (mx, y + ch)}
                for k in _BOX[chv]:
                    ex, ey = seg[k]
                    lines.append(f"M{n(mx)} {n(my)}L{n(ex)} {n(ey)}")
    return (f'<path d="{"".join(lines)}" stroke="{shadow}" stroke-width="1.3" stroke-opacity=".85" stroke-linecap="square"/>'
            f'<path d="{"".join(blocks)}" fill="{fill}"/>')


# ───────────────────────── header ─────────────────────────
def header():
    h = 460
    cx, cy = 925, 222
    iv, ie = icosahedron()
    ov, oe = octahedron(0.5)
    solid = wireframe(iv, ie, cx, cy, 142, 72, 26,
                      lambda s: (0.38 + 0.18 * math.sin(TAU * s), TAU * s, 0.1 * math.sin(2 * TAU * s)),
                      ACC, 1.5, op=(0.08, 0.95), dot_r=2.8)
    core = wireframe(ov, oe, cx, cy, 142, 72, 26, lambda s: (0.5, -2 * TAU * s, 0.3), "#FFFFFF", 1, op=(0.04, 0.4))
    defs = (f'<defs>{glow_defs()}'
            f'<radialGradient id="glow"><stop offset="0" stop-color="{ACC}" stop-opacity=".16"/>'
            f'<stop offset=".55" stop-color="{ACC}" stop-opacity=".035"/><stop offset="1" stop-color="{ACC}" stop-opacity="0"/>'
            f'</radialGradient>'
            f'<linearGradient id="shine" x1="0" x2="1" gradientUnits="objectBoundingBox">'
            f'<stop offset="0" stop-color="{ACC_D}"/><stop offset=".45" stop-color="{ACC}"/>'
            f'<stop offset=".55" stop-color="#E6F6FF"/><stop offset=".65" stop-color="{ACC}"/><stop offset="1" stop-color="{ACC_D}"/>'
            f'<animateTransform attributeName="gradientTransform" type="translate" values="-1 0;1 0" dur="5s" repeatCount="indefinite"/>'
            f'</linearGradient><clipPath id="hc"><rect width="{W}" height="{h}" rx="24"/></clipPath></defs>')
    p, _ = pill(64, 62, "R&D ENGINEER · FARO, PORTUGAL", GREEN, 11, pulse=True)
    facts = []
    x = 64
    for i, item in enumerate(["Faro, Portugal", "MSc Electronic Eng. (RF) · UAlg", "Hardware · Firmware · RF",
                              "Formula 1 fan"]):
        if i:
            dc = "#E10600" if i == 3 else ACC  # vermelho F1 no último item
            facts.append(f'<rect x="{n(x)}" y="381" width="6" height="6" fill="{dc}" transform="rotate(45 {n(x + 3)} 384)"/>')
            x += 18
        facts.append(t(x, 389, esc(item), 13.5, 600, MUTED))
        x += text_w(tr(item), 13.5) + 22
    text = (fade(0, p)
            + fade(1, name_art(64, 100, 7.0, 12.6))
            + fade(2, t(66, 208, "MECHATRONICS ENGINEER · EMBEDDED SYSTEMS · RF &amp; IOT", 12.5, 800, ACC, spacing=2.6))
            + fade(3, t(64, 272, "From the schematic to the radio link,", 29, 700, TXT, spacing=-.4)
                   + f'<text x="64" y="312" font-family="{SANS}" font-size="29" font-weight="700" fill="{TXT}" '
                     f'letter-spacing="-.4">{esc(tr("I build hardware that"))} <tspan font-family="{SERIF}" font-style="italic" '
                     f'font-weight="500" font-size="34" fill="url(#shine)">{esc(tr("talks."))}</tspan></text>')
            + fade(4, f'<line x1="64" y1="352" x2="690" y2="352" stroke="{EDGE2}"/>' + "".join(facts)))
    body = (defs + card(W, h, 24, BG, EDGE)
            + '<g clip-path="url(#hc)">'
            + f'<circle cx="{cx}" cy="{cy}" r="340" fill="url(#glow)"/>'
            + stars(620, 30, 1180, 430, 30, 7)
            + orbit_lines(760, 236, [(640, 150, -7, 30), (520, 118, 5, 22), (300, 64, -16, 14)])
            + core + solid + text
            + f'<rect x="0" y="{h - 1.5}" width="{W}" height="1.5" fill="url(#gH)" opacity=".7"/>'
            + "</g>")
    write("header.svg", doc(W, h, "Vitor Freire — Mechatronics Engineer, embedded systems, RF and IoT. Faro, Portugal.",
                            body, FADE, serif=True))

# ───────────────────────── botões ─────────────────────────
def button(name, label, glyph, primary=False):
    size = 14
    w = int(text_w(tr(label), size) + 104)
    h = 52
    fill, stroke, col = (ACC, ACC, BG) if primary else (CARD, EDGE2, TXT)
    body = [f'<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="{(h - 1) / 2}" fill="{fill}" stroke="{stroke}"/>']
    gx, gy = 30, 26
    gcol = BG if primary else ACC
    body.append(glyph(gx, gy, gcol))
    body.append(t(52, 31, esc(label), size, 700, col))
    ax = w - 32
    body.append(f'<path d="M {ax - 6} 26 H {ax + 5} M {ax + 1} 21.5 L {ax + 5.5} 26 L {ax + 1} 30.5" stroke="{col}" '
                f'stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" opacity=".85">'
                f'<animateTransform attributeName="transform" type="translate" values="0 0;3 0;0 0" dur="2.4s" '
                f'repeatCount="indefinite"/></path>')
    write(name, doc(w, h, label, "".join(body)))


def hint(name, label):
    """Título pequeno acima dos botões: cursor a clicar + texto + setas a descer."""
    size, sp = 11.5, 2.6
    tw = text_w(tr(label), size, sp)
    w, h = int(tw + 150), 34
    cx = w / 2
    x0 = cx - tw / 2
    body = [t(x0, 21.5, esc(label), size, 800, ACC, spacing=sp)]
    # cursor (seta de rato) com um anel a pulsar, à esquerda do texto
    mx, my = x0 - 34, 8
    body.append(f'<circle cx="{mx + 2}" cy="{my + 2}" r="3" stroke="{ACC_L}">{anim("r", 1.8, [3, 11])}'
                f'{anim("stroke-opacity", 1.8, [.9, 0])}</circle>'
                f'<path d="M {mx} {my} L {mx} {my + 15} L {mx + 4} {my + 11.5} L {mx + 7} {my + 17.5} L {mx + 9.5} {my + 16.3} '
                f'L {mx + 6.6} {my + 10.5} L {mx + 11.5} {my + 10.5} Z" fill="{TXT}" stroke="{BG}" stroke-width="1" '
                f'stroke-linejoin="round"/>')
    # setas a descer à direita
    ax = x0 + tw + 22
    for i in range(2):
        body.append(f'<path d="M {ax + i * 14 - 4.5} 13 L {ax + i * 14} 18 L {ax + i * 14 + 4.5} 13" stroke="{ACC}" '
                    f'stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">'
                    f'<animateTransform attributeName="transform" type="translate" values="0 -2;0 3;0 -2" dur="1.6s" '
                    f'begin="{i * .2}s" repeatCount="indefinite"/>{anim("opacity", 1.6, [.35, 1, .35], begin=i * .2)}</path>')
    write(name, doc(w, h, label, "".join(body)))


def g_grid(x, y, c):
    return "".join(f'<rect x="{x - 7 + i * 8}" y="{y - 7 + j * 8}" width="6" height="6" rx="1.5" stroke="{c}" '
                   f'stroke-width="1.5"/>' for i in range(2) for j in range(2))


def g_layers(x, y, c):
    return (f'<path d="M {x} {y - 7} L {x + 8} {y - 3} L {x} {y + 1} L {x - 8} {y - 3} Z" stroke="{c}" stroke-width="1.5" '
            f'stroke-linejoin="round"/><path d="M {x - 8} {y + 1} L {x} {y + 5} L {x + 8} {y + 1}" stroke="{c}" '
            f'stroke-width="1.5" stroke-linejoin="round" stroke-linecap="round"/>')


def g_mail(x, y, c):
    return (f'<rect x="{x - 8}" y="{y - 6}" width="16" height="12" rx="2.5" stroke="{c}" stroke-width="1.5"/>'
            f'<path d="M {x - 7} {y - 4.5} L {x} {y + 1} L {x + 7} {y - 4.5}" stroke="{c}" stroke-width="1.5" '
            f'stroke-linejoin="round"/>')


def g_globe(x, y, c):
    return (f'<circle cx="{x}" cy="{y}" r="7.5" stroke="{c}" stroke-width="1.5"/>'
            f'<path d="M {x - 7.5} {y} H {x + 7.5} M {x} {y - 7.5} C {x + 3} {y - 4.5} {x + 3} {y + 4.5} {x} {y + 7.5} '
            f'M {x} {y - 7.5} C {x - 3} {y - 4.5} {x - 3} {y + 4.5} {x} {y + 7.5}" stroke="{c}" stroke-width="1.5"/>')


def g_linkedin(x, y, c):
    p = icon_path("linkedin")
    return (f'<svg x="{x - 8}" y="{y - 8}" width="16" height="16" viewBox="0 0 24 24">'
            f'<path fill="{c}" d="{p}"/></svg>')


# ───────────────────────── botões de idioma (com bandeiras) ─────────────────────────
def flag(code, x, y, w=22, h=15, uid=""):
    cid = f"fl{code}{uid}"
    o = [f'<clipPath id="{cid}"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="3"/></clipPath><g clip-path="url(#{cid})">']
    if code == "gb":
        o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#012169"/>'
                 f'<path d="M{x} {y}L{x + w} {y + h}M{x + w} {y}L{x} {y + h}" stroke="#FFF" stroke-width="3"/>'
                 f'<path d="M{x} {y}L{x + w} {y + h}M{x + w} {y}L{x} {y + h}" stroke="#C8102E" stroke-width="1.2"/>'
                 f'<path d="M{x + w / 2} {y}V{y + h}M{x} {y + h / 2}H{x + w}" stroke="#FFF" stroke-width="5"/>'
                 f'<path d="M{x + w / 2} {y}V{y + h}M{x} {y + h / 2}H{x + w}" stroke="#C8102E" stroke-width="2.6"/>')
    elif code == "br":
        o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#009C3B"/>'
                 f'<path d="M{x + w / 2} {y + 1.8}L{x + w - 2.2} {y + h / 2}L{x + w / 2} {y + h - 1.8}L{x + 2.2} {y + h / 2}Z" fill="#FFDF00"/>'
                 f'<circle cx="{x + w / 2}" cy="{y + h / 2}" r="3.5" fill="#002776"/>')
    elif code == "pt":
        o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#DA291C"/>'
                 f'<rect x="{x}" y="{y}" width="{w * .4}" height="{h}" fill="#046A38"/>'
                 f'<circle cx="{x + w * .4}" cy="{y + h / 2}" r="3.4" fill="#FFE900" stroke="#DA291C" stroke-width=".6"/>')
    elif code == "es":
        o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#AA151B"/>'
                 f'<rect x="{x}" y="{y + h / 4}" width="{w}" height="{h / 2}" fill="#F1BF00"/>')
    o.append(f'</g><rect x="{x + .25}" y="{y + .25}" width="{w - .5}" height="{h - .5}" rx="3" stroke="#FFF" stroke-opacity=".18" stroke-width=".5"/>')
    return "".join(o)


def lang_button(name, label, codes, active=False):
    size, h = 13.5, 40
    fw = len(codes) * 22 + (len(codes) - 1) * 4
    w = int(18 + fw + 10 + text_w(label, size) + 20)
    body = [f'<rect x=".75" y=".75" width="{w - 1.5}" height="{h - 1.5}" rx="{h / 2 - 1}" '
            f'fill="{CARD2 if active else CARD}" stroke="{ACC if active else EDGE2}" stroke-width="1.5"/>']
    x = 18
    for c in codes:
        body.append(flag(c, x, (h - 15) / 2, uid=name[:2]))
        x += 26
    body.append(t(x + 6, h / 2 + size * .36, esc(label), size, 700, TXT if active else SOFT))
    write(name, doc(w, h, label, "".join(body)))


# ───────────────────────── cabeçalhos de secção ─────────────────────────
def section(i, kicker, title):
    h = 104
    body = [f'<defs>{glow_defs()}</defs>',
            t(2, 34, f"{i:02d}", 12, 800, ACC, spacing=2),
            f'<line x1="28" y1="30" x2="46" y2="30" stroke="{EDGE2}"/>',
            t(56, 34, esc(tr(kicker).upper()), 11.5, 700, MUTED, spacing=3),
            t(0, 80, esc(title), 30, 700, TXT, spacing=-.5)]
    x0 = text_w(tr(title), 30) + 28
    body.append(f'<line x1="{n(x0)}" y1="70" x2="{W}" y2="70" stroke="{EDGE}"/>')
    body.append(f'<rect x="{n(x0 + 140)}" y="69" width="220" height="2" fill="url(#gH)">'
                f'<animate attributeName="x" dur="7s" repeatCount="indefinite" values="{n(x0)};{W - 220};{n(x0)}"/></rect>')
    write(f"sec-{i:02d}.svg", doc(W, h, f"{i:02d} — {tr(title)}", "".join(body)))


# ───────────────────────── perfil ─────────────────────────
def smith(cx, cy, R):
    """Carta de Smith com um caminho de casamento de impedância animado."""
    out = [f'<defs><clipPath id="sc"><circle cx="{cx}" cy="{cy}" r="{R}"/></clipPath>'
           f'<radialGradient id="sg" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="{ACC}" stop-opacity=".1"/>'
           f'<stop offset="1" stop-color="{ACC}" stop-opacity=".02"/></radialGradient></defs>',
           f'<circle cx="{cx}" cy="{cy}" r="{R + 22}" stroke="{EDGE}" stroke-dasharray="2 6"/>',
           f'<circle cx="{cx}" cy="{cy}" r="{R}" fill="url(#sg)" stroke="{ACC}" stroke-opacity=".6" stroke-width="1.3"/>',
           f'<g clip-path="url(#sc)">']
    S = lambda u, v: (cx + u * R, cy - v * R)  # noqa: E731
    for r in (0.2, 0.5, 1, 2, 5):
        c, rad = r / (1 + r), 1 / (1 + r)
        x, y = S(c, 0)
        out.append(f'<circle cx="{n(x)}" cy="{n(y)}" r="{n(rad * R)}" stroke="{ACC}" stroke-opacity=".28"/>')
    for xv in (0.2, 0.5, 1, 2, 5):
        for sgn in (1, -1):
            x, y = S(1, sgn / xv)
            out.append(f'<circle cx="{n(x)}" cy="{n(y)}" r="{n(R / xv)}" stroke="{ACC}" stroke-opacity=".2"/>')
    out.append(f'<line x1="{cx - R}" y1="{cy}" x2="{cx + R}" y2="{cy}" stroke="{ACC}" stroke-opacity=".4"/>')
    out.append("</g>")

    # caminho: carga 0.4 - j0.8 → série L (r const.) → shunt C (g = 1) → 50 Ω
    def gamma(z):
        g = (z - 1) / (z + 1)
        return S(g.real, g.imag)
    pts = [gamma(complex(0.4, x)) for x in [(-0.8 + 1.29 * i / 30) for i in range(31)]]
    y0 = 1 / complex(0.4, 0.49)
    pts += [gamma(1 / complex(1, y0.imag * (1 - i / 30))) for i in range(1, 31)]
    d = "M " + " L ".join(f"{n(a)} {n(b)}" for a, b in pts)
    out.append(f'<path d="{d}" stroke="{COPPER}" stroke-width="2.2" stroke-linecap="round" fill="none" '
               f'stroke-dasharray="520" stroke-dashoffset="520">'
               f'<animate attributeName="stroke-dashoffset" dur="2s" repeatCount="indefinite" values="520;0;0;520" '
               f'keyTimes="0;.45;.85;1"/></path>')
    lx, ly = pts[0]
    out.append(f'<circle cx="{n(lx)}" cy="{n(ly)}" r="4.5" fill="{COPPER}"/>')
    out.append(t(lx + 10, ly + 16, "Z<tspan font-size=\"9\" dy=\"3\">L</tspan>", 13, 700, COPPER))
    out.append(f'<circle cx="{cx}" cy="{cy}" r="5" fill="{ACC_L}"/>'
               f'<circle cx="{cx}" cy="{cy}" r="5" stroke="{ACC_L}">{anim("r", 2.2, [5, 18])}'
               f'{anim("stroke-opacity", 2.2, [.9, 0])}</circle>')
    out.append(f'<line x1="{cx + 6}" y1="{cy - 6}" x2="{cx + 52}" y2="{cy - 52}" stroke="{ACC_L}" stroke-opacity=".6"/>')
    out.append(t(cx + 58, cy - 54, "50 Ω", 13, 700, ACC_L))
    return "".join(out)


def globe(cx, cy, R):
    """Globo em rotação lenta (meridianos animados), pontos e Faro marcado."""
    out = [f'<defs><radialGradient id="gg" cx=".42" cy=".38" r=".62"><stop offset="0" stop-color="{ACC}" stop-opacity=".16"/>'
           f'<stop offset="1" stop-color="{ACC}" stop-opacity=".02"/></radialGradient></defs>',
           f'<circle cx="{cx}" cy="{cy}" r="{R + 22}" stroke="{EDGE}" stroke-dasharray="2 6"/>',
           f'<circle cx="{cx}" cy="{cy}" r="{R}" fill="url(#gg)" stroke="{ACC}" stroke-opacity=".6" stroke-width="1.3"/>']
    # paralelos
    for lat in (-60, -40, -20, 0, 20, 40, 60):
        y = cy - R * math.sin(math.radians(lat))
        hw = R * math.cos(math.radians(lat))
        op = .45 if lat == 0 else .2
        out.append(f'<line x1="{n(cx - hw)}" y1="{n(y)}" x2="{n(cx + hw)}" y2="{n(y)}" stroke="{ACC}" stroke-opacity="{op}"/>')
    # rotação completa em D segundos; os meridianos repetem-se a cada 20°, por isso o laço deles dura D·20/360
    D, F = 12, 72
    steps = 12
    for k in range(9):
        vals = [n(R * abs(math.sin(math.radians(k * 20 + 20 * s / steps)))) for s in range(steps + 1)]
        out.append(f'<ellipse cx="{cx}" cy="{cy}" rx="{vals[0]}" ry="{R}" stroke="{ACC}" stroke-opacity=".22">'
                   f'<animate attributeName="rx" dur="{D * 20 / 360:.3f}s" repeatCount="indefinite" values="{";".join(vals)}"/></ellipse>')

    def track(lat, lon0):
        xs, ops = [], []
        for s in range(F + 1):
            lon = math.radians(lon0 + 360 * s / F)
            xs.append(cx + R * math.cos(math.radians(lat)) * math.sin(lon))
            vis = math.cos(math.radians(lat)) * math.cos(lon)
            ops.append(f"{(.25 + .7 * vis) if vis > 0 else 0:.2f}")
        return xs, ops

    # pontos sobre a esfera inteira; só os do lado da frente aparecem
    rnd = random.Random(11)
    for i in range(120):
        lat = math.degrees(math.asin(rnd.uniform(-.97, .97)))
        lon0 = rnd.uniform(-180, 180)
        xs, ops = track(lat, lon0)
        y = cy - R * math.sin(math.radians(lat))
        out.append(f'<rect x="{n(xs[0] - 1.2)}" y="{n(y - 1.2)}" width="2.4" height="2.4" fill="{ACC_L}" opacity="{ops[0]}">'
                   f'{anim("x", D, [n(v - 1.2) for v in xs])}{anim("opacity", D, ops)}</rect>')
    # Faro (37.02° N) gira junto com o globo
    flat = 37.02
    xs, ops = track(flat, -18)
    fx, fy = xs[0], cy - R * math.sin(math.radians(flat))
    dx = ";".join(f"{n(v - fx)} 0" for v in xs)
    out.append(f'<g opacity="{ops[0]}">{anim("opacity", D, [min(1, float(o) * 1.4) for o in ops])}'
               f'<animateTransform attributeName="transform" type="translate" dur="{D}s" repeatCount="indefinite" values="{dx}"/>'
               f'<circle cx="{n(fx)}" cy="{n(fy)}" r="4" fill="{COPPER}"/>'
               f'<circle cx="{n(fx)}" cy="{n(fy)}" r="4" stroke="{COPPER}">{anim("r", 2.2, [4, 16])}'
               f'{anim("stroke-opacity", 2.2, [.9, 0])}</circle>'
               f'<line x1="{n(fx + 5)}" y1="{n(fy - 5)}" x2="{n(fx + 30)}" y2="{n(fy - 24)}" stroke="{COPPER}" stroke-opacity=".7"/>'
               f'{t(fx + 34, fy - 26, "Faro", 12.5, 700, COPPER)}</g>')
    return "".join(out)


def about():
    h = 500
    body = [card(W, h), smith(786, 222, 112), globe(1040, 222, 112)]
    body.append(t(786, 392, "Impedance matching", 13.5, 700, TXT, anchor="middle"))
    body.append(t(786, 414, esc(tr("Smith chart")) + " · Z<tspan font-size=\"8\" dy=\"2\">L</tspan><tspan dy=\"-2\"> → 50 Ω</tspan>",
                  11.5, 500, MUTED, anchor="middle"))
    body.append(t(1040, 392, "Faro, Portugal", 13.5, 700, TXT, anchor="middle"))
    body.append(t(1040, 414, "37.0194° N · 7.9322° W", 11.5, 500, MUTED, anchor="middle"))
    body.append(t(56, 74, "PROFILE", 11.5, 800, ACC, spacing=3))
    body.append(t(56, 118, "Hardware, firmware and radio,", 27, 700, TXT, spacing=-.4))
    body.append(f'<text x="56" y="154" font-family="{SERIF}" font-style="italic" font-size="29" font-weight="500" '
                f'fill="{ACC_L}">{esc(tr("end to end."))}</text>')
    para = ["Mechatronics Engineer and MSc student in Electronic Engineering (RF)",
            "at the University of Algarve. I work where hardware, firmware and",
            "communications meet: schematic and PCB, the code, the radio link and",
            "the field test. Today I'm an R&D Engineer at Smartconnect, building",
            "IoT for water monitoring and smart cities."]
    for i, ln in enumerate(para):
        body.append(t(56, 198 + i * 24, esc(ln), 15, 500, SOFT))
    a, b, c = F1_LINE[vf_style.LANG]
    body.append(f'<rect x="56" y="{327 - 9}" width="7" height="7" fill="#E10600" transform="rotate(45 59.5 {327 - 5.5})"/>'
                + t(72, 327, f'{esc(a)} <tspan fill="{TXT}" font-weight="700">{esc(b)}</tspan>{esc(c)}', 13.5, 500, MUTED))
    cols = [("01", "Hardware &amp; PCB", ["Schematics and layout", "in Altium and KiCad."]),
            ("02", "Firmware", ["C/C++, Zephyr RTOS and", "LVGL on MCUs."]),
            ("03", "RF &amp; IoT", ["LoRa, NB-IoT, MQTT", "and OTA in the field."])]
    for i, (num, title, desc) in enumerate(cols):
        x = 56 + i * 190
        body.append(f'<rect x="{x}" y="348" width="26" height="2" fill="{ACC}"/>')
        body.append(f'<line x1="{x + 30}" y1="349" x2="{x + 170}" y2="349" stroke="{EDGE2}"/>')
        body.append(f'<text x="{x}" y="384" font-family="{SERIF}" font-style="italic" font-size="20" fill="{ACC}">{num}'
                    f'<tspan font-family="{SANS}" font-style="normal" font-size="15" font-weight="700" fill="{TXT}" dx="8">'
                    f'{esc(tr(title.replace("&amp;", "&")))}</tspan></text>')
        for j, d in enumerate(desc):
            body.append(t(x, 410 + j * 19, esc(d), 12.5, 500, MUTED))
    write("about.svg", doc(W, h, "Profile — Mechatronics Engineer and MSc student in Electronic Engineering (RF), "
                                 "R&D Engineer at Smartconnect, Faro.", "".join(body), serif=True))


# ───────────────────────── experiência ─────────────────────────
EXPERIENCE = [
    ("2026 — now", "R&D Engineer", "Smartconnect · Faro, Portugal",
     "IoT for water monitoring, smart irrigation and smart cities.", ["IoT", "Telemetry", "LoRa · NB-IoT"], True),
    ("2025 — now", "Field Applications Engineer", "Ciontek · Toshiba Brazil",
     "Toshiba microcontrollers and discretes, supporting R&D teams.", ["Toshiba MCU", "Discretes"], True),
    ("2023 — 2026", "R&D Engineer", "Tech Lab Development",
     "Electronics, mechanics and software for new products.", ["Hardware", "Firmware", "CAD"], False),
    ("2022 — 2024", "R&D Researcher & Developer", "Verin",
     "Product development under ISO 9001.", ["Altium", "SolidWorks", "ISO 9001"], False),
    ("2019 — 2020", "Soldier · CAD Designer", "Brazilian Army · 3rd Area Telematics Center",
     "Technical (engineering) division of a telecommunications unit.", ["CAD", "Telecom"], False),
    ("2018 — 2022", "Mechatronics Developer", "Tecnohold",
     "PCB design and firmware for embedded products.", ["PCB", "Firmware"], False),
]


def experience():
    row = 86
    top = 44
    h = top + row * len(EXPERIENCE) + 22
    body = [card(W, h)]
    lx = 236
    body.append(f'<line x1="{lx}" y1="{top + 14}" x2="{lx}" y2="{top + row * (len(EXPERIENCE) - 1) + 14}" '
                f'stroke="{EDGE2}" stroke-width="1.5"/>')
    for i, (period, role, org, desc, tags, now) in enumerate(EXPERIENCE):
        y = top + i * row
        col = GREEN if now else ACC
        body.append(t(56, y + 19, esc(period), 13, 700, col, MONO))
        body.append(f'<circle cx="{lx}" cy="{y + 14}" r="5.5" fill="{BG}" stroke="{col}" stroke-width="1.6"/>')
        if now:
            body.append(f'<circle cx="{lx}" cy="{y + 14}" r="5.5" stroke="{col}">{anim("r", 2.4, [5.5, 13])}'
                        f'{anim("stroke-opacity", 2.4, [.8, 0])}</circle>')
        else:
            body.append(f'<circle cx="{lx}" cy="{y + 14}" r="2" fill="{col}"/>')
        body.append(t(268, y + 20, esc(role), 18, 700, TXT))
        body.append(t(268, y + 43, esc(org), 13.5, 600, ACC_L if now else SOFT))
        body.append(t(268, y + 63, esc(desc), 13, 500, MUTED))
        x = W - 48
        for tag in reversed(tags):
            w = text_w(tr(tag), 11.5, .2) + 24
            x -= w
            c, _ = chip(x, y + 6, tag)
            body.append(c)
            x -= 8
        if i < len(EXPERIENCE) - 1:
            body.append(f'<line x1="268" y1="{y + row - 8}" x2="{W - 48}" y2="{y + row - 8}" stroke="{EDGE}" '
                        f'stroke-dasharray="2 5"/>')
    alt = tr("Experience — ") + "; ".join(f"{tr(p)}: {tr(r)}{tr(' at ')}{tr(o)}" for p, r, o, *_ in EXPERIENCE)
    write("experience.svg", doc(W, h, alt.replace("&amp;", "&"), "".join(body)))


# ───────────────────────── projetos ─────────────────────────
def water_scene(cx, cy):
    """Nó sensor isométrico numa conduta de água, com telemetria a subir."""
    k = 26
    P = lambda x, y, z: iso(cx, cy, k, x, y, z)  # noqa: E731
    out = [f'<defs><linearGradient id="wl" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#11222D"/>'
           f'<stop offset="1" stop-color="#081118"/></linearGradient>'
           f'<linearGradient id="wd" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{ACC_L}"/>'
           f'<stop offset="1" stop-color="{ACC}"/></linearGradient></defs>']
    # base
    for lvl, op in ((-.35, .35), (0, .9)):
        b = [P(-4, -4, lvl), P(4, -4, lvl), P(4, 4, lvl), P(-4, 4, lvl)]
        out.append(poly(b, CARD2 if lvl == 0 else "none", ACC if lvl == 0 else EDGE2, 1.1, op))
    for i in range(-3, 4):
        out.append(line(P(i, -4, 0), P(i, 4, 0), ACC, .6, .1))
        out.append(line(P(-4, i, 0), P(4, i, 0), ACC, .6, .1))
    # conduta
    out.append(line(P(-4, 1.6, .35), P(4, 1.6, .35), ACC_D, 11, .55))
    p0, p1 = P(-4, 1.6, .35), P(4, 1.6, .35)
    out.append(f'<line x1="{n(p0[0])}" y1="{n(p0[1])}" x2="{n(p1[0])}" y2="{n(p1[1])}" stroke="{ACC_L}" '
               f'stroke-width="1.4" stroke-dasharray="6 10" stroke-linecap="round">'
               f'<animate attributeName="stroke-dashoffset" dur="1.6s" repeatCount="indefinite" values="32;0"/></line>')
    # caixa do nó
    x0, x1, y0, y1, z0, z1 = -1.2, 1.2, -1.6, .8, 0, 2.2
    top = [P(x0, y0, z1), P(x1, y0, z1), P(x1, y1, z1), P(x0, y1, z1)]
    right = [P(x1, y0, z0), P(x1, y1, z0), P(x1, y1, z1), P(x1, y0, z1)]
    left = [P(x0, y1, z0), P(x1, y1, z0), P(x1, y1, z1), P(x0, y1, z1)]
    out.append(poly(left, "url(#wl)", ACC, 1.2, .9))
    out.append(poly(right, CARD, ACC, 1.2, .9))
    out.append(poly(top, "#14303F", ACC_L, 1.2, .95))
    # LED e ecrã
    lx, ly = P(-.6, y1, 1.5)
    out.append(f'<circle cx="{n(lx)}" cy="{n(ly)}" r="3" fill="{GREEN}">{anim("opacity", 1.6, [1, .25, 1])}</circle>')
    scr = [P(-.1, y1, .7), P(.9, y1, .7), P(.9, y1, 1.7), P(-.1, y1, 1.7)]
    out.append(poly(scr, ACC, ACC, .8, .6, ' fill-opacity=".18"'))
    # antena
    a0, a1 = P(.6, -1, z1), P(.6, -1, z1 + 2.3)
    out.append(line(a0, a1, SOFT, 2, .85))
    out.append(f'<circle cx="{n(a1[0])}" cy="{n(a1[1])}" r="3.6" fill="{ACC_L}"/>')
    for i, r in enumerate((14, 26, 38)):
        d = f"M {n(a1[0] - r * .7)} {n(a1[1] - r * .7)} A {r} {r} 0 0 1 {n(a1[0] + r * .7)} {n(a1[1] - r * .7)}"
        out.append(f'<path d="{d}" stroke="{ACC}" stroke-width="1.6" stroke-linecap="round" opacity="0">'
                   f'{anim("opacity", 2.4, [0, .9, 0], begin=i * .35)}</path>')
    # gota
    gx, gy = P(-3, -2.4, 3.2)
    out.append(f'<path d="M {n(gx)} {n(gy - 24)} C {n(gx + 10)} {n(gy - 9)} {n(gx + 15)} {n(gy - 1)} {n(gx + 15)} {n(gy + 6)} '
               f'A 15 15 0 0 1 {n(gx - 15)} {n(gy + 6)} C {n(gx - 15)} {n(gy - 1)} {n(gx - 10)} {n(gy - 9)} {n(gx)} {n(gy - 24)} Z" '
               f'fill="url(#wd)" fill-opacity=".9"><animateTransform attributeName="transform" type="translate" '
               f'values="0 0;0 -6;0 0" dur="4s" repeatCount="indefinite"/></path>')
    # painel de telemetria flutuante
    px, py = cx + 70, cy - 190
    out.append(f'<g><animateTransform attributeName="transform" type="translate" values="0 0;0 -5;0 0" dur="5s" '
               f'repeatCount="indefinite"/>'
               f'<rect x="{px}" y="{py}" width="150" height="92" rx="12" fill="{CARD}" stroke="{EDGE2}"/>'
               f'{t(px + 14, py + 22, "FLOW · L/s", 9.5, 800, ACC, spacing=1.4)}'
               f'{t(px + 136, py + 22, "LIVE", 9.5, 800, GREEN, anchor="end", spacing=1.4)}')
    vals = [.35, .5, .42, .66, .58, .8, .72, .9]
    for i, v in enumerate(vals):
        bh = v * 46
        out.append(f'<rect x="{px + 16 + i * 15.5}" y="{n(py + 80 - bh)}" width="9" height="{n(bh)}" rx="2" '
                   f'fill="{ACC}" fill-opacity="{.35 + v * .6:.2f}"/>')
    out.append("</g>")
    return "".join(out)


def feat_iot():
    h = 520
    body = [f'<defs><radialGradient id="fg" cx=".76" cy=".55" r=".5"><stop offset="0" stop-color="{ACC}" '
            f'stop-opacity=".12"/><stop offset="1" stop-color="{ACC}" stop-opacity="0"/></radialGradient>'
            f'<clipPath id="fc"><rect width="{W}" height="{h}" rx="22"/></clipPath>{glow_defs()}</defs>',
            card(W, h), f'<g clip-path="url(#fc)"><rect width="{W}" height="{h}" fill="url(#fg)"/>'
            f'<rect x="0" y="0" width="{W}" height="2" fill="url(#gH)"/>',
            water_scene(905, 318), "</g>"]
    p, _ = pill(56, 52, "NOW · R&D AT SMARTCONNECT", GREEN, 11, pulse=True)
    body.append(p)
    body.append(f'<text x="54" y="138" font-family="{SANS}" font-size="50" font-weight="800" fill="{TXT}" '
                f'letter-spacing="-1.2">{WATER_TITLE[vf_style.LANG][0]} <tspan font-family="{SERIF}" font-style="italic" '
                f'font-weight="500" fill="{ACC_L}">{WATER_TITLE[vf_style.LANG][1]}</tspan></text>')
    for i, ln in enumerate(["IoT for water monitoring, smart irrigation and smart",
                            "cities: sensing, telemetry and remote supervision of",
                            "water networks, from the field node to the dashboard."]):
        body.append(t(56, 182 + i * 25, esc(ln), 16, 500, SOFT))
    feats = ["Field sensor nodes", "LoRa &amp; NB-IoT links", "MQTT telemetry",
             "OTA firmware updates", "Low-power hardware", "Remote supervision"]
    for i, f in enumerate(feats):
        x = 56 + (i % 2) * 230
        y = 286 + (i // 2) * 30
        body.append(f'<rect x="{x}" y="{y - 9}" width="7" height="7" rx="1" fill="{ACC}" transform="rotate(45 {x + 3.5} {y - 5.5})"/>')
        body.append(t(x + 18, y, f, 14.5, 600, TXT))
    body.append(f'<line x1="56" y1="390" x2="560" y2="390" stroke="{EDGE2}"/>')
    meta = [("ROLE", "R&amp;D engineering"), ("STACK", "C · Zephyr · LoRa · NB-IoT"), ("WHERE", "Faro, Portugal")]
    x = 56
    for k, v in meta:
        body.append(t(x, 420, k, 10, 800, MUTED, spacing=2))
        body.append(t(x, 443, v, 13.5, 700, TXT))
        x += text_w(tr(v.replace("&amp;", "&")), 13.5) + 40
    write("proj-water.svg", doc(W, h, "Water Telemetry — IoT for water monitoring, smart irrigation and smart cities "
                                      "at Smartconnect. LoRa, NB-IoT, MQTT, OTA.", "".join(body), serif=True))


def tile_art(kind, x, y, w, h):
    cx, cy = x + w / 2, y + h / 2
    g = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="16" fill="{CARD2}" stroke="{EDGE}"/>',
         f'<circle cx="{cx}" cy="{cy}" r="{w * .42}" fill="url(#gR)"/>']
    if kind == "sat":
        g.append(cubesat(cx, cy + 8, 13, "c"))
    elif kind == "radio":
        g.append(f'<line x1="{cx}" y1="{cy + 44}" x2="{cx}" y2="{cy - 10}" stroke="{SOFT}" stroke-width="2"/>'
                 f'<path d="M {cx - 22} {cy + 44} L {cx} {cy - 10} L {cx + 22} {cy + 44}" stroke="{ACC}" '
                 f'stroke-opacity=".6" stroke-width="1.3"/>'
                 f'<circle cx="{cx}" cy="{cy - 14}" r="4" fill="{ACC_L}"/>')
        for i, r in enumerate((16, 30, 44)):
            for s in (-1, 1):
                a0, a1 = (-40, 40) if s > 0 else (140, 220)
                x0, y0 = cx + r * math.cos(math.radians(a0)), cy - 14 + r * math.sin(math.radians(a0))
                x1, y1 = cx + r * math.cos(math.radians(a1)), cy - 14 + r * math.sin(math.radians(a1))
                g.append(f'<path d="M {n(x0)} {n(y0)} A {r} {r} 0 0 1 {n(x1)} {n(y1)}" stroke="{ACC}" '
                         f'stroke-width="1.6" stroke-linecap="round" opacity="0">'
                         f'{anim("opacity", 2.4, [0, .9, 0], begin=i * .35)}</path>')
    elif kind == "opamp":
        g.append(f'<path d="M {cx - 34} {cy - 38} L {cx + 36} {cy} L {cx - 34} {cy + 38} Z" stroke="{ACC}" '
                 f'stroke-width="1.6" fill="{ACC}" fill-opacity=".08" stroke-linejoin="round"/>'
                 f'{t(cx - 26, cy - 10, "−", 15, 700, ACC_L)}{t(cx - 26, cy + 20, "+", 15, 700, ACC_L)}'
                 f'<path d="M {cx - 58} {cy - 16} H {cx - 34} M {cx - 58} {cy + 16} H {cx - 34} M {cx + 36} {cy} H {cx + 60}" '
                 f'stroke="{SOFT}" stroke-width="1.5"/>'
                 f'<path d="M {cx + 48} {cy} V {cy - 52} H {cx - 46} V {cy - 16}" stroke="{COPPER}" stroke-width="1.4" '
                 f'stroke-dasharray="4 4"><animate attributeName="stroke-dashoffset" dur="1.4s" repeatCount="indefinite" '
                 f'values="16;0"/></path>')
    return "".join(g)


def compact(name, art, kicker, title, desc, chips, status, status_col, meta, alt):
    h = 270
    body = [f'<defs>{glow_defs()}</defs>', card(W, h), tile_art(art, 24, 24, 222, 222)]
    x0 = 280
    body.append(t(x0, 62, esc(kicker), 10.5, 800, ACC, spacing=2.4))
    body.append(t(x0, 104, esc(title), 32, 800, TXT, spacing=-.6))
    for i, ln in enumerate(desc):
        body.append(t(x0, 138 + i * 22, esc(ln), 14.5, 500, SOFT))
    x, y = x0, 196
    for c in chips:
        cw = text_w(tr(c), 11.5, .2) + 24
        if x + cw > 860:
            x, y = x0, y + 32
        s, _ = chip(x, y, c)
        body.append(s)
        x += cw + 8
    body.append(f'<line x1="890" y1="40" x2="890" y2="{h - 40}" stroke="{EDGE}"/>')
    sw = text_w(tr(status), 10.5, 1.3) + 40
    p, _ = pill(W - 44 - sw, 40, status, status_col, 10.5, h=26)
    body.append(p)
    y = 112
    for k, v in meta:
        body.append(t(918, y, k, 9.5, 800, MUTED, spacing=2))
        body.append(t(918, y + 21, v, 13.5, 700, TXT))
        y += 52
    write(name, doc(W, h, alt, "".join(body)))


GRID = [
    ("car", "Automotive", ["Embedded electronics and user", "interfaces for vehicles."], "C · Zephyr · LVGL"),
    ("flame", "Fire alarm", ["Hardware and firmware for fire", "detection and alarm systems."], "Altium · Firmware"),
    ("bulb", "Lighting", ["Electronics and firmware for", "lighting systems."], "Hardware · Firmware"),
    ("washer", "White goods", ["Hardware and firmware for home", "appliances."], "Altium · C · Firmware"),
    ("cube", "CAD &amp; 3D printing", ["Enclosures, brackets, fixtures,", "drawings and printed parts."],
     "SolidWorks · Fusion 360 · AutoCAD"),
    ("node", "IoT devices", ["Connected devices, telemetry", "and remote monitoring."], "LoRa · NB-IoT · MQTT · OTA"),
]


def glyph(kind, x, y):
    c, s = ACC, 'stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"'
    if kind == "car":
        return (f'<path d="M {x - 14} {y + 6} A 14 14 0 1 1 {x + 14} {y + 6}" stroke="{c}" {s}/>'
                f'<path d="M {x} {y + 2} L {x + 8} {y - 7}" stroke="{ACC_L}" {s}/><circle cx="{x}" cy="{y + 2}" r="2.4" fill="{c}"/>')
    if kind == "flame":
        return (f'<path d="M {x} {y - 15} C {x + 9} {y - 5} {x + 12} {y} {x + 10} {y + 7} A 10 10 0 0 1 {x - 10} {y + 7} '
                f'C {x - 11} {y + 1} {x - 6} {y - 3} {x - 3} {y - 7} C {x - 1} {y - 3} {x + 1} {y - 2} {x + 2} {y - 1} Z" '
                f'stroke="{COPPER}" {s}/>')
    if kind == "bulb":
        return (f'<path d="M {x - 5} {y + 8} V {y + 4} A 10 10 0 1 1 {x + 5} {y + 4} V {y + 8} Z" stroke="{c}" {s}/>'
                f'<path d="M {x - 4} {y + 12} H {x + 4}" stroke="{c}" {s}/>')
    if kind == "washer":
        return (f'<rect x="{x - 12}" y="{y - 14}" width="24" height="28" rx="4" stroke="{c}" {s}/>'
                f'<circle cx="{x}" cy="{y + 3}" r="7" stroke="{ACC_L}" {s}/><path d="M {x - 8} {y - 9} H {x - 3}" stroke="{c}" {s}/>')
    if kind == "cube":
        return (f'<path d="M {x} {y - 14} L {x + 12} {y - 7} V {y + 7} L {x} {y + 14} L {x - 12} {y + 7} V {y - 7} Z" stroke="{c}" {s}/>'
                f'<path d="M {x - 12} {y - 7} L {x} {y} L {x + 12} {y - 7} M {x} {y} V {y + 14}" stroke="{c}" {s}/>')
    return (f'<rect x="{x - 9}" y="{y - 2}" width="18" height="14" rx="3" stroke="{c}" {s}/>'
            f'<path d="M {x + 4} {y - 2} V {y - 13}" stroke="{c}" {s}/>'
            f'<path d="M {x - 2} {y - 15} A 7 7 0 0 1 {x + 10} {y - 15}" stroke="{ACC_L}" {s}/>')


def grid():
    cols, tw, th, gap, pad = 3, 368, 196, 16, 16
    h = pad * 2 + th * 2 + gap
    body = [f'<rect x=".5" y=".5" width="{W - 1}" height="{h - 1}" rx="22" fill="{BG}" stroke="{EDGE}"/>']
    for i, (kind, title, desc, stack) in enumerate(GRID):
        x = pad + (i % cols) * (tw + gap)
        y = pad + (i // cols) * (th + gap)
        body.append(card(tw, th, 16, CARD, EDGE, x, y))
        body.append(f'<rect x="{x + 24}" y="{y + 24}" width="48" height="48" rx="12" fill="{CARD2}" stroke="{EDGE2}"/>')
        body.append(glyph(kind, x + 48, y + 48))
        body.append(t(x + 88, y + 55, title, 18, 700, TXT))
        for j, d in enumerate(desc):
            body.append(t(x + 24, y + 104 + j * 20, esc(d), 13.5, 500, MUTED))
        body.append(f'<line x1="{x + 24}" y1="{y + 148}" x2="{x + tw - 24}" y2="{y + 148}" stroke="{EDGE}"/>')
        body.append(t(x + 24, y + 172, esc(stack), 12, 700, ACC_L))
    alt = tr("More projects — ") + "; ".join(f"{tr(g[1].replace('&amp;', '&'))}: {g[3]}" for g in GRID)
    write("proj-grid.svg", doc(W, h, alt.replace("&amp;", "&"), "".join(body)))


# ───────────────────────── stack ─────────────────────────
STACK = [
    ("Firmware", ["Languages, RTOS", "and UI."], [
        ("c", "#A8B9CC", "C", ""), ("cplusplus", "#6A9FD8", "C++", ""), ("python", "#FFD43B", "Python", ""),
        (None, "#A78BFA", "Zephyr RTOS", "Z"), (None, "#7FD3C0", "LVGL", "LV"), (None, "#C084FC", "VHDL", "HDL")],
     "Smartconnect · Tech Lab"),
    ("Silicon", ["Microcontrollers", "and tools."], [
        (None, "#FF4D4D", "Toshiba MCU", "T"), ("stmicroelectronics", "#3CB4E6", "STM32", ""),
        ("espressif", "#E7352C", "ESP32", ""), (None, "#5B9BFF", "WCH MCU", "WCH"),
        ("linux", "#FCC624", "Linux", ""), ("git", "#F05032", "Git", "")],
     "Ciontek · Toshiba"),
    ("Hardware &amp; CAD", ["Schematics, PCB", "and mechanics."], [
        ("altiumdesigner", "#C9B37E", "Altium Designer", ""), ("kicad", "#7C93FF", "KiCad", ""),
        ("dassaultsystemes", "#E2231A", "SolidWorks", ""), ("autodesk", "#F58025", "Fusion 360", ""),
        ("autodesk", "#E51050", "AutoCAD", ""), (None, COPPER, "3D printing", "3D")],
     "Verin · Tecnohold"),
    ("Connectivity", ["Radio links and", "field buses."], [
        (None, "#4DB6EE", "LoRa / LoRaWAN", "LoRa"), (None, "#34C38F", "NB-IoT", "NB"),
        ("mqtt", "#B455B4", "MQTT", ""), (None, "#A0AEC0", "RS-485 · Modbus", "485"),
        (None, "#F6AD55", "CAN", "CAN"), ("bluetooth", "#3B9BFF", "BLE · Wi-Fi", "")],
     "IoT &amp; nanosatellite"),
]


def stack():
    h = 560
    cw, gap, pad = 276, 14, 26
    body = [card(W, h)]
    for i, (title, desc, items, used) in enumerate(STACK):
        x = pad + i * (cw + gap)
        y = 26
        ch = h - 52
        body.append(card(cw, ch, 16, CARD2, EDGE, x, y))
        body.append(f'<rect x="{x + 22}" y="{y + 1}" width="30" height="2" fill="{ACC}"/>')
        body.append(f'<text x="{x + 22}" y="{y + 50}" font-family="{SERIF}" font-style="italic" font-size="26" '
                    f'fill="{ACC}">0{i + 1}</text>')
        # pilha de camadas (destaca a camada desta coluna)
        lx, ly = x + cw - 52, y + 40
        for j in range(4):
            yy = ly + (3 - j) * 7
            on = j == 3 - i
            body.append(f'<path d="M {lx} {yy - 9} L {lx + 22} {yy} L {lx} {yy + 9} L {lx - 22} {yy} Z" '
                        f'fill="{ACC if on else CARD}" fill-opacity="{.85 if on else 1}" stroke="{ACC if on else EDGE2}"/>')
        body.append(t(x + 22, y + 104, title, 19, 700, TXT))
        for j, d in enumerate(desc):
            body.append(t(x + 22, y + 128 + j * 18, esc(d), 12.5, 500, MUTED))
        for j, (icon, col, label, mono) in enumerate(items):
            yy = y + 172 + j * 52
            body.append(icon_tile(x + 22, yy, icon, col, mono, 40))
            body.append(t(x + 76, yy + 26, esc(label), 15.5, 600, SOFT))
        if i < 3:
            ax = x + cw + gap / 2
            body.append(f'<circle cx="{n(ax)}" cy="{y + 102}" r="2.5" fill="{ACC}">{anim("opacity", 2, [1, .2, 1], begin=i * .4)}</circle>')
    alt = tr("Tech stack in four layers — ") + " ".join(
        f"{tr(s[0].replace('&amp;', '&'))}: {', '.join(tr(it[2]) for it in s[2])}." for s in STACK)
    write("stack.svg", doc(W, h, alt.replace("&amp;", "&"), "".join(body), serif=True))


# ───────────────────────── contacto ─────────────────────────
def contact(name, kicker, title, sub, icon, col, primary=False):
    w, h = 590, 150
    body = [f'<defs>{glow_defs()}</defs>',
            card(w, h, 20, CARD2 if primary else CARD, ACC if primary else EDGE)]
    if primary:
        body.append(f'<rect x="1" y="1" width="{w - 2}" height="2" fill="url(#gH)"/>')
    body.append(icon_tile(32, 45, icon, col, "", 60))
    body.append(t(116, 62, esc(kicker), 10.5, 800, ACC, spacing=2.4))
    body.append(t(116, 94, esc(title), 22, 700, TXT))
    body.append(t(116, 118, esc(sub), 13.5, 500, MUTED))
    ax = w - 44
    body.append(f'<circle cx="{ax}" cy="75" r="18" stroke="{EDGE2}" fill="{CARD}"/>'
                f'<path d="M {ax - 6} 75 H {ax + 5} M {ax + 1} 70.5 L {ax + 5.5} 75 L {ax + 1} 79.5" stroke="{ACC_L}" '
                f'stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>')
    write(name, doc(w, h, f"{title} — {sub}", "".join(body)))


# ───────────────────────── rodapé ─────────────────────────
def footer():
    h = 240
    body = [f'<defs>{glow_defs()}<clipPath id="fc"><rect width="{W}" height="{h}" rx="24"/></clipPath></defs>',
            card(W, h, 24, BG, EDGE), '<g clip-path="url(#fc)">', stars(20, 20, W - 20, h - 20, 40, 3)]
    # sinal a atravessar o rodapé (onda senoidal modulada)
    pts = []
    for i in range(241):
        x = i * 5
        env = math.sin(math.pi * i / 240)
        pts.append(f"{x} {n(150 + math.sin(i * .35) * 18 * env)}")
    body.append(f'<path d="M {" L ".join(pts)}" stroke="{ACC}" stroke-opacity=".35" stroke-width="1.4" '
                f'stroke-dasharray="1200" stroke-dashoffset="1200"><animate attributeName="stroke-dashoffset" '
                f'dur="8s" repeatCount="indefinite" values="1200;0;0;-1200" keyTimes="0;.45;.6;1"/></path>')
    body.append("</g>")
    aw = len(NAME_ART[0]) * 5.2
    body.append(name_art((W - aw) / 2, 46, 5.2, 9.6))
    body.append(t(W / 2, 130, "MECHATRONICS ENGINEER · EMBEDDED · RF &amp; IOT", 11.5, 800, ACC, anchor="middle", spacing=2.6))
    body.append(t(W / 2, 204, "Faro, Portugal", 12, 500, MUTED, anchor="middle"))
    write("footer.svg", doc(W, h, "Vitor Freire — Mechatronics Engineer, embedded systems, RF and IoT. Faro, Portugal.",
                            "".join(body), serif=True))


def main():
    for lang in ("en", "pt", "es"):
        vf_style.LANG = lang
        print(f"A gerar assets ({lang})…")
        build()


def build():
    header()
    hint("hint-links.svg", "CLICK A BUTTON TO NAVIGATE")
    button("btn-work.svg", "View projects", g_grid)
    button("btn-techlab.svg", "Tech Lab", g_globe)
    button("btn-linkedin.svg", "LinkedIn", g_linkedin)
    button("btn-contact.svg", "Contact", g_mail, primary=True)
    lang_button("lang-en.svg", "English", ["gb"], active=vf_style.LANG == "en")
    lang_button("lang-pt.svg", "Português", ["br", "pt"], active=vf_style.LANG == "pt")
    lang_button("lang-es.svg", "Español", ["es"], active=vf_style.LANG == "es")
    for i, (k, ttl) in enumerate([("Who I am", "Profile"), ("Where I've worked", "Experience"),
                                  ("What I build", "Projects"), ("Tools and layers", "Tech stack"),
                                  ("Let's talk", "Contact")], 1):
        section(i, k, ttl)
    about()
    experience()
    feat_iot()
    compact("proj-sat.svg", "sat", "MSC RESEARCH · UNIVERSITY OF ALGARVE", "Nanosatellite",
            ["CubeSat development: onboard electronics, the RF", "link and the ground data platform."],
            ["RF link", "Embedded", "Python", "Ground station"], "IN RESEARCH", ACC,
            [("FIELD", "Electronic Eng. (RF)"), ("WHERE", "UAlg · Faro")],
            "Nanosatellite — CubeSat research at the University of Algarve: onboard electronics, RF link, ground data.")
    compact("proj-telecom.svg", "radio", "WIRED &amp; WIRELESS LINKS".replace("&amp;", "&"), "Telecommunications",
            ["Communication links for embedded devices, from", "the radio front-end to the field bus."],
            ["LoRa / LoRaWAN", "NB-IoT", "433 / 868 / 915 MHz", "RS-485 · Modbus RTU", "CAN", "BLE · Wi-Fi"],
            "ACROSS PROJECTS", ACC, [("BUSES", "UART · SPI · I²C"), ("BANDS", "Sub-GHz · 2.4 GHz")],
            "Telecommunications — LoRa/LoRaWAN, NB-IoT, RF 433/868/915 MHz, RS-485 Modbus RTU, CAN, BLE, Wi-Fi.")
    compact("proj-circuits.svg", "opamp", "HARDWARE DESIGN", "Analog & Digital Circuits",
            ["Circuit development from signal to logic: amplifiers,", "filters, power stages, MCUs and digital logic."],
            ["Analog electronics", "Op-amps & filters", "Power stages", "Digital logic", "VHDL"],
            "CORE SKILL", GREEN,
            [("FOCUS", "Analog · Digital · Mixed-signal"), ("TOOLS", "Altium · KiCad")],
            "Analog and digital circuits — circuit development: amplifiers, filters, power stages, MCUs and digital logic.")
    grid()
    stack()
    contact("contact-linkedin.svg", "LET'S CONNECT", "LinkedIn", "linkedin.com/in/vitor-a-freire",
            "linkedin", "#3B8FE0", primary=True)
    contact("contact-github.svg", "CODE &amp; NOTES".replace("&amp;", "&"), "GitHub", "github.com/VitorFreire0806",
            "github", "#E6EDF3")
    footer()


if __name__ == "__main__":
    main()
