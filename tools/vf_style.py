"""Identidade visual do perfil de Vitor Freire.

Fundo grafite quase preto, texto claro e azul "RF" como cor de destaque
(a mesma cor que o perfil já usava). As fontes Manrope e Fraunces (licença
OFL, ver tools/fonts) são embutidas em base64 para o SVG ter o mesmo aspeto
em qualquer sistema, mesmo dentro de <img> no GitHub.
"""
from __future__ import annotations

import base64
import re
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
FONTS = Path(__file__).resolve().parent / "fonts"
ICONS = Path(__file__).resolve().parent / "icons"
VERSION = "v1"

# ── idioma ── (os textos estão escritos em inglês; i18n.py tem as traduções)
LANG = "en"
try:
    from i18n import TR
except ImportError:  # pragma: no cover
    TR = {}


def tr(s: str) -> str:
    """Traduz um texto (sem escapes) para o idioma atual; sem tradução, devolve o original."""
    if LANG == "en":
        return s
    v = TR.get(s)
    return v[LANG] if v else s


def _tr_xml(s: str) -> str:
    """Igual a tr(), mas para texto que já vem escapado para XML (ignora marcação)."""
    if LANG == "en" or "<" in s:
        return s
    raw = s.replace("&amp;", "&").replace("&lt;", "<").replace("&gt;", ">").replace("&quot;", '"')
    out = tr(raw)
    return s if out == raw else esc(out)

# ── paleta ──
BG = "#06090C"
CARD = "#0B1116"
CARD2 = "#10181F"
EDGE = "#1A242D"
EDGE2 = "#27343F"
TXT = "#ECF1F5"
SOFT = "#C2CCD4"
MUTED = "#84929E"
ACC = "#4DB6EE"      # azul RF
ACC_L = "#9AD6F8"
ACC_D = "#2D7FAE"
GREEN = "#8FD6B4"    # "agora / em produção"
COPPER = "#E3A06A"   # cobre de PCB (detalhes)

SANS = "Manrope, 'Segoe UI', 'Helvetica Neue', Arial, sans-serif"
SERIF = "Fraunces, Georgia, 'Times New Roman', serif"
MONO = "'JetBrains Mono', 'Cascadia Code', Consolas, 'Courier New', monospace"


@lru_cache(maxsize=None)
def _b64(name: str) -> str:
    return base64.b64encode((FONTS / name).read_bytes()).decode()


def font_css(serif: bool = False) -> str:
    css = ("@font-face{font-family:Manrope;font-weight:200 800;font-style:normal;"
           f"src:url(data:font/woff2;base64,{_b64('manrope.woff2')}) format('woff2')}}")
    if serif:
        css += ("@font-face{font-family:Fraunces;font-weight:100 900;font-style:italic;"
                f"src:url(data:font/woff2;base64,{_b64('fraunces-italic.woff2')}) format('woff2')}}")
    return css


def n(v: float) -> str:
    s = f"{v:.1f}"
    return s[:-2] if s.endswith(".0") else s


def esc(s: str) -> str:
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


def text_w(s: str, size: float, spacing: float = 0.0, factor: float = 0.56) -> float:
    """Largura aproximada de texto em Manrope."""
    wide = sum(1 for c in s if c.isupper() or c.isdigit() or c in "mwMW@")
    narrow = sum(1 for c in s if c in "il.,:;|!'· ")
    return (len(s) + wide * 0.2 - narrow * 0.35) * size * factor + spacing * len(s)


def doc(w: int, h: int, title: str, body: str, style: str = "", serif: bool = False) -> str:
    title = tr(title)
    css = font_css(serif) + style
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
            f'fill="none" role="img" aria-label="{esc(title)}"><title>{esc(title)}</title>'
            f"<style>{css}</style>{body}</svg>\n")


def write(name: str, content: str) -> None:
    folder = ASSETS / VERSION if LANG == "en" else ASSETS / VERSION / LANG
    folder.mkdir(parents=True, exist_ok=True)
    (folder / name).write_text(content, encoding="utf-8")
    print(f"  {VERSION}/{"" if LANG == "en" else LANG + "/"}{name:<24} {len(content.encode()) / 1024:7.1f} KB")


def anim(attr: str, dur: float, values, begin: float = 0, extra: str = "") -> str:
    b = f' begin="{begin:.2f}s"' if begin else ""
    return (f'<animate attributeName="{attr}" dur="{dur}s"{b} repeatCount="indefinite" '
            f'values="{";".join(str(v) for v in values)}"{extra}/>')


