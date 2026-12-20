#!/usr/bin/env python3
"""Bedah Laporan video engine (v2.1, animated).

v2.1 (12 Des 2026): bars always end at the exact source value; integer gauges show no decimals;
outdir made absolute so the audio concat list works with relative paths.

Usage:
  python3 -I bedah_engine.py build  <spec.json> <outdir>   # TTS (if missing) + render + backsound + mix -> <outdir>/<id>.mp4
  python3 -I bedah_engine.py preview <spec.json> <outdir> [i,j,...]   # end-state JPG of selected panels (default: all)

Env:
  XI_KEY_FILE  path to a chmod-600 file holding the ElevenLabs API key
  BEDAH_MAP    path to peta_indonesia.json (default: next to this file)

Spec JSON:
{ "id": "D1", "short": false, "series": "SERI ENERGI",
  "panels": [ { "eyebrow": "...", "title": "...", "src": "Media, 9 Des 2026", "text": "narasi panel",
                "els": [ ...elements... ], "opinion": false, "outro": false } ] }
Every element may have "at": a keyword from the panel narration; the element animates in when that word is spoken
(0 or omitted = at panel start).

Elements:
  big      {value, label, color?(amber|white|red|green), count?(default true)}  number counts up from 0
  card     {text, sub?, accent?|danger?|good?, strike?(keyword: red strike + DITARIK)}   pops in
  note     {text}
  arrow    {}
  row      {children:[...]}   side by side
  flow     {nodes:[...], ats:[...]}   boxes joined by arrows, appear one by one
  timeline {points:[[date,label],...], ats:[...]}
  bars     {items:[[label, value, display_text],...], maxv?}   bars grow, numbers count up
  range    {lo, hi, val, lolabel, hilabel}
  gauge    {pct, label, color?}   ring fills to pct, percent counts up
  map      {region:"jawa"|"sumatra"|"kalimantan"|"sulawesi"|"indonesia"|[lon0,lon1,lat0,lat1], height?,
            points:[{name, lon, lat, value, label, at, color?, side?(left|right)}], note?, height?, rmax?}
           circles sized by sqrt(value), pop in at "at", pulse; label = text shown next to the circle
"""
import os, sys, json, hashlib, subprocess, math, re, base64, urllib.request
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FD = "/usr/share/fonts/opentype/inter/"
FPS = 30
LEAD, TAIL = 0.35, 0.6
BG = (11, 14, 19); PANEL = (22, 27, 34); BORDER = (44, 51, 62)
AMBER = (245, 165, 36); WHITE = (236, 234, 229); MUTED = (146, 152, 162)
RED = (239, 83, 80); GREEN = (76, 195, 120); CYAN = (79, 195, 247)
COL = dict(amber=AMBER, white=WHITE, red=RED, green=GREEN, cyan=CYAN)
VOICE = "HMNyu7lRACFo8FL3ukjz"

_fc = {}
def F(w, s):
    k = (w, s)
    if k not in _fc:
        name = {"reg": "Inter-Regular", "med": "Inter-Medium", "semi": "Inter-SemiBold", "bold": "Inter-Bold",
                "xb": "InterDisplay-ExtraBold", "black": "InterDisplay-Black"}[w]
        try:
            _fc[k] = ImageFont.truetype(FD + name + ".otf", s)
        except OSError:
            _fc[k] = ImageFont.load_default(s)
    return _fc[k]

_dd = ImageDraw.Draw(Image.new("RGB", (10, 10)))
def wrap(text, font, maxw):
    out = []
    for para in str(text).split("\n"):
        line = ""
        for wd in para.split(" "):
            t = (line + " " + wd).strip()
            if _dd.textlength(t, font=font) <= maxw or not line: line = t
            else: out.append(line); line = wd
        out.append(line)
    return out

