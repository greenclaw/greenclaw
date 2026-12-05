#!/usr/bin/env python3
"""Generate every SVG in assets/ (banner, buttons; light + dark).

Usage:
  uv run --with fonttools --with brotli scripts/build_assets.py --fonts DIR
DIR must hold SpaceGrotesk.ttf and JetBrainsMono.ttf (variable fonts, SIL OFL 1.1;
see assets/NOTICE). Each SVG embeds woff2 subsets of the weights it uses as base64,
because SVGs rendered through <img> cannot load web fonts.
"""
import argparse, base64, io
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
def banner(theme):
    c = THEMES[theme]; W, H = 1000, 180
    name_w = tw("sg700", "Roman Varnava", 60) + 13 * 60 * -0.02
    css = (".caret{animation:blink 1.1s steps(1) infinite}@keyframes blink{50%{opacity:0}}"
           "@media (prefers-reduced-motion:reduce){.caret{animation:none}}")
    body = f'''<defs><pattern id="dots" width="26" height="26" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1.1" fill="{c["grid"]}"/></pattern></defs>
<rect width="{W}" height="{H}" rx="18" fill="{c["bg"]}"/><rect width="{W}" height="{H}" rx="18" fill="url(#dots)"/>
<rect x=".75" y=".75" width="{W-1.5}" height="{H-1.5}" rx="17.5" fill="none" stroke="{c["line"]}" stroke-width="1.5"/>
<rect x="48" y="34" width="9" height="9" fill="{c["amber"]}"/>
<text x="68" y="43" font-family="{JB}" font-weight="500" font-size="15" letter-spacing="2" fill="{c["teal"]}">$ whoami</text>
<text x="952" y="43" text-anchor="end" font-family="{JB}" font-weight="500" font-size="15" fill="{c["mute"]}">ANTALYA · UTC+3</text>
<text x="46" y="112" font-family="{SG}" font-weight="700" font-size="60" letter-spacing="-1.2" fill="{c["text"]}">Roman Varnava</text>
<rect class="caret" x="{46+name_w+10:.0f}" y="70" width="26" height="48" fill="{c["amber"]}"/>
<text font-family="{SG}" font-weight="500" font-size="22" fill="{c["mute"]}"><tspan x="48" y="148">Plumbing for LLMs</tspan></text>'''
    return svg(W, H, "Roman Varnava", "Plumbing for LLMs.", body,
               ["sg700", "sg500", "jb500"], css)

# ---------------------------------------------------------------- numbers
NUMBERS = [
    ("MODEL CALL", "~1 s → 1–2 ms", ["Python to the ONNX C++ runtime,", "one call in an RTB auction"]),
    ("RTB SERVING", "200k+ RPS", ["Go bidder and ML serving,", "inside a 50 ms bid round-trip"]),
    ("MODERATION", "30% → 85%", ["automatic moderation decisions", "at a 400M-install streaming app"]),
    ("TEAMS LED", "4 · 3 · lead", ["staff engineer of 4, lead of 3,", "then moderation team lead"]),
]

def numbers(theme):
    c = THEMES[theme]; W, H = 880, 380; cw, ch = W / 2, H / 2
    cells = []
    for i, (tag, fig, lab) in enumerate(NUMBERS):
        x, y = (i % 2) * cw, (i // 2) * ch
        assert tw("sg700", fig, 54) < cw - 60, fig
        for l in lab: assert tw("sg500", l, 24) < cw - 50, l
        cells.append(f'''<text x="{x+30}" y="{y+44}" font-family="{JB}" font-weight="500" font-size="17" letter-spacing="2.5" fill="{c["teal"]}">{tag}</text>
<text x="{x+30}" y="{y+110}" font-family="{SG}" font-weight="700" font-size="54" letter-spacing="-1" fill="{c["amber"]}">{escape(fig)}</text>
<text font-family="{SG}" font-weight="500" font-size="24" fill="{c["mute"]}"><tspan x="{x+30}" y="{y+146}">{escape(lab[0])}</tspan><tspan x="{x+30}" y="{y+174}">{escape(lab[1])}</tspan></text>''')
    body = f'''<rect width="{W}" height="{H}" rx="16" fill="{c["panel"]}"/>
<rect x=".75" y=".75" width="{W-1.5}" height="{H-1.5}" rx="15.5" fill="none" stroke="{c["line"]}" stroke-width="1.5"/>
<path d="M{cw} 24V{H-24}M24 {ch}H{W-24}" stroke="{c["line"]}" stroke-width="1.5"/>
{"".join(cells)}'''
    alt = "; ".join(f"{f} ({' '.join(l)})" for _, f, l in NUMBERS)
    return svg(W, H, "Selected numbers", alt, body, ["sg700", "sg500", "jb500"])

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
