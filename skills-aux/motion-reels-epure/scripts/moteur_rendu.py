#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Moteur de rendu headless du lecteur motion-studio.html — 100 % code, sans IA.

Port fidèle (PIL) du canvas du lecteur : mêmes constantes, mêmes timings
(SC.compose, SC.cta, enter, surligneur, pulse, fondu de sortie, logo), mêmes
VIS (icon, grid, crowd, counter, bars, curve, slider, card, list, pills,
compare), mêmes ICONS et mêmes formes « shapes » de la bibliothèque.

Usage :
  from moteur_rendu import rendre_frames
  rendre_frames(cfg_dict, dossier_frames)   # PNG 1080x1920, 30 fps
"""
import math
import re
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H, FPS = 1080, 1920, 30
BG = "#FEFEFE"
FONTS = Path(__file__).resolve().parent.parent / "fonts"
SIZES = {"S": [53, 600], "M": [76, 700], "L": [101, 800], "XL": [131, 800]}


def _hex(c):
    n = int(c[1:], 16)
    return (n >> 16) & 255, (n >> 8) & 255, n & 255


def mix(c, k):
    r, g, b = _hex(c)
    return (round(254 + (r - 254) * k), round(254 + (g - 254) * k), round(254 + (b - 254) * k))


def clamp(v):
    return 0.0 if v < 0 else 1.0 if v > 1 else v


def outC(p):
    return 1 - (1 - clamp(p)) ** 3


def backC(p, c=1.4):
    p = clamp(p) - 1
    return 1 + (c + 1) * p ** 3 + c * p ** 2


def _marker(cv, x0, x1, cy, size, p, phase, ls):
    """Marqueur fluo « dessiné à la main » : bords ondulés, légère inclinaison,
    bout de feutre arrondi qui suit le balayage, étincelle à la fin."""
    hh = size * 0.30
    wob = size * 0.05
    slope = -0.022 + 0.044 * ((phase * 13.7) % 1)
    n = 16
    xe = x0 + (x1 - x0) * p
    top, bot = [], []
    for i in range(n + 1):
        u = i / n
        x = x0 + (x1 - x0) * u
        if x > xe:
            x = xe
        wt_ = math.sin(u * 5.3 + phase) * wob + math.sin(u * 11.7 + phase * 2.1) * wob * 0.35
        wb_ = math.sin(u * 4.7 + phase + 2.2) * wob + math.sin(u * 10.1 + phase * 1.4) * wob * 0.3
        ym = cy + slope * (x - x0)
        top.append((x, ym - hh + wt_))
        bot.append((x, ym + hh + wb_))
    d = "M " + " L ".join(f"{px:.1f} {py:.1f}" for px, py in top)
    if p < 1:
        d += (f" C {xe + size * 0.10:.1f} {top[-1][1]:.1f}"
              f" {xe + size * 0.10:.1f} {bot[-1][1]:.1f} {xe:.1f} {bot[-1][1]:.1f}")
    else:
        d += f" L {bot[-1][0]:.1f} {bot[-1][1]:.1f}"
    for px, py in reversed(bot):
        d += f" L {px:.1f} {py:.1f}"
    d += " Z"
    cv.path(d, fill="accent")
    if p < 1:
        ym = cy + slope * (xe - x0)
        cv.circle(xe - size * 0.02, ym + hh * 0.1, size * 0.085, "accent")
    elif ls > 0.55:
        a_sp = clamp(min(1.0, (ls - 0.55) / 0.22)) * (1 - clamp((ls - 1.6) / 0.5))
        if a_sp > 0.01:
            sx, sy = x1 + size * 0.10, cy - hh - size * 0.10
            r1, r2 = size * 0.10, size * 0.22
            cv.save()
            cv.stack[-1] = (cv.st[0] * a_sp, *cv.st[1:])
            for k in range(4):
                ang = 0.785 + k * 1.571
                dx, dy = math.cos(ang), math.sin(ang)
                cv.line(sx + dx * r1, sy + dy * r1, sx + dx * r2, sy + dy * r2,
                        "dark", max(2, round(size * 0.035)))
            cv.circle(sx, sy, size * 0.03, "accent", 0)
            cv.restore()


def fmt(n):
    return f"{round(n):,}".replace(",", " ")


class Canvas:

    def __init__(self, dark, acc):
        self.img = Image.new("RGBA", (W, H), (*_hex(BG), 255))
        self._target = self.img
        self.dark = dark
        self.acc = acc
        self.pale = mix(acc, 0.38)
        self.pale2 = mix(acc, 0.2)
        self.stack = [(1.0, 0.0, 0.0, 1.0, 1.0)]
        self._fonts = {}
        self._shadows = {}

    # --- état ------------------------------------------------------------
    def save(self):
        self.stack.append(self.stack[-1])

    def restore(self):
        self.stack.pop()

    @property
    def st(self):
        return self.stack[-1]

    def translate(self, dx, dy):
        a, x, y, sx, sy = self.st
        self.stack[-1] = (a, x + dx * sx, y + dy * sy, sx, sy)

    def scale(self, kx, ky=None):
        ky = kx if ky is None else ky
        a, x, y, sx, sy = self.st
        self.stack[-1] = (a, x, y, sx * kx, sy * ky)

    def _pt(self, x, y):
        a, tx, ty, sx, sy = self.st
        return (tx + x * sx, ty + y * sy)

    # --- polices ----------------------------------------------------------
    def _font(self, size, weight):
        size = max(6, round(size))
        key = (size, weight)
        if key not in self._fonts:
            path = FONTS / f"Inter-{weight}.otf"
            self._fonts[key] = ImageFont.truetype(str(path), size)
        return self._fonts[key]

    def textlength(self, s, size, weight):
        probe = Image.new("RGBA", (8, 8))
        d = ImageDraw.Draw(probe)
        return d.textlength(s, font=self._font(size, weight))

    # --- alpha / couches ----------------------------------------------------
    def _draw(self, bbox, fn):
        a = self.st[0]
        if bbox:
            x0, y0 = max(0, int(bbox[0]) - 4), max(0, int(bbox[1]) - 4)
            x1, y1 = min(W, int(bbox[2]) + 4), min(H, int(bbox[3]) + 4)
            if x1 <= x0 or y1 <= y0:
                return
            layer = Image.new("RGBA", (x1 - x0, y1 - y0), (0, 0, 0, 0))
            prev = self.stack[-1]
            self.stack[-1] = (1.0, self.st[1] - x0, self.st[2] - y0, self.st[3], self.st[4])
            self._target = layer
            fn()
            self._target = self.img
            self.stack[-1] = prev
            if a < 0.999:
                layer.putalpha(layer.getchannel("A").point(lambda v: int(v * a)))
            self.img.alpha_composite(layer, (x0, y0))
        else:
            layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            prev = self.stack[-1]
            self.stack[-1] = (1.0, self.st[1], self.st[2], self.st[3], self.st[4])
            self._target = layer
            fn()
            self._target = self.img
            self.stack[-1] = prev
            if a < 0.999:
                layer.putalpha(layer.getchannel("A").point(lambda v: int(v * a)))
            self.img.alpha_composite(layer)

    def _fill_rgba(self, fill):
        if fill in (None, "none", ""):
            return None
        m = {"dark": self.dark, "accent": self.acc, "pale": self.pale,
             "pale2": self.pale2, "white": "#FFFFFF", "bg": BG}
        c = m.get(fill, fill)
        return (*_hex(c), 255) if isinstance(c, str) else (*c, 255)

    def _shadow_stamp(self, w, h, r):
        key = (round(w / 20), round(h / 20), round(r / 8))
        if key not in self._shadows:
            pad = 60
            s = Image.new("RGBA", (int(w) + pad * 2, int(h) + pad * 2), (0, 0, 0, 0))
            d = ImageDraw.Draw(s)
            d.rounded_rectangle([pad, pad, pad + w, pad + h], max(0, r), fill=(11, 18, 31, 90))
            s = s.filter(ImageFilter.GaussianBlur(17))
            self._shadows[key] = (s, pad)
        return self._shadows[key]

    # --- opérations (fn recalcule tout depuis self.st) ----------------------
    def box(self, x, y, w, h, r, fill, stroke=None, lw=3, sh=False):
        p0, p1 = self._pt(x, y), self._pt(x + w, y + h)
        bbox = (min(p0[0], p1[0]), min(p0[1], p1[1]), max(p0[0], p1[0]), max(p0[1], p1[1]))

        def fn():
            d = ImageDraw.Draw(self._target)
            q0, q1 = self._pt(x, y), self._pt(x + w, y + h)
            sx = abs(self.st[3])
            bb = (min(q0[0], q1[0]), min(q0[1], q1[1]), max(q0[0], q1[0]), max(q0[1], q1[1]))
            if sh:
                s, pad = self._shadow_stamp(w * sx, h * abs(self.st[4]), r * sx)
                self._target.alpha_composite(s, (int(bb[0]) - pad + 16, int(bb[1]) - pad + 16))
            fr = self._fill_rgba(fill)
            if fr:
                d.rounded_rectangle(bb, r * sx, fill=fr)
            if stroke:
                d.rounded_rectangle(bb, r * sx, outline=self._fill_rgba(stroke),
                                    width=max(1, round(lw * sx)))
        self._draw(bbox, fn)

    def fill_rect(self, x, y, w, h, fill, lw=0, stroke=None):
        self.box(x, y, w, h, 0, fill, stroke, lw)

    def circ(self, x, y, r):
        p = self._pt(x, y)
        r = r * abs(self.st[3])
        return (p[0] - r, p[1] - r, p[0] + r, p[1] + r)

    def circle(self, x, y, r, fill=None, lw=0, stroke=None):
        bbox = self.circ(x, y, r)

        def fn():
            d = ImageDraw.Draw(self._target)
            bb = self.circ(x, y, r)
            fr = self._fill_rgba(fill)
            if fr:
                d.ellipse(bb, fill=fr)
            if lw > 0:
                d.ellipse(bb, outline=self._fill_rgba(stroke or "dark"),
                          width=max(1, round(lw * abs(self.st[3]))))
        self._draw(bbox, fn)

    def ellipse_half(self, x, y, rx, ry, fill=None, lw=0, stroke=None):
        """ellipse(x,y,rx,ry,0,PI,2PI) canvas — moitié supérieure (y vers le bas)."""
        p = self._pt(x, y)
        rx, ry = rx * abs(self.st[3]), ry * abs(self.st[4])
        bbox = (p[0] - rx, p[1] - ry, p[0] + rx, p[1] + ry)

        def fn():
            d = ImageDraw.Draw(self._target)
            c = self._pt(x, y)
            sx, sy = abs(self.st[3]), abs(self.st[4])
            bb = (c[0] - rx * sx, c[1] - ry * sy, c[0] + rx * sx, c[1] + ry * sy)
            fr = self._fill_rgba(fill)
            if fr:
                d.pieslice(bb, 180, 360, fill=fr)
            if lw > 0:
                d.arc(bb, 180, 360, fill=self._fill_rgba(stroke or "dark"),
                      width=max(1, round(lw * abs(sx))))
        self._draw(bbox, fn)

    def ellipse(self, x, y, rx, ry, fill=None):
        p = self._pt(x, y)
        rx, ry = rx * abs(self.st[3]), ry * abs(self.st[4])
        bbox = (p[0] - rx, p[1] - ry, p[0] + rx, p[1] + ry)

        def fn():
            d = ImageDraw.Draw(self._target)
            c = self._pt(x, y)
            sx, sy = abs(self.st[3]), abs(self.st[4])
            bb = (c[0] - rx * sx, c[1] - ry * sy, c[0] + rx * sx, c[1] + ry * sy)
            d.ellipse(bb, fill=self._fill_rgba(fill))
        self._draw(bbox, fn)

    def path(self, d, fill=None, lw=0, stroke=None):
        subs = parse_path(d)
        allpts = [p for sub in subs for p in sub]
        if not allpts:
            return
        tp = [self._pt(x, y) for x, y in allpts]
        xs = [p[0] for p in tp]
        ys = [p[1] for p in tp]
        bbox = (min(xs), min(ys), max(xs), max(ys))

        def fn():
            d2 = ImageDraw.Draw(self._target)
            lw_s = lw * abs(self.st[3])
            fr = self._fill_rgba(fill)
            if fr:
                for sub in subs:
                    sp = [self._pt(x, y) for x, y in sub]
                    if len(sp) >= 3:
                        d2.polygon(sp, fill=fr)
                    elif len(sp) == 2:
                        d2.line(sp, fill=fr, width=max(1, round(lw_s)))
            if lw > 0:
                for sub in subs:
                    sp = [self._pt(x, y) for x, y in sub]
                    if len(sp) >= 2:
                        d2.line(sp, fill=self._fill_rgba(stroke or "dark"),
                                width=max(1, round(lw_s)), joint="curve")
                        for pt in (sp[0], sp[-1]):
                            r = lw_s / 2
                            d2.ellipse([pt[0] - r, pt[1] - r, pt[0] + r, pt[1] + r],
                                       fill=self._fill_rgba(stroke or "dark"))
        self._draw(bbox, fn)

    def line(self, x0, y0, x1, y1, fill=None, lw=3):
        p0, p1 = self._pt(x0, y0), self._pt(x1, y1)
        bbox = (min(p0[0], p1[0]), min(p0[1], p1[1]), max(p0[0], p1[0]), max(p0[1], p1[1]))

        def fn():
            d = ImageDraw.Draw(self._target)
            q0, q1 = self._pt(x0, y0), self._pt(x1, y1)
            d.line([q0, q1], fill=self._fill_rgba(fill),
                   width=max(1, round(lw * abs(self.st[3]))))
        self._draw(bbox, fn)

    def text(self, s, x, y_baseline, size, weight, fill=None, anchor="ls"):
        if not s:
            return
        p = self._pt(x, y_baseline)
        size = size * abs(self.st[3])
        f = self._font(size, weight)
        try:
            gb = f.getbbox(s)
            tw = f.getlength(s)
        except Exception:
            return
        fr = self._fill_rgba(fill or "dark")
        bb = (p[0], p[1] - gb[3] - 6, p[0] + tw, p[1] + gb[1] + 6)

        def fn():
            ImageDraw.Draw(self._target).text(self._pt(x, y_baseline), s, font=f,
                                              fill=fr, anchor=anchor)
        self._draw(bb, fn)


_TOK = re.compile(r"([MLCZHVmlczhv])|(-?\d*\.?\d+(?:e-?\d+)?)", re.I)


def parse_path(d):
    """Chemin SVG (M L C Z H V, absolu et relatif) -> sous-chemins de points."""
    subs, cur, cx, cy, sx, sy = [], [], 0.0, 0.0, 0.0, 0.0
    toks = _TOK.findall(d)
    i = 0
    cmd = None

    def nums():
        nonlocal i
        out = []
        while i < len(toks) and toks[i][0] == "" and toks[i][1] != "":
            out.append(float(toks[i][1]))
            i += 1
        return out

    while i < len(toks):
        if toks[i][0] != "":
            cmd = toks[i][0]
            i += 1
            if cmd in "Zz":
                if cur:
                    subs.append(cur)
                cur, cx, cy = [], sx, sy
                continue
        args = nums()
        rel = cmd.islower()
        C = cmd.upper() if cmd else "M"
        if C == "M":
            for j in range(0, len(args), 2):
                x, y = args[j], args[j + 1]
                if rel:
                    x, y = cx + x, cy + y
                if j == 0:
                    if cur:
                        subs.append(cur)
                    cur = []
                    sx, sy = x, y
                else:
                    cur.append((x, y))
                cx, cy = x, y
        elif C == "L":
            for j in range(0, len(args), 2):
                x, y = args[j], args[j + 1]
                if rel:
                    x, y = cx + x, cy + y
                cur.append((x, y))
                cx, cy = x, y
        elif C == "H":
            for x in args:
                if rel:
                    x = cx + x
                cur.append((x, cy))
                cx = x
        elif C == "V":
            for y in args:
                if rel:
                    y = cy + y
                cur.append((cx, y))
                cy = y
        elif C == "C":
            for j in range(0, len(args), 6):
                x1, y1, x2, y2, x3, y3 = args[j:j + 6]
                if rel:
                    x1, y1, x2, y2 = cx + x1, cy + y1, cx + x2, cy + y2
                    x3, y3 = cx + x3, cy + y3
                for k in range(1, 21):
                    t = k / 20
                    mt = 1 - t
                    px = mt**3 * cx + 3 * mt**2 * t * x1 + 3 * mt * t**2 * x2 + t**3 * x3
                    py = mt**3 * cy + 3 * mt**2 * t * y1 + 3 * mt * t**2 * y2 + t**3 * y3
                    cur.append((px, py))
                cx, cy = x3, y3
    if cur:
        subs.append(cur)
    return subs


ICONS = {
    "target": [["circle", 0, 0, 200, "pale2", 0], ["circle", 0, 0, 170, "white", 18], ["circle", 0, 0, 110, "accent", 14], ["circle", 0, 0, 48, "dark", 0], ["path", "M0 0 L150 -150 M105 -150 L150 -150 L150 -105", "none", 18]],
    "bulb": [["path", "M-70 60 C-170 -20 -130 -180 0 -180 C130 -180 170 -20 70 60 L60 100 L-60 100 Z", "accent", 16], ["path", "M-40 -60 L0 0 L40 -60", "none", 14], ["path", "M-58 100 L58 100", "none", 12], ["rect", -60, 100, 120, 70, 22, "dark", 0], ["path", "M0 -232 L0 -204 M158 -160 L134 -144 M-158 -160 L-134 -144 M188 -55 L160 -55 M-188 -55 L-160 -55 M120 -225 L106 -206 M-120 -225 L-106 -206", "none", 14]],
    "rocket": [["circle", -150, -125, 8, "accent", 0], ["circle", 152, -152, 8, "accent", 0], ["circle", 175, -55, 6, "accent", 0], ["path", "M0 -190 C90 -120 90 20 55 100 L-55 100 C-90 20 -90 -120 0 -190 Z", "white", 16], ["circle", 0, -60, 52, "white", 12], ["circle", 0, -60, 36, "accent", 14], ["path", "M-62 20 L-130 130 L-55 100 Z M62 20 L130 130 L55 100 Z", "dark", 14], ["path", "M-30 125 L0 190 L30 125 Z", "accent", 12], ["path", "M-16 138 L0 172 L16 138 Z", "white", 0]],
    "clock": [["circle", 0, 0, 175, "white", 22], ["circle", 0, 0, 128, "pale", 0], ["path", "M0 -150 L0 -128 M0 150 L0 128 M-150 0 L-128 0 M150 0 L128 0", "none", 14], ["path", "M0 -95 L0 0 L70 45", "none", 22], ["circle", 0, 0, 18, "accent", 10]],
    "calendar": [["rect", -170, -140, 340, 310, 36, "white", 16], ["path", "M-170 -50 L170 -50", "none", 16], ["rect", -105, -185, 34, 90, 17, "dark", 0], ["rect", 71, -185, 34, 90, 17, "dark", 0], ["rect", -120, -5, 70, 60, 12, "pale", 0], ["rect", -35, -5, 70, 60, 12, "pale", 0], ["rect", 50, -5, 70, 60, 12, "accent", 8], ["path", "M60 22 L76 40 L108 0", "none", 10], ["rect", -120, 75, 70, 60, 12, "pale", 0], ["rect", -35, 75, 70, 60, 12, "pale", 0]],
    "check": [["circle", 0, 0, 170, "accent", 18], ["circle", 0, 0, 205, "pale2", 0], ["path", "M-80 5 L-22 62 L88 -58", "none", 30], ["path", "M-165 -105 L-188 -128 M165 -105 L188 -128 M0 -195 L0 -222", "none", 12]],
    "cross": [["circle", 0, 0, 205, "pale2", 0], ["circle", 0, 0, 170, "white", 18], ["circle", 0, 0, 128, "pale", 0], ["path", "M-58 -58 L58 58 M58 -58 L-58 58", "none", 30], ["path", "M-165 -105 L-188 -128 M165 -105 L188 -128 M-165 105 L-188 128 M165 105 L188 128", "none", 12]],
    "heart": [["path", "M0 160 C-110 80 -180 10 -180 -60 C-180 -170 -40 -190 0 -90 C40 -190 180 -170 180 -60 C180 10 110 80 0 160 Z", "accent", 18], ["path", "M-98 -98 C-132 -62 -126 -18 -100 14", "white", 14], ["path", "M-95 -8 L-45 -8 L-22 -58 L8 32 L28 -8 L78 -8", "none", 12]],
    "chat": [["rect", -135, -200, 300, 140, 44, "pale", 0], ["path", "M35 -62 L68 -105 L92 -62", "pale", 0], ["rect", -180, -150, 360, 250, 60, "white", 18], ["path", "M-90 98 L-110 175 L-10 98", "white", 18], ["circle", -80, -25, 24, "dark", 0], ["circle", 0, -25, 24, "accent", 8], ["circle", 80, -25, 24, "dark", 0]],
    "bell": [["path", "M-130 80 C-90 40 -120 -150 0 -150 C120 -150 90 40 130 80 Z", "accent", 18], ["rect", -155, 80, 310, 36, 18, "dark", 0], ["circle", 0, 150, 34, "dark", 0], ["circle", 0, -172, 22, "dark", 0]],
    "money": [["rect", -185, -105, 370, 210, 26, "accent", 16], ["circle", 0, 0, 62, "white", 14], ["path", "M18 -26 C-30 -45 -40 0 0 0 C40 0 30 45 -18 26 M0 -45 L0 45", "none", 10], ["circle", -130, 0, 16, "dark", 0], ["circle", 130, 0, 16, "dark", 0]],
    "lock": [["path", "M-80 -20 L-80 -90 C-80 -200 80 -200 80 -90 L80 -20", "none", 30], ["rect", -130, -30, 260, 200, 36, "dark", 0], ["circle", 0, 55, 30, "accent", 0], ["rect", -11, 60, 22, 55, 10, "accent", 0]],
    "star": [["path", "M150 -140 L172 -162 M172 -140 L150 -162 M-150 -140 L-172 -162 M-172 -140 L-150 -162", "none", 12], ["path", "M0 -180 L52 -62 L180 -50 L84 36 L112 162 L0 96 L-112 162 L-84 36 L-180 -50 L-52 -62 Z", "accent", 18], ["path", "M0 -110 L31 -40 L105 -34 L49 15 L65 88 L0 50 L-65 88 L-49 15 L-105 -34 L-31 -40 Z", "white", 0]],
    "book": [["path", "M0 -110 C-60 -160 -140 -155 -180 -135 L-180 130 C-120 105 -50 115 0 155 C50 115 120 105 180 130 L180 -135 C140 -155 60 -160 0 -110 Z", "white", 18], ["rect", 58, -148, 44, 92, 8, "accent", 0], ["path", "M0 -110 L0 150", "none", 16], ["path", "M-135 -75 L-50 -60 M-135 -15 L-50 0 M50 -60 L135 -75 M50 0 L135 -15", "none", 12]],
    "search": [["rect", -168, -140, 250, 320, 30, "pale", 0], ["path", "M-126 -60 L4 -60 M-126 -2 L4 -2 M-126 56 L-46 56", "none", 12], ["circle", -2, -28, 125, "white", 24], ["circle", -2, -28, 66, "accent", 0], ["path", "M90 62 L172 144", "none", 40]],
    "video": [["rect", -185, -125, 370, 250, 46, "dark", 0], ["rect", -140, -88, 280, 176, 20, "white", 0], ["circle", 0, 0, 60, "accent", 0], ["path", "M-16 -30 L36 0 L-16 30 Z", "dark", 0], ["circle", -162, -92, 10, "accent", 0], ["circle", -162, -46, 10, "accent", 0], ["circle", -162, 0, 10, "accent", 0], ["circle", -162, 46, 10, "accent", 0], ["circle", 162, 92, 10, "accent", 0], ["circle", 162, 46, 10, "accent", 0], ["circle", 162, 0, 10, "accent", 0], ["circle", 162, -46, 10, "accent", 0]],
    "shield": [["path", "M0 -185 L155 -125 C155 40 100 135 0 185 C-100 135 -155 40 -155 -125 Z", "accent", 18], ["path", "M-65 -5 L-15 45 L75 -45", "none", 26]],
    "bolt": [["path", "M40 -190 L-110 30 L-5 30 L-40 190 L110 -40 L5 -40 Z", "accent", 18]],
    "mail": [["rect", -185, -125, 370, 250, 30, "white", 18], ["path", "M-170 -105 L0 30 L170 -105", "none", 18], ["circle", 150, -115, 42, "accent", 12]],
    "magnet": [["path", "M-140 -150 L-140 20 C-140 210 140 210 140 20 L140 -150 L60 -150 L60 20 C60 100 -60 100 -60 20 L-60 -150 Z", "dark", 12], ["rect", -140, -175, 80, 60, 8, "accent", 12], ["rect", 60, -175, 80, 60, 8, "accent", 12], ["path", "M178 -70 C235 0 235 80 178 150", "none", 12], ["path", "M-178 -70 C-235 0 -235 80 -178 150", "none", 12]],
    "trophy": [["path", "M-95 -140 C-190 -140 -170 -10 -80 -10 M95 -140 C190 -140 170 -10 80 -10", "none", 20], ["path", "M-100 -170 L100 -170 L90 -20 C70 70 -70 70 -90 -20 Z", "accent", 18], ["path", "M0 -140 L13 -112 L44 -108 L21 -87 L26 -57 L0 -71 L-26 -57 L-21 -87 L-44 -108 L-13 -112 Z", "white", 0], ["rect", -18, 55, 36, 70, 6, "dark", 0], ["rect", -90, 125, 180, 50, 16, "dark", 0], ["rect", -72, 138, 144, 11, 5, "accent", 0], ["path", "M150 -170 L172 -192 M172 -170 L150 -192 M-150 -170 L-172 -192 M-172 -170 L-150 -192", "none", 12]],
}


def shapes(cv, lst, pale=False):
    for s in lst:
        if s[0] == "circle":
            fill, lw = s[4], s[5]
            if pale:
                if fill and fill not in ("none", "white"):
                    cv.circle(s[1], s[2], s[3], fill="pale2")
                continue
            cv.circle(s[1], s[2], s[3], fill=fill, lw=lw or 0,
                      stroke="dark" if lw else None)
        elif s[0] == "rect":
            fill, lw = s[6], s[7]
            if pale:
                if fill and fill not in ("none", "white"):
                    cv.box(s[1], s[2], s[3], s[4], s[5], "pale2")
                continue
            cv.box(s[1], s[2], s[3], s[4], s[5], fill,
                   "dark" if lw else None, lw or 3)
        elif s[0] == "path":
            fill, lw = s[2], s[3]
            if pale:
                if fill and fill not in ("none", "white"):
                    cv.path(s[1], fill="pale2")
                continue
            cv.path(s[1], fill=fill, lw=lw or 0, stroke="dark" if lw else None)


def icon(cv, name, custom=None):
    if custom:
        shapes(cv, custom)
        return
    if name == "eye":
        eye(cv, 0, 0, 0.78)
        return
    if name == "person":
        suit(cv, 0, 160, 1.3)
        return
    if name == "face":
        cv.circle(0, -100, 88, "accent", 10)
        cv.ellipse_half(0, 180, 170, 185, "accent", 10)
        cv.ellipse(-26, -112, 11, 14, "dark")
        cv.ellipse(26, -112, 11, 14, "dark")
        cv.circle(0, -98, 32, None, 7)
        return
    shapes(cv, ICONS.get(name, ICONS["star"]))


def eye(cv, cx, cy, s):
    cv.save()
    cv.translate(cx, cy)
    cv.scale(s)
    cv.path("M-246 0 C-120 -183 120 -183 246 0 C120 183 -120 183 -246 0 Z", None, 22)
    cv.circle(0, 0, 97, "accent", 14)
    cv.circle(0, 0, 52, "dark")
    cv.circle(20, -26, 18, "white")
    cv.restore()


def suit(cv, cx, bottom, s, col="dark", tie="accent"):
    cv.save()
    cv.translate(cx, bottom)
    cv.scale(s)
    cv.circle(0, -213, 51, col)
    cv.ellipse_half(0, 0, 120, 150, col)
    cv.path("M-30 -120 L0 -126 L30 -120 L0 -88 Z", "white")
    cv.path("M-9 -106 L9 -106 L18 -84 L0 -6 L-18 -84 Z", tie)
    cv.restore()


def rings(cv, l, cx, cy, r0, step, n, period):
    f = (l / period) % 1
    for k in range(n):
        r = r0 + (k + f) * step
        u = (r - r0) / (n * step)
        cv.save()
        cv.stack[-1] = (cv.st[0] * 0.7 * (1 - u) * (clamp(f * 3) if k == 0 else 1),
                        *cv.st[1:])
        cv.circle(cx, cy, r, None, 4, "accent")
        cv.restore()


def curve(cv, x0, y0, x1, y1, u, fillA):
    if u <= 0:
        return
    L = lambda v: 1 / (1 + math.exp(-10 * (v - 0.62)))
    n = lambda v: (L(v) - L(0)) / (L(1) - L(0))
    pts = [(x0 + (x1 - x0) * u * i / 80, y0 + (y1 - y0) * n(u * i / 80)) for i in range(81)]
    e = pts[-1]
    if fillA:
        cv.save()
        cv.stack[-1] = (cv.st[0] * fillA, *cv.st[1:])
        dpath = "M" + " L".join(f"{x} {y}" for x, y in pts) + f" L{e[0]} {y0} L{x0} {y0} Z"
        cv.path(dpath, "pale")
        cv.restore()
    cv.path("M" + " L".join(f"{x} {y}" for x, y in pts), None, 6)
    cv.circle(e[0], e[1], 11, "accent", 3)


def enter(cv, l, at, fn, rise=24, dur=0.3, ease=None):
    p = (l - at) / dur
    if p <= 0:
        return
    cv.save()
    cv.stack[-1] = (cv.st[0] * clamp(p), *cv.st[1:])
    if ease is None:
        f = outC(p)
    else:
        c = ease[1] if isinstance(ease, tuple) else 1.4
        f = backC(p, c)
    cv.translate(0, rise * (1 - f))
    fn()
    cv.restore()


def line_txt(cv, l, s, cy, size, at, x=540, w=700, hl=False, color=None,
             max=980, rise=24, weight=None, ease=None):
    if not s:
        return

    def fn():
        wt = weight or w
        tw = cv.textlength(s, size, wt)
        size2 = size * max / tw if tw > max else size
        left = x - cv.textlength(s, size2, wt) / 2
        part = None
        if hl:
            part = str(hl) if hl is not True else s
            i = s.find(part)
            if i >= 0:
                a = left + cv.textlength(s[:i], size2, wt)
                pw = cv.textlength(part, size2, wt)
                pad = size2 * 0.18
                p = outC((l - at - 0.15) / 0.4)
                if p > 0:
                    phase = (sum(ord(c) for c in part) % 97) / 97 * 6.283
                    _marker(cv, a - pad, a + pw + pad, cy, size2, p, phase,
                            l - at - 0.15)
        cv.text(s, left, cy + size2 * 0.364, size2, wt, color)
        if part:
            i = s.find(part)
            if i >= 0:
                a = left + cv.textlength(s[:i], size2, wt)
                pw = cv.textlength(part, size2, wt)
                g = 1 + 0.05 * backC((l - at - 0.45) / 0.35, 2.2)
                if g > 1.001:
                    cx, cyw = a + pw / 2, cy
                    cv.save()
                    cv.translate(cx, cyw)
                    cv.scale(g)
                    cv.translate(-cx, -cyw)
                    cv.text(part, a, cy + size2 * 0.364, size2,
                            800 if wt < 800 else wt, color)
                    cv.restore()
    enter(cv, l, at, fn, rise, ease=ease)


def spaced(cv, s, x0, x1, cy, size):
    ws = [cv.textlength(c, size, 800) for c in s]
    total = sum(ws)
    sp = (x1 - x0 - total) / (len(s) - 1) if len(s) > 1 else 0
    x = x0
    for c, wc in zip(s, ws):
        cv.text(c, x, cy + size * 0.364, size, 800, "dark")
        x += wc + sp


def logo(cv, brand):
    w1 = brand.get("word1", "CORTEX")
    w2 = brand.get("word2", "BUSINESS")
    n = [(74, 193), (126, 183), (136, 235), (84, 244)]
    for a, c in [(0, 3), (3, 1), (1, 2), (2, 0)]:
        cv.line(n[a][0], n[a][1], n[c][0], n[c][1], "dark", 4)
    for p in n:
        cv.circle(p[0], p[1], 5.5, "dark")
    cv.circle(102, 219, 9.5, "accent", 3)
    end = 159 + len(w1) * 27
    spaced(cv, w1, 159, end, 214, 32)
    px, pw = end + 16, len(w2) * 26 + 19
    cv.box(px, 189, pw, 52, 12, "accent")
    spaced(cv, w2, px + 19, px + pw - 15, 214, 32)


# ---------------------------------------------------------------------------
# VIS (visuels compose) — coordonnées autour de (0,0), +-440 x +-340
# ---------------------------------------------------------------------------
_FORMES_CACHE = None


def _forme(nom):
    """Recette d'icône depuis la bibliothèque de représentations (clé « formes »)."""
    global _FORMES_CACHE
    if _FORMES_CACHE is None:
        import json
        p = Path(__file__).resolve().parent.parent / "bibliotheque-representations.json"
        _FORMES_CACHE = json.loads(p.read_text())["formes"]
    return _FORMES_CACHE.get(nom)


