"""Small SVG toolkit: theme tokens, text converted to outlines, shared shapes.

GitHub blocks external fonts inside SVG images, so every string is drawn as
glyph outlines. Each glyph is defined once per file and reused.
"""
import re
from pathlib import Path
from xml.sax.saxutils import escape

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

HERE = Path(__file__).parent
ASSETS = HERE.parent / "assets"

DARK = dict(bg="#0B0F1A", alt="#10162A", card="#151C33", border="#2A3558", text="#E6E9F2",
            muted="#9AA3BD", blue="#38BDF8", violet="#A78BFA", ink="#0B0F1A", glow=".16",
            heat=["#1B2440", "#1D4E74", "#2480B0", "#38BDF8", "#A78BFA"])
LIGHT = dict(bg="#F4F7FD", alt="#FFFFFF", card="#FFFFFF", border="#D3DBEC", text="#0F172A",
             muted="#4F5D7A", blue="#0284C7", violet="#7C3AED", ink="#FFFFFF", glow=".10",
             heat=["#E6EBF6", "#A5DCF7", "#38BDF8", "#0284C7", "#7C3AED"])
THEMES = {"dark": DARK, "light": LIGHT}

FILES = {"head": "space-grotesk-latin-700-normal", "headm": "space-grotesk-latin-500-normal",
         "body": "inter-latin-400-normal", "bold": "inter-latin-600-normal"}
_fonts = {}


def font(name):
    if name not in _fonts:
        f = TTFont(HERE / "fonts" / f"{FILES[name]}.ttf")
        _fonts[name] = (f, f.getGlyphSet(), f.getBestCmap(), f["head"].unitsPerEm)
    return _fonts[name]


def width(s, name, size, spacing=0):
    _, gs, cmap, upm = font(name)
    return sum(gs[cmap[ord(c)]].width for c in s) * size / upm + spacing * len(s)


def wrap(s, name, size, limit):
    lines, cur = [], ""
    for word in s.split():
        trial = f"{cur} {word}".strip()
        if cur and width(trial, name, size) > limit:
            lines.append(cur)
            cur = word
        else:
            cur = trial
    return lines + [cur]


class Doc:
    def __init__(self, w, h, title, theme=DARK):
        self.w, self.h, self.title, self.c = w, h, title, theme
        self.glyphs, self.defs, self.css, self.body = {}, [], [], []
        self.gap = 0  # transparent space above and below, so stacked cards never touch

    def add(self, *parts):
        self.body.extend(parts)

    def text(self, x, y, s, name="body", size=15, fill=None, anchor="start", spacing=0, extra=""):
        _, gs, cmap, upm = font(name)
        k = size / upm
        total = width(s, name, size, spacing)
        x -= {"start": 0, "middle": total / 2, "end": total}[anchor]
        if fill == "gradient":  # one outline, so the gradient spans the whole string
            pen, cx = SVGPathPen(gs, ntos=lambda v: f"{v:.0f}"), 0
            for ch in s:
                gs[cmap[ord(ch)]].draw(TransformPen(pen, (1, 0, 0, -1, cx, 0)))
                cx += gs[cmap[ord(ch)]].width + spacing / k
            self.add(f'<path transform="translate({x:.1f} {y:.1f}) scale({k:.5f})" fill="url(#bv)" d="{pen.getCommands()}"/>')
            return total
        out, cx = [], 0
        for ch in s:
            g = cmap[ord(ch)]
            if ch != " ":
                key = (name, g)
                if key not in self.glyphs:
                    pen = SVGPathPen(gs, ntos=lambda v: f"{v:.0f}")
                    gs[g].draw(TransformPen(pen, (1, 0, 0, -1, 0, 0)))
                    self.glyphs[key] = (f"g{len(self.glyphs)}", pen.getCommands())
                out.append(f'<use href="#{self.glyphs[key][0]}" x="{cx:.0f}"/>')
            cx += gs[g].width + spacing / k
        self.add(f'<g transform="translate({x:.1f} {y:.1f}) scale({k:.5f})" '
                 f'fill="{fill or self.c["text"]}" {extra}>{"".join(out)}</g>')
        return total

    def para(self, x, y, s, limit, name="body", size=15, fill=None, lead=1.5):
        for line in wrap(s, name, size, limit):
            self.text(x, y, line, name, size, fill)
            y += size * lead
        return y

    def chips(self, x, y, items, limit, size=12.5):
        """Rounded tags that wrap; returns the y below the last row."""
        cx, h = x, size * 2.1
        for item in items:
            w = width(item, "bold", size) + size * 1.7
            if cx + w > x + limit:
                cx, y = x, y + h + 7
            self.add(f'<rect x="{cx:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{h/2:.1f}" '
                     f'fill="{self.c["blue"]}" fill-opacity=".09" stroke="{self.c["blue"]}" stroke-opacity=".32"/>')
            self.text(cx + size * .85, y + h * .67, item, "bold", size, self.c["blue"])
            cx += w + 7
        return y + h

    def icon(self, slug, x, y, size, fill):
        src = (HERE / "icons" / f"{slug}.svg").read_text(encoding="utf8")
        d = re.search(r'\bd="([^"]+)"', src).group(1)
        self.add(f'<path transform="translate({x:.1f} {y:.1f}) scale({size/24:.4f})" fill="{fill}" d="{d}"/>')

    def panel(self, r=18):
        c = self.c
        self.gap = 4
        self.defs.append(
            f'<linearGradient id="edge" x2="1" y2="1"><stop stop-color="{c["blue"]}" stop-opacity=".75"/>'
            f'<stop offset=".45" stop-color="{c["border"]}"/><stop offset="1" stop-color="{c["violet"]}" stop-opacity=".75"/></linearGradient>'
            f'<linearGradient id="fill" x2="1" y2="1"><stop stop-color="{c["card"]}"/><stop offset="1" stop-color="{c["alt"]}"/></linearGradient>')
        self.add(f'<rect x=".75" y=".75" width="{self.w-1.5}" height="{self.h-1.5}" rx="{r}" fill="url(#fill)" stroke="url(#edge)" stroke-width="1.5"/>')

    def gradient(self, gid="bv"):
        self.defs.append(f'<linearGradient id="{gid}" x2="1"><stop stop-color="{self.c["blue"]}"/>'
                         f'<stop offset="1" stop-color="{self.c["violet"]}"/></linearGradient>')

    def save(self, name):
        glyphs = "".join(f'<path id="{i}" d="{d}"/>' for i, d in self.glyphs.values())
        css = "".join(self.css)
        if css:
            css = f"<style>{css}@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>"
        out = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 {-self.gap} {self.w} {self.h + 2*self.gap}" width="{self.w}" '
               f'height="{self.h + 2*self.gap}" role="img"><title>{escape(self.title)}</title>{css}'
               f'<defs>{glyphs}{"".join(self.defs)}</defs>{"".join(self.body)}</svg>\n')
        path = ASSETS / f"{name}.svg"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(out, encoding="utf8", newline="\n")