def text_block(lines, font, fill, lh):
    w = int(max(_dd.textlength(l, font=font) for l in lines)) + 6
    im = Image.new("RGBA", (w, int(lh * len(lines)) + 10), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for i, l in enumerate(lines): d.text((0, i * lh), l, font=font, fill=fill)
    return im

def clamp(x): return max(0.0, min(1.0, x))
def ease(x): x = clamp(x); return 1 - (1 - x) ** 3
def eback(x):
    x = clamp(x); c = 1.70158
    return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2

# ---------- Indonesian number count-up ----------
NUM = re.compile(r"\d{1,3}(?:\.\d{3})+(?:,\d+)?|\d+(?:,\d+)?")
def count_fn(s):
    """Return f(k)->string that counts the single number in s from 0 to its value; None if not countable."""
    ms = list(NUM.finditer(s))
    if len(ms) != 1: return None
    m = ms[0]; tok = m.group()
    if re.fullmatch(r"(19|20)\d\d", tok): return None  # a year
    dec = len(tok.split(",")[1]) if "," in tok else 0
    thou = "." in tok.split(",")[0]
    val = float(tok.replace(".", "").replace(",", "."))
    pre, post = s[:m.start()], s[m.end():]
    def f(k):
        v = val * k
        t = f"{v:,.{dec}f}" if thou else f"{v:.{dec}f}"
        t = t.replace(",", "X").replace(".", ",").replace("X", ".")
        return pre + t + post
    return f

# ---------- map data ----------
_MAP = None
def map_polys():
    global _MAP
    if _MAP is None:
        p = os.environ.get("BEDAH_MAP", os.path.join(HERE, "peta_indonesia.json"))
        _MAP = json.load(open(p))
    return _MAP
REGIONS = {"jawa": (105.0, 115.0, -9.0, -5.4), "sumatra": (94.5, 106.5, -6.2, 6.2), "kalimantan": (108.5, 119.5, -4.5, 7.5),
           "sulawesi": (118.5, 125.8, -6.0, 2.0), "indonesia": (94.0, 141.5, -11.5, 6.5)}

# ---------- layers ----------
class Layer:
    """img: static RGBA; dyn: f(k, t) -> RGBA (same size) for count-ups/growth; persist: dyn keeps animating (pulse)."""
    def __init__(s, img, x, y, at, anim="fade", dyn=None, persist=False, dur=None):
        s.img, s.x, s.y, s.at, s.anim, s.dyn, s.persist = img, x, y, at, anim, dyn, persist
        s.dur = dur or {"fade": 0.45, "wipe": 0.8, "pop": 0.55, "none": 0.01}[anim]

class Builder:
    def __init__(s, short):
        s.short = short
        s.W, s.H = (1080, 1920) if short else (1920, 1080)
        s.M = 70 if short else 130
        s.big = 132 if short else 120

    def el(s, e, w): return getattr(s, "b_" + e["t"])(e, w)

    def b_big(s, e, w):
        col = COL[e.get("color", "amber")]
        size = s.big; f = F("black", size)
        while _dd.textlength(e["value"], font=f) > w and size > 40: size -= 4; f = F("black", size)
        fl = F("med", 40 if s.short else 32)
        lb = text_block(wrap(e.get("label", ""), fl, w), fl, MUTED, 50 if s.short else 42)
        vh = int(size * 1.12) + 6
        h = vh + lb.height + 12
        def draw(val):
            im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
            d.text((0, 0), val, font=f, fill=col); im.alpha_composite(lb, (0, vh + 12)); return im
        fn = count_fn(e["value"]) if e.get("count", True) else None
        final = draw(e["value"])
        if fn:
            cache = {}
            def dyn(k, t):
                v = fn(ease(k / 0.75) if k < 0.75 else 1.0) if k < 1 else e["value"]
                if k >= 0.75: v = e["value"]
                if v not in cache: cache[v] = draw(v)
                return cache[v]
            return h, [Layer(final, 0, 0, e.get("at", 0), "fade", dyn=dyn, dur=1.4)]
        return h, [Layer(final, 0, 0, e.get("at", 0), "pop")]

    def _card_img(s, e, w, H=None):
        pad = 26
        ft = F("semi", 48 if s.short else 38); fs = F("reg", 36 if s.short else 29)
        tl = wrap(e["text"], ft, w - 2 * pad - 14)
        sl = wrap(e["sub"], fs, w - 2 * pad - 14) if e.get("sub") else []
        LH = 60 if s.short else 50; SH = 46 if s.short else 40
        h = pad * 2 + len(tl) * LH + (len(sl) * SH + 8 if sl else 0)
        if H: h = max(h, H)
        im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        acc = RED if e.get("danger") else GREEN if e.get("good") else AMBER if e.get("accent") else None
        d.rounded_rectangle((0, 0, w - 1, h - 1), 16, fill=PANEL + (255,), outline=(acc or BORDER) + (255,), width=2)
        if acc: d.rounded_rectangle((0, 0, 9, h - 1), 4, fill=acc + (255,))
        y = pad
        for l in tl: d.text((pad + 14, y), l, font=ft, fill=WHITE); y += LH
        y += 8
        for l in sl: d.text((pad + 14, y), l, font=fs, fill=MUTED); y += SH
        return im, tl, ft, pad

    def b_card(s, e, w, H=None):
        im, tl, ft, pad = s._card_img(e, w, H)
        h = im.height
        out = [Layer(im, 0, 0, e.get("at", 0), "pop")]
        if e.get("strike"):
            st = Image.new("RGBA", (w, h), (0, 0, 0, 0)); sd = ImageDraw.Draw(st)
            yy = pad + (31 if s.short else 25)
            sd.line((pad + 6, yy, min(w - pad, pad + 20 + _dd.textlength(tl[0], font=ft)), yy), fill=RED + (255,), width=6)
            sd.text((w - pad - 150, h // 2 - 18), "DITARIK", font=F("bold", 28), fill=RED)
            out.append(Layer(st, 0, 0, e["strike"], "wipe"))
        return h, out

    def b_note(s, e, w):
        f = F("med", 34 if s.short else 30); ll = wrap(e["text"], f, w - 40)
        h = len(ll) * 44 + 8
        im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.ellipse((2, 12, 18, 28), fill=AMBER)
        for i, l in enumerate(ll): d.text((34, i * 44), l, font=f, fill=(214, 200, 170))
        return h, [Layer(im, 0, 0, e.get("at", 0), "fade")]

    def b_arrow(s, e, w):
        h = 56; im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im); cx = w // 2
        d.line((cx, 4, cx, h - 18), fill=AMBER, width=5)
        d.polygon([(cx - 16, h - 22), (cx + 16, h - 22), (cx, h - 2)], fill=AMBER)
        return h, [Layer(im, 0, 0, e.get("at", 0), "wipe")]

    def b_row(s, e, w):
        ch = e["children"]; gap = 24; cw = (w - gap * (len(ch) - 1)) // len(ch)
        built = [s.el(c, cw) for c in ch]
        h = max(b[0] for b in built)
        out = []
        for i, (bh, ls) in enumerate(built):
            if ch[i]["t"] == "card" and bh < h: bh, ls = s.b_card(ch[i], cw, h)
            for l in ls: l.x += i * (cw + gap); out.append(l)
        return h, out

    def b_flow(s, e, w):
        n = len(e["nodes"]); ag = 64; nw = (w - ag * (n - 1)) // n
        f = F("semi", 34 if n <= 3 else 30)
        texts = [wrap(t, f, nw - 36) for t in e["nodes"]]
        h = max(len(t) for t in texts) * 44 + 60
        out = []; ats = e.get("ats", [])
        for i, tl in enumerate(texts):
            im = Image.new("RGBA", (nw + (ag if i else 0), h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
            ox = ag if i else 0
            if i:
                d.line((8, h // 2, ag - 18, h // 2), fill=AMBER, width=5)
                d.polygon([(ag - 22, h // 2 - 13), (ag - 22, h // 2 + 13), (ag - 4, h // 2)], fill=AMBER)
            d.rounded_rectangle((ox, 0, ox + nw - 1, h - 1), 16, fill=PANEL, outline=AMBER if i == n - 1 else BORDER, width=2)
            y0 = (h - len(tl) * 44) // 2 - 4
            for j, l in enumerate(tl):
                tw = d.textlength(l, font=f); d.text((ox + (nw - tw) / 2, y0 + j * 44), l, font=f, fill=WHITE if j == 0 else MUTED)
            out.append(Layer(im, i * (nw + ag) - (ag if i else 0), 0, ats[i] if i < len(ats) else 0, "wipe" if i else "pop"))
        return h, out

    def b_timeline(s, e, w):
        pts = e["points"]; n = len(pts); ats = e.get("ats", [])
        fd, ft = F("bold", 36), F("reg", 30); seg = w / n
        tls = [wrap(p[1], ft, seg - 30) for p in pts]
        h = 140 + max(len(t) for t in tls) * 40; ly = 70
        line = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(line)
        d.line((seg / 2, ly, w - seg / 2, ly), fill=BORDER, width=4)
        out = [Layer(line, 0, 0, ats[0] if ats else 0, "wipe")]
        for i, (dt, _) in enumerate(pts):
            im = Image.new("RGBA", (int(seg), h), (0, 0, 0, 0)); d = ImageDraw.Draw(im); cx = seg / 2
            if i: d.line((0, ly, cx, ly), fill=AMBER, width=4)
            d.ellipse((cx - 14, ly - 14, cx + 14, ly + 14), fill=AMBER)
            tw = d.textlength(dt, font=fd); d.text((cx - tw / 2, ly - 64), dt, font=fd, fill=AMBER)
            for j, l in enumerate(tls[i]):
                tw = d.textlength(l, font=ft); d.text((cx - tw / 2, ly + 34 + j * 40), l, font=ft, fill=WHITE if j == 0 else MUTED)
            out.append(Layer(im, int(i * seg), 0, ats[i] if i < len(ats) else 0, "pop"))
        return h, out

    def b_bars(s, e, w):
        items = e["items"]; mx = e.get("maxv") or max(v for _, v, _ in items)
        fl, fv = F("med", 34 if s.short else 30), F("bold", 38 if s.short else 34)
        rowh = 120; h = rowh * len(items)
        fns = [count_fn(disp) for _, _, disp in items]
        def draw(k):
            im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
            for i, (lab, v, disp) in enumerate(items):
                ki = 1.0 if k >= 1 else ease((k - i * 0.12) / 0.7)
                y = i * rowh; by = y + 46
                d.text((0, y), lab, font=fl, fill=MUTED)
                d.rounded_rectangle((0, by, w - 1, by + 56), 10, fill=(26, 31, 39))
                Lw = max(14, int((w - 1) * v / mx * ki))
                d.rounded_rectangle((0, by, Lw, by + 56), 10, fill=AMBER)
                txt = (fns[i](ki) if fns[i] and ki < 1 else disp) if ki > 0 else ""
                tw = d.textlength(txt, font=fv)
                full = max(14, int((w - 1) * v / mx))
                if full + 20 + _dd.textlength(disp, font=fv) < w: d.text((Lw + 18, by + 7), txt, font=fv, fill=WHITE)
                else: d.text((max(8, Lw - tw - 18), by + 7), txt, font=fv, fill=BG)
            return im
        final = draw(1.0)
        return h, [Layer(final, 0, 0, e.get("at", 0), "fade", dyn=lambda k, t: draw(k), dur=1.5)]

    def b_range(s, e, w):
        lo, hi, v = e["lo"], e["hi"], e["val"]; f = F("reg", 28); h = 170; y = 40
        def draw(k):
            im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
            d.rounded_rectangle((0, y, w, y + 14), 7, fill=(40, 46, 56))
            x = int(w * (v - lo) / (hi - lo) * ease(k))
            d.ellipse((x - 16, y - 9, x + 16, y + 23), fill=GREEN)
            for j, l in enumerate(e["lolabel"].split("\n")): d.text((0, y + 40 + j * 36), l, font=f, fill=MUTED)
            for j, l in enumerate(e["hilabel"].split("\n")):
                tw = d.textlength(l, font=f); d.text((w - tw, y + 40 + j * 36), l, font=f, fill=MUTED)
            return im
        return h, [Layer(draw(1), 0, 0, e.get("at", 0), "fade", dyn=lambda k, t: draw(k), dur=1.2)]

    def b_gauge(s, e, w):
        R = 130 if s.short else 115; th = 24
        col = COL[e.get("color", "amber")]; pct = float(e["pct"])
        fl = F("med", 34 if s.short else 30); fv = F("xb", 54 if s.short else 48)
        ll = wrap(e.get("label", ""), fl, w)[:3]; lh = 42 if s.short else 38
        h = 2 * R + 30 + 20 + len(ll) * lh
        cx = w // 2 if e.get("center", True) else R + 15
        def draw(k):
            kk = ease(k)
            im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
            box = (cx - R, 15, cx + R, 15 + 2 * R)
            d.ellipse(box, outline=BORDER, width=th)
            if kk > 0: d.arc(box, -90, -90 + 360 * pct / 100 * kk, fill=col, width=th)
            dec = 0 if float(pct).is_integer() else 2
            v = f"{pct * kk:.{dec}f}".replace(".", ",") + "%"
            d.text((cx, 15 + R), v, font=fv, fill=WHITE, anchor="mm")
            for j, l in enumerate(ll): d.text((cx, 2 * R + 45 + j * lh), l, font=fl, fill=MUTED, anchor="mt")
            return im
        return h, [Layer(draw(1), 0, 0, e.get("at", 0), "fade", dyn=lambda k, t: draw(k), dur=1.4)]


    def b_illus(s, e, w):
        import illus
        h = e.get("height", 420 if not s.short else 560); kind = e["kind"]
        w2 = e.get("width", w)
        def draw(k, t): return illus.scene(kind, w2, h, k, t, AMBER, WHITE, MUTED, RED, F)
        return h, [Layer(draw(1, 3.0), (w - w2) // 2, 0, e.get("at", 0), "none", dyn=draw, persist=True, dur=1.0)]

    def b_map(s, e, w):
        reg = e.get("region", "jawa")
        lon0, lon1, lat0, lat1 = REGIONS[reg] if isinstance(reg, str) else reg
        hmax = e.get("height") or (560 if s.short else 470)
        sc = min(w / (lon1 - lon0), hmax / (lat1 - lat0))
        h = int((lat1 - lat0) * sc); mw = (lon1 - lon0) * sc; offx = (w - mw) / 2
        def P(lon, lat): return ((lon - lon0) * sc + offx, (lat1 - lat) * sc)
        SS = 2
        base = Image.new("RGBA", (w * SS, h * SS), (0, 0, 0, 0)); bd = ImageDraw.Draw(base)
        for country, polys in map_polys().items():
            idn = country == "Indonesia"
            for ring in polys:
                if not any(lon0 - 1 < x < lon1 + 1 and lat0 - 1 < y < lat1 + 1 for x, y in ring): continue
                pts = [(P(x, y)[0] * SS, P(x, y)[1] * SS) for x, y in ring]
                bd.polygon(pts, fill=(40, 48, 61, 255) if idn else (26, 31, 40, 255), outline=(92, 104, 122, 255) if idn else (50, 58, 70, 255), width=SS * 2)
        base = base.resize((w, h), Image.LANCZOS)
        pts = e.get("points", [])
        vmax = max([p.get("value", 1) for p in pts] or [1])
        rmax = e.get("rmax", 55 if s.short else 55)
        fn_, fl_ = F("semi", 30 if s.short else 26), F("bold", 32 if s.short else 28)
        layers = [Layer(base, 0, 0, e.get("at", 0), "wipe", dur=1.0)]
        for p in pts:
            col = COL[p.get("color", "amber")]
            x, y = P(p["lon"], p["lat"])
            r = max(10, rmax * math.sqrt(p.get("value", vmax) / vmax))
            pad = int(r + 40)
            name, lab = p.get("name", ""), p.get("label", "")
            tw = int(max(_dd.textlength(name, font=fn_), _dd.textlength(lab, font=fl_))) + 20
            right = (x + pad + tw < w) if p.get("side") not in ("left", "right") else p["side"] == "right"
            Wd, Hd = 2 * pad + tw, 2 * pad
            ox, oy = int(x - pad - (0 if right else tw)), int(y - pad)
            cxl, cyl = x - ox, y - oy
            def draw(k, t, col=col, r=r, cxl=cxl, cyl=cyl, name=name, lab=lab, right=right, Wd=Wd, Hd=Hd, pad=pad):
                im = Image.new("RGBA", (Wd, Hd), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
                g = eback(k / 0.5); rr = r * g
                if k >= 0.5:
                    ph = (t % 1.6) / 1.6; pr = rr + 30 * ph
                    d.ellipse((cxl - pr, cyl - pr, cxl + pr, cyl + pr), outline=col + (int(140 * (1 - ph)),), width=3)
                d.ellipse((cxl - rr, cyl - rr, cxl + rr, cyl + rr), fill=col + (110,), outline=col + (255,), width=4)
                a = int(255 * clamp((k - 0.3) / 0.4))
                if a > 0:
                    tx = cxl + rr + 14 if right else cxl - rr - 14
                    anc = "l" if right else "r"
                    d.text((tx, cyl - 18), name, font=fn_, fill=WHITE + (a,), anchor=anc + "m")
                    d.text((tx, cyl + 18), lab, font=fl_, fill=col + (a,), anchor=anc + "m")
                return im
            layers.append(Layer(draw(1, 0), ox, oy, p.get("at", 0), "none", dyn=draw, persist=True, dur=1.0))
        hh = h
        if e.get("note"):
            fnn = F("reg", 24); nl = text_block(wrap(e["note"], fnn, w), fnn, MUTED, 30)
            layers.append(Layer(nl, 0, h + 8, e.get("at", 0), "fade")); hh = h + 8 + nl.height
        return hh, layers

    # ---------- chrome ----------
    def overlay(s, series, src, opinion):
        W, H = s.W, s.H
        im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        top = 150 if s.short else 44; x = s.M
        d.rounded_rectangle((x, top, x + 30, top + 30), 6, fill=AMBER)
        d.text((x + 46, top - 2), "BEDAH LAPORAN", font=F("bold", 30), fill=WHITE)
        if series and not opinion and not s.short:
            f = F("semi", 24); tw = d.textlength(series, font=f); d.text((W - s.M - tw, top + 3), series, font=f, fill=MUTED)
        if opinion:
            f = F("bold", 26); txt = "PENDAPAT, BUKAN FAKTA"; tw = d.textlength(txt, font=f)
            bx = (W - s.M - tw - 30) if not s.short else s.M; by = top if not s.short else top + 56
            d.rounded_rectangle((bx, by - 6, bx + tw + 30, by + 36), 8, outline=AMBER, width=2)
            d.text((bx + 15, by), txt, font=f, fill=AMBER)
        fs = F("reg", 28 if s.short else 26)
        sl = wrap("Sumber: " + src, fs, W - 2 * s.M)
        sy = 1500 if s.short else (H - 70 - 34 * len(sl))
        for i, l in enumerate(sl): d.text((s.M, sy + i * 34), l, font=fs, fill=MUTED)
        return im

    def bg(s):
        W, H = s.W, s.H
        g = np.zeros((H, W, 3), np.float32); g[:] = BG
        yy, xx = np.mgrid[0:H, 0:W]
        r = np.sqrt(((xx - W * 0.82) / (W * 0.7)) ** 2 + ((yy - H * 0.18) / (H * 0.7)) ** 2)
        g += (np.clip(1 - r, 0, 1) ** 2 * 0.10)[..., None] * np.array(AMBER, np.float32)
        g[::60, :, :] += 6; g[:, ::60, :] += 6
        return np.clip(g, 0, 255).astype(np.uint8)

def kw_time(al, at):
    if at in (0, None): return 0.0
    chars = "".join(al["characters"]); st = al["character_start_times_seconds"]
    i = chars.find(at)
    if i < 0: i = chars.lower().find(str(at).lower())
    if i < 0: print("  ! keyword not found:", at, flush=True); return 0.0
    return max(0.0, st[i] - 0.12)

# ---------- TTS ----------
def audio_paths(work, sid, text):
    h = hashlib.sha1(text.encode()).hexdigest()[:10]
    return f"{work}/audio/{sid}/{h}.mp3", f"{work}/audio/{sid}/{h}.json"

def tts_all(spec, work):
    key = None
    os.makedirs(f"{work}/audio/{spec['id']}", exist_ok=True)
    ps = spec["panels"]
    for i, p in enumerate(ps):
        mp3, js = audio_paths(work, spec["id"], p["text"])
        if os.path.exists(mp3) and os.path.exists(js): continue
        if key is None: key = open(os.environ["XI_KEY_FILE"]).read().strip()
        body = dict(text=p["text"], model_id="eleven_multilingual_v2",
                    voice_settings=dict(stability=0.45, similarity_boost=0.8, style=0.35, speed=1.05),
                    previous_text=ps[i - 1]["text"] if i else None, next_text=ps[i + 1]["text"] if i + 1 < len(ps) else None)
        req = urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{VOICE}/with-timestamps?output_format=mp3_44100_128",
                                     data=json.dumps(body).encode(), headers={"xi-api-key": key, "Content-Type": "application/json"})
        try:
            r = json.load(urllib.request.urlopen(req, timeout=180))
        except urllib.error.HTTPError as ex:
            raise SystemExit(f"ElevenLabs HTTP {ex.code}: {ex.read()[:300]}")
        open(mp3, "wb").write(base64.b64decode(r["audio_base64"])); json.dump(r["alignment"], open(js, "w"))
        print("tts", spec["id"], i, flush=True)

def dur_of(p): return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p]))

# ---------- render one panel ----------
def layout(B, p, al):
    W, H = B.W, B.H; short = B.short; cw = W - 2 * B.M
    fe = F("bold", 36 if short else 28); ft = F("xb", 80 if short else 64)
    eb = text_block([p["eyebrow"]], fe, AMBER, 40)
    tt = text_block(wrap(p["title"], ft, cw), ft, WHITE, 94 if short else 76)
    built = []; ch = 0; gap = 34 if short else 26
    for e in p["els"]:
        h, ls = B.el(e, cw); built.append((h, ls)); ch += h + gap
    ch -= gap
    th = eb.height + 10 + tt.height + 40
    if short: top = int(330 + max(0, (1450 - 330 - (th + ch)) / 2))
    else: top = int(130 + max(0, (H - 260 - (th + ch)) / 2))
    out = [Layer(eb, B.M, top, 0, "fade"), Layer(tt, B.M, top + eb.height + 10, 0, "fade")]
    for l in out: l.t0 = 0.0 if l is out[0] else 0.08
    y = top + th
    for h, ls in built:
        for l in ls:
            l.x += B.M; l.y += y
            l.t0 = LEAD + kw_time(al, l.at) if l.at not in (0, None) else 0.25
            out.append(l)
        y += h + gap
    if y - gap > (1480 if short else H - 110): print("  ! overflow panel:", p["title"], y - gap, flush=True)
    return out

def blend(dst, rgb, a, x, y, W, H):
    hh, ww = rgb.shape[:2]
    ys, ye = max(0, y), min(H, y + hh); xs, xe = max(0, x), min(W, x + ww)
    if ye <= ys or xe <= xs: return
    aa = a[ys - y:ye - y, xs - x:xe - x]
    dst[ys:ye, xs:xe] = dst[ys:ye, xs:xe] * (1 - aa) + rgb[ys - y:ye - y, xs - x:xe - x] * aa

def arr(im):
    a = np.asarray(im, dtype=np.float32); return a[..., :3], a[..., 3:4] / 255

def draw_layer(dst, l, k, t, W, H):
    kk = ease(k)
    if l.dyn is not None:
        rgb, a = arr(l.dyn(k, t))
        if l.anim == "fade": a = a * clamp(k / 0.3); blend(dst, rgb, a, l.x, int(l.y + (1 - ease(k / 0.3)) * 18), W, H)
        else: blend(dst, rgb, a, l.x, l.y, W, H)
        return
    rgb, a = l._rgb, l._a
    if l.anim == "fade": blend(dst, rgb, a * kk, l.x, int(l.y + (1 - kk) * 22), W, H)
    elif l.anim == "wipe":
        cw = int(rgb.shape[1] * kk)
        if cw > 0: blend(dst, rgb[:, :cw], a[:, :cw], l.x, l.y, W, H)
    elif l.anim == "pop":
        sc = 0.9 + 0.1 * eback(k)
        hh, ww = rgb.shape[:2]; nw, nh = max(1, int(ww * sc)), max(1, int(hh * sc))
        r2 = cv2.resize(rgb, (nw, nh)); a2 = cv2.resize(a, (nw, nh))[..., None]
        blend(dst, r2, a2 * clamp(k / 0.4), l.x + (ww - nw) // 2, l.y + (hh - nh) // 2, W, H)
    else: blend(dst, rgb, a, l.x, l.y, W, H)

def render_panel(args):
    spec, work, pi, nfr, done, total, outp, preview = args
    B = Builder(spec.get("short", False)); W, H = B.W, B.H
    p = spec["panels"][pi]
    _, js = audio_paths(work, spec["id"], p["text"]); al = json.load(open(js))
    layers = layout(B, p, al)
    for l in layers:
        if l.dyn is None: l._rgb, l._a = arr(l.img)
    bgimg = B.bg(); bgf = bgimg.astype(np.float32)
    ov = np.asarray(B.overlay(spec.get("series", ""), p["src"], p.get("opinion")), dtype=np.float32)
    ova, ovr = ov[..., 3:4] / 255, ov[..., :3]
    rows = np.where(ova[..., 0].max(axis=1) > 0)[0]
    bands = []
    if len(rows):
        for g in np.split(rows, np.where(np.diff(rows) > 1)[0] + 1):
            r0, r1 = g.min(), g.max() + 1; bands.append((r0, r1, ova[r0:r1], ovr[r0:r1]))
    if preview:
        comp = bgf.copy()
        for l in layers: draw_layer(comp, l, 1.0, 5.0, W, H)
        comp = comp * (1 - ova) + ovr * ova
        Image.fromarray(np.clip(comp, 0, 255).astype(np.uint8)).save(outp, quality=88); return outp
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", "-r", str(FPS), outp + ".tmp.mp4"], stdin=subprocess.PIPE)
    settled = bgf.copy(); settled_u8 = bgimg.copy(); done_flags = [False] * len(layers)
    z1 = 1.035; fx = W * (0.35 if pi % 2 else 0.65); fy = H * 0.5
    for f in range(nfr):
        t = f / FPS; dirty = False; active = []
        for i, l in enumerate(layers):
            if done_flags[i] or t < l.t0: continue
            k = (t - l.t0) / l.dur
            if k >= 1 and not l.persist:
                if l.dyn is not None: l._rgb, l._a = arr(l.dyn(1.0, t)); l.dyn = None; l.anim = "none"
                draw_layer(settled, l, 1.0, t, W, H); done_flags[i] = True; dirty = True
            else: active.append((l, min(k, 1.0)))
        if dirty: settled_u8 = np.clip(settled, 0, 255).astype(np.uint8)
        if active:
            comp = settled.copy()
            for l, k in active: draw_layer(comp, l, k, t, W, H)
            img = np.clip(comp, 0, 255).astype(np.uint8)
        else: img = settled_u8
        fo = min(1.0, (nfr - 1 - f) / (0.25 * FPS))
        if fo < 1.0: img = cv2.addWeighted(bgimg, 1 - fo, img, fo, 0)
        z = 1 + (z1 - 1) * (f / max(1, nfr - 1))
        M = np.float32([[z, 0, fx * (1 - z)], [0, z, fy * (1 - z)]])
        out = cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        for r0, r1, a, rgb in bands: out[r0:r1] = (out[r0:r1] * (1 - a) + rgb * a).astype(np.uint8)
        out[H - 8:H] = (30, 34, 42); out[H - 8:H, :int(W * (done + f) / total)] = AMBER
        ff.stdin.write(out.tobytes())
    ff.stdin.close(); ff.wait()
    if ff.returncode: raise SystemExit("ffmpeg failed panel %d" % pi)
    os.replace(outp + ".tmp.mp4", outp)
    print("panel", pi, "ok", flush=True)
    return outp

# ---------- backsound ----------
def music(dur, out, seed=0):
    SR = 44100; rng = np.random.default_rng(seed); n = int(dur * SR); t = np.arange(n) / SR
    def note(m): return 440.0 * 2 ** ((m - 69) / 12)
    bpm = 104; beat = 60 / bpm; bar = 4 * beat; cl = 2 * bar
    prog = [(57, [57, 60, 64]), (53, [53, 57, 60]), (48, [48, 52, 55]), (55, [55, 59, 62])]
    Lc = np.zeros(n); Rc = np.zeros(n)
    for ci in range(int(dur / cl) + 1):
        root, ch = prog[ci % 4]; s0 = int(ci * cl * SR); s1 = min(n, int((ci + 1) * cl * SR) + int(0.6 * SR))
        if s0 >= n: break
        tt = np.arange(s1 - s0) / SR
        env = np.minimum(1, tt / 0.8) * np.minimum(1, np.maximum(0, (s1 - s0) / SR - tt) / 0.6)
        sig = sum(np.sin(2 * np.pi * note(m) * tt) + 0.5 * np.sin(2 * np.pi * note(m) * 1.003 * tt) for m in ch + [root - 12]) * env * 0.05
        Lc[s0:s1] += sig; Rc[s0:s1] += np.roll(sig, 30)
    k = 0; e8 = beat / 2
    while k * e8 < dur:
        root, ch = prog[int(k * e8 / cl) % 4]; m = ch[[0, 1, 2, 1, 2, 0, 1, 2][k % 8]] + 12
        s0 = int(k * e8 * SR); s1 = min(n, s0 + int(0.5 * SR)); tt = np.arange(s1 - s0) / SR
        sig = (np.sin(2 * np.pi * note(m) * tt) + 0.3 * np.sin(4 * np.pi * note(m) * tt)) * np.exp(-tt * 9) * 0.084
        pan = 0.35 if k % 2 else 0.65; Lc[s0:s1] += sig * (1 - pan); Rc[s0:s1] += sig * pan; k += 1
    b = 0
    while b * beat < dur:
        s0 = int(b * beat * SR)
        if b % 2 == 0:
            tt = np.arange(min(int(0.25 * SR), n - s0)) / SR; fq = 50 + 60 * np.exp(-tt * 30)
            sig = np.sin(2 * np.pi * np.cumsum(fq) / SR) * np.exp(-tt * 14) * 0.12; Lc[s0:s0 + len(tt)] += sig; Rc[s0:s0 + len(tt)] += sig
        h0 = int((b + 0.5) * beat * SR); ln = int(0.05 * SR)
        if h0 + ln < n:
            nz = np.diff(np.concatenate([[0], rng.standard_normal(ln)])) * np.exp(-np.arange(ln) / SR * 80) * 0.025
            Lc[h0:h0 + ln] += nz; Rc[h0:h0 + ln] += nz
        b += 1
    fade = np.minimum(1, t / 2.0) * np.minimum(1, (dur - t) / 3.0)
    st = np.stack([Lc * fade, Rc * fade], 1); st /= max(1e-6, np.abs(st).max()) / 0.8
    import wave
    wv = wave.open(out, "wb"); wv.setnchannels(2); wv.setsampwidth(2); wv.setframerate(SR)
    wv.writeframes((st * 32767).astype(np.int16).tobytes()); wv.close()

def run(c): subprocess.run(c, check=True)

def build(spec_path, outdir, preview_idx=None):
    spec = json.load(open(spec_path)); sid = spec["id"]
    outdir = os.path.abspath(outdir)
    work = outdir; os.makedirs(f"{outdir}/panels_{sid}", exist_ok=True)
    tts_all(spec, work)
    ps = spec["panels"]; nfrs = []
    for p in ps:
        mp3, _ = audio_paths(work, sid, p["text"])
        nfrs.append(int(round((LEAD + dur_of(mp3) + TAIL + (2.0 if p.get("outro") else 0)) * FPS)))
    total = sum(nfrs); offs = np.cumsum([0] + nfrs[:-1]).tolist()
    if preview_idx is not None:
        idx = preview_idx or list(range(len(ps)))
        for i in idx: render_panel((spec, work, i, nfrs[i], offs[i], total, f"{outdir}/preview_{sid}_{i:02d}.jpg", True))
        print("previews in", outdir); return
    jobs = [(spec, work, i, nfrs[i], offs[i], total, f"{outdir}/panels_{sid}/p{i:02d}.mp4", False) for i in range(len(ps))]
    jobs = [j for j in jobs if not os.path.exists(j[6])]
    with ProcessPoolExecutor(max_workers=max(1, min(4, os.cpu_count() or 1))) as ex: list(ex.map(render_panel, jobs))
    with open(f"{outdir}/panels_{sid}/list.txt", "w") as fl:
        for i in range(len(ps)): fl.write(f"file '{outdir}/panels_{sid}/p{i:02d}.mp4'\n")
    ad = f"{outdir}/aud_{sid}"; os.makedirs(ad, exist_ok=True)
    with open(f"{ad}/list.txt", "w") as lst:
        for i, p in enumerate(ps):
            mp3, _ = audio_paths(work, sid, p["text"]); o = f"{ad}/n{i:02d}.wav"
            run(["ffmpeg", "-y", "-loglevel", "error", "-i", mp3, "-af",
                 f"aresample=48000,aformat=channel_layouts=stereo,adelay={int(LEAD * 1000)}:all=1,apad,atrim=0:{nfrs[i] / FPS:.4f}", "-ar", "48000", o])
            lst.write(f"file '{o}'\n")
    run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", f"{ad}/list.txt", "-c", "copy", f"{ad}/narr.wav"])
    music(total / FPS, f"{ad}/music.wav", seed=abs(hash(sid)) % 1000)
    fc = ("[0:a]highpass=f=70,lowpass=f=15000,acompressor=threshold=-20dB:ratio=3:attack=10:release=150:makeup=2,asplit=2[n][sc];"
          "[1:a]aresample=48000,volume=-17dB[m];[m][sc]sidechaincompress=threshold=0.02:ratio=10:attack=30:release=500[md];"
          "[n][md]amix=inputs=2:duration=first:normalize=0[out]")
    run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{ad}/narr.wav", "-i", f"{ad}/music.wav", "-filter_complex", fc, "-map", "[out]", "-ar", "48000", f"{ad}/pre.wav"])
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", f"{ad}/pre.wav", "-af", "loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    j = json.loads(r[r.rindex("{"):r.rindex("}") + 1])
    af = (f"loudnorm=I=-16:TP=-1.5:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:"
          f"measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true")
    run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{ad}/pre.wav", "-af", af, "-ar", "48000", "-c:a", "aac", "-b:a", "192k", f"{ad}/final.m4a"])
    run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", f"{outdir}/panels_{sid}/list.txt", "-c", "copy", f"{ad}/v.mp4"])
    out = f"{outdir}/{sid}.mp4"
    run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{ad}/v.mp4", "-i", f"{ad}/final.m4a", "-map", "0:v", "-map", "1:a", "-c", "copy",
         "-shortest", "-movflags", "+faststart", out + ".tmp.mp4"])
    os.replace(out + ".tmp.mp4", out)
    print("DONE", out, f"{total / FPS:.1f}s", flush=True)

if __name__ == "__main__":
    mode, sp, od = sys.argv[1], sys.argv[2], sys.argv[3]
    if mode == "build": build(sp, od)
    elif mode == "preview": build(sp, od, preview_idx=[int(x) for x in sys.argv[4].split(",")] if len(sys.argv) > 4 else [])
