#!/usr/bin/env python3
"""Generate every SVG in assets/ (banner, buttons; light + dark).

Usage:
  uv run --with fonttools --with brotli scripts/build_assets.py --fonts DIR
DIR must hold SpaceGrotesk.ttf and JetBrainsMono.ttf (variable fonts, SIL OFL 1.1;
see assets/NOTICE). Each SVG embeds woff2 subsets of the weights it uses as base64,
because SVGs rendered through <img> cannot load web fonts.
"""
import argparse, base64, io, re
from pathlib import Path
from xml.sax.saxutils import escape
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer
from fontTools import subset

OUT = Path(__file__).resolve().parent.parent / "assets"
CHARS = "".join(chr(c) for c in range(0x20, 0x7F)) + "→↗·–—×"

THEMES = {
    "dark": dict(bg="#0A0E14", panel="#0F161F", line="#1F2B3A", text="#E8EEF5", mute="#93A1B2",
                 amber="#F4A63B", teal="#43D1BC", grid="#1B2634"),
    "light": dict(bg="#F5F0E6", panel="#FBF8F1", line="#D8CDB8", text="#121C26", mute="#55626F",
                  amber="#A85A00", teal="#0B7468", grid="#E3DAC8"),
}

# ---------------------------------------------------------------- fonts
FACES = {}   # key -> (css family, weight, TTFont instance, woff2 base64)

def load_fonts(d):
    d = Path(d)
    spec = [("sg500", "Space Grotesk", 500, "SpaceGrotesk.ttf"), ("sg700", "Space Grotesk", 700, "SpaceGrotesk.ttf"),
            ("jb500", "JetBrains Mono", 500, "JetBrainsMono.ttf")]
    for key, fam, w, fn in spec:
        f = TTFont(d / fn)
        f = instancer.instantiateVariableFont(f, {"wght": w})
        full = f.getBestCmap()
        missing = [c for c in CHARS if ord(c) not in full]
        if missing:
            raise SystemExit(f"{key}: glyphs missing {missing}")
        opts = subset.Options(); opts.flavor = "woff2"; opts.layout_features = ["kern", "liga", "calt"]
        opts.hinting = False; opts.name_IDs = [1, 2]; opts.notdef_outline = True
        s = subset.Subsetter(opts)
        s.populate(text=CHARS)
        sub = TTFont(io.BytesIO(_save(f)))
        s.subset(sub)
        buf = io.BytesIO(); sub.flavor = "woff2"; sub.save(buf)
        FACES[key] = (fam, w, f, base64.b64encode(buf.getvalue()).decode())

def _save(f):
    b = io.BytesIO(); f.save(b); return b.getvalue()

def tw(key, text, size):
    """text width in px using the real advance widths (letter-spacing excluded)."""
    f = FACES[key][2]; cmap = f.getBestCmap(); hm = f["hmtx"]; upm = f["head"].unitsPerEm
    return sum(hm[cmap[ord(c)]][0] for c in text) * size / upm

def css_fonts(keys):
    return "".join(f'@font-face{{font-family:"{FACES[k][0]}";font-weight:{FACES[k][1]};'
                   f'src:url(data:font/woff2;base64,{FACES[k][3]}) format("woff2")}}' for k in keys)

SG = "'Space Grotesk',sans-serif"
JB = "'JetBrains Mono',monospace"

def svg(w, h, title, desc, body, fonts, extra_css="", t=None):
    css = css_fonts(fonts) + extra_css
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" '
            f'aria-labelledby="t d"><title id="t">{escape(title)}</title><desc id="d">{escape(desc)}</desc>'
            f'<style>{css}</style>{body}</svg>\n')

def write(name, content):
    p = OUT / name; p.write_text(content, encoding="utf-8")
    kb = p.stat().st_size / 1024
    assert kb < 150, f"{name} is {kb:.0f} KB"
    print(f"{name:34s}{kb:6.1f} KB")

# ---------------------------------------------------------------- banner
# Artwork drawn in Open Design (scripts/banner-src/<theme>.svg, fonts not embedded);
# this step sets the tagline, sizes the hanging tag to it and embeds the fonts.
TAGLINE = "Green-check deliverer"
SRC = Path(__file__).resolve().parent / "banner-src"
TAG_RECT = re.compile(r'<rect x="\d+" y="158" width="\d+"')

def banner(theme):
    s = (SRC / f"{theme}.svg").read_text(encoding="utf-8")
    w = round(tw("sg500", TAGLINE, 32)) + 48          # 24 px padding each side
    s, n = TAG_RECT.subn(f'<rect x="{402 - w // 2}" y="158" width="{w}"', s)
    assert n == 1, f"{theme}: tag rect matched {n}x"
    for old in ("Plumbing for LLMs",):
        assert old in s, old
        s = s.replace(old, escape(TAGLINE))
    return s.replace("<style>", "<style>" + css_fonts(["sg700", "sg500"]), 1)

# ---------------------------------------------------------------- buttons
BUTTONS = [("site", "romavarnava.com"), ("linkedin", "LinkedIn"), ("telegram", "Telegram")]

def button(theme, label):
    c = THEMES[theme]; W, H = 320, 46
    assert tw("sg700", label, 18) < W - 90, label
    body = f'''<rect x=".75" y=".75" width="{W-1.5}" height="{H-1.5}" rx="23" fill="{c["panel"]}" stroke="{c["amber"]}" stroke-width="1.5"/>
<text x="{W/2-10}" y="29.5" text-anchor="middle" font-family="{SG}" font-weight="700" font-size="18" fill="{c["text"]}">{escape(label)}</text>
<text x="{W-38}" y="29.5" font-family="{JB}" font-weight="500" font-size="18" fill="{c["amber"]}">↗</text>'''
    return svg(W, H, label, f"Link: {label}", body, ["sg700", "jb500"])

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--fonts", required=True); a = ap.parse_args()
    load_fonts(a.fonts); OUT.mkdir(exist_ok=True)
    for th in THEMES:
        write(f"banner-{th}.svg", banner(th))
        for k, lab in BUTTONS: write(f"btn-{k}-{th}.svg", button(th, lab))
