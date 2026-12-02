#!/usr/bin/env python3
"""Builds palette.css, palette.html and README.md from palette.json.

Standard library only. Run:  python build_palette.py
palette.json is the source of truth; never edit the three outputs by hand.
"""
import base64
import colorsys
import html
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = json.loads((HERE / "palette.json").read_text(encoding="utf-8"))

STATUSES = ["approved", "open", "proposed", "not-used"]
STATUS_LABEL = {
    "approved": "Approved",
    "open": "Open: shown, not picked",
    "proposed": "Proposed: needs a yes",
    "not-used": "Passed over",
}
STATUS_SHORT = {"approved": "Approved", "open": "Open", "proposed": "Proposed", "not-used": "Passed over"}

# Hue families as arcs of the wheel, degrees clockwise from the top. 'end' may pass 360.
FAMILY_ARCS = [
    ("red", 346, 374), ("orange", 14, 42), ("yellow", 42, 66), ("yellow-green", 66, 100),
    ("green", 100, 165), ("aqua", 165, 185), ("cyan", 185, 200), ("blue", 200, 252),
    ("purple", 252, 290), ("magenta", 290, 318), ("pink", 318, 346),
]
FAMILY_ORDER = ["purple", "magenta", "pink", "red", "orange", "yellow", "yellow-green",
                "green", "aqua", "cyan", "blue", "neutral"]


# ---------- color math ----------
def rgb(hexcode):
    h = hexcode.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def lin(c):
    c /= 255
    return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4


def lum(hexcode):
    r, g, b = rgb(hexcode)
    return 0.2126 * lin(r) + 0.7152 * lin(g) + 0.0722 * lin(b)


def ratio(a, b):
    la, lb = lum(a), lum(b)
    return (max(la, lb) + 0.05) / (min(la, lb) + 0.05)


def hue_chroma(hexcode):
    r, g, b = rgb(hexcode)
    h, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
    return h * 360, s * v  # chroma 0..1 (how vivid)


def family_of_hue(h):
    for name, a, b in FAMILY_ARCS:
        if a <= h < b or a <= h + 360 < b:
            return name
    raise ValueError(h)


def ang_dist(a, b):
    d = abs(a - b) % 360
    return min(d, 360 - d)


def use_words(r):
    if r >= 7:
        return "text: strong"
    if r >= 4.5:
        return "text: fine"
    if r >= 3:
        return "large or bold text only"
    return "fills only, not text"


# ---------- load and check ----------
SURF_DARK = DATA["surfaces"]["dark"]
SURF_LIGHT = DATA["surfaces"]["light"]
colors = DATA["colors"]
ids = [c["id"] for c in colors]
if len(ids) != len(set(ids)):
    sys.exit("duplicate ids in palette.json")
warnings = []
for c in colors:
    if c["status"] not in STATUSES:
        sys.exit("bad status on " + c["id"])
    if c["family"] not in FAMILY_ORDER:
        sys.exit("bad family on " + c["id"])
    c["hue"], c["chroma"] = hue_chroma(c["hex"])
    _h, c["sat"], c["val"] = colorsys.rgb_to_hsv(*(x / 255 for x in rgb(c["hex"])))
    # a "tinted neutral" is a very dark or very pale color that still leans a clear hue (the dark violets)
    c["tint"] = c["family"] == "neutral" and c["sat"] >= 0.4 and c["val"] >= 0.08
    c["cdark"] = ratio(c["hex"], SURF_DARK)
    c["cwhite"] = ratio(c["hex"], SURF_LIGHT)
    if c["family"] != "neutral" and c["chroma"] >= 0.3:
        derived = family_of_hue(c["hue"])
        if derived != c["family"]:
            warnings.append(f"{c['id']}: json says {c['family']}, hue {c['hue']:.1f} is {derived}")
byid = {c["id"]: c for c in colors}
main = byid["primary"]
MAIN_HUE = main["hue"]
REP = DATA["familyRep"]
for fam, cid in REP.items():
    if cid not in byid:
        sys.exit("familyRep points at missing id " + cid)


def centre(a, b):
    return ((a + b) / 2) % 360


FAM_CENTRE = {n: centre(a, b) for n, a, b in FAMILY_ARCS}


def dist_words(fam):
    if fam == "neutral":
        return None, "no hue"
    d = ang_dist(FAM_CENTRE[fam], MAIN_HUE)
    if fam == "purple":
        return d, "the main family"
    if d <= 40:
        return d, "neighbour"
    if d >= 140:
        return d, "opposite side"
    return d, "in between"


for c in colors:
    if c["family"] == "neutral" and not c["tint"]:
        c["dist"] = None
    else:
        c["dist"] = ang_dist(c["hue"], MAIN_HUE)

# ---------- the purple ramp: bands, in the order given in palette.json ----------
RAMP = DATA.get("ramp", [])
BAND_IDS = [b["id"] for b in RAMP]
for c in colors:
    if "ramp" in c and c["ramp"] not in BAND_IDS:
        sys.exit("bad ramp band on " + c["id"])
RAMP_COLORS = [c for c in colors if "ramp" in c]

# ---------- wheel placement: a color that lands on top of another one is not drawn twice ----------
CX, CY = 400, 350
R_DOT, R_RING0, R_RING1, R_LABEL = 215, 236, 266, 288
STACK_PX = 9  # closer than this and the two dots would be one blob


def dot_xy(c):
    rr = max(26, R_DOT * math.sqrt(c["chroma"]))
    a = math.radians(c["hue"])
    return CX + rr * math.sin(a), CY - rr * math.cos(a)


_placed = []
for st in STATUSES:  # approved colors claim their spot first
    for c in colors:
        if c["status"] != st or c["family"] == "neutral":
            continue
        x, y = dot_xy(c)
        c["stack"] = None
        for o in _placed:
            ox, oy = dot_xy(o)
            if math.hypot(x - ox, y - oy) < STACK_PX:
                c["stack"] = o["id"]
                break
        if c["stack"] is None:
            _placed.append(c)


def up(h):
    return h.upper()


# ---------- palette.css ----------
def build_css():
    lines = [
        "/* CockyCam color palette. Approved colors only.",
        "   Generated from palette.json by build_palette.py: edit palette.json, then rebuild. */",
        ":root {",
    ]
    for c in colors:
        if c["status"] != "approved":
            continue
        if "alpha" in c:
            r, g, b = rgb(c["hex"])
            lines.append(f"  --cc-{c['id']}: rgb({r} {g} {b} / {round(c['alpha'] * 100)}%); /* {c['name']}, {up(c['hex'])} at {round(c['alpha'] * 100)} percent */")
        else:
            lines.append(f"  --cc-{c['id']}: {up(c['hex'])}; /* {c['name']} */")
    lines += [
        "}",
        "",
        "/* Rule 15: the pointer and text caret are Hooker's green in every app.",
        "   A web app can set the caret like this (the pointer needs a custom cursor image):",
        "     input, textarea, [contenteditable] { caret-color: var(--cc-pointer); } */",
        "",
    ]
    return "\n".join(lines)


# ---------- wheel geometry (centre and radii are set above) ----------
def pt(r, deg):
    a = math.radians(deg)
    return CX + r * math.sin(a), CY - r * math.cos(a)


def f(v):
    return f"{v:.1f}"


def sector(r0, r1, a, b):
    large = 1 if (b - a) % 360 > 180 else 0
    p0, p1 = pt(r1, a), pt(r1, b)
    if r0 <= 0:
        return f"M{f(CX)} {f(CY)} L{f(p0[0])} {f(p0[1])} A{r1} {r1} 0 {large} 1 {f(p1[0])} {f(p1[1])} Z"
    p2, p3 = pt(r0, b), pt(r0, a)
    return (f"M{f(p0[0])} {f(p0[1])} A{r1} {r1} 0 {large} 1 {f(p1[0])} {f(p1[1])} "
            f"L{f(p2[0])} {f(p2[1])} A{r0} {r0} 0 {large} 0 {f(p3[0])} {f(p3[1])} Z")


