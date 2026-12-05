#!/usr/bin/env python3
"""Generate every SVG in assets/ (banner, numbers, repo cards, buttons; light + dark).

Usage:
  uv run --with fonttools --with brotli scripts/build_assets.py --fonts DIR
DIR must hold SpaceGrotesk.ttf and JetBrainsMono.ttf (variable fonts, SIL OFL 1.1;
see assets/NOTICE). Each SVG embeds woff2 subsets of the weights it uses as base64,
because SVGs rendered through <img> cannot load web fonts.
"""
import argparse, base64, io, math, random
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
def trace_points(x0, x1, base, rnd):
    pts, x, spike = [], x0, 0
    nxt = x0 + 90
    while x <= x1:
        y = base + rnd.uniform(-4, 4)
        if x >= nxt:
            amp = rnd.uniform(26, 52); nxt = x + rnd.uniform(110, 170)
            for k, f in enumerate([0.35, 1.0, 0.55, 0.3, 0.12]):
                pts.append((x + k * 6, base - amp * f + rnd.uniform(-2, 2)))
            x += 5 * 6; continue
        pts.append((x, y)); x += 8
    return pts

def banner(theme):
    c = THEMES[theme]; W, H = 1000, 430
    rnd = random.Random(11)
    pts = trace_points(48, 890, 358, rnd)
    d = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts)
    length = sum(math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1))
    name_w = tw("sg700", "Roman Varnava", 92) + 13 * 92 * -0.02
    chips, x = [], 48
    cr = random.Random(5)
    while x < 900:
        w = cr.choice([22, 34, 46, 28, 58, 38]); chips.append((x, w)); x += w + 8
    chip_svg = "".join(f'<rect x="{x}" y="398" width="{w}" height="12" rx="3" fill="{c["teal"]}" opacity="{0.28 if i % 5 else 0.55}"/>'
                       for i, (x, w) in enumerate(chips))
    last = chips[-1]; cx = last[0] + last[1] + 8
    css = (f".caret{{animation:blink 1.1s steps(1) infinite}}@keyframes blink{{50%{{opacity:0}}}}"
           f".pulse{{stroke-dasharray:130 {length:.0f};stroke-dashoffset:-{length*0.42:.0f};animation:run 5.5s linear infinite}}"
           f"@keyframes run{{from{{stroke-dashoffset:130}}to{{stroke-dashoffset:-{length:.0f}}}}}"
           f"@media (prefers-reduced-motion:reduce){{.caret,.pulse{{animation:none}}}}")
    body = f'''<defs><pattern id="dots" width="26" height="26" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1.1" fill="{c["grid"]}"/></pattern>
<linearGradient id="fade" x1="0" x2="1"><stop offset="0" stop-color="{c["teal"]}" stop-opacity="0"/><stop offset=".08" stop-color="{c["teal"]}" stop-opacity=".8"/><stop offset=".92" stop-color="{c["teal"]}" stop-opacity=".8"/><stop offset="1" stop-color="{c["teal"]}" stop-opacity="0"/></linearGradient></defs>
<rect width="{W}" height="{H}" rx="18" fill="{c["bg"]}"/><rect width="{W}" height="{H}" rx="18" fill="url(#dots)"/>
<rect x=".75" y=".75" width="{W-1.5}" height="{H-1.5}" rx="17.5" fill="none" stroke="{c["line"]}" stroke-width="1.5"/>
<rect x="48" y="52" width="10" height="10" fill="{c["amber"]}"/>
<text x="70" y="62" font-family="{JB}" font-weight="500" font-size="17" letter-spacing="3" fill="{c["teal"]}">AI / ML INFRASTRUCTURE</text>
<text x="952" y="62" text-anchor="end" font-family="{JB}" font-weight="500" font-size="17" fill="{c["mute"]}">ANTALYA · REMOTE</text>
<text x="44" y="168" font-family="{SG}" font-weight="700" font-size="92" letter-spacing="-1.8" fill="{c["text"]}">Roman Varnava</text>
<rect class="caret" x="{44+name_w+14:.0f}" y="100" width="40" height="76" fill="{c["amber"]}"/>
<text font-family="{SG}" font-weight="500" font-size="31" fill="{c["text"]}"><tspan x="48" y="222">Founding engineer, AI/ML infrastructure.</tspan><tspan x="48" y="262" fill="{c["mute"]}">From inference serving to LLM quality.</tspan></text>
<g stroke="{c["line"]}" stroke-width="1" stroke-dasharray="3 6"><line x1="48" x2="952" y1="316" y2="316"/><line x1="48" x2="952" y1="358" y2="358"/></g>
<text x="952" y="310" text-anchor="end" font-family="{JB}" font-weight="500" font-size="13" fill="{c["mute"]}">p99</text>
<text x="952" y="352" text-anchor="end" font-family="{JB}" font-weight="500" font-size="13" fill="{c["mute"]}">p50</text>
<path d="{d}" fill="none" stroke="url(#fade)" stroke-width="2.2" stroke-linejoin="round"/>
<path class="pulse" d="{d}" fill="none" stroke="{c["amber"]}" stroke-width="3.6" stroke-linecap="round" stroke-linejoin="round"/>
{chip_svg}<rect x="{cx}" y="396" width="10" height="16" fill="{c["amber"]}"/>'''
    return svg(W, H, "Roman Varnava", "Founding engineer, AI/ML infrastructure: from inference serving to LLM quality. "
               "Decorative request-latency trace with a moving pulse and a stream of tokens.", body,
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

# ---------------------------------------------------------------- repo cards
REPOS = [
    ("gpuwarden", "Scheduler for rented RunPod GPUs: verified teardown every evening. Also verifies self-hosted vLLM.", "Python", "MIT"),
    ("engram", "Git-native memory for Claude Code agents: local semantic recall and an LLM curator behind a human gate.", "Python", "Apache-2.0"),
    ("mcpwarden", "Local guard between an agent and an untrusted MCP server: pins tool definitions, quarantines on drift.", "Go", "Apache-2.0"),
    ("tokencounter", "Offline token counts and cost estimates per LLM model.", "Python", "MIT"),
]
CARD_W, CARD_FS, CARD_LH = 440, 23, 31

def wrap(text, key, size, limit):
    lines, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if cur and tw(key, t, size) > limit: lines.append(cur); cur = w
        else: cur = t
    return lines + [cur]

def card(theme, repo):
    name, text, lang, lic = repo
    lines = wrap(text, "sg500", CARD_FS, CARD_W - 56)
    n = max(len(wrap(r[1], "sg500", CARD_FS, CARD_W - 56)) for r in REPOS)  # same height for every card
    c = THEMES[theme]; W = CARD_W; H = 106 + n * CARD_LH + 66
    fy = H - 44
    ts = "".join(f'<tspan x="28" y="{100+i*CARD_LH}">{escape(l)}</tspan>' for i, l in enumerate(lines))
    body = f'''<rect width="{W}" height="{H}" rx="14" fill="{c["panel"]}"/>
<rect x=".75" y=".75" width="{W-1.5}" height="{H-1.5}" rx="13.5" fill="none" stroke="{c["line"]}" stroke-width="1.5"/>
<rect x="0" y="22" width="5" height="34" fill="{c["amber"]}"/>
<text x="28" y="52" font-family="{SG}" font-weight="700" font-size="34" letter-spacing="-.5" fill="{c["text"]}">{name}</text>
<text x="{W-26}" y="50" text-anchor="end" font-family="{JB}" font-weight="500" font-size="26" fill="{c["amber"]}">↗</text>
<text font-family="{SG}" font-weight="500" font-size="{CARD_FS}" fill="{c["mute"]}">{ts}</text>
<line x1="28" x2="{W-28}" y1="{fy}" y2="{fy}" stroke="{c["line"]}" stroke-width="1.5"/>
<circle cx="35" cy="{fy+23}" r="6" fill="{c["teal"]}"/>
<text x="50" y="{fy+29}" font-family="{JB}" font-weight="500" font-size="18" fill="{c["text"]}">{lang}</text>
<text x="{W-28}" y="{fy+29}" text-anchor="end" font-family="{JB}" font-weight="500" font-size="18" fill="{c["mute"]}">{lic}</text>'''
    return svg(W, H, f"{name}: public repository", text + f" {lang}, {lic}.", body, ["sg700", "sg500", "jb500"])

# ---------------------------------------------------------------- buttons
BUTTONS = [("site", "romavarnava.com"), ("linkedin", "LinkedIn"), ("telegram", "Telegram")]

def button(theme, label):
    c = THEMES[theme]; W, H = 320, 64
    assert tw("sg700", label, 26) < W - 90, label
    body = f'''<rect x=".75" y=".75" width="{W-1.5}" height="{H-1.5}" rx="32" fill="{c["panel"]}" stroke="{c["amber"]}" stroke-width="1.5"/>
<text x="{W/2-14}" y="42" text-anchor="middle" font-family="{SG}" font-weight="700" font-size="26" fill="{c["text"]}">{escape(label)}</text>
<text x="{W-42}" y="42" font-family="{JB}" font-weight="500" font-size="26" fill="{c["amber"]}">↗</text>'''
    return svg(W, H, label, f"Link: {label}", body, ["sg700", "jb500"])

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--fonts", required=True); a = ap.parse_args()
    load_fonts(a.fonts); OUT.mkdir(exist_ok=True)
    for th in THEMES:
        write(f"banner-{th}.svg", banner(th))
        write(f"numbers-{th}.svg", numbers(th))
        for r in REPOS: write(f"card-{r[0]}-{th}.svg", card(th, r))
        for k, lab in BUTTONS: write(f"btn-{k}-{th}.svg", button(th, lab))
