#!/usr/bin/env python3
"""Isometric pixel-art boiler room: assets/pipes-{dark,light}.svg for the GitHub profile README.

Usage:
  uv run --with fonttools --with brotli scripts/build.py --fonts DIR
DIR holds SpaceGrotesk.ttf and JetBrainsMono.ttf (variable, SIL OFL 1.1).
Palette from greenclaw-profile/scripts/build_assets.py (backgrounds set to GitHub's).
The scene is drawn at half resolution and scaled x2 with crisp edges, so every
"pixel" is a 2x2 block; geometry follows a 2:1 isometric grid (tile 16x8 units).
"""
import argparse, base64, io, math
from pathlib import Path
from xml.sax.saxutils import escape
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer
from fontTools import subset

OUT = Path(__file__).resolve().parent.parent / "assets"
W, H = 1000, 420          # px; scene units are px / 2
OX, OY = 90, 84           # scene origin of iso point (0, 0)

PAL = {  # build_assets.py THEMES, bg overridden to GitHub's
    "dark": dict(bg="#0d1117", line="#1F2B3A", text="#E8EEF5", mute="#93A1B2", amber="#F4A63B",
                 teal="#43D1BC", grid="#1B2634"),
    "light": dict(bg="#ffffff", line="#D8CDB8", text="#121C26", mute="#55626F", amber="#A85A00",
                  teal="#0B7468", grid="#E3DAC8"),
}