def wheel_svg():
    o = [f'<svg id="wheel-svg" viewBox="0 0 830 700" role="img" aria-label="Color wheel showing where each palette color sits by hue and vividness">']
    # base disc, rings of vividness, spokes
    o.append(f'<circle cx="{CX}" cy="{CY}" r="{R_RING0 - 4}" class="disc"/>')
    for ch in (0.25, 0.5, 0.75, 1.0):
        o.append(f'<circle cx="{CX}" cy="{CY}" r="{f(R_DOT * math.sqrt(ch))}" class="vring"/>')
    for k in range(12):
        x, y = pt(R_RING0 - 4, k * 30)
        o.append(f'<line x1="{CX}" y1="{CY}" x2="{f(x)}" y2="{f(y)}" class="spoke"/>')
    # guide wedges: neighbours of the main color and its opposite
    o.append('<g class="guides">')
    o.append(f'<path d="{sector(0, R_RING0 - 4, MAIN_HUE - 30, MAIN_HUE + 30)}" class="wedge"/>')
    o.append(f'<path d="{sector(0, R_RING0 - 4, MAIN_HUE + 150, MAIN_HUE + 210)}" class="wedge"/>')
    x1, y1 = pt(R_RING0 - 4, MAIN_HUE)
    x2, y2 = pt(R_RING0 - 4, MAIN_HUE + 180)
    o.append(f'<line x1="{f(x1)}" y1="{f(y1)}" x2="{f(x2)}" y2="{f(y2)}" class="axis"/>')
    o.append('</g>')
    # hue ring: 72 wedges of 5 degrees
    for k in range(72):
        a = k * 5
        o.append(f'<path d="{sector(R_RING0, R_RING1, a, a + 5.2)}" fill="hsl({a + 2.5} 90% 52%)"/>')
    # family boundaries and labels
    for name, a, b in FAMILY_ARCS:
        x0, y0 = pt(R_RING0 - 2, a)
        x1_, y1_ = pt(R_RING1 + 2, a)
        o.append(f'<line x1="{f(x0)}" y1="{f(y0)}" x2="{f(x1_)}" y2="{f(y1_)}" class="famline"/>')
        mid = (a + b) / 2
        lx, ly = pt(R_LABEL, mid)
        s, cs = math.sin(math.radians(mid)), math.cos(math.radians(mid))
        anchor = "start" if s > 0.3 else ("end" if s < -0.3 else "middle")
        dy = -6 if cs > 0.5 else (18 if cs < -0.5 else 6)
        o.append(f'<text x="{f(lx)}" y="{f(ly + dy)}" text-anchor="{anchor}" class="famlabel">{name}</text>')
    # main spoke
    mx, my = pt(R_RING0 - 4, MAIN_HUE)
    o.append(f'<line x1="{CX}" y1="{CY}" x2="{f(mx)}" y2="{f(my)}" class="mainspoke"/>')
    # trails (filled in by the Mood bar: a thin line from where each dot started to where it is now), then dots
    o.append('<g id="trails"></g>')
    for c in colors:
        if c["family"] == "neutral" or c.get("stack"):
            continue
        rr = max(26, R_DOT * math.sqrt(c["chroma"]))
        x, y = pt(rr, c["hue"])
        st = c["status"]
        fill = c["hex"]
        shape = ""
        if st == "approved":
            shape = f'<circle r="12" fill="{fill}" class="shape sh-approved"/>'
        elif st == "open":
            shape = f'<circle r="10" fill="{fill}" class="shape sh-open"/>'
        elif st == "proposed":
            shape = f'<rect x="-10" y="-10" width="20" height="20" transform="rotate(45)" fill="{fill}" class="shape sh-proposed"/>'
        else:
            shape = f'<circle r="6" fill="{fill}" class="shape sh-passed"/>'
        o.append(
            f'<g class="dot fl" data-id="{c["id"]}" data-status="{st}" tabindex="0" role="button" '
            f'aria-label="{html.escape(c["name"])} {up(c["hex"])}" transform="translate({f(x)} {f(y)})">'
            f'<circle r="17" class="hit"/>{shape}</g>')
    tx, ty = pt(R_DOT * math.sqrt(main["chroma"]) - 80, MAIN_HUE)  # inside the wheel, clear of the dot cluster on the rim
    o.append(f'<text x="{f(tx)}" y="{f(ty + 5)}" text-anchor="middle" class="maintag">MAIN</text>')
    o.append('</svg>')
    return "\n".join(o)


# ---------- html pieces ----------
def where_words(c):
    if c["family"] == "neutral" and not c["tint"]:
        return "no hue (neutral)"
    if c["family"] == "neutral":
        return f"neutral, tinted violet · hue {c['hue']:.0f}° · {c['dist']:.0f}° from the main"
    s = f"{c['family']} · hue {c['hue']:.0f}° · {c['dist']:.0f}° from the main"
    if c.get("stack"):
        s += f" · sits under {byid[c['stack']]['name']} on the wheel"
    return s


def lum_key(c):
    return lum(c["hex"])


def rchip(c):
    """One purple-ramp entry: a big swatch, the name, the hex, how readable it is, and what it is for."""
    cont = f"On dark {c['cdark']:.1f}:1 · on white {c['cwhite']:.1f}:1"
    extra = " ".join(x for x in (c["role"], c["note"]) if x)
    return (f'<div class="rchip fl" data-status="{c["status"]}">'
            f'<span class="rsw2" data-bg="{c["hex"]}" style="background:{c["hex"]}"></span>'
            f'<span class="rtext"><b>{html.escape(c["name"])}</b><br>'
            f'<span class="rhex" data-hexlabel="{c["hex"]}">{up(c["hex"])}</span> · {STATUS_SHORT[c["status"]]}<br>'
            f'<span class="rsmall" data-ct="{c["hex"]}" data-form="line">{cont}</span><br>'
            f'<span class="rsmall">{html.escape(extra)}</span></span></div>')


def ramp_html():
    ordered = sorted(RAMP_COLORS, key=lum_key)
    o = ['<div class="strip" id="strip" aria-label="Every purple, darkest to lightest">']
    for c in ordered:
        o.append(f'<span class="blk" data-bg="{c["hex"]}" data-name="{html.escape(c["name"])}" style="background:{c["hex"]}" title="{html.escape(c["name"])} {up(c["hex"])}"></span>')
    o.append('</div>')
    o.append('<div class="stripcap"><span>darkest</span><span>lightest</span></div>')
    for b in RAMP:
        items = sorted([c for c in RAMP_COLORS if c["ramp"] == b["id"]], key=lum_key)
        o.append(f'<h3>{html.escape(b["title"])} ({len(items)})</h3>')
        o.append(f'<p class="lead">{html.escape(b["about"])}</p>')
        o.append('<div class="rgrid">' + "\n".join(rchip(c) for c in items) + '</div>')
    return "\n".join(o)


def chip(c):
    return (f'<button class="chip fl" data-id="{c["id"]}" data-status="{c["status"]}">'
            f'<span class="chipsw" data-bg="{c["hex"]}"' + (f' data-alpha="{c["alpha"]}"' if c.get("alpha") else "") + f' style="background:{c["hex"]}"></span>'
            f'<span class="chiptext"><b>{html.escape(c["name"])}</b><br><span data-hexlabel="{c["hex"]}">{up(c["hex"])}</span> · {STATUS_SHORT[c["status"]]}</span></button>')


def card(c):
    alpha = c.get("alpha")
    bg = c["hex"]
    if alpha:
        r, g, b = rgb(c["hex"])
        bg = f"rgb({r} {g} {b} / {round(alpha * 100)}%)"
    if alpha:
        cont = f"<p>Used at {round(alpha * 100)} percent over the video.</p>"
    else:
        cont = (f'<div data-ct="{c["hex"]}" data-form="card">'
                f"<p>On dark {c['cdark']:.1f}:1 · on white {c['cwhite']:.1f}:1</p>"
                f"<p class=\"use\">On dark: {use_words(c['cdark'])}. On white: {use_words(c['cwhite'])}.</p></div>")
    where = where_words(c)
    extra = c["role"] or c["note"]
    if c["role"] and c["note"]:
        extra = c["role"] + " " + c["note"]
    return (f'<article class="card" data-status="{c["status"]}">'
            f'<div class="cardsw" data-bg="{c["hex"]}"' + (f' data-alpha="{alpha}"' if alpha else "") + f' style="background:{bg}"></div>'
            f'<h4>{html.escape(c["name"])}</h4>'
            f'<p class="hex" data-hexlabel="{c["hex"]}">{up(c["hex"])}</p>{cont}'
            f'<p class="where">{where}</p>'
            f'<p class="note">{html.escape(extra)}</p></article>')


