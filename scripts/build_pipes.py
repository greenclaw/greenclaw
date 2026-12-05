#!/usr/bin/env python3
"""Generate assets/pipes-pixel-{dark,light}.svg (plumbing schematic for the profile README).

Usage:
  uv run --with fonttools --with brotli --with pillow scripts/build_pipes.py --fonts DIR
DIR must hold JetBrainsMono.ttf (variable, SIL OFL 1.1). The SVGs embed a woff2 subset
as base64 because SVGs rendered through <img> cannot load web fonts. No JS, no URLs;
motion is SMIL (tokens) + CSS (gauge needle), both off under prefers-reduced-motion.
"""
import argparse, base64, io, math
from pathlib import Path
from xml.sax.saxutils import escape
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer
from fontTools import subset

OUT = Path(__file__).resolve().parent.parent / "assets"

# text/mute/amber/teal/grid from greenclaw-profile scripts/build_assets.py THEMES;
# bg per README spec (#0d1117 / #ffffff), so pipe/frame greys are neutral for those grounds
# (outline vs bg >= 3:1).
THEMES = {
    "dark": dict(bg="#0d1117", frame="#1F2B3A", grid="#1B2634", pipe="#5B6B80", fill="#131B26",
                 text="#E8EEF5", mute="#93A1B2", amber="#F4A63B", teal="#43D1BC"),
    "light": dict(bg="#ffffff", frame="#D0D7DE", grid="#E6E9ED", pipe="#8A939D", fill="#F6F8FA",
                  text="#121C26", mute="#55626F", amber="#A85A00", teal="#0B7468"),
}
W = 1000
PIPE = 16      # inner pipe width; outline adds 1.5 px per side
BEND = 20      # elbow radius
SPEED = 80     # token speed, px/s (main line ~10.5 s)
GAP = 125      # token spacing along a route, px (not a multiple of the 140 px fitting pitch in flow)
JB = "'JetBrains Mono',monospace"
FONT_B64 = None


# ---------------------------------------------------------------- font
def load_font(d, text):
    global FONT_B64
    f = instancer.instantiateVariableFont(TTFont(Path(d) / "JetBrainsMono.ttf"), {"wght": 500})
    missing = [ch for ch in set(text) if ord(ch) not in f.getBestCmap()]
    if missing:
        raise SystemExit(f"glyphs missing {missing}")
    opts = subset.Options(); opts.flavor = "woff2"; opts.layout_features = ["kern", "liga", "calt"]
    opts.hinting = False; opts.name_IDs = [1, 2]; opts.notdef_outline = True
    s = subset.Subsetter(opts); s.populate(text=text); s.subset(f)
    buf = io.BytesIO(); f.flavor = "woff2"; f.save(buf)
    FONT_B64 = base64.b64encode(buf.getvalue()).decode()


# ---------------------------------------------------------------- geometry
def _unit(p, q):
    L = math.dist(p, q); return ((q[0] - p[0]) / L, (q[1] - p[1]) / L)

def _lerp(p, q, t):
    return (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t)