def card(w: int, h: int, rx: int = 22, fill: str = CARD, stroke: str = EDGE, x: float = 0, y: float = 0) -> str:
    return (f'<rect x="{n(x + .5)}" y="{n(y + .5)}" width="{n(w - 1)}" height="{n(h - 1)}" rx="{rx}" '
            f'fill="{fill}" stroke="{stroke}"/>')


def pill(x: float, y: float, label: str, color: str = ACC, size: float = 11.5, dot: bool = True,
         pulse: bool = False, h: float = 28, fill_op: float = .08) -> tuple[str, float]:
    label = tr(label)
    w = text_w(label, size, 1.3) + (40 if dot else 26)
    tx = x + (28 if dot else 13)
    out = [f'<rect x="{n(x)}" y="{n(y)}" width="{n(w)}" height="{h}" rx="{h / 2}" fill="{color}" '
           f'fill-opacity="{fill_op}" stroke="{color}" stroke-opacity=".38"/>']
    if dot:
        cy = y + h / 2
        out.append(f'<circle cx="{n(x + 15)}" cy="{n(cy)}" r="3.4" fill="{color}"/>')
        if pulse:
            out.append(f'<circle cx="{n(x + 15)}" cy="{n(cy)}" r="3.4" stroke="{color}">'
                       f'{anim("r", 2, [3.4, 10])}{anim("stroke-opacity", 2, [0.9, 0])}</circle>')
    out.append(f'<text x="{n(tx)}" y="{n(y + h / 2 + size * .36)}" font-family="{SANS}" font-size="{size}" '
               f'font-weight="700" letter-spacing="1.3" fill="{color}">{esc(label)}</text>')
    return "".join(out), w


def chip(x: float, y: float, label: str, size: float = 11.5, color: str = SOFT) -> tuple[str, float]:
    label = tr(label)
    w = text_w(label, size, .2) + 24
    return (f'<rect x="{n(x)}" y="{n(y)}" width="{n(w)}" height="24" rx="12" fill="{CARD2}" stroke="{EDGE2}"/>'
            f'<text x="{n(x + 12)}" y="{n(y + 16)}" font-family="{SANS}" font-size="{size}" font-weight="600" '
            f'fill="{color}">{esc(label)}</text>'), w


def t(x: float, y: float, s: str, size: float = 14, weight: int = 500, fill: str = SOFT,
      family: str = SANS, spacing: float = 0, anchor: str = "start", extra: str = "") -> str:
    s = _tr_xml(s)
    ls = f' letter-spacing="{spacing}"' if spacing else ""
    an = f' text-anchor="{anchor}"' if anchor != "start" else ""
    return (f'<text x="{n(x)}" y="{n(y)}" font-family="{family}" font-size="{size}" font-weight="{weight}" '
            f'fill="{fill}"{ls}{an}{extra}>{s}</text>')


@lru_cache(maxsize=None)
def icon_path(name: str) -> str | None:
    f = ICONS / f"{name}.svg"
    if not f.exists():
        return None
    m = re.search(r'<path d="([^"]+)"', f.read_text(encoding="utf-8"))
    return m.group(1) if m else None


def icon_tile(x: float, y: float, name: str | None, color: str, mono: str = "", size: float = 24) -> str:
    """Quadradinho com o logótipo (Simple Icons, CC0) ou um monograma."""
    out = [f'<rect x="{n(x)}" y="{n(y)}" width="{size}" height="{size}" rx="6" fill="{color}" '
           f'fill-opacity=".13" stroke="{color}" stroke-opacity=".32"/>']
    p = icon_path(name) if name else None
    if p:
        s = size * .62
        o = (size - s) / 2
        out.append(f'<svg x="{n(x + o)}" y="{n(y + o)}" width="{n(s)}" height="{n(s)}" viewBox="0 0 24 24">'
                   f'<path fill="{color}" d="{p}"/></svg>')
    else:
        fs = size * .36 if len(mono) <= 2 else size * .28
        out.append(t(x + size / 2, y + size / 2 + fs * .36, esc(mono), fs, 800, color, anchor="middle"))
    return "".join(out)


def glow_defs(idp: str = "g") -> str:
    return (f'<linearGradient id="{idp}H" x1="0" x2="1"><stop offset="0" stop-color="{ACC}" stop-opacity="0"/>'
            f'<stop offset=".5" stop-color="{ACC}"/><stop offset="1" stop-color="{ACC}" stop-opacity="0"/></linearGradient>'
            f'<radialGradient id="{idp}R" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="{ACC}" stop-opacity=".22"/>'
            f'<stop offset="1" stop-color="{ACC}" stop-opacity="0"/></radialGradient>')