def sections_for_colors():
    out = []
    for st in STATUSES:
        items = [c for c in colors if c["status"] == st]
        if not items:
            continue
        out.append(f'<h3 class="stlabel st-{st}">{STATUS_LABEL[st]} ({len(items)})</h3>')
        groups = []
        for c in items:
            if c["group"] not in groups:
                groups.append(c["group"])
        for g in groups:
            out.append(f'<h4 class="grp">{html.escape(g)}</h4><div class="cards">')
            out.extend(card(c) for c in items if c["group"] == g)
            out.append('</div>')
    return "\n".join(out)


def coverage_rows():
    rows = []
    for fam in FAMILY_ORDER:
        mem = [c for c in colors if c["family"] == fam]
        ap = [c for c in mem if c["status"] == "approved"]
        op = [c for c in mem if c["status"] == "open"]
        pr = [c for c in mem if c["status"] == "proposed"]
        if ap:
            state, cls = "Covered", "ok"
        elif pr:
            state, cls = "Only proposed: needs a yes", "warn"
        elif op:
            state, cls = "Only shown, not picked", "warn"
        else:
            state, cls = "No color yet", "gap"
        rows.append((fam, ap, op, pr, state, cls))
    return rows


def coverage_html():
    o = ['<table class="cov"><thead><tr><th>Family</th><th>Approved colors</th><th>Waiting</th><th>Status</th></tr></thead><tbody>']
    for fam, ap, op, pr, state, cls in coverage_rows():
        def sw(lst):
            return " ".join(f'<span class="mini" data-bg="{c["hex"]}"' + (f' data-alpha="{c["alpha"]}"' if c.get("alpha") else "") + f' data-name="{html.escape(c["name"])}" style="background:{c["hex"]}" title="{html.escape(c["name"])} {up(c["hex"])}"></span>' for c in lst) or "none"
        waiting = sw(op + pr) if (op or pr) else "none"
        o.append(f'<tr class="{cls}"><td><b>{fam}</b></td><td>{sw(ap)}</td><td>{waiting}</td><td>{state}</td></tr>')
    o.append('</tbody></table>')
    return "\n".join(o)


RATIO_FAMS = ["neutral", "purple", "magenta", "pink", "blue", "yellow-green", "green", "red", "orange", "yellow", "aqua"]
RATIO_DEFAULT = {"neutral": 60, "purple": 25, "blue": 5, "magenta": 4, "pink": 3, "green": 2, "yellow-green": 1}


def ratio_rows():
    rows = []
    for fam in RATIO_FAMS:
        d, words = dist_words(fam)
        if fam == "purple":
            d = 0  # the main color itself lives in this family
        label ={"neutral": "Neutrals (backgrounds, text)", "purple": "Main purple family"}.get(fam, fam.capitalize())
        rows.append({"key": fam, "label": label, "rep": byid[REP[fam]]["hex"],
                     "dist": None if d is None else round(d), "words": words,
                     "start": RATIO_DEFAULT.get(fam, 0)})
    return rows


def detail_data():
    d = {}
    for c in colors:
        d[c["id"]] = {
            "name": c["name"], "hex": up(c["hex"]), "alpha": c.get("alpha"),
            "status": STATUS_LABEL[c["status"]], "group": c["group"], "family": c["family"],
            "hue": None if (c["family"] == "neutral" and not c["tint"]) else round(c["hue"]),
            "tint": c["tint"], "hueF": round(c["hue"], 3), "cdarkF": c["cdark"],
            "stack": byid[c["stack"]]["name"] if c.get("stack") else None,
            "chroma": round(c["chroma"] * 100),
            "dist": None if c["dist"] is None else round(c["dist"]),
            "cdark": round(c["cdark"], 1), "cwhite": round(c["cwhite"], 1),
            "udark": use_words(c["cdark"]), "uwhite": use_words(c["cwhite"]),
            "role": c["role"], "note": c["note"], "swatch": c["hex"],
        }
    return d