def mix(a, b, t):
    rgb = lambda h: [int(h[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x + (y - x) * t):02x}" for x, y in zip(rgb(a), rgb(b)))

def theme(name):
    p = dict(PAL[name])
    if name == "dark":
        p.update(ol=mix(p["bg"], "#000000", .5), top=mix(p["line"], p["mute"], .42), left=mix(p["line"], p["mute"], .2),
                 right=mix(p["line"], p["bg"], .3), hi=mix(p["line"], p["mute"], .6), mid=mix(p["line"], p["mute"], .28),
                 lo=mix(p["line"], p["bg"], .4), dial=mix(p["mute"], p["text"], .55), dots=p["grid"],
                 shadow="#000000", shop=".45", steam=p["mute"], glass=mix(p["bg"], p["teal"], .18))
    else:
        w = p["bg"]
        p.update(ol=mix(p["text"], p["mute"], .25), top=mix(w, p["mute"], .08), left=mix(w, p["mute"], .26),
                 right=mix(w, p["mute"], .44), hi=mix(w, p["mute"], .04), mid=mix(w, p["mute"], .24),
                 lo=mix(w, p["mute"], .46), dial=w, dots=mix(w, p["mute"], .22),
                 shadow=p["mute"], shop=".2", steam=p["mute"], glass=mix(w, p["teal"], .12))
    return p

# ---------------------------------------------------------------- fonts
FACES = {}

def load_fonts(d, text):
    chars = sorted(set(text) | {" "})
    for key, fam, w, fn in [("sg", "Space Grotesk", 500, "SpaceGrotesk.ttf"), ("jb", "JetBrains Mono", 500, "JetBrainsMono.ttf")]:
        f = instancer.instantiateVariableFont(TTFont(Path(d) / fn), {"wght": w})
        missing = [c for c in chars if ord(c) not in f.getBestCmap()]
        if missing:
            raise SystemExit(f"{fn}: glyphs missing {missing}")
        o = subset.Options(); o.flavor = "woff2"; o.hinting = False; o.name_IDs = [1, 2]; o.notdef_outline = True
        b = io.BytesIO(); f.save(b); sub = TTFont(io.BytesIO(b.getvalue()))
        s = subset.Subsetter(o); s.populate(text="".join(chars)); s.subset(sub)
        buf = io.BytesIO(); sub.flavor = "woff2"; sub.save(buf)
        FACES[key] = f'@font-face{{font-family:"{fam}";font-weight:{w};src:url(data:font/woff2;base64,{base64.b64encode(buf.getvalue()).decode()}) format("woff2")}}'

SG, JB = "'Space Grotesk',sans-serif", "'JetBrains Mono',monospace"

# ---------------------------------------------------------------- iso geometry (scene units)
def scr(i, j, z=0):
    return OX + 8 * (i - j), OY + 4 * (i + j) - z

def pts(*ps):
    return " ".join(f"{x:g},{y:g}" for x, y in ps)

def poly(ps, fill, c, extra=""):
    return f'<polygon points="{pts(*ps)}" fill="{fill}" stroke="{c["ol"]}"{extra}/>'

def box(c, i, j, z0, a, b, h, top=None, left=None, right=None):
    B, R, F, L = scr(i, j, z0 + h), scr(i + a, j, z0 + h), scr(i + a, j + b, z0 + h), scr(i, j + b, z0 + h)
    Fd, Rd, Ld = scr(i + a, j + b, z0), scr(i + a, j, z0), scr(i, j + b, z0)
    return (poly([L, F, Fd, Ld], left or c["left"], c) + poly([F, R, Rd, Fd], right or c["right"], c)
            + poly([B, R, F, L], top or c["top"], c))

def face_l(i, j, z0, a, b, u0, u1, v0, v1):
    """parallelogram on the +J (left, visible) face of box(i,j,z0,a,b): u along I, v up"""
    return [scr(i + u0, j + b, z0 + v0), scr(i + u1, j + b, z0 + v0), scr(i + u1, j + b, z0 + v1), scr(i + u0, j + b, z0 + v1)]

def face_r(i, j, z0, a, b, u0, u1, v0, v1):
    """parallelogram on the +I (right, visible) face: u from front corner toward -J"""
    return [scr(i + a, j + b - u0, z0 + v0), scr(i + a, j + b - u1, z0 + v0), scr(i + a, j + b - u1, z0 + v1), scr(i + a, j + b - u0, z0 + v1)]

def cyl(c, i, j, z0, r, h, gid, bands=()):
    x, y = scr(i, j, z0); t = y - h
    s = (f'<ellipse cx="{x}" cy="{y}" rx="{r}" ry="{r/2:g}" fill="url(#{gid})" stroke="{c["ol"]}"/>'
         f'<rect x="{x-r}" y="{t}" width="{2*r}" height="{h}" fill="url(#{gid})"/>'
         f'<path d="M{x-r} {t}V{y}M{x+r} {t}V{y}" stroke="{c["ol"]}"/>')
    for v in bands:
        s += f'<path d="M{x-r} {y-v}A{r} {r/2:g} 0 0 0 {x+r} {y-v}" fill="none" stroke="{c["ol"]}" opacity=".7"/>'
    return s + f'<ellipse cx="{x}" cy="{t}" rx="{r}" ry="{r/2:g}" fill="{c["top"]}" stroke="{c["ol"]}"/>'

PR = 3  # pipe radius

def pipe(c, path, flanges=True):
    """path: list of (i,j,z); segments are along I, J or vertical"""
    P = [scr(*p) for p in path]
    segs = list(zip(P, P[1:]))
    def band(d0, d1, col):
        out = ""
        for (x0, y0), (x1, y1) in segs:
            if x0 == x1:  # vertical riser
                out += f'<rect x="{x0+d0}" y="{min(y0,y1)}" width="{d1-d0}" height="{abs(y1-y0)}" fill="{col}"/>'
            else:
                out += f'<polygon points="{pts((x0,y0+d0),(x1,y1+d0),(x1,y1+d1),(x0,y0+d1))}" fill="{col}"/>'
        return out
    shadow = "".join(f'<polygon points="{pts(scr(a[0],a[1],0),scr(b[0],b[1],0),(scr(b[0],b[1],0)[0],scr(b[0],b[1],0)[1]+3),(scr(a[0],a[1],0)[0],scr(a[0],a[1],0)[1]+3))}"/>'
                     for a, b in zip(path, path[1:]) if a[2] == b[2])
    s = f'<g fill="{c["shadow"]}" opacity="{c["shop"]}">{shadow}</g>' if shadow else ""
    s += band(-PR - 1, PR + 1, c["ol"]) + band(-PR, PR, c["mid"]) + band(-PR, -PR + 1, c["hi"]) + band(PR - 1, PR, c["lo"])
    if flanges:
        for p in path[1:-1]:
            s += box(c, p[0] - .4, p[1] - .4, p[2] - PR - 1, .8, .8, 2 * PR + 2)
    return s

def dpath(P):
    return "M" + "L".join(f"{x:g} {y:g}" for x, y in P)

# ---------------------------------------------------------------- scene
Z = 8                                   # pipe centre height
SJ = [1, 3.5, 6]                        # session lines (j)
SI0, SI1 = 8, 22                        # session lines run i: SI0 -> SI1
TANK = (14, -3.6)                       # cogscribe tank floor centre
HZ = 30                                 # memory header height

def scene(c):
    defs = (f'<pattern id="dots" width="16" height="8" patternUnits="userSpaceOnUse"><rect width="1" height="1" fill="{c["dots"]}"/>'
            f'<rect x="8" y="4" width="1" height="1" fill="{c["dots"]}"/></pattern>'
            '<radialGradient id="fadeG" cx=".5" cy=".55" r=".6"><stop offset=".55" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>'
            f'<mask id="fade"><rect width="{W/2}" height="{H/2}" fill="url(#fadeG)"/></mask>')
    for gid, a, b in [("cg", c["top"], c["right"]), ("tg", c["hi"], c["lo"])]:
        defs += (f'<linearGradient id="{gid}"><stop offset=".22" stop-color="{a}"/><stop offset=".22" stop-color="{mix(a, b, .35)}"/>'
                 f'<stop offset=".62" stop-color="{mix(a, b, .35)}"/><stop offset=".62" stop-color="{mix(a, b, .7)}"/>'
                 f'<stop offset=".86" stop-color="{mix(a, b, .7)}"/><stop offset=".86" stop-color="{b}"/></linearGradient>')
    g = {}
    # --- MCP lane: agent -> mcpwarden -> MCP server
    g["mcp_pipe"] = pipe(c, [(1.5, 2, Z), (1.5, -6.6, Z)])
    g["server"] = (box(c, 0, -10, 0, 3, 3.4, 30)
                   + "".join(poly(face_l(0, -10, 0, 3, 3.4, .35, 2.65, v, v + 3), c["lo"], c) for v in (6, 12, 18, 24))
                   + "".join(f'<polygon class="blink b{k}" points="{pts(*face_l(0, -10, 0, 3, 3.4, 2.2, 2.45, v + 1, v + 2))}" fill="{c["teal"]}"/>'
                             for k, v in enumerate((6, 12, 18, 24))))
    wx = (1.5, -2.6)
    g["warden"] = (cyl(c, *wx, 0, 9, 26, "cg", bands=(6, 20)) +
                   "".join(f'<rect x="{scr(*wx)[0]-6+3*k}" y="{scr(*wx)[1]-17}" width="1" height="6" fill="{c["ol"]}"/>' for k in range(5)))
    # --- agent
    g["agent"] = (box(c, 0, 2, 0, 3, 3, 24)
                  + poly(face_l(0, 2, 0, 3, 3, .4, 2.6, 10, 19), c["lo"], c)
                  + "".join(f'<polygon points="{pts(*face_l(0, 2, 0, 3, 3, .7 + .55 * k, 1.0 + .55 * k, 13, 16))}" fill="{c["amber"] if k == 0 else c["teal"]}" class="{"blink b"+str(k) if k else ""}"/>' for k in range(4))
                  + poly(face_r(0, 2, 0, 3, 3, .5, 2.5, 4, 6), c["lo"], c))
    # --- agent -> horde
    g["feed"] = pipe(c, [(3, 3.5, Z), (6, 3.5, Z)], flanges=False)
    g["horde"] = (box(c, 6, 0, 0, 2, 7, 18)
                  + "".join(poly(face_r(6, 0, 0, 2, 7, 7 - jj - .7, 7 - jj + .7, Z - 5, Z + 5), c["top"], c) for jj in SJ))
    # --- sessions + collector + models lane
    g["sessions"] = "".join(pipe(c, [(SI0, jj, Z), (SI1, jj, Z)], flanges=False) for jj in SJ[:2])
    g["lane"] = pipe(c, [(SI0, SJ[2], Z), (SI1, SJ[2], Z), (SI1, -14, Z)])
    g["tees"] = "".join(box(c, SI1 - .4, jj - .4, Z - PR - 1, .8, .8, 2 * PR + 2) for jj in SJ[:2])
    # gauges on each session line
    gg = ""
    for k, jj in enumerate(SJ):
        x, y = scr(11, jj, Z)
        gg += (f'<rect x="{x-1}" y="{y-14}" width="2" height="10" fill="{c["ol"]}"/>'
               f'<circle cx="{x}" cy="{y-17}" r="5" fill="{c["dial"]}" stroke="{c["ol"]}"/>'
               f'<g transform="translate({x} {y-17})"><g class="nd n{k}"><rect x="-.5" y="-4" width="1" height="4" fill="{c["ol"]}"/></g></g>'
               f'<rect x="{x-1}" y="{y-18}" width="2" height="2" fill="{c["amber"]}"/>')
    g["gauges"] = gg
    # cogscribe tank + memory header
    tx, ty = scr(*TANK, 0)
    g["tank"] = (cyl(c, *TANK, 0, 15, 50, "tg", bands=(8, 42))
                 + f'<rect x="{tx-3}" y="{ty-38}" width="6" height="26" fill="{c["glass"]}" stroke="{c["ol"]}"/>'
                 + f'<rect class="lvl" x="{tx-2}" y="{ty-26}" width="4" height="13.5" fill="{c["teal"]}"/>'
                 + f'<circle cx="{tx+9}" cy="{ty-28}" r="4" fill="{c["dial"]}" stroke="{c["ol"]}"/>'
                 + f'<g transform="translate({tx+9} {ty-28})"><g class="nd n1"><rect x="-.5" y="-3" width="1" height="3" fill="{c["ol"]}"/></g></g>')
    g["header"] = (pipe(c, [(TANK[0], TANK[1] + 1.4, HZ), (TANK[0], SJ[2], HZ)], flanges=False)
                   + "".join(pipe(c, [(TANK[0], jj, HZ), (TANK[0], jj, Z + PR)], flanges=False) for jj in SJ)
                   + "".join(box(c, TANK[0] - .4, jj - .4, HZ - PR - 1, .8, .8, 2 * PR + 2) for jj in SJ))
    # tokencounter (meter)
    T = (20.6, -5.8, 0, 2.8, 2.8, 22)
    g["counter"] = (box(c, *T) + poly(face_l(*T[:5], .3, 2.5, 6, 18), c["ol"], c)
                    + "".join(f'<polygon class="seg s{k}" points="{pts(*face_l(*T[:5], .5 + .25 * k, .68 + .25 * k, 8, 16))}" fill="{c["amber"]}"/>' for k in range(8)))
    # gpuwarden (valve)
    vi, vj = SI1, -9.4
    vx, vy = scr(vi, vj, Z)
    spokes = "".join(f'<path d="M{vx} {vy-22}l{dx} {dy}" stroke="{c["ol"]}"/>' for dx, dy in ((-8, 0), (8, 0), (0, -4), (0, 4)))
    g["valve"] = (box(c, vi - .9, vj - .9, Z - PR - 3, 1.8, 1.8, 2 * PR + 6)
                  + f'<rect x="{vx-1.5}" y="{vy-22}" width="3" height="12" fill="{c["mid"]}" stroke="{c["ol"]}"/>'
                  + f'<ellipse cx="{vx}" cy="{vy-22}" rx="9" ry="4.5" fill="none" stroke="{c["ol"]}" stroke-width="3"/>'
                  + f'<ellipse cx="{vx}" cy="{vy-22}" rx="9" ry="4.5" fill="none" stroke="{c["teal"]}"/>' + spokes
                  + f'<rect x="{vx-1}" y="{vy-23}" width="2" height="2" fill="{c["teal"]}"/>')
    # GPU
    G = (19.6, -19, 0, 4.8, 5, 26)
    fins = "".join(box(c, G[0] + .3, G[1] + .5 + .8 * k, 26, 4.2, .35, 5) for k in range(6))
    g["gpu"] = (box(c, *G) + fins
                + "".join(poly(face_l(*G[:5], .4, 4.4, v, v + 2), c["lo"], c) for v in (5, 10, 15))
                + poly(face_r(*G[:5], .6, 4.4, 5, 18), c["lo"], c)
                + f'<polygon class="blink b2" points="{pts(*face_r(*G[:5], 3.6, 4.1, 20, 22))}" fill="{c["teal"]}"/>')
    # steam
    steam = ""
    for (sx, sy) in (scr(*TANK, 58), scr(G[0] + 2.4, G[1] + 2.5, 33)):
        for k, (dx, sz) in enumerate(((-5, 4), (1, 3), (-2, 5), (4, 3), (-6, 3), (2, 4))):
            steam += f'<rect class="puff p{k}" x="{sx + dx}" y="{sy - 2 - 4 * k}" width="{sz}" height="{sz}" fill="{c["steam"]}"/>'
    # --- tokens
    def P(*ijz): return [scr(*p) for p in ijz]
    mcp = P((1.5, 3.5, Z), (1.5, -8.5, Z))
    rej = P((1.5, 3.5, Z), (1.5, -2.6, Z))
    toks, stat = "", ""
    def tok(path, dur, begin, col, kp=None, size=3):
        nonlocal toks, stat
        a = f'dur="{dur}s" begin="{begin:g}s" repeatCount="indefinite"'
        kt = f' keyPoints="{kp[0]}" keyTimes="{kp[1]}" calcMode="linear"' if kp else ""
        op = '0;1;1;0" keyTimes="0;.06;.94;1' if not kp else kp[2]
        toks += (f'<rect class="mv" x="{-size/2}" y="{-size/2}" width="{size}" height="{size}" fill="{col}">'
                 f'<animateMotion {a} path="{dpath(path)}"{kt}/><animate attributeName="opacity" {a} values="{op}"/></rect>')
    def still(ijz, col, size=3):  # reduced-motion token, placed on open pipe
        nonlocal stat
        x, y = scr(*ijz); stat += f'<rect x="{x-size/2:g}" y="{y-size/2:g}" width="{size}" height="{size}" fill="{col}"/>'
    for k in range(3):
        tok(mcp, 5, -k * 5 / 3 if k != 1 else 0, c["amber"]) if k != 1 else \
            tok(rej, 5, -2.5, c["amber"], ("0;1;1", "0;.5;1", '0;1;1;0;0" keyTimes="0;.05;.45;.5;1'))
    still((1.5, -5, Z), c["amber"]); still((1.5, .6, Z), c["amber"])
    for k, jj in enumerate(SJ):
        main = P((1.5, 3.5, Z), (7, 3.5, Z), (7, jj, Z), (SI1, jj, Z), (SI1, -16, Z))
        for m in range(3):
            tok(main, 10, -(k * 10 / 9 + m * 10 / 3), c["amber"])
        still(((10.5, 1, Z), (18, 3.5, Z), (SI1, -1.5, Z))[k], c["amber"])
        mem = P((TANK[0], jj, Z), (TANK[0], jj, HZ), (TANK[0], TANK[1] + 1.4, HZ))
        kp = ("0;1", "0;1", '0;1;1;0" keyTimes="0;.1;.9;1') if k != 1 else ("1;0", "0;1", '0;1;1;0" keyTimes="0;.1;.9;1')
        tok(mem, 2.5, -k * .8, c["teal"], kp, 2)
        still((TANK[0], jj, Z + 12), c["teal"], 2)
    order = ["mcp_pipe", "server", "warden", "agent", "tank", "feed", "horde", "gpu", "sessions", "tees", "lane",
             "header", "gauges", "counter", "valve"]
    occl = ["server", "warden", "agent", "horde", "gauges", "counter", "valve", "gpu"]
    body = "".join(f'<g id="{k}">{g[k]}</g>' for k in order)
    body += f'<g class="mv">{toks}</g><g class="st">{stat}</g>' + "".join(f'<use href="#{k}"/>' for k in occl)
    body += f'<g>{steam}</g>'
    scene_svg = (f'<rect width="{W/2}" height="{H/2}" fill="url(#dots)" mask="url(#fade)"/>{body}')
    return defs, scene_svg

# ---------------------------------------------------------------- labels (px)
def lab(x, y, name, tag, c, anchor="start"):
    s = f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-family="{SG}" font-weight="500" font-size="17" fill="{c["text"]}">{escape(name)}</text>'
    if tag:
        s += f'<text x="{x}" y="{y+16}" text-anchor="{anchor}" font-family="{JB}" font-weight="500" font-size="11" letter-spacing="1.5" fill="{c["mute"]}">{escape(tag)}</text>'
    return s

def px(i, j, z=0):
    x, y = scr(i, j, z); return 2 * x, 2 * y

def skew(x, y, slope, text, c, size=12, col="mute"):
    return (f'<text transform="matrix(1 {slope} 0 1 {x:g} {y:g})" font-family="{JB}" font-weight="500" font-size="{size}" '
            f'letter-spacing="1" fill="{c[col]}">{escape(text)}</text>')

LABELS = ["agent", "mcpwarden", "MCP server", "horde", "session", "cogscribe", "models", "tokencounter", "gpuwarden", "GPU",
          "CLIENT", "GUARD", "TOOLS", "SPLIT / JOIN", "MEMORY", "METER", "VALVE", "COMPUTE", "token", "memory r/w"]

def labels(c):
    s = ""
    x, y = px(0, 2, 24); s += lab(x - 70, y - 4, "agent", "CLIENT", c, "middle")
    x, y = px(1.5, -2.6, 26); s += lab(x - 26, y - 28, "mcpwarden", "GUARD", c, "end")
    x, y = px(3, -10, 30); s += lab(x + 16, y + 8, "MCP server", "TOOLS", c)
    x, y = px(6, 7, 0); s += lab(x - 14, y + 26, "horde", "SPLIT / JOIN", c, "end")
    for jj in SJ:
        x, y = px(15.6, jj, Z); s += skew(x + 4, y + 20, .5, "session", c)
    x, y = px(*TANK, 50); s += lab(x - 42, y - 6, "cogscribe", "MEMORY", c, "end")
    x, y = px(SI1, -.6, Z); s += skew(x + 4, y + 34, -.5, "models", c)
    x, y = px(20.6 + 2.8, -5.8 + 2.8, 0); s += lab(x + 22, y + 22, "tokencounter", "METER", c)
    x, y = px(SI1, -9.4, Z); s += lab(x - 28, y - 46, "gpuwarden", "VALVE", c, "end")
    x, y = px(19.6 + 4.8, -19, 26); s += lab(x + 28, y + 4, "GPU", "COMPUTE", c)
    # legend
    s += (f'<g font-family="{JB}" font-weight="500" font-size="11" letter-spacing="1" fill="{c["mute"]}">'
          f'<rect x="40" y="{H-36}" width="8" height="8" fill="{c["amber"]}"/><text x="56" y="{H-28}">token</text>'
          f'<rect x="118" y="{H-35}" width="6" height="6" fill="{c["teal"]}"/><text x="132" y="{H-28}">memory r/w</text></g>')
    return s

CSS = """
.blink{animation:bl 2.5s steps(1) infinite}.b1{animation-delay:-.8s}.b2{animation-delay:-1.7s}.b3{animation-delay:-1.2s}
@keyframes bl{50%{opacity:.25}}
.nd{animation:nd 5s ease-in-out infinite}.n1{animation-delay:-1.6s}.n2{animation-delay:-3.3s}
@keyframes nd{0%,100%{transform:rotate(-50deg)}40%{transform:rotate(35deg)}70%{transform:rotate(10deg)}}
.lvl{transform-box:fill-box;transform-origin:bottom;animation:lv 10s ease-in-out infinite}
@keyframes lv{0%,100%{transform:scaleY(.7)}50%{transform:scaleY(1.6)}}
.seg{animation:sg 10s steps(1) infinite;opacity:.18}
@keyframes sg{0%,100%{opacity:.18}}
.puff{opacity:0;animation:pf 2.5s cubic-bezier(.3,.6,.5,1) infinite}.p1{animation-delay:-.42s}.p2{animation-delay:-.83s}.p3{animation-delay:-1.25s}.p4{animation-delay:-1.67s}.p5{animation-delay:-2.08s}
@keyframes pf{0%{opacity:0;transform:translate(0,0)}12%{opacity:.85}100%{opacity:0;transform:translate(4px,-26px)}}
.st{display:none}
@media (prefers-reduced-motion:reduce){.blink,.nd,.lvl,.seg,.puff{animation:none}.puff{opacity:.4}.seg.s0,.seg.s1,.seg.s2,.seg.s3,.seg.s4{opacity:1}.mv{display:none}.st{display:inline}}
"""

def seg_css():
    # meter fills one segment per 1.25 s over the 10 s loop
    return "".join(f".s{k}{{animation-name:sg{k}}}@keyframes sg{k}{{0%,{k*10}%{{opacity:.18}}{k*10+1}%,88%{{opacity:1}}90%,100%{{opacity:.18}}}}" for k in range(8))

def build(name):
    c = theme(name)
    defs, sc = scene(c)
    css = FACES["sg"] + FACES["jb"] + CSS + seg_css()
    desc = ("Isometric pixel-art boiler room. agent feeds through mcpwarden, a guard, to an MCP server. "
            "horde splits work into three session lines that rejoin; the sessions share a cogscribe memory tank. "
            "A models branch runs through tokencounter, a meter, and gpuwarden, a valve, to the GPU. Amber tokens flow along the pipes.")
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-labelledby="t d">'
            f'<title id="t">Boiler room: agent, horde, cogscribe, GPU</title><desc id="d">{escape(desc)}</desc>'
            f'<style>{css}</style><defs>{defs}</defs><rect width="{W}" height="{H}" fill="{c["bg"]}"/>'
            f'<g transform="scale(2)" shape-rendering="crispEdges" stroke-width="1">{sc}</g>{labels(c)}</svg>\n')

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--fonts", required=True); a = ap.parse_args()
    load_fonts(a.fonts, "".join(LABELS))
    for th in ("dark", "light"):
        p = OUT / f"pipes-{th}.svg"; p.write_text(build(th), encoding="utf-8")
        kb = p.stat().st_size / 1024
        assert kb < 150, f"{p.name} is {kb:.0f} KB"
        assert "http://" not in p.read_text().replace("http://www.w3.org/2000/svg", ""), "external URL"
        print(f"{p.name:14s}{kb:6.1f} KB")