def vis_icon(cv, l, v):
    def fn():
        cv.circle(0, 0, 238, "pale2")
        cv.scale(v.get("scale", 1.45))
        custom = v.get("shapes")
        if custom is None and v.get("formes"):
            custom = _forme(v["formes"])
        icon(cv, v.get("name"), custom)
    enter(cv, l, v.get("at", 0), fn, rise=34, dur=0.5, ease=("back", 2.1))


def vis_grid(cv, l, v):
    mode = v.get("mode", "table")
    h = v.get("highlight", 4)
    if mode == "serp":
        def barre():
            cv.box(-330, -300, 660, 110, 55, "white", "dark", 3, True)
            cv.save()
            cv.translate(-262, -245)
            cv.scale(0.32)
            icon(cv, "search")
            cv.restore()
            tw = cv.textlength(v.get("query", ""), 40, 600)
            vu = clamp((l - 0.5) / 1.0)
            cv.text(v.get("query", "")[:max(0, int(len(v.get("query", "")) * vu))],
                    -200, -232, 40, 600, "dark")
            if 0 < vu < 1 or (l % 1.0) < 0.5:
                cv.box(-200 + tw * min(vu, 1.0) + 6, -268, 6, 44, 3, "accent")
        enter(cv, l, 0, barre, rise=30, dur=0.4)
        for i in range(3):
            y = -150 + i * 150
            star = (h // 3) == i
            def fn(i=i, y=y, star=star):
                cv.box(-330, y, 660, 130, 30, "pale" if star else "white",
                       "dark" if star else "#a3a8ae", 4 if star else 3, True)
                cv.circle(-280, y + 65, 26, "accent" if star else "pale", 0)
                cv.box(-236, y + 26, 330, 26, 13, "dark" if star else "#B5BCC3")
                cv.box(-236, y + 66, 220, 18, 9, "accent" if star else "pale")
                cv.box(-236, y + 94, 420, 16, 8, "#d8dce0")
                if star:
                    cv.circle(280, y + 65, 34, "accent", 5)
                    line_txt(cv, l, "1", y + 66, 40, 0.9 + i * 0.15, x=280, rise=0, w=800)
            enter(cv, l, 0.5 + i * 0.28, fn, rise=34, dur=0.35,
                  ease=("back", 1.8) if star else None)
        return
    s = 170
    gap = 26
    hd = 62
    c = min(v.get("cols", 3), 4)
    r = min(v.get("rows", 3), 3)
    gw = c * s + (c - 1) * gap
    gh = r * s + (r - 1) * gap
    x0 = -gw / 2
    y0 = (hd + gap) / 2 - gh / 2

    def entete():
        cv.box(x0, y0 - gap - hd, gw, hd, 18, "dark")
        for k in range(1, c):
            cv.line(x0 + k * (s + gap) - gap / 2, y0 - gap - hd + 14,
                    x0 + k * (s + gap) - gap / 2, y0 - gap - 6, "pale", 3)
    enter(cv, l, 0, entete, rise=20, dur=0.3)
    for i in range(c * r):
        x = x0 + (i % c) * (s + gap)
        y = y0 + (i // c) * (s + gap)

        def fn(i=i, x=x, y=y):
            cv.box(x, y, s, s, 22, "white", "#a3a8ae", 3, True)
            cv.line(x + 16, y + 42, x + s - 16, y + 42, "pale2", 4)
            cv.line(x + 16, y + 76, x + s - 52, y + 76, "pale2", 4)
            p = outC((l - 0.95) / 0.2)
            if i == h and p > 0:
                cv.save()
                cv.stack[-1] = (cv.st[0] * p, *cv.st[1:])
                g = 0.86 + 0.14 * backC((l - 0.95) / 0.45, 2.2)
                cx, cy = x + s / 2, y + s / 2
                cv.translate(cx, cy)
                cv.scale(g)
                cv.translate(-cx, -cy)
                cv.box(x, y, s, s, 22, "accent", "dark", 3)
                cv.restore()
        enter(cv, l, 0.08 + i * 0.045, fn, rise=30, dur=0.25, ease=("back", 1.8))


def vis_crowd(cv, l, v):
    pos = [(-270, 80, 0.55), (0, 10, 0.75), (270, 80, 0.55), (-340, 280, 0.55),
           (340, 280, 0.55), (-140, 350, 0.55), (140, 350, 0.55)]
    cv.line(-430, 440, 430, 440, "pale2", 6)
    for i, (x, y, k) in enumerate(pos):
        main = bool(v.get("highlight")) and i == 1

        def fn(x=x, y=y, k=k, main=main):
            col = "dark" if main else "#B5BCC3"
            tie = "accent" if main else mix(cv.acc, 0.55)
            cv.save()
            cv.translate(x, y - 80)
            cv.scale(k)
            if main:
                cv.line(72, -60, 132, -206, col, 15)
                cv.circle(138, -218, 19, "accent")
            suit(cv, 0, 0, 1.0, col, tie)
            if main:
                cv.ellipse(-17, -222, 6, 9, "white")
                cv.ellipse(17, -222, 6, 9, "white")
                cv.path("M-20 -196 C-8 -186 8 -186 20 -196", None, 6)
            else:
                cv.circle(-15, -224, 5, "white", 0)
                cv.circle(15, -224, 5, "white", 0)
            cv.restore()
        enter(cv, l, 0.1 + i * 0.1, fn, rise=0,
              ease=("back", 2.0) if main else None)


def vis_counter(cv, l, v):
    if v.get("icon") or v.get("shapes"):
        def fic():
            cv.translate(0, -170)
            cv.scale(0.85)
            icon(cv, v.get("icon"), v.get("shapes"))
        enter(cv, l, 0.1, fic, rise=0, dur=0.45)
    a, b = v.get("from", 0), v.get("to", 100)
    txt = (v.get("prefix") or "") + fmt(a + (b - a) * outC((l - 0.3) / 1.2)) + (v.get("suffix") or "")
    line_txt(cv, l, txt, 150, 150, 0.1, x=0, w=800, max=900)
    if v.get("label"):
        def fn():
            tw = cv.textlength(v["label"], 46, 700)
            bw = min(900, max(460, tw + 100))
            cv.box(-bw / 2, 260, bw, 100, 50, "accent", "dark", 3, True)
            line_txt(cv, l, v["label"], 310, 46, 0, x=0, rise=0, max=bw - 60)
        enter(cv, l, 1.3, fn, rise=22, ease=("back", 2.0))


def vis_bars(cv, l, v):
    it = (v.get("items") or [])[:4]
    n = len(it)
    mx = max((d.get("value", 0) for d in it), default=1e-9)
    gap = 220 if n > 2 else 280
    for gy in (30, 160):
        cv.line(-440, 300 - gy, 440, 300 - gy, "pale2", 3)
    cv.line(-452, 300, 462, 300, "dark", 4)
    cv.path("M462 300 L440 289 L440 311 Z", "dark")
    for i, d in enumerate(it):
        at = 0.1 + i * 0.11
        k = outC((l - at) / 0.95)
        x = (i - (n - 1) / 2) * gap
        h = 520 * (d.get("value", 0) / mx) * k
        if h < 1:
            continue
        cv.box(x - 60, 300 - h, 120, h, min(24, h / 2),
               "accent" if i == v.get("highlight", -1) else "dark", None, 0, True)
        line_txt(cv, l, d.get("label", ""), 300 - h - 60, 46, at, x=x, rise=0, max=gap - 30)
        if d.get("display"):
            line_txt(cv, l, d["display"], 360, 46, at + 0.5, x=x, w=800, max=gap - 30)


def vis_curve(cv, l, v):
    m = v.get("labels") or ["", "↗"]

    def fn():
        cv.box(-310, -310, 620, 570, 48, "white", "dark", 3, True)
        for gy in (-60, 60):
            cv.line(-272, gy, 272, gy, "pale2", 3)
        cv.line(-272, 195, 288, 195, "dark", 4)
        cv.path("M288 195 L264 183 L264 207 Z", "dark")
        cv.line(-272, 195, -272, -240, "dark", 4)
        cv.path("M-272 -240 L-284 -216 L-260 -216 Z", "dark")
        line_txt(cv, l, m[0] if l < 1 else m[1], -195, 66, 0, x=-192, w=800, rise=0, max=430)
        u = 0.5 * outC((l - 0.1) / 0.8) if l < 1 else 0.5 + 0.5 * outC((l - 1) / 0.55)
        curve(cv, -235, 160, 228, -92, u, 1)
        Lf = lambda w: 1 / (1 + math.exp(-10 * (w - 0.62)))
        nn = lambda w: (Lf(w) - Lf(0)) / (Lf(1) - Lf(0))
        for wpt, r in [(0.38, 9), (0.68, 9)]:
            px = -235 + (228 + 235) * wpt
            py = 160 + (-92 - 160) * nn(wpt)
            pk = clamp((l - 0.35 - wpt * 0.8) / 0.25)
            if pk > 0:
                cv.save()
                cv.stack[-1] = (cv.st[0] * pk, *cv.st[1:])
                cv.circle(px, py, r, "dark")
                cv.restore()
        q = outC((l - 1.55) / 0.35)
        if q > 0:
            cv.circle(228, -92, 9 + 7 * (1 - q), "accent", 6)
        af = outC((l - 1.85) / 0.3)
        if af > 0:
            cv.save()
            cv.stack[-1] = (cv.st[0] * af, *cv.st[1:])
            cv.path("M120 -175 L188 -240 M188 -240 L152 -238 M188 -240 L186 -204", "accent", 10)
            cv.restore()
    enter(cv, l, 0.02, fn, rise=30, dur=0.4)
    if v.get("tag"):
        line_txt(cv, l, v["tag"], 355, 76, 0.9, x=0, w=800)


def vis_slider(cv, l, v):
    k = outC((l - 0.3) / 1.4)
    x = -343 + 686 * k
    mx = v.get("value", 100)

    def fn():
        cv.box(-360, -15, 720, 30, 15, "pale")
        cv.box(-360, -15, x + 360, 30, 15, "dark")
        cv.box(x - 60, -60, 120, 120, 60, "white", "dark", 3.5, True)
        cv.text(fmt(mx * k) + (v.get("suffix") or ""), x, 14, 40, 700, "dark", "ms")
    enter(cv, l, 0, fn, rise=0)


def vis_card(cv, l, v):
    L = (v.get("lines") or [])[:4]
    hasI = v.get("icon") or v.get("shapes")

    def fn():
        cv.box(-310, -340, 620, 700, 40, "pale" if v.get("fill") == "accent" else "white",
               "dark", 3, True)
        ys = stack_lines(L, -220 if hasI else -((len(L) - 1) * 55))
        for i, xline in enumerate(L):
            draw_line(cv, l, xline, ys[i], 0.4 + i * 0.25, x_pos=0, max=540, rise=10)
        if hasI:
            def fic():
                cv.translate(0, 190)
                cv.scale(0.65)
                icon(cv, v.get("icon"), v.get("shapes"))
            enter(cv, l, 0.9, fic, rise=20)
    enter(cv, l, 0, fn, rise=50, dur=0.5)


def vis_list(cv, l, v):
    it = (v.get("items") or [])[:4]
    y0 = -(len(it) * 170 - 30) / 2
    for i, t in enumerate(it):
        def fn(t=t, i=i):
            y = y0 + i * 170
            cv.box(-420, y, 840, 140, 36, "white", "dark", 3, True)
            cv.save()
            cv.translate(-340, y + 70)
            cv.scale(0.24)
            icon(cv, "cross" if v.get("negative") else "check")
            cv.restore()
            line_txt(cv, l, t, y + 70, 46, 0, x=30, rise=0, max=620)
        enter(cv, l, 0.2 + i * 0.3, fn, rise=38, ease=("back", 1.9))


def vis_pills(cv, l, v):
    it = (v.get("items") or [])[:4]
    y0 = -(len(it) * 150 - 40) / 2
    for i, t in enumerate(it):
        def fn(t=t, i=i):
            y = y0 + i * 150
            cv.box(-380, y, 760, 110, 55, "#FFFFFF" if i % 2 else "accent", "dark", 3, True)
            line_txt(cv, l, t, y + 55, 46, 0, x=0, rise=0, max=680)
        enter(cv, l, 0.2 + i * 0.25, fn, rise=38, ease=("back", 1.9))


def vis_compare(cv, l, v):
    for key, x, f, at in [("left", -235, "white", 0.1), ("right", 235, "accent", 0.8)]:
        d = v.get(key)
        if not d:
            continue

        def fn(d=d, x=x, f=f):
            cv.box(x - 215, -270, 430, 540, 40, f, "dark", 3, True)
            cv.save()
            cv.translate(x, -90)
            cv.scale(0.62)
            if f == "accent":
                cv.circle(0, 0, 215, "white")
            icon(cv, d.get("icon"), d.get("shapes"))
            cv.restore()
            line_txt(cv, l, d.get("title", ""), 105, 66, 0, x=x, w=800, rise=0, max=380)
            line_txt(cv, l, d.get("sub", ""), 190, 36, 0, x=x, w=600, rise=0, max=390)
        enter(cv, l, at, fn, rise=44, dur=0.45, ease=("back", 1.9))


def stack_lines(lst, cy):
    ys = []
    prev = None
    for x in lst:
        s = SIZES[x.get("size", "M")][0]
        if prev is not None:
            cy += prev * 0.55 + s * 0.7
        ys.append(cy)
        prev = s
    return ys


def draw_line(cv, l, x, y, at, x_pos=None, max=980, rise=24):
    sz, wt = SIZES[x.get("size", "M")]
    kw = {} if x_pos is None else {"x": x_pos}
    if sz >= SIZES["L"][0]:
        rise, ease = 32, ("back", 1.6)
    else:
        ease = None
    line_txt(cv, l, x.get("t"), y, sz, x.get("at", at), w=wt,
             hl=x.get("hl", False), max=max, rise=rise, ease=ease, **kw)


VIS = {"icon": vis_icon, "grid": vis_grid, "crowd": vis_crowd, "counter": vis_counter,
       "bars": vis_bars, "curve": vis_curve, "slider": vis_slider, "card": vis_card,
       "list": vis_list, "pills": vis_pills, "compare": vis_compare}


def sc_compose(cv, l, s):
    T = (s.get("texts") or [])[:5]
    v = s.get("visual")
    lay = (s.get("layout") or "top") if v else "center"
    cut = s.get("split", math.ceil(len(T) / 2)) if lay == "split" else len(T)

    def size_sum(a):
        n = 0
        for i, x in enumerate(a):
            if i:
                n += SIZES[a[i - 1].get("size", "M")][0] * 0.55 + SIZES[x.get("size", "M")][0] * 0.7
        return n

    groups, vy, vk = [], 960, 1
    if lay == "center":
        if v:
            vy, vk = 600, 1
            groups = [(T, 1330 - size_sum(T) / 2)]
        else:
            groups = [(T, 940 - size_sum(T) / 2)]
    elif lay == "top":
        groups = [(T, 330)]
        end = 330 + size_sum(T) + 90
        vk = min(1, (1720 - end) / 700)
        vy = end + 360 * vk
        vy = max(vy, min(1250, 1720 - 360 * vk))
    elif lay == "bottom":
        vy = 720
        groups = [(T, 1190)]
        vk = 0.8 if (1720 - 1190 - size_sum(T)) < 0 else 1
    else:
        a, b = T[:cut], T[cut:]
        groups = [(a, 560 - size_sum(a) / 2), (b, 1520 - size_sum(b) / 2)]
        vy, vk = 1040, 0.8
    if s.get("bg"):
        def fbg():
            cv.translate(540, vy)
            cv.scale(2.4 * vk)
            shapes(cv, ICONS.get(s["bg"], ICONS["video"]), True)
        enter(cv, l, -0.2, fbg, rise=0)
    if v and v.get("kind") in VIS:
        cv.save()
        cv.translate(540, vy)
        cv.scale(vk)
        if s.get("rings"):
            enter(cv, l, 0, lambda: rings(cv, l, 0, 0, 270, 90, 3, 0.8), rise=0)
        VIS[v["kind"]](cv, l, v)
        cv.restore()
    i = 0
    for lst, y in groups:
        ys = stack_lines(lst, y)
        for x in lst:
            at = 0.1 + i * 0.3 + (0.3 if x.get("hl") else 0)
            draw_line(cv, l, x, ys[i], at, max=980)
            i += 1


def sc_cta(cv, l, s):
    line_txt(cv, l, s.get("title", "Le Cortex Business"), 520, 93, 1.0, w=800)
    enter(cv, l, 0.75, lambda: cv.box(490, 596, 100, 8, 4, "accent"), rise=0)

    def site():
        line_txt(cv, l, s.get("siteLabel", "SITE WEB"), 680, 27, 0, w=700, rise=0)
        cv.box(92, 716, 896, 108, 54, "accent", "dark", 3, True)
        line_txt(cv, l, s.get("url", "le-cortex-business.netlify.app"), 770, 40, 0, rise=0, max=830)
    enter(cv, l, 1.0, site)

    def social():
        cv.box(130, 926, 820, 168, 36, "white", "dark", 3, True)
        line_txt(cv, l, s.get("socialLabel", "INSTAGRAM"), 978, 25, 0, x=240, rise=0)
        line_txt(cv, l, s.get("handle", "@le_cortex_business"), 1030, 46, 0, x=240, rise=0, max=540)
        cv.box(814, 966, 88, 88, 44, "accent", "dark", 3)
        line_txt(cv, l, s.get("badge", "IG"), 1010, 34, 0, x=858, w=800, rise=0)
    enter(cv, l, 1.8, social, rise=36)


SC = {"compose": sc_compose, "cta": sc_cta}


def render_frame(cfg, t, starts, total):
    cv = Canvas(cfg.get("colors", {}).get("dark", "#0B121F"),
                cfg.get("colors", {}).get("accent", "#9AE6DC"))
    scenes = cfg["scenes"]
    for i, s in enumerate(scenes):
        l = t - starts[i]
        if l < -0.2 or l >= s.get("dur", 0) or s.get("type") not in SC:
            continue
        cv.save()
        a = cv.st[0]
        if i < len(scenes) - 1:
            a *= clamp((s["dur"] - l) / 0.25)
        ai = clamp(l / 0.35)
        a *= ai
        cv.stack[-1] = (a, *cv.st[1:])
        g = 0.965 + 0.035 * outC(ai)
        cv.translate(540, 960)
        cv.scale(g, g)
        cv.translate(-540, -960)
        cv.translate(0, 52 * (1 - outC(ai)))
        SC[s["type"]](cv, l, s)
        cv.restore()
        if s.get("pulse"):
            u = (l + 0.07) / 1.0
            if 0 < u < 1:
                cv.save()
                cv.stack[-1] = (cv.st[0] * 0.55 * (1 - u), *cv.st[1:])
                cv.circle(540, 915, 80 + 500 * max(0, u - 0.05), None, 4, "accent")
                cv.restore()
    logo(cv, cfg.get("brand", {}))
    return cv.img


def rendre_frames(cfg, dossier):
    """Rend toutes les frames PNG (30 fps) dans dossier ; renvoie (nb, total)."""
    dossier = Path(dossier)
    dossier.mkdir(parents=True, exist_ok=True)
    starts, tot = [], 0
    for s in cfg["scenes"]:
        starts.append(tot)
        tot += s["dur"]
    n = int(round(tot * FPS))
    for f in range(n):
        t = f / FPS
        img = render_frame(cfg, min(t, tot - 1e-6), starts, tot)
        img.convert("RGB").save(dossier / f"{f:05d}.png")
    return n, tot