TEMPLATE = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>CockyCam colors</title>
<style>
:root{
  --bg:#0D011E; --white:#FEF9F9; --primary:#4501FC; --orchid:#F25EFB; --cam:#D477FD; --pink:#FB05A7;
  --line:rgba(254,249,249,.24); --soft:rgba(254,249,249,.07); --dim:rgba(254,249,249,.82);
  --ptr:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='24' height='32' viewBox='0 0 24 32'%3E%3Cpath d='M2 2 L2 26 L8 20 L12 30 L16 28 L12 18 L20 18 Z' fill='%2349796B' stroke='%23FEF9F9' stroke-width='1.5'/%3E%3C/svg%3E") 2 2, auto;
}
*{box-sizing:border-box;cursor:var(--ptr)}
html{scrollbar-width:none;scroll-behavior:smooth;scroll-padding-top:96px;background:var(--bg)}
html::-webkit-scrollbar,body::-webkit-scrollbar{display:none}
body{margin:0;background:var(--bg);color:var(--white);font:18px/1.6 "Segoe UI",system-ui,sans-serif;caret-color:#49796B}
.wrap{max-width:1180px;margin:0 auto;padding:0 28px 260px}
header.top{display:flex;align-items:center;gap:24px;padding:36px 0 20px}
header.top img{height:84px;width:auto}
h1{font-size:40px;line-height:1.15;margin:0 0 6px;font-weight:700}
h2{font-size:30px;margin:0 0 10px;font-weight:700}
h3{font-size:22px;margin:40px 0 6px}
h4{font-size:18px;margin:0}
.lead{margin:0;color:var(--dim);max-width:62ch}
.counts{margin:8px 0 0;font-weight:600}
nav.map{position:sticky;top:0;z-index:5;display:flex;gap:12px;flex-wrap:wrap;padding:14px 0;background:var(--bg);border-bottom:1px solid var(--line)}
nav.map a,button.big{display:inline-flex;align-items:center;justify-content:center;min-height:56px;padding:0 22px;border:2px solid var(--cam);background:var(--primary);color:var(--white);font:600 18px "Segoe UI",system-ui,sans-serif;text-decoration:none;border-radius:6px;transition:background .25s,transform .25s}
nav.map a:hover,button.big:hover{background:#5a24ff;transform:translateY(-2px)}
button.big.off{background:transparent;border-color:var(--line)}
section{padding-top:64px}
.filters{display:flex;gap:12px;flex-wrap:wrap;margin:22px 0}
.wheelgrid{display:grid;grid-template-columns:minmax(0,1.5fr) minmax(280px,1fr);gap:40px;align-items:start}
@media(max-width:900px){.wheelgrid{grid-template-columns:1fr}}
#wheel-svg{width:100%;height:auto;display:block}
.disc{fill:var(--soft);stroke:var(--line);stroke-width:1.5}
.vring{fill:none;stroke:var(--line);stroke-width:1;stroke-dasharray:3 6}
.spoke{stroke:rgba(254,249,249,.10);stroke-width:1}
.wedge{fill:rgba(254,249,249,.09)}
.axis{stroke:rgba(254,249,249,.42);stroke-width:1.5;stroke-dasharray:6 6}
.mainspoke{stroke:var(--white);stroke-width:2;stroke-dasharray:2 5;opacity:.7}
.famline{stroke:var(--bg);stroke-width:3}
.famlabel{fill:var(--white);font:600 18px "Segoe UI",system-ui,sans-serif}
.maintag{fill:var(--white);font:700 15px "Segoe UI",system-ui,sans-serif;letter-spacing:.08em;paint-order:stroke;stroke:#0D011E;stroke-width:5px;stroke-linejoin:round;pointer-events:none}
body.noguides .guides{display:none}
.dot{transition:none}
.dot .hit{fill:transparent}
.dot .shape{stroke:var(--white);stroke-width:3;transition:stroke .2s,stroke-width .2s}
.dot .sh-open{stroke-dasharray:4 3;stroke-width:2.5}
.dot .sh-proposed{stroke-dasharray:4 3;stroke-width:2.5}
.dot .sh-passed{stroke-width:1.5}
.dot:hover .shape,.dot:focus .shape{stroke:var(--cam);stroke-width:5}
.dot.sel .shape{stroke:var(--cam);stroke-width:6;stroke-dasharray:none}
.dot:focus{outline:none}
.fl.gone{display:none}
aside.detail{background:var(--soft);border:1px solid var(--line);border-radius:6px;padding:24px;position:sticky;top:104px}
aside.detail .dsw{height:96px;border-radius:6px;border:1px solid var(--line);margin-bottom:16px}
aside.detail h3{margin:0 0 2px;font-size:26px}
aside.detail .dhex{font:700 24px Consolas,monospace;margin:0 0 10px}
aside.detail p{margin:6px 0}
aside.detail .tag{display:inline-block;font-weight:600;border:1px solid var(--cam);border-radius:4px;padding:2px 10px;margin-bottom:8px}
.chips{display:flex;flex-wrap:wrap;gap:12px;margin-top:12px}
.chip{display:flex;align-items:center;gap:12px;text-align:left;min-height:64px;padding:8px 16px 8px 10px;border:1px solid var(--line);background:var(--soft);color:var(--white);font:16px/1.35 "Segoe UI",system-ui,sans-serif;border-radius:6px;transition:border-color .2s}
.chip:hover,.chip.sel{border-color:var(--cam);border-width:2px}
.chipsw{width:44px;height:44px;border-radius:4px;border:1px solid var(--line);flex:none}
.legend{display:flex;flex-wrap:wrap;gap:12px 32px;margin:8px 0 0;padding:0;list-style:none}
.legend li{display:flex;align-items:center;gap:10px}
.legend svg{width:30px;height:30px;overflow:visible}
.legend svg *{stroke:var(--white);fill:var(--primary)}
table{width:100%;border-collapse:collapse;margin:20px 0}
th,td{padding:12px 14px;text-align:left;border-bottom:1px solid var(--line);vertical-align:middle}
th{font-weight:700}
.stack{display:flex;height:76px;border:2px solid var(--white);border-radius:6px;overflow:hidden;margin:24px 0 8px}
.seg{display:flex;align-items:center;justify-content:center;font:700 16px "Segoe UI",system-ui,sans-serif;overflow:hidden;white-space:nowrap;transition:width .25s}
td.sl{min-width:240px}
input[type=range]{width:100%;height:40px;accent-color:var(--cam)}
.rsw{display:inline-block;width:28px;height:28px;border-radius:4px;vertical-align:middle;margin-right:10px;border:1px solid var(--line)}
.num{font:700 20px Consolas,monospace;white-space:nowrap}
.btnrow{display:flex;gap:12px;flex-wrap:wrap;margin:16px 0}
pre#rule{white-space:pre-wrap;background:var(--soft);border:1px solid var(--line);border-radius:6px;padding:18px 20px;font:17px/1.55 Consolas,monospace;margin:12px 0}
.strip{display:flex;height:96px;border:2px solid var(--white);border-radius:6px;overflow:hidden;margin:22px 0 6px}
.blk{flex:1}
.stripcap{display:flex;justify-content:space-between;font-weight:600;margin-bottom:8px}
.rgrid{display:grid;grid-template-columns:repeat(auto-fill,minmax(330px,1fr));gap:20px;margin:16px 0 8px}
.rchip{display:flex;gap:16px;align-items:flex-start;padding:14px;border:1px solid var(--line);background:var(--soft);border-radius:6px}
.rsw2{width:72px;height:72px;border-radius:4px;border:1px solid var(--line);flex:none}
.rtext{font-size:16px;line-height:1.45}
.rtext b{font-size:18px}
.rhex{font:700 18px Consolas,monospace}
.rsmall{color:var(--dim)}
.cards{display:grid;grid-template-columns:repeat(auto-fill,minmax(240px,1fr));gap:24px;margin:14px 0 8px}
.card{background:var(--soft);border:1px solid var(--line);border-radius:6px;padding:14px}
.card p{margin:4px 0;font-size:16px;line-height:1.5}
.cardsw{height:64px;border-radius:4px;border:1px solid var(--line);margin-bottom:10px}
.card .hex{font:700 20px Consolas,monospace}
.card .note{color:var(--dim)}
.card .where{font-weight:600}
.stlabel{margin-top:48px;font-size:26px}
.grp{margin-top:22px;color:var(--cam);font-size:19px}
.mini{display:inline-block;width:26px;height:26px;border-radius:4px;border:1px solid var(--line);margin:0 6px 4px 0;vertical-align:middle}
table.cov td:last-child{font-weight:700}
tr.gap td:last-child{color:var(--white);text-decoration:underline wavy var(--pink);text-underline-offset:5px}
tr.warn td:last-child{text-decoration:underline dashed var(--cam);text-underline-offset:5px}
code{font:17px Consolas,monospace;background:var(--soft);padding:2px 6px;border-radius:4px}
#selftest{font:16px Consolas,monospace;color:var(--dim);margin-top:40px}
.trail{stroke:rgba(254,249,249,.42);stroke-width:2;stroke-dasharray:3 4;fill:none;pointer-events:none}
.trail.still{display:none}
.mood{position:fixed;left:0;right:0;bottom:0;z-index:20;background:var(--bg);border-top:3px solid var(--cam);padding:8px 28px 10px}
.mood-in{max-width:1500px;margin:0 auto}
.m-status{margin:0 0 2px;font-weight:600;font-size:16px;line-height:1.25}
.m-row{display:flex;gap:6px 28px;flex-wrap:wrap;align-items:flex-end}
.m-ctl{flex:1 1 240px;min-width:220px;display:block}
.m-top{display:flex;justify-content:space-between;align-items:baseline;font-weight:700;font-size:18px;line-height:1.25}
.m-top output{font:700 20px Consolas,monospace}
.m-cap{display:flex;justify-content:space-between;color:var(--dim);font-size:16px;line-height:1.2}
.m-gray{flex:0 0 auto}
.m-grp{display:flex;gap:8px}
.mood button.big{min-height:52px;padding:0 16px;white-space:nowrap}
.mood input[type=range]{-webkit-appearance:none;appearance:none;background:transparent;height:34px;margin:0;width:100%}
.mood input[type=range]::-webkit-slider-runnable-track{height:10px;border-radius:5px;background:rgba(254,249,249,.30)}
.mood input[type=range]::-webkit-slider-thumb{-webkit-appearance:none;width:30px;height:30px;margin-top:-10px;border-radius:50%;background:var(--white);border:5px solid var(--primary);box-shadow:0 0 0 2px var(--cam)}
.mood input[type=range]::-moz-range-track{height:10px;border-radius:5px;background:rgba(254,249,249,.30)}
.mood input[type=range]::-moz-range-thumb{width:20px;height:20px;border-radius:50%;background:var(--white);border:5px solid var(--primary);box-shadow:0 0 0 2px var(--cam)}
.mood input[type=range]:focus-visible{outline:3px solid var(--cam);outline-offset:4px}
#d-was{font-weight:600}
@media(max-width:700px){
  .wrap{padding-bottom:300px}
  .mood{padding:6px 12px 8px}
  .m-row{gap:2px 14px}
  .m-ctl{flex:1 1 40%;min-width:140px}
  .m-cap{display:none}
  .m-gray .m-top{display:none}
  .mood button.big{min-height:48px;padding:0 10px}
}
@media (prefers-reduced-motion:reduce){*{transition:none!important;scroll-behavior:auto!important}}
</style>
</head>
<body>
<div class="wrap">
<header class="top">
  <img src="__COCKY__" alt="Cocky, the CockyCam mascot">
  <div>
    <h1>CockyCam colors</h1>
    <p class="lead">Every approved color, where it sits on the color wheel, and how much of each to use. Slide the Mood bar at the bottom to mute or flatten them all and watch it change. Updated __UPDATED__.</p>
    <p class="counts">__COUNTS__</p>
  </div>
</header>
<nav class="map" aria-label="Where things are">
  <a href="#wheel">1. The wheel</a>
  <a href="#purples">2. The purples</a>
  <a href="#ratio">3. Main vs the others</a>
  <a href="#colors">4. Every color</a>
  <a href="#missing">5. What is missing</a>
</nav>

<section id="wheel">
  <h2>1. The color wheel</h2>
  <p class="lead">Around the wheel is the hue, the color family. The distance from the middle is how vivid: the middle is muted, the rim is full strength. The outer ring names the general families; each dot is one specific color. Tap a dot to see it.</p>
  <p class="lead" style="margin-top:12px"><b>Try the Mood bar at the bottom of the screen.</b> Drag Muted to drain the color and every dot slides toward the middle of the wheel. Drag Matte to flatten it: blacks lift and whites soften. A thin dashed line trails back to where each dot started. Every swatch, number and bar on this page follows along.</p>
  <div class="filters">
    <button class="big" data-filter="approved" aria-pressed="true">Approved: shown</button>
    <button class="big" data-filter="open" aria-pressed="true">Open: shown</button>
    <button class="big" data-filter="proposed" aria-pressed="true">Proposed: shown</button>
    <button class="big off" data-filter="not-used" aria-pressed="false">Passed over: hidden</button>
    <button class="big" id="guidebtn" aria-pressed="true">Guide wedges: shown</button>
  </div>
  <div class="wheelgrid">
    <div>
      __WHEEL__
      <ul class="legend" aria-label="Key to the dots">
        <li><svg viewBox="-15 -15 30 30"><circle r="12" stroke-width="3"/></svg>Approved</li>
        <li><svg viewBox="-15 -15 30 30"><circle r="10" stroke-width="2.5" stroke-dasharray="4 3"/></svg>Open</li>
        <li><svg viewBox="-15 -15 30 30"><rect x="-10" y="-10" width="20" height="20" transform="rotate(45)" stroke-width="2.5" stroke-dasharray="4 3"/></svg>Proposed</li>
        <li><svg viewBox="-15 -15 30 30"><circle r="6" stroke-width="1.5"/></svg>Passed over</li>
      </ul>
      <p class="lead" style="margin-top:14px">The two light wedges show the neighbours of the main color (within 30 degrees) and its opposite. The dashed line through the middle joins the main color to its exact opposite.</p>
    </div>
    <aside class="detail" id="detail" aria-live="polite">
      <div class="dsw" id="d-sw"></div>
      <span class="tag" id="d-status"></span>
      <h3 id="d-name"></h3>
      <p class="dhex" id="d-hex"></p>
      <p id="d-was" hidden></p>
      <p id="d-where"></p>
      <p id="d-contrast"></p>
      <p id="d-role"></p>
    </aside>
  </div>
  <h3>Neutrals</h3>
  <p class="lead">Whites, near-blacks and very pale tints have no clear hue, so they are not on the wheel. The dark violets are in the purples below.</p>
  <div class="chips">__NEUTRALS__</div>
</section>

<section id="purples">
  <h2>2. The purples</h2>
  <p class="lead">Purple is the main color, so here is every purple in one place. The wheel shows hue and vividness but not lightness, so a lighter and a darker step of the same purple sit on top of each other there. This strip shows the steps instead: every purple, darkest to lightest.</p>
  __RAMP__
</section>

<section id="ratio">
  <h2>3. The main color versus the other hue families</h2>
  <p class="lead">The main color is the primary purple __MAINHEX__, at hue __MAINHUE__ degrees. "Degrees away" is how far a family sits from it on the wheel: close ones are neighbours, far ones are opposite. Drag a bar to say how much of the screen a family gets. The others shrink or grow so the total stays 100 percent. The starting numbers are a rough guess, not approved.</p>
  <div class="stack" id="stack" aria-label="Share of the screen by color family"></div>
  <table id="ratiotable">
    <thead><tr><th>Family</th><th>Degrees away</th><th>Share of the screen</th><th>Share</th><th>Main : this</th></tr></thead>
    <tbody></tbody>
  </table>
  <div class="btnrow">
    <button class="big" id="copy">Copy this rule</button>
    <button class="big off" id="reset">Start over</button>
  </div>
  <pre id="rule"></pre>
</section>

<section id="colors">
  <h2>4. Every color</h2>
  <p class="lead">Each color with its hex code, how readable it is as text on the dark background and on white, and where it sits on the wheel. Approved first.</p>
  __CARDS__
</section>

<section id="missing">
  <h2>5. What is missing</h2>
  <p class="lead">Each hue family and whether it has an approved color. Wavy underline means nothing is waiting; dashed means something is shown or proposed and needs a yes.</p>
  __COVERAGE__
  <h3>How to use this in another app</h3>
  <p>Copy <code>palette.css</code> for ready-made variables (approved colors only), or read <code>palette.json</code> from a tool: every color has a status, so a program can ignore anything that is not approved. Rebuild after any change with <code>python build_palette.py</code>.</p>
</section>
<div id="selftest" hidden></div>
</div>
<div class="mood" id="mood" role="group" aria-label="Mood: make every color more muted or more matte">
  <div class="mood-in">
    <p class="m-status" id="m-status" aria-live="polite"></p>
    <div class="m-row">
      <label class="m-ctl" for="muted"><span class="m-top"><span>Muted</span><output id="o-muted" for="muted">0%</output></span>
        <input type="range" id="muted" min="0" max="100" step="1" value="0">
        <span class="m-cap"><span>full color</span><span>all gray</span></span></label>
      <label class="m-ctl" for="matte"><span class="m-top"><span>Matte</span><output id="o-matte" for="matte">0%</output></span>
        <input type="range" id="matte" min="0" max="100" step="1" value="0">
        <span class="m-cap"><span>crisp</span><span>flat and chalky</span></span></label>
      <div class="m-gray"><span class="m-top"><span>The gray is</span></span>
        <div class="m-grp">
          <button class="big" data-gray="plain" aria-pressed="true">Plain gray</button>
          <button class="big off" data-gray="purple" aria-pressed="false">Purple gray</button>
        </div></div>
      <div class="m-grp">
        <button class="big off" id="mreset">Back to original</button>
        <button class="big" id="mcopy">Copy these colors</button>
      </div>
    </div>
  </div>
</div>
<script>
const DATA = __DATA__;
const ROWS = __ROWS__;
const MAIN_ID = "primary";
const $ = (s, r=document) => r.querySelector(s);
const $$ = (s, r=document) => [...r.querySelectorAll(s)];

/* ---- mood engine: muted, matte and the kind of gray. Plain RGB math, runs on this page only, sends nothing anywhere.
   Matte squeezes every channel (blacks lift, whites soften). Muted slides each color toward a gray of the same brightness.
   Both keep the hue, so on the wheel a dot only ever slides straight toward the middle, never around it. ---- */
const SURF = {dark:"__SURFDARK__", light:"__SURFLIGHT__"};
const GEO = {cx:__CX__, cy:__CY__, rdot:__RDOT__, rmin:26};
const mood = {muted:0, matte:0, gray:"plain"};
const cache = new Map();
const hex2 = h => [1,3,5].map(i => parseInt(h.slice(i,i+2),16));
const lin = c => { c /= 255; return c <= 0.04045 ? c/12.92 : Math.pow((c+0.055)/1.055, 2.4); };
const to8 = x => Math.max(0, Math.min(255, Math.round(x)));
const toHex = (r,g,b) => "#" + [r,g,b].map(x => to8(x).toString(16).padStart(2,"0")).join("").toUpperCase();
const brightOf = (r,g,b) => 0.2126*r + 0.7152*g + 0.0722*b;
/* the direction the main purple leans away from a gray of its own brightness: "purple gray" leans this way */
const MAIN_DIR = (() => { const [r,g,b] = hex2(DATA.primary.swatch), y = brightOf(r,g,b), v = [r-y, g-y, b-y], n = Math.hypot(v[0], v[1], v[2]); return v.map(x => x/n); })();
/* adj(hex): the color after the Mood bar. At 0 and 0 it is the color itself, untouched. */
function adj(hex){
  let res = cache.get(hex); if(res) return res;
  const rgb0 = hex2(hex);
  if(mood.muted === 0 && mood.matte === 0){
    res = {hex: hex.toUpperCase(), r:rgb0[0], g:rgb0[1], b:rgb0[2]};
  } else {
    const m = mood.muted/100, t = mood.matte/100, lo = 46*t, hi = 255 - 25.5*t;
    let c = rgb0.map(x => lo + x*(hi - lo)/255);                       /* matte */
    const y = brightOf(c[0], c[1], c[2]);
    let tgt = [y, y, y];
    if(mood.gray === "purple"){                                          /* purple gray: drain toward a gray that leans toward the main purple */
      const k = 26*Math.sqrt(Math.max(0, 4*(y/255)*(1 - y/255)));
      tgt = tgt.map((v,i) => Math.min(255, Math.max(0, v + k*MAIN_DIR[i])));
    }
    c = c.map((x,i) => x*(1-m) + tgt[i]*m);                             /* muted */
    res = {hex: toHex(c[0], c[1], c[2]), r:c[0], g:c[1], b:c[2]};
  }
  cache.set(hex, res); return res;
}
const lumOf = h => { const [r,g,b] = hex2(h); return 0.2126*lin(r) + 0.7152*lin(g) + 0.0722*lin(b); };
const contrast = (a,b) => { const x = lumOf(a), y = lumOf(b); return (Math.max(x,y)+0.05)/(Math.min(x,y)+0.05); };
const words = r => r >= 7 ? "text: strong" : r >= 4.5 ? "text: fine" : r >= 3 ? "large or bold text only" : "fills only, not text";
const bestText = bg => contrast(bg, "#FEF9F9") >= contrast(bg, "#0D011E") ? "#FEF9F9" : "#0D011E";
const angd = (a,b) => { const d = Math.abs(a-b) % 360; return Math.min(d, 360-d); };
/* where a color sits on the wheel: hue (degrees) and how vivid (max minus min of the channels) */
function posOf(c, hue0){
  const r = c.r/255, g = c.g/255, b = c.b/255, mx = Math.max(r,g,b), mn = Math.min(r,g,b), d = mx - mn;
  let h = null;
  if(d > 1e-6){ h = mx === r ? ((g-b)/d) % 6 : (mx === g ? (b-r)/d + 2 : (r-g)/d + 4); h *= 60; if(h < 0) h += 360; }
  const hue = h === null ? hue0 : h;
  const rr = Math.max(GEO.rmin, GEO.rdot*Math.sqrt(d)), a = hue*Math.PI/180;
  return {x: GEO.cx + rr*Math.sin(a), y: GEO.cy - rr*Math.cos(a), hue: hue, chroma: d};
}
const liveOf = id => { const d = DATA[id], a = adj(d.swatch); return Object.assign({a: a}, posOf(a, d.hueF)); };
const alphaCss = (a, al) => "rgb(" + to8(a.r) + " " + to8(a.g) + " " + to8(a.b) + " / " + Math.round(al*100) + "%)";

/* ---- wheel: choose a color ---- */
let selId = "primary";
function select(id){
  const d = DATA[id]; if(!d) return;
  selId = id;
  const LV = liveOf(id), MH = liveOf("primary").hue, D = adj(SURF.dark).hex, W = adj(SURF.light).hex;
  $$(".dot,.chip").forEach(el => el.classList.toggle("sel", el.dataset.id === id));
  $("#d-sw").style.background = d.alpha ? alphaCss(LV.a, d.alpha) : LV.a.hex;
  const was = $("#d-was"); was.hidden = LV.a.hex === d.hex; was.textContent = "Was " + d.hex + " before the Mood bar.";
  $("#d-status").textContent = d.status;
  $("#d-name").textContent = d.name;
  $("#d-hex").textContent = LV.a.hex + (d.alpha ? " at " + Math.round(d.alpha*100) + " percent" : "");
  const hueTxt = "Hue " + Math.round(LV.hue) + " degrees, " + Math.round(angd(LV.hue, MH)) + " degrees from the main color";
  $("#d-where").textContent = d.hue === null
    ? "Neutral: no hue."
    : (d.tint
        ? "Neutral, tinted violet. " + hueTxt + ". Too dark for the wheel: see the purples in section 2."
        : "Family: " + d.family + ". " + hueTxt + ". Vividness " + Math.round(LV.chroma*100) + " out of 100."
          + (d.stack ? " On the wheel it sits under " + d.stack + ", the same hue and vividness; only its lightness differs (see section 2)." : ""));
  const cdv = contrast(LV.a.hex, D), cwv = contrast(LV.a.hex, W);
  $("#d-contrast").textContent = d.alpha
    ? "Drawn at " + Math.round(d.alpha*100) + " percent over the video."
    : "On dark " + cdv.toFixed(1) + ":1 (" + words(cdv) + "). On white " + cwv.toFixed(1) + ":1 (" + words(cwv) + ").";
  $("#d-role").textContent = [d.role, d.note].filter(Boolean).join(" ");
}
$$(".dot").forEach(el => {
  el.addEventListener("click", () => select(el.dataset.id));
  el.addEventListener("keydown", e => { if(e.key==="Enter"||e.key===" "){ e.preventDefault(); select(el.dataset.id);} });
});
$$(".chip").forEach(el => el.addEventListener("click", () => select(el.dataset.id)));

/* ---- filters ---- */
const LABEL = {approved:"Approved", open:"Open", proposed:"Proposed", "not-used":"Passed over"};
function applyFilter(){
  const on = {};
  $$("[data-filter]").forEach(b => on[b.dataset.filter] = b.getAttribute("aria-pressed")==="true");
  $$(".fl").forEach(el => el.classList.toggle("gone", !on[el.dataset.status]));
}
$$("[data-filter]").forEach(b => b.addEventListener("click", () => {
  const now = b.getAttribute("aria-pressed") !== "true";
  b.setAttribute("aria-pressed", now);
  b.classList.toggle("off", !now);
  b.textContent = LABEL[b.dataset.filter] + (now ? ": shown" : ": hidden");
  applyFilter();
}));
$("#guidebtn").addEventListener("click", e => {
  const b = e.currentTarget, now = b.getAttribute("aria-pressed") !== "true";
  b.setAttribute("aria-pressed", now); b.classList.toggle("off", !now);
  b.textContent = "Guide wedges: " + (now ? "shown" : "hidden");
  document.body.classList.toggle("noguides", !now);
});

/* ---- ratio builder ---- */
let vals = ROWS.map(r => r.start);
const tbody = $("#ratiotable tbody");
ROWS.forEach((r, i) => {
  const tr = document.createElement("tr");
  tr.innerHTML =
    '<td><span class="rsw" style="background:'+r.rep+'"></span><b>'+r.label+'</b></td>' +
    '<td>'+(r.dist===null ? "none" : r.dist+"° ("+r.words+")")+'</td>' +
    '<td class="sl"><input type="range" min="0" max="100" step="1" aria-label="Share for '+r.label+'"></td>' +
    '<td class="num"></td><td class="num"></td>';
  tbody.appendChild(tr);
  $("input", tr).addEventListener("input", e => setVal(i, +e.target.value));
});
function setVal(i, v){
  v = Math.max(0, Math.min(100, v));
  const others = vals.reduce((s, x, j) => j===i ? s : s + x, 0);
  const rest = 100 - v;
  if(others > 0) vals = vals.map((x, j) => j===i ? v : x * rest / others);
  else { const n = vals.length - 1; vals = vals.map((x, j) => j===i ? v : rest / n); }
  render();
}
function shown(){
  const r = vals.map(Math.round);
  let big = 0; r.forEach((x, j) => { if(x > r[big]) big = j; });
  r[big] += 100 - r.reduce((a, b) => a + b, 0);
  return r;
}
function render(){
  const r = shown();
  const mi = ROWS.findIndex(x => x.key === "purple");
  const rows = $$("#ratiotable tbody tr");
  ROWS.forEach((row, i) => {
    const tr = rows[i];
    $("input", tr).value = r[i];
    $(".rsw", tr).style.background = adj(row.rep).hex;
    const cells = tr.querySelectorAll("td");
    cells[3].textContent = r[i] + "%";
    cells[4].textContent = i === mi ? "the main" : (r[i] === 0 ? "none" : (r[mi] / r[i]).toFixed(1).replace(/\.0$/, "") + " : 1");
  });
  const stack = $("#stack"); stack.innerHTML = "";
  ROWS.forEach((row, i) => {
    if(r[i] <= 0) return;
    const s = document.createElement("div");
    const segBg = adj(row.rep).hex;
    s.className = "seg"; s.style.width = vals[i] + "%"; s.style.background = segBg;
    s.style.color = bestText(segBg);
    s.textContent = r[i] >= 7 ? row.label.split(" (")[0].replace("Main purple family","Main purple") + " " + r[i] + "%" : "";
    s.title = row.label + " " + r[i] + "%";
    stack.appendChild(s);
  });
  const lines = ["Color ratio rule (share of the screen, total 100%):"];
  ROWS.forEach((row, i) => { if(r[i] > 0) lines.push("  " + row.label.split(" (")[0] + ": " + r[i] + "%" + (i===mi ? "  <- main color " + "__MAINHEX__" : "")); });
  lines.push("Main compared with each other family:");
  ROWS.forEach((row, i) => { if(i !== mi && r[i] > 0) lines.push("  " + row.label.split(" (")[0] + ": " + (r[mi] / r[i]).toFixed(1).replace(/\.0$/, "") + " : 1"); });
  $("#rule").textContent = lines.join("\n");
}
$("#reset").addEventListener("click", () => { vals = ROWS.map(r => r.start); render(); });
$("#copy").addEventListener("click", async e => {
  const b = e.currentTarget, text = $("#rule").textContent;
  try { await navigator.clipboard.writeText(text); }
  catch(_) { const t = document.createElement("textarea"); t.value = text; document.body.appendChild(t); t.select(); document.execCommand("copy"); t.remove(); }
  b.textContent = "Copied"; setTimeout(() => b.textContent = "Copy this rule", 2000);
});

/* ---- Mood bar: wire the controls, move the dots, repaint everything ---- */
const trails = {};
(function(){
  const grp = $("#trails");
  $$(".dot").forEach(el => {
    const d = DATA[el.dataset.id], [r,g,b] = hex2(d.swatch), p = posOf({r:r, g:g, b:b}, d.hueF);
    const ln = document.createElementNS("http://www.w3.org/2000/svg", "line");
    ln.setAttribute("class", "trail fl still"); ln.dataset.status = el.dataset.status;
    ["x1","x2"].forEach(k => ln.setAttribute(k, p.x.toFixed(1))); ["y1","y2"].forEach(k => ln.setAttribute(k, p.y.toFixed(1)));
    ln.x0 = p.x; ln.y0 = p.y; grp.appendChild(ln); trails[el.dataset.id] = ln;
  });
})();
const READ = Object.keys(DATA).filter(id => DATA[id].status === "Approved" && !DATA[id].alpha && DATA[id].cdarkF >= 4.5);
function applyMood(){
  cache.clear();
  const D = adj(SURF.dark).hex, W = adj(SURF.light).hex;
  $$("[data-bg]").forEach(el => {
    const a = adj(el.dataset.bg), al = el.dataset.alpha;
    el.style.background = al ? alphaCss(a, +al) : a.hex;
    if(el.dataset.name) el.title = el.dataset.name + " " + a.hex;
  });
  $$("[data-hexlabel]").forEach(el => { el.textContent = adj(el.dataset.hexlabel).hex; });
  $$("[data-ct]").forEach(el => {
    const h = adj(el.dataset.ct).hex, cd = contrast(h, D), cw = contrast(h, W);
    const line = "On dark " + cd.toFixed(1) + ":1 · on white " + cw.toFixed(1) + ":1";
    if(el.dataset.form === "card") el.innerHTML = "<p>" + line + '</p><p class="use">On dark: ' + words(cd) + ". On white: " + words(cw) + ".</p>";
    else el.textContent = line;
  });
  $$(".dot").forEach(el => {
    const d = DATA[el.dataset.id], LV = liveOf(el.dataset.id);
    el.querySelector(".shape").setAttribute("fill", LV.a.hex);
    el.style.transform = "translate(" + LV.x.toFixed(1) + "px, " + LV.y.toFixed(1) + "px)";
    el.setAttribute("aria-label", d.name + " " + LV.a.hex);
    const t = trails[el.dataset.id];
    t.setAttribute("x2", LV.x.toFixed(1)); t.setAttribute("y2", LV.y.toFixed(1));
    t.classList.toggle("still", Math.hypot(LV.x - t.x0, LV.y - t.y0) < 2);
  });
  const ok = READ.filter(id => contrast(adj(DATA[id].swatch).hex, D) >= 4.5).length, orig = mood.muted === 0 && mood.matte === 0;
  $("#m-status").textContent = (orig ? "Original colors." : "Muted " + mood.muted + " percent, matte " + mood.matte + " percent, " + (mood.gray === "plain" ? "plain gray." : "purple gray."))
    + " Colors readable as text on dark: " + ok + " of " + READ.length + "."
    + (ok < READ.length ? " " + (READ.length - ok) + " now fall below 4.5:1 and are for fills only." : "");
  select(selId);
  render();
}
function setMood(m, t, g){
  mood.muted = Math.round(m); mood.matte = Math.round(t); if(g) mood.gray = g;
  $("#muted").value = mood.muted; $("#matte").value = mood.matte;
  $("#o-muted").textContent = mood.muted + "%"; $("#o-matte").textContent = mood.matte + "%";
  $$("[data-gray]").forEach(b => { const on = b.dataset.gray === mood.gray; b.setAttribute("aria-pressed", on); b.classList.toggle("off", !on); });
  applyMood();
}
let anim = 0;
function animateTo(m, t){
  cancelAnimationFrame(anim);
  const m0 = mood.muted, t0 = mood.matte;
  if(matchMedia("(prefers-reduced-motion: reduce)").matches){ setMood(m, t, "plain"); return; }
  const start = performance.now(), span = 260;
  const step = now => {
    const k = Math.min(1, (now - start)/span), e = 1 - Math.pow(1 - k, 3);
    setMood(m0 + (m - m0)*e, t0 + (t - t0)*e, k >= 1 ? "plain" : null);
    if(k < 1) anim = requestAnimationFrame(step);
  };
  anim = requestAnimationFrame(step);
}
function moodCss(){
  const out = ["/* CockyCam colors. Mood: muted " + mood.muted + "%, matte " + mood.matte + "%, " + (mood.gray === "plain" ? "plain gray" : "purple gray") + " (0% and 0% is the original palette) */", ":root {"];
  Object.keys(DATA).forEach(id => {
    const d = DATA[id]; if(d.status !== "Approved") return;
    const a = adj(d.swatch);
    out.push("  --cc-" + id + ": " + (d.alpha ? alphaCss(a, d.alpha) : a.hex) + "; /* " + d.name + " */");
  });
  out.push("}"); return out.join("\n");
}
$("#muted").addEventListener("input", e => { cancelAnimationFrame(anim); setMood(+e.target.value, mood.matte); });
$("#matte").addEventListener("input", e => { cancelAnimationFrame(anim); setMood(mood.muted, +e.target.value); });
$$("[data-gray]").forEach(b => b.addEventListener("click", () => setMood(mood.muted, mood.matte, b.dataset.gray)));
$("#mreset").addEventListener("click", () => animateTo(0, 0));
$("#mcopy").addEventListener("click", async e => {
  const b = e.currentTarget, text = moodCss();
  try { await navigator.clipboard.writeText(text); }
  catch(_) { const t = document.createElement("textarea"); t.value = text; document.body.appendChild(t); t.select(); document.execCommand("copy"); t.remove(); }
  b.textContent = "Copied"; setTimeout(() => b.textContent = "Copy these colors", 2000);
});

select(MAIN_ID);
render();
setMood(0, 0, "plain");

/* ---- self test: open palette.html?selftest ---- */
if(location.search.includes("selftest")){
  const out = []; const ok = (n, c) => out.push((c ? "PASS " : "FAIL ") + n);
  ok("detail shows main hex", $("#d-hex").textContent === DATA[MAIN_ID].hex);
  select("lobe-pink"); ok("select lobe-pink", $("#d-name").textContent === "Lobe pink");
  const sum = () => vals.reduce((a, b) => a + b, 0);
  ok("start total 100", Math.abs(sum() - 100) < 1e-6);
  setVal(1, 50); ok("main to 50, total 100", Math.abs(sum() - 100) < 1e-6 && Math.round(vals[1]) === 50);
  setVal(0, 100); ok("neutral to 100, others 0", Math.abs(sum() - 100) < 1e-6 && vals.filter((x, j) => j && x > 0.001).length === 0);
  setVal(3, 40); ok("pink to 40 from all-zero others, total 100", Math.abs(sum() - 100) < 1e-6);
  const r = shown(); ok("shown() totals 100", r.reduce((a, b) => a + b, 0) === 100);
  $("#reset").click(); ok("reset", vals[0] === 60 && vals[1] === 25);
  $("[data-filter=approved]").click(); ok("hide approved", $$('.dot[data-status="approved"]').every(e => e.classList.contains("gone")));
  $("[data-filter=approved]").click(); ok("show approved", $$('.dot[data-status="approved"]').every(e => !e.classList.contains("gone")));
  ok("purple ramp strip has __NRAMP__ blocks", $$("#strip .blk").length === __NRAMP__);
  ok("purple ramp lists __NRAMP__ colors", $$(".rchip").length === __NRAMP__);
  ok("every ramp color is in a band", $$(".rgrid").length === __NBANDS__);
  ok("no wheel dot is drawn twice", new Set($$(".dot").map(e => e.dataset.id)).size === $$(".dot").length);
  /* Mood bar */
  const dotR = () => { const m = /translate\(([\d.\-]+)px, ([\d.\-]+)px\)/.exec($('.dot[data-id="primary"]').style.transform); return Math.hypot(+m[1] - GEO.cx, +m[2] - GEO.cy); };
  setMood(0, 0, "plain");
  const r0 = dotR();
  ok("mood 0 and 0 leaves #4501FC untouched", adj("#4501FC").hex === "#4501FC");
  ok("mood 0 and 0 shows no trails", $$(".trail:not(.still)").length === 0);
  setMood(100, 0, "plain");
  ok("muted 100, plain: every color is a gray", Object.keys(DATA).every(id => { const a = adj(DATA[id].swatch); return Math.max(a.r, a.g, a.b) - Math.min(a.r, a.g, a.b) <= 1.01; }));
  ok("muted 100: the primary dot moves toward the middle", dotR() < r0*0.3);
  ok("muted 100: trails appear", $$(".trail:not(.still)").length > 5);
  setMood(50, 0, "plain");
  ok("muted 50: every vivid color keeps its hue, so dots slide straight inward", Object.keys(DATA).every(id => DATA[id].hue === null || DATA[id].tint || angd(liveOf(id).hue, DATA[id].hueF) < 0.6));
  setMood(0, 100, "plain");
  ok("matte 100: blacks lifted, whites softened", lumOf(adj("#0D011E").hex) > lumOf("#0D011E")*3 && lumOf(adj("#FEF9F9").hex) < lumOf("#FEF9F9")*0.85);
  setMood(100, 0, "purple");
  ok("purple gray: the neon green drains to a gray that leans purple", (a => a.b > a.g)(adj("#2AFF00")));
  setMood(40, 30, "plain");
  ok("status line counts the readable colors", /of \d+\./.test($("#m-status").textContent));
  ok("copy text names the primary", /--cc-primary: #[0-9A-F]{6};/.test(moodCss()));
  setMood(0, 0, "plain");
  ok("back to original: the dot returns to its first spot", Math.abs(dotR() - r0) < 0.2);
  ok("back to original: every hex label is the original", $$("[data-hexlabel]").every(el => el.textContent === el.dataset.hexlabel.toUpperCase()));
  ok("swatches are tagged for the Mood bar", $$("[data-bg]").length > 100);
  const el = $("#selftest"); el.hidden = false; el.textContent = out.join("\n");
}
</script>
</body>
</html>
"""


def build_html():
    counts = {s: sum(1 for c in colors if c["status"] == s) for s in STATUSES}
    count_line = (f"{counts['approved']} approved · {counts['open']} open · "
                  f"{counts['proposed']} proposed · {counts['not-used']} passed over")
    # neutrals that are in the purple ramp are shown there, not twice
    neutrals = sorted([c for c in colors if c["family"] == "neutral" and "ramp" not in c], key=lambda c: lum(c["hex"]))
    page = TEMPLATE
    cocky = HERE / "assets" / "cocky.png"
    if cocky.exists():  # embed so palette.html is one portable file
        src = "data:image/png;base64," + base64.b64encode(cocky.read_bytes()).decode("ascii")
    else:
        src = ""
    page = page.replace("__COCKY__", src)
    page = page.replace("__UPDATED__", DATA["updated"])
    page = page.replace("__COUNTS__", count_line)
    page = page.replace("__WHEEL__", wheel_svg())
    page = page.replace("__NEUTRALS__", "\n".join(chip(c) for c in neutrals))
    page = page.replace("__SURFDARK__", up(SURF_DARK)).replace("__SURFLIGHT__", up(SURF_LIGHT))
    page = page.replace("__CX__", str(CX)).replace("__CY__", str(CY)).replace("__RDOT__", str(R_DOT))
    page = page.replace("__RAMP__", ramp_html())
    page = page.replace("__NRAMP__", str(len(RAMP_COLORS)))
    page = page.replace("__NBANDS__", str(len(RAMP)))
    page = page.replace("__MAINHEX__", up(main["hex"]))
    page = page.replace("__MAINHUE__", f"{MAIN_HUE:.0f}")
    page = page.replace("__CARDS__", sections_for_colors())
    page = page.replace("__COVERAGE__", coverage_html())
    page = page.replace("__DATA__", json.dumps(detail_data(), ensure_ascii=False).replace("</", "<\\/"))
    page = page.replace("__ROWS__", json.dumps(ratio_rows(), ensure_ascii=False).replace("</", "<\\/"))
    return page


# ---------- README.md ----------
def md_table(items):
    lines = ["| Color | Hex | On dark | On white | Family | Notes |", "|---|---|---|---|---|---|"]
    for c in items:
        if c.get("alpha"):
            cd, cw = f"at {round(c['alpha'] * 100)}%", "n/a"
        else:
            cd, cw = f"{c['cdark']:.1f}:1", f"{c['cwhite']:.1f}:1"
        note = " ".join(x for x in (c["role"], c["note"]) if x).replace("|", "/")
        lines.append(f"| {c['name']} | `{up(c['hex'])}` | {cd} | {cw} | {c['family']} | {note} |")
    return "\n".join(lines)


def build_readme():
    out = [
        "# CockyCam color palette",
        "",
        "One list of colors for every app made with the CockyCam look. Open `palette.html` in a browser to see them on a color wheel, compare the main purple with the other hue families, and try ratios by dragging bars.",
        "",
        "- `palette.json` is the source. Every color has a status.",
        "- `palette.css` has CSS variables for the **approved** colors only.",
        "- `palette.html` is the visual sheet. It runs offline and sends nothing anywhere. A Mood bar at the bottom mutes or flattens every color live (muted, matte, plain gray or purple gray), moves the dots on the wheel to match, and copies the adjusted colors as CSS variables.",
        "- `build_palette.py` rebuilds the other files from `palette.json` (Python 3, standard library only): `python build_palette.py`",
        "",
        "## Statuses",
        "",
        "| Status | Meaning |",
        "|---|---|",
        "| approved | Decided. Safe to use. |",
        "| open | Shown while exploring, not picked. Do not ship. |",
        "| proposed | A gap-filler waiting for a yes. Do not ship. |",
        "| not-used | Shown and passed over. |",
        "",
        "Contrast numbers are WCAG ratios against the dark background `" + up(SURF_DARK) + "` and the off-white `" + up(SURF_LIGHT) + "`. At least 4.5:1 is fine for small text, 3:1 for large or bold text only; anything lower is for fills.",
        "",
        "The main color is the primary purple `" + up(main["hex"]) + "`. The pointer and text caret are Hooker's green `#49796B` in every app. Red is used only on the Recording sign.",
    ]
    for st in STATUSES:
        items = [c for c in colors if c["status"] == st]
        if not items:
            continue
        out += ["", f"## {STATUS_LABEL[st]} ({len(items)})", "", md_table(items)]
    out += ["", "## The purples, darkest to lightest", "",
            "Purple is the main color. The color wheel shows hue and vividness but not lightness, so the steps of one purple are listed here by band."]
    for b in RAMP:
        items = sorted([c for c in RAMP_COLORS if c["ramp"] == b["id"]], key=lum_key)
        out += ["", f"**{b['title']}.** {b['about']}", "", "| Color | Hex | Status | What it is for |", "|---|---|---|---|"]
        for c in items:
            what = " ".join(x for x in (c["role"], c["note"]) if x).replace("|", "/")
            out.append(f"| {c['name']} | `{up(c['hex'])}` | {STATUS_SHORT[c['status']]} | {what} |")
    out += ["", "## Coverage by hue family", "", "| Family | Approved | Waiting | Status |", "|---|---|---|---|"]
    for fam, ap, op, pr, state, cls in coverage_rows():
        a = ", ".join(f"`{up(c['hex'])}`" for c in ap) or "none"
        w = ", ".join(f"`{up(c['hex'])}`" for c in op + pr) or "none"
        out.append(f"| {fam} | {a} | {w} | {state} |")
    out += ["", "## License", "", "MIT. See `LICENSE`. The CockyCam mascot image (`assets/cocky.png`, also embedded in `palette.html`) is brand artwork and is not covered by that license.", "", "*Generated by `build_palette.py`. Edit `palette.json`, not this file.*", ""]
    return "\n".join(out)


def main_():
    (HERE / "palette.css").write_text(build_css(), encoding="utf-8")
    (HERE / "palette.html").write_text(build_html(), encoding="utf-8")
    (HERE / "README.md").write_text(build_readme(), encoding="utf-8")
    n = len(colors)
    print(f"built {n} colors: " + ", ".join(f"{sum(1 for c in colors if c['status'] == s)} {s}" for s in STATUSES))
    for w in warnings:
        print("WARNING", w)


if __name__ == "__main__":
    main_()