def route(pts, r=BEND):
    """Axis-aligned polyline -> (svg path d with rounded elbows, dense samples, elbow-end collars)."""
    pts = [p for i, p in enumerate(pts) if i == 0 or p != pts[i - 1]]
    d, samples, collars, cur = [f"M{pts[0][0]:g} {pts[0][1]:g}"], [pts[0]], [], pts[0]

    def line_to(p):
        nonlocal cur
        n = max(1, int(math.dist(cur, p) // 2))
        samples.extend(_lerp(cur, p, k / n) for k in range(1, n + 1))
        d.append(f"L{p[0]:g} {p[1]:g}"); cur = p

    for i in range(1, len(pts) - 1):
        p, c, n = pts[i - 1], pts[i], pts[i + 1]
        u, v = _unit(p, c), _unit(c, n)
        if abs(u[0] * v[1] - u[1] * v[0]) < 1e-9:
            continue  # collinear
        rr = min(r, math.dist(p, c) / 2, math.dist(c, n) / 2)
        a = (c[0] - u[0] * rr, c[1] - u[1] * rr); b = (c[0] + v[0] * rr, c[1] + v[1] * rr)
        line_to(a)
        for k in range(1, 13):
            t = k / 12
            samples.append(tuple((1 - t) ** 2 * a[j] + 2 * (1 - t) * t * c[j] + t * t * b[j] for j in (0, 1)))
        d.append(f"Q{c[0]:g} {c[1]:g} {b[0]:g} {b[1]:g}"); cur = b
        collars += [(a, u), (b, v)]
    line_to(pts[-1])
    return " ".join(d), samples, collars

def length(samples):
    return sum(math.dist(p, q) for p, q in zip(samples, samples[1:]))

def point_at(samples, s):
    for p, q in zip(samples, samples[1:]):
        L = math.dist(p, q)
        if s <= L:
            return _lerp(p, q, s / L if L else 0)
        s -= L
    return samples[-1]


# ---------------------------------------------------------------- drawing
def pipes(lines, c):
    ds, bands = [], []
    for pts in lines:
        d, _, collars = route(pts); ds.append(f'<path d="{d}"/>')
        for (x, y), (ux, uy) in collars:  # collar band across the pipe at each elbow end
            w, h = (6, PIPE + 8) if abs(ux) > abs(uy) else (PIPE + 8, 6)
            bands.append(f'<rect x="{x - w / 2:g}" y="{y - h / 2:g}" width="{w}" height="{h}" rx="2"/>')
    body = "".join(ds)
    return (f'<g fill="none" stroke-linejoin="round"><g stroke="{c["pipe"]}" stroke-width="{PIPE + 3}">{body}</g>'
            f'<g stroke="{c["fill"]}" stroke-width="{PIPE}">{body}</g></g>'
            f'<g fill="{c["fill"]}" stroke="{c["pipe"]}" stroke-width="1.5">{"".join(bands)}</g>')

def tokens(routes, c):
    moving, still = [], []
    for j, pts in enumerate(routes):
        d, samples, _ = route(pts)
        L = length(samples); dur = L / SPEED; n = max(1, round(L / GAP))
        for k in range(n):
            off = (k / n + j * 0.37) % 1
            moving.append(f'<circle r="3.5"><animateMotion dur="{dur:.2f}s" begin="-{off * dur:.2f}s" '
                          f'repeatCount="indefinite" path="{d}"/></circle>')
            x, y = point_at(samples, off * L)
            still.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3.5"/>')
    return (f'<g class="flow" fill="{c["amber"]}">{"".join(moving)}</g>'
            f'<g class="still" fill="{c["amber"]}">{"".join(still)}</g>')

def flange(x, y, vertical=True):
    w, h = (6, PIPE + 12) if vertical else (PIPE + 12, 6)
    return f'<rect x="{x - w / 2:g}" y="{y - h / 2:g}" width="{w}" height="{h}" rx="2"/>'

def inlet(x, y):
    return f'<rect x="{x}" y="{y - 18}" width="12" height="36" rx="3"/>'

def outlet(x, y, kind, c):
    inner = (f'<path d="M{x + 18} {y - 7}h20M{x + 18} {y + 1}h20M{x + 18} {y + 9}h12" stroke="{c["mute"]}"/>'
             if kind == "server" else
             "".join(f'<rect x="{x + 19 + i * 11}" y="{y - 10 + j * 11}" width="8" height="8" rx="1.5" stroke="{c["mute"]}"/>'
                     for i in (0, 1) for j in (0, 1)))
    return f'{flange(x + 3, y)}<rect x="{x + 10}" y="{y - 22}" width="40" height="44" rx="6"/>{inner}'

def valve(x, y):
    return (f'{flange(x - 34, y)}{flange(x + 34, y)}'
            f'<path d="M{x - 30} {y - 14}L{x} {y}L{x - 30} {y + 14}ZM{x + 30} {y - 14}L{x} {y}L{x + 30} {y + 14}Z" stroke-linejoin="round"/>'
            f'<path d="M{x} {y}V{y - 30}"/><rect x="{x - 18}" y="{y - 36}" width="36" height="6" rx="3"/>'
            f'<circle cx="{x}" cy="{y}" r="3"/>')

def svg(h, title, desc, head, lines, routes, fittings, labels, c):
    css = (f'@font-face{{font-family:"JetBrains Mono";font-weight:500;'
           f'src:url(data:font/woff2;base64,{FONT_B64}) format("woff2")}}' + CSS)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {h}" width="{W}" height="{h}" role="img" '
            f'aria-labelledby="t d"><title id="t">{escape(title)}</title><desc id="d">{escape(desc)}</desc>'
            f'<style>{css}</style>'
            f'<defs><pattern id="dots" width="26" height="26" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1.1" fill="{c["grid"]}"/></pattern>'
            f'<pattern id="hatch" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><path d="M0 0V6" stroke="{c["teal"]}" stroke-width="1" opacity=".55"/></pattern></defs>'
            f'<rect width="{W}" height="{h}" rx="18" fill="{c["bg"]}"/><rect width="{W}" height="{h}" rx="18" fill="url(#dots)"/>'
            f'<rect x=".75" y=".75" width="{W - 1.5}" height="{h - 1.5}" rx="17.5" fill="none" stroke="{c["frame"]}" stroke-width="1.5"/>'
            f'<rect x="48" y="30" width="9" height="9" fill="{c["amber"]}"/>'
            f'<text x="68" y="39" font-family="{JB}" font-weight="500" font-size="15" letter-spacing="2" fill="{c["teal"]}">{escape(head)}</text>'
            f'{pipes(lines, c)}{tokens(routes, c)}'
            f'<g fill="{c["fill"]}" stroke="{c["teal"]}" stroke-width="1.5">{fittings}</g>'
            f'{"".join(labels)}</svg>\n')


# ---------------------------------------------------------------- variant A: named
# ---------------------------------------------------------------- variant B: flow
# ---------------------------------------------------------------- variant C: pixel
# Art pixel = 4 px; layout coordinates are multiples of 8 (2 art px). Pipes are 6 art px wide,
# centred on their layout line. Labels are JetBrains Mono rasterised without antialiasing at 2 px/pixel.
AP, LP = 4, 2
PIXEL = {
    "dark": dict(o="#43D1BC", f="#1F2B3A", p="#0F161F", m="#93A1B2", t="#E8EEF5", a="#F4A63B",
                 bg="#0d1117", grid="#1B2634", frame="#1F2B3A", hop=.22),
    "light": dict(o="#0B7468", f="#FBF8F1", p="#ffffff", m="#55626F", t="#121C26", a="#A85A00",
                  bg="#ffffff", grid="#E3DAC8", frame="#D8CDB8", hop=.25),
}
PFONT = None
HOP = 8          # token hop, px (one layout cell)
NEEDLE = (0, 1, 2, 3, 4, 3, 2, 1)   # gauge frame sequence over one 10 s loop


def _sgn(v):
    return (v > 0) - (v < 0)

def pipe_pixels(lines):
    """Union of thick axis-aligned pipes with stepped outer elbows -> {art px: key}."""
    m = set()
    for pts in lines:
        pts = [(x // AP, y // AP) for x, y in pts]
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            for i in range(min(x0, x1) - 3, max(x0, x1) + 3):
                for j in range(min(y0, y1) - 3, max(y0, y1) + 3):
                    m.add((i, j))
        for p, c, n in zip(pts, pts[1:], pts[2:]):
            ox = _sgn(c[0] - p[0]) - _sgn(n[0] - c[0]); oy = _sgn(c[1] - p[1]) - _sgn(n[1] - c[1])
            x0 = c[0] + 2 if ox > 0 else c[0] - 3; y0 = c[1] + 2 if oy > 0 else c[1] - 3
            for di in range(3):
                for dj in range(3 - di):
                    m.discard((x0 - di * ox, y0 - dj * oy))
    edge = {q for q in m if any(nb not in m for nb in ((q[0] + 1, q[1]), (q[0] - 1, q[1]), (q[0], q[1] + 1), (q[0], q[1] - 1)))}
    return {q: "o" if q in edge else "h" if (q[0], q[1] - 1) in edge or (q[0] - 1, q[1]) in edge else "f" for q in m}

class Px(dict):
    def rect(s, x, y, w, h, k):
        for i in range(x, x + w):
            for j in range(y, y + h):
                s[(i, j)] = k

    def box(s, x, y, w, h, fill="p", cut=1):
        for i in range(w):
            for j in range(h):
                ci, cj = min(i, w - 1 - i), min(j, h - 1 - j)
                if ci + cj < cut:
                    continue
                s[(x + i, y + j)] = "o" if ci == 0 or cj == 0 or ci + cj == cut else fill

    def flange(s, cx, cy, vertical=True):  # centred on a pipe line at art (cx, cy)
        if vertical:
            s.box(cx - 1, cy - 5, 3, 10); s[(cx, cy - 4)] = s[(cx, cy + 3)] = "m"
        else:
            s.box(cx - 5, cy - 1, 10, 3); s[(cx - 4, cy)] = s[(cx + 3, cy)] = "m"

    def text(s, x, y, txt, anchor="middle", key="m"):
        """Rasterise txt at layout (x, baseline y) into this LP-scale layer."""
        asc, desc = PFONT.getmetrics(); w = PFONT.getlength(txt)
        im = Image.new("1", (int(w) + 2, asc + desc), 0); dr = ImageDraw.Draw(im); dr.fontmode = "1"
        dr.text((0, 0), txt, font=PFONT, fill=1)
        gx = round((x - {"start": 0, "middle": w * LP / 2, "end": w * LP}[anchor]) / LP); gy = y // LP - asc
        for i in range(im.width):
            for j in range(im.height):
                if im.getpixel((i, j)):
                    s[(gx + i, gy + j)] = key

def emit(px, c, scale):
    """Pixels -> one crisp path per colour; runs merged across rows into rectangles."""
    by, out = {}, []
    for (x, y), k in px.items():
        by.setdefault(k, []).append((y, x))
    for k in sorted(by):
        runs = []
        for y, x in sorted(by[k]):
            if runs and runs[-1][0] == y and runs[-1][1] + runs[-1][2] == x:
                runs[-1][2] += 1
            else:
                runs.append([y, x, 1])
        live, rects = {}, []
        for y, x, n in runs:
            r = live.get((x, n))
            if r and r[1] + r[3] == y:
                r[3] += 1
            else:
                r = [x, y, n, 1]; rects.append(r); live[(x, n)] = r
        d = "".join(f"M{x * scale} {y * scale}h{n * scale}v{h * scale}h-{n * scale}z" for x, y, n, h in rects)
        col, op = (c["o"], f' fill-opacity="{c["hop"]}"') if k == "h" else (c[k], "")
        out.append(f'<path fill="{col}"{op} d="{d}"/>')
    return "".join(out)

def stair(x, y, w, h, s=4):
    """Rectangle with 2-step pixel corners."""
    return (f"M{x + 2 * s} {y}H{x + w - 2 * s}v{s}h{s}v{s}h{s}V{y + h - 2 * s}h-{s}v{s}h-{s}v{s}"
            f"H{x + 2 * s}v-{s}h-{s}v-{s}h-{s}V{y + 2 * s}h{s}v-{s}h{s}z")

def hop_tokens(routes, c):
    """Tokens hop HOP px at a time (steps() per segment); the transform attribute is the
    still position used by non-animating renderers and under prefers-reduced-motion."""
    css, toks = [], []
    for j, pts in enumerate(routes):
        segs = [(p, q, math.dist(p, q)) for p, q in zip(pts, pts[1:])]
        L = sum(s[2] for s in segs); acc = 0; kf = []
        for p, q, dl in segs:
            kf.append(f"{acc / L * 100:.3f}%{{transform:translate({p[0]}px,{p[1]}px);"
                      f"animation-timing-function:steps({int(dl // HOP)},end)}}")
            acc += dl
        kf.append(f"100%{{transform:translate({pts[-1][0]}px,{pts[-1][1]}px)}}")
        css.append(f"@keyframes r{j}{{{''.join(kf)}}}")
        dur = L / SPEED; n = max(1, round(L / GAP))
        for k in range(n):
            off = (k / n + j * 0.37) % 1
            sx, sy = (round(v / HOP) * HOP for v in point_at(route(pts, 0)[1], off * L))
            toks.append(f'<rect class="tk" x="-4" y="-4" width="8" height="8" transform="translate({sx} {sy})" '
                        f'style="animation:r{j} {dur:.2f}s -{off * dur:.2f}s infinite"/>')
    return "".join(css), f'<g fill="{c["a"]}">{"".join(toks)}</g>'

def pgauge(P, frames, cx, cy):
    R = 7
    for i in range(-R - 1, R + 1):
        for j in range(-R - 1, R + 1):
            r = math.hypot(i + .5, j + .5)
            if r <= R + .5:
                P[(cx + i, cy + j)] = "o" if r > R - .6 else "p"
    for a in range(-120, 121, 40):
        t = math.radians(a); P[(cx + math.floor((R - 2) * math.sin(t)), cy + math.floor(-(R - 2) * math.cos(t)))] = "m"
    for k, a in enumerate((-60, -30, 0, 30, 60)):
        t = math.radians(a)
        for r in range(0, 11):
            frames[k][(cx + math.floor(r / 2 * math.sin(t)), cy + math.floor(-r / 2 * math.cos(t)))] = "t"
    P.rect(cx - 1, cy - 1, 2, 2, "t")
    P.flange(cx - R - 2, cy); P.flange(cx + R + 1, cy)

def pvalve(P, cx, cy):
    for dx in range(1, 8):
        for dy in range(-dx, dx):
            k = "o" if dy in (-dx, dx - 1) or dx == 7 else "p"
            P[(cx - dx, cy + dy)] = k; P[(cx + dx - 1, cy + dy)] = k
    P.rect(cx - 1, cy - 1, 2, 2, "o"); P.rect(cx - 1, cy - 8, 2, 7, "o"); P.box(cx - 5, cy - 10, 10, 3)
    P.flange(cx - 9, cy); P.flange(cx + 8, cy)

def pixel(th):
    c = PIXEL[th]; H = 472; Y, YM, S = 120, 400, (176, 224, 272)
    lines = [[(56, Y), (904, Y)], [(152, Y), (152, YM), (904, YM)], [(368, Y), (368, 224), (408, 224)],
             *[[(424, y), (696, y)] for y in S], [(712, 224), (808, 224), (808, Y)],
             [(600, 272), (600, 320)], [(656, 272), (656, 320)]]
    routes = [[(56, Y), (904, Y)], [(152, Y), (152, YM), (904, YM)],
              *[[(368, Y), (368, 224), (424, 224), (424, y), (696, y), (696, 224), (808, 224), (808, Y)] for y in S],
              [(600, 272), (600, 320)]]
    P, frames, T = Px(), [Px() for _ in range(5)], Px()
    a = lambda v: v // AP
    P.box(a(44), a(Y) - 5, 3, 10)                                   # agent inlet
    for oy, icon in ((Y, "server"), (YM, "gpu")):                   # outlets
        P.flange(a(904), a(oy)); P.box(a(912), a(oy) - 6, 10, 12, cut=2)
        if icon == "server":
            for r in (-3, 0, 3):
                P.rect(a(912) + 2, a(oy) + r - 1 + 1, 6 if r < 3 else 4, 1, "m")
        else:
            for i in (0, 3):
                for j in (0, 3):
                    P.rect(a(912) + 2 + i, a(oy) - 3 + j, 2, 2, "m")
    fx = a(256); P.flange(fx - 9, a(Y)); P.flange(fx + 8, a(Y))      # mcpwarden filter
    P.box(fx - 5, a(Y) - 15, 10, 2); P.box(fx - 7, a(Y) - 13, 14, 26, cut=2)
    for i in range(6):
        for j in range(16):
            P[(fx - 3 + i, a(Y) - 8 + j)] = "o" if (i + j) % 3 == 0 else "p"
    for x in (152, 368, 808):                                       # tees on the main line
        P.box(a(x) - 4, a(Y) - 4, 8, 8)
    for x in (408, 680):                                            # horde manifold + collector
        P.box(a(x), a(144), 8, 40, cut=2)
        for j in (2, 37):
            P[(a(x) + 3, a(144) + j)] = P[(a(x) + 4, a(144) + j)] = "m"
    for x in (600, 656):                                            # engram: drop flanges + tank
        P.flange(a(x), a(320) - 1, vertical=False)
    P.box(a(568), a(320), 32, 12, cut=3)
    for i in range(3, 29, 3):
        P.rect(a(568) + i, a(320) + 9, 2, 1, "m")
    pgauge(P, frames, a(296), a(YM)); pvalve(P, a(760), a(YM))
    T.text(48, 92, "agent", "start"); T.text(952, 92, "MCP server", "end"); T.text(256, 200, "mcpwarden")
    T.text(176, 264, "models", "start"); T.text(440, 324, "horde")
    for y in S:
        T.text(520, y - 18, "session")
    T.text(632, 342, "engram"); T.text(296, 360, "tokencounter"); T.text(760, 452, "gpuwarden")
    T.text(952, 364, "GPU", "end"); T.text(68, 44, "$ pipes --pixel", "start", "o")
    hop_css, toks = hop_tokens(routes, c)
    kf = "".join(f"@keyframes n{k}{{" + "".join(f"{i * 12.5}%{{opacity:{int(v == k)}}}" for i, v in enumerate(NEEDLE))
                 + f"100%{{opacity:{int(NEEDLE[0] == k)}}}}}" for k in range(5))
    css = (hop_css + kf + "".join(f".n{k}{{opacity:{int(k == 2)};animation:n{k} 10s step-end infinite}}" for k in range(5))
           + "@media (prefers-reduced-motion:reduce){.tk,.n0,.n1,.n2,.n3,.n4{animation:none}}")
    desc = ("Pixel-art plumbing schematic. An agent inlet flows through the mcpwarden filter to an MCP server outlet. "
            "The horde manifold splits the line into three parallel session lines that rejoin; an engram tank "
            "hangs below them. A models branch runs through the tokencounter gauge and the gpuwarden valve to a GPU outlet. "
            "Amber pixel tokens hop through the pipes.")
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" '
            f'aria-labelledby="t d" shape-rendering="crispEdges"><title id="t">Plumbing for LLMs: the pipes, pixel edition</title>'
            f'<desc id="d">{escape(desc)}</desc><style>{css}</style>'
            f'<defs><pattern id="px" width="16" height="16" patternUnits="userSpaceOnUse"><rect x="8" y="8" width="2" height="2" fill="{c["grid"]}"/></pattern></defs>'
            f'<path d="{stair(0, 0, W, H)}" fill="{c["frame"]}"/><path d="{stair(2, 2, W - 4, H - 4)}" fill="{c["bg"]}"/>'
            f'<path d="{stair(2, 2, W - 4, H - 4)}" fill="url(#px)"/><rect x="48" y="32" width="8" height="8" fill="{c["a"]}"/>'
            f'{emit(pipe_pixels(lines), c, AP)}{toks}{emit(P, c, AP)}'
            + "".join(f'<g class="n{k}">{emit(fr, c, AP)}</g>' for k, fr in enumerate(frames))
            + f'{emit(T, c, LP)}</svg>\n')


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--fonts", required=True); a = ap.parse_args()
    load_font(a.fonts, "".join(chr(ch) for ch in range(0x20, 0x7F)))
    from PIL import Image, ImageDraw, ImageFont
    PFONT = ImageFont.truetype(str(Path(a.fonts) / "JetBrainsMono.ttf"), 10); PFONT.set_variation_by_axes([500])
    for th in THEMES:
        for name, fn in (("pixel", pixel),):
            p = OUT / f"pipes-{name}-{th}.svg"; p.write_text(fn(th), encoding="utf-8")
            kb = p.stat().st_size / 1024
            assert kb < 150, f"{p.name} is {kb:.0f} KB"
            print(f"{p.name:26s}{kb:6.1f} KB")
