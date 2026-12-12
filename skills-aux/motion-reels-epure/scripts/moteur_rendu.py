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
                    cur = [(x, y)]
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
    "globe": [["circle", 0, 0, 170, "white", 20], ["path", "M0 -170 C90 -115 90 115 0 170 C-90 115 -90 -115 0 -170 Z", "none", 14], ["path", "M-170 0 C-90 55 90 55 170 0 M-146 -86 C-60 -48 60 -48 146 -86 M-146 86 C-60 48 60 48 146 86", "none", 12], ["circle", 62, -62, 26, "accent", 0], ["circle", -74, 58, 20, "accent", 0]],
    "eyeoff": [["path", "M-185 0 C-100 -125 100 -125 185 0 C100 125 -100 125 -185 0 Z", "white", 20], ["circle", 0, 0, 62, "accent", 0], ["circle", 0, 0, 24, "dark", 0], ["path", "M-155 150 L155 -150", "none", 24]],
    "page": [["rect", -135, -185, 270, 370, 30, "white", 18], ["path", "M135 -185 L135 -100 L50 -185 Z", "dark", 0], ["path", "M-85 -40 L85 -40 M-85 30 L85 30 M-85 100 L15 100", "none", 14], ["circle", 95, 120, 40, "accent", 10]],
    "checklist": [["rect", -140, -185, 280, 370, 32, "white", 18], ["rect", -62, -212, 124, 54, 16, "dark", 0], ["rect", -100, -120, 52, 52, 12, "accent", 0], ["path", "M-90 -94 L-76 -80 L-52 -108", "none", 10], ["path", "M-20 -94 L95 -94", "none", 14], ["rect", -100, -20, 52, 52, 12, "pale", 0], ["path", "M-20 6 L95 6", "none", 14]],
    "cursor": [["path", "M-75 -185 L115 45 L25 55 L75 165 L15 188 L-35 80 L-75 135 Z", "accent", 14], ["circle", 138, -128, 12, "dark", 0], ["path", "M160 -180 L178 -198 M105 -204 L98 -226 M185 -118 L210 -122", "none", 12]],
    "link": [["path", "M-45 -60 L-125 -60 C-200 -60 -200 60 -125 60 L-45 60", "none", 22], ["path", "M45 -60 L125 -60 C200 -60 200 60 125 60 L45 60", "none", 22], ["rect", -70, -20, 140, 40, 20, "accent", 0]],
    "sitemap": [["rect", -70, -195, 140, 95, 20, "accent", 0], ["path", "M0 -100 L0 -55 M-115 -55 L115 -55 M-115 -55 L-115 -15 M115 -55 L115 -15", "none", 14], ["rect", -185, -15, 140, 95, 18, "white", 16], ["rect", 45, -15, 140, 95, 18, "white", 16]],
    "robot": [["path", "M0 -105 L0 -165", "none", 14], ["circle", 0, -185, 20, "accent", 0], ["rect", -165, -105, 330, 250, 42, "white", 18], ["circle", -75, -5, 32, "dark", 0], ["circle", 75, -5, 32, "accent", 0], ["rect", -85, 80, 170, 28, 14, "pale", 0]],
    "pin": [["path", "M0 185 C-55 95 -150 45 -150 -45 C-150 -160 150 -160 150 -45 C150 45 55 95 0 185 Z", "accent", 16], ["circle", 0, -45, 58, "white", 0], ["ellipse", 0, 208, 120, 22, "pale"]],
    "compass": [["circle", 0, 0, 180, "white", 20], ["path", "M110 -110 L23 23 L-23 -23 Z", "accent", 0], ["path", "M-110 110 L23 23 L-23 -23 Z", "dark", 0], ["circle", 0, 0, 16, "white", 0]],
    "trend": [["rect", -185, -145, 370, 310, 32, "white", 18], ["path", "M-135 115 L-55 15 L15 55 L140 -75", "none", 20], ["path", "M62 -78 L145 -78 L145 5", "none", 18], ["circle", -55, 15, 12, "accent", 0], ["circle", 15, 55, 12, "accent", 0]],
    "ladder": [["path", "M-112 -190 L-68 190 M112 -190 L68 190", "none", 22], ["path", "M-104 -125 L104 -125 M-97 -45 L97 -45 M-90 35 L90 35 M-83 115 L83 115", "none", 18]],
    "flag": [["path", "M-115 -195 L-115 195", "none", 22], ["path", "M-115 -170 C-35 -205 65 -135 150 -170 L150 -25 C65 10 -35 -60 -115 -25 Z", "accent", 14], ["ellipse", 0, 205, 110, 20, "pale"]],
    "seed": [["path", "M0 -30 C0 -140 85 -195 145 -150 C155 -60 65 -15 0 -30 Z", "accent", 14], ["path", "M0 -30 C0 -95 -15 -140 -45 -175", "none", 16], ["path", "M-170 175 C-170 85 170 85 170 175 Z", "dark", 0]],
    "pie": [["path", "M-24 24 L-24 -146 C70 -146 146 -70 146 24 C146 118 70 194 -24 194 C-118 194 -194 118 -194 24 Z", "white", 18], ["path", "M24 -24 L24 -172 C118 -172 194 -96 194 -24 Z", "accent", 12]],
    "filter": [["path", "M-175 -110 L175 -110 M-175 0 L175 0 M-175 110 L175 110", "none", 18], ["circle", 60, -110, 34, "accent", 12], ["circle", -60, 0, 34, "accent", 12], ["circle", 90, 110, 34, "accent", 12]],
    "funnel": [["path", "M-175 -175 L175 -175 L55 15 L55 130 L-55 175 L-55 15 Z", "accent", 14], ["path", "M-135 -125 L135 -125", "none", 12], ["circle", 0, 205, 16, "dark", 0]],
    "sigma": [["path", "M115 -160 L-115 -160 L15 0 L-115 160 L115 160", "none", 28]],
    "fx": [["path", "M55 -185 C10 -185 -20 -155 -20 -105 L-20 175 M-75 -60 L55 -60", "none", 26], ["path", "M25 30 L150 175 M150 30 L25 175", "none", 26]],
    "table": [["rect", -185, -135, 370, 270, 24, "white", 18], ["rect", -185, -135, 370, 82, 24, "dark", 0], ["path", "M-62 -53 L-62 135 M62 -53 L62 135 M-185 40 L185 40", "none", 12], ["rect", 62, 40, 123, 95, 0, "accent", 0]],
    "clipboard": [["rect", -150, -170, 300, 355, 30, "white", 18], ["rect", -62, -198, 124, 58, 16, "dark", 0], ["path", "M-100 -70 L100 -70 M-100 -5 L100 -5 M-100 60 L30 60", "none", 14], ["circle", 95, 125, 52, "accent", 12], ["path", "M72 125 L90 143 L122 105", "none", 12]],
    "gear": [["path", "M0 -200 L0 -148 M142 -142 L106 -106 M200 0 L148 0 M142 142 L106 106 M0 200 L0 148 M-142 142 L-106 106 M-200 0 L-148 0 M-142 -142 L-106 -106", "none", 36], ["circle", 0, 0, 150, "accent", 16], ["circle", 0, 0, 62, "white", 0]],
    "mouse": [["rect", -88, -185, 176, 370, 88, "white", 18], ["path", "M-88 -55 L88 -55", "none", 12], ["rect", -13, -145, 26, 75, 13, "accent", 0]],
    "pen": [["rect", -52, -70, 104, 230, 20, "accent", 14], ["rect", -62, -180, 124, 95, 22, "dark", 0], ["path", "M-32 160 L0 215 L32 160 Z", "dark", 0], ["path", "M-30 120 L30 120", "none", 12]],
    "medal": [["path", "M-72 -195 L-18 -58 L-72 -35 Z", "dark", 0], ["path", "M72 -195 L18 -58 L72 -35 Z", "dark", 0], ["circle", 0, 65, 120, "accent", 16], ["circle", 0, 65, 76, "white", 0], ["path", "M0 30 L13 58 L44 62 L21 83 L26 113 L0 99 L-26 113 L-21 83 L-44 62 L-13 58 Z", "dark", 0]],
    "badge": [["circle", 0, -45, 145, "accent", 18], ["circle", 0, -45, 100, "white", 0], ["path", "M-42 -45 L-10 -13 L50 -75", "none", 18], ["path", "M-48 65 L-80 190 L-38 162 L-8 190 Z", "dark", 0], ["path", "M48 65 L80 190 L38 162 L8 190 Z", "dark", 0]],
    "coins": [["ellipse", 0, 75, 135, 42, "pale"], ["path", "M-135 40 L-135 75 M135 40 L135 75", "none", 12], ["ellipse", 0, 15, 135, 42, "pale"], ["path", "M-135 -20 L-135 15 M135 -20 L135 15", "none", 12], ["ellipse", 0, -45, 135, 42, "accent", 0]],
    "wallet": [["rect", -60, -175, 210, 110, 18, "white", 14], ["rect", -175, -85, 350, 240, 34, "accent", 16], ["rect", 55, 15, 120, 75, 22, "white", 0], ["circle", 140, 52, 16, "dark", 0]],
    "receipt": [["path", "M-120 -185 L120 -185 L120 155 L88 188 L56 155 L24 188 L-8 155 L-40 188 L-72 155 L-104 188 L-120 155 Z", "white", 16], ["rect", -120, -185, 240, 34, 10, "accent", 0], ["path", "M-68 -105 L68 -105 M-68 -45 L68 -45 M-68 15 L8 15", "none", 12], ["path", "M-68 85 L40 85", "none", 14]],
    "hourglass": [["rect", -135, -195, 270, 38, 16, "dark", 0], ["rect", -135, 157, 270, 38, 16, "dark", 0], ["path", "M-92 -157 L92 -157 C92 -70 18 -35 18 0 C18 35 92 70 92 157 L-92 157 C-92 70 -18 35 -18 0 C-18 -35 -92 -70 -92 -157 Z", "accent", 14], ["path", "M-58 -135 L58 -135 C58 -85 22 -60 12 -35 L-12 -35 C-22 -60 -58 -85 -58 -135 Z", "white", 0]],
    "stopwatch": [["circle", 0, 40, 165, "white", 20], ["rect", -32, -180, 64, 42, 14, "dark", 0], ["path", "M0 -125 L0 -160 M128 -50 L152 -74 M-128 -50 L-152 -74", "none", 16], ["path", "M0 40 L0 -55 M0 40 L72 68", "none", 18], ["circle", 0, 40, 16, "accent", 0]],
    "camera": [["path", "M-70 -95 L-50 -150 L55 -150 L78 -95 Z", "dark", 0], ["rect", -185, -95, 370, 260, 38, "dark", 0], ["circle", 0, 35, 82, "white", 14], ["circle", 0, 35, 46, "accent", 0], ["circle", 130, -55, 20, "accent", 0]],
    "mic": [["rect", -72, -195, 144, 265, 72, "accent", 14], ["path", "M-45 -125 L45 -125 M-45 -65 L45 -65", "none", 10], ["path", "M-135 -25 C-135 115 135 115 135 -25", "none", 18], ["path", "M0 95 L0 160 M-75 165 L75 165", "none", 16]],
    "film": [["rect", -190, -135, 380, 270, 24, "dark", 0], ["rect", -110, -98, 220, 196, 14, "white", 0], ["path", "M-22 -48 L48 0 L-22 48 Z", "accent", 0], ["circle", -152, -88, 13, "accent", 0], ["circle", -152, -29, 13, "accent", 0], ["circle", -152, 30, 13, "accent", 0], ["circle", -152, 89, 13, "accent", 0], ["circle", 152, -88, 13, "accent", 0], ["circle", 152, -29, 13, "accent", 0], ["circle", 152, 30, 13, "accent", 0], ["circle", 152, 89, 13, "accent", 0]],
    "headset": [["path", "M-150 45 C-150 -165 150 -165 150 45", "none", 24], ["rect", -188, 25, 72, 130, 30, "accent", 0], ["rect", 116, 25, 72, 130, 30, "accent", 0], ["path", "M152 155 C100 215 10 215 -45 180", "none", 16], ["circle", -58, 176, 24, "accent", 0]],
    "userplus": [["circle", -65, -85, 78, "accent", 0], ["path", "M-185 155 C-185 45 55 45 55 155 Z", "dark", 0], ["path", "M115 -45 L115 65 M60 10 L170 10", "none", 26]],
    "users": [["circle", -90, -75, 62, "dark", 0], ["path", "M-190 145 C-190 48 10 48 10 145 Z", "dark", 0], ["circle", 80, -95, 55, "accent", 0], ["path", "M-5 145 C35 62 190 62 190 145 Z", "accent", 0]],
    "handshake": [["path", "M-195 105 L-80 105 L-15 45", "none", 28], ["path", "M195 105 L80 105 L15 45", "none", 28], ["path", "M0 -75 L85 10 L0 95 L-85 10 Z", "accent", 0], ["path", "M-34 -6 L10 38 M-10 -30 L34 14", "none", 10]],
    "thumbsup": [["rect", -150, -15, 105, 185, 20, "accent", 0], ["path", "M-45 40 C-15 15 5 -40 12 -95 C17 -135 60 -142 62 -100 C63 -62 52 -15 42 25 L125 25 C155 25 162 58 138 72 C158 84 150 112 126 118 C138 134 124 160 100 160 L-45 160 Z", "accent", 12]],
    "layers": [["path", "M0 -160 L175 -75 L0 10 L-175 -75 Z", "accent", 16], ["path", "M-175 15 L0 100 L175 15", "none", 20], ["path", "M-175 85 L0 170 L175 85", "none", 20]],
    "orbit": [["path", "M-235 0 C-235 52 235 52 235 0 C235 -52 -235 -52 -235 0 Z", "none", 18], ["circle", 0, 0, 92, "accent", 0], ["circle", -28, -30, 26, "white", 0], ["circle", 190, -88, 26, "white", 12]],
    "branch": [["circle", -115, -125, 44, "dark", 0], ["circle", -115, 125, 44, "accent", 12], ["circle", 115, 55, 44, "dark", 0], ["path", "M-115 -81 L-115 81 M-115 -30 C-115 -110 115 -95 115 11", "none", 18]],
    "brain": [["path", "M-10 -150 C-90 -150 -130 -100 -120 -50 C-160 -30 -150 40 -110 55 C-115 110 -70 150 -10 140 Z", "accent", 14], ["path", "M-10 -150 C70 -150 110 -100 100 -50 C140 -30 130 40 90 55 C95 110 50 150 -10 140 Z", "white", 14], ["path", "M-10 -150 L-10 140 M-60 -80 C-40 -60 -60 -30 -40 -10 M40 -70 C60 -50 40 -20 60 0", "none", 10]],
    "calculator": [["rect", -120, -170, 240, 340, 24, "white", 18], ["rect", -85, -130, 170, 70, 12, "pale"], ["circle", -55, 20, 16, "dark"], ["circle", 0, 20, 16, "dark"], ["circle", 55, 20, 16, "accent"], ["circle", -55, 80, 16, "dark"], ["circle", 0, 80, 16, "dark"], ["circle", 55, 80, 16, "accent"], ["rect", -85, 130, 170, 44, 14, "accent"]],
    "database": [["ellipse", 0, -120, 130, 42, "accent"], ["path", "M-130 -120 L-130 120 M130 -120 L130 120", "none", 14], ["path", "M-130 120 C-130 162 130 162 130 120", "none", 14], ["path", "M-130 -10 C-130 32 130 32 130 -10 M-130 70 C-130 112 130 112 130 70", "none", 12]],
    "server": [["rect", -160, -160, 320, 140, 22, "white", 18], ["rect", -160, 20, 320, 140, 22, "white", 18], ["circle", -120, -90, 14, "accent"], ["circle", -120, 90, 14, "accent"], ["path", "M-60 -90 L100 -90 M-60 90 L100 90", "none", 12]],
    "cloud": [["path", "M-140 60 C-200 60 -200 -30 -130 -40 C-120 -110 -10 -130 40 -90 C110 -110 160 -50 130 0 C180 20 160 60 110 60 Z", "accent", 16]],
    "wifi": [["path", "M-150 -30 C-60 -110 60 -110 150 -30 M-95 25 C-35 -25 35 -25 95 25", "none", 20], ["circle", 0, 85, 26, "accent"]],
    "monitor": [["rect", -180, -140, 360, 250, 24, "dark"], ["rect", -150, -112, 300, 194, 14, "white"], ["path", "M0 110 L0 165 M-70 170 L70 170", "none", 16], ["path", "M-100 40 L-40 -20 L10 10 L100 -60", "none", 12]],
    "laptop": [["rect", -150, -160, 300, 210, 18, "dark"], ["rect", -125, -138, 250, 166, 10, "white"], ["path", "M-200 80 L200 80 L160 120 L-160 120 Z", "accent", 14]],
    "key": [["circle", -110, -60, 70, "white", 18], ["circle", -110, -60, 26, "pale"], ["path", "M-55 -10 L150 150 M100 100 L130 70 M125 125 L155 95", "none", 22]],
    "map": [["rect", -185, -150, 370, 300, 26, "white", 18], ["path", "M-62 -150 L-62 150 M62 -150 L62 150", "none", 10], ["path", "M-185 -40 L-62 -90 M-62 40 L62 -30 M62 60 L185 0", "none", 12], ["circle", 120, -60, 20, "dark"], ["path", "M120 -20 L100 -52 L140 -52 Z", "dark"], ["path", "M0 90 C-30 45 -75 20 -75 -20 C-75 -80 75 -80 75 -20 C75 20 30 45 0 90 Z", "accent", 12], ["circle", 0, -20, 26, "white"]],
    "code": [["path", "M-60 -110 L-150 0 L-60 110 M60 -110 L150 0 L60 110", "none", 24], ["path", "M20 -140 L-20 140", "none", 20]],
    "refresh": [["path", "M120 -80 C60 -170 -80 -160 -130 -60", "none", 20], ["path", "M-136 -52 L-128 -98 L-88 -78 Z", "accent"], ["path", "M-120 80 C-60 170 80 160 130 60", "none", 20], ["path", "M136 52 L128 98 L88 78 Z", "accent"]],
    "download": [["path", "M-150 60 L-150 130 C-150 155 -125 160 -100 160 L100 160 C125 160 150 155 150 130 L150 60", "none", 20], ["path", "M0 -170 L0 40 M-55 -15 L0 40 L55 -15", "none", 22]],
    "upload": [["path", "M-150 60 L-150 130 C-150 155 -125 160 -100 160 L100 160 C125 160 150 155 150 130 L150 60", "none", 20], ["path", "M0 40 L0 -170 M-55 -115 L0 -170 L55 -115", "none", 22]],
    "bookmark": [["path", "M-110 -180 L110 -180 L110 180 L0 90 L-110 180 Z", "accent", 16], ["path", "M-55 -110 L55 -110 M-55 -55 L20 -55", "none", 12]],
    "tag": [["rect", -60, -140, 200, 280, 30, "accent", 14], ["path", "M-60 -140 L-170 0 L-60 140 Z", "accent"], ["circle", -110, 0, 24, "white"]],
    "percent": [["circle", -95, 95, 62, "white", 18], ["circle", 95, -95, 62, "white", 18], ["path", "M130 -160 L-130 160", "none", 24]],
    "cart": [["path", "M-190 -145 L-140 -145 L-120 -110 L-95 -60 M-170 -110 L-120 -110 L-75 80 L120 80 C145 80 155 60 160 40 L190 -60 L-95 -60", "none", 18], ["circle", -40, 150, 26, "dark"], ["circle", 110, 150, 26, "dark"]],
    "box": [["path", "M-140 -40 L-80 -110 L200 -110 L140 -40 Z", "#C4F2EB", 12], ["path", "M140 -40 L200 -110 L200 90 L140 160 Z", "#6FC9BC", 12], ["rect", -140, -40, 280, 200, 16, "accent", 14]],
    "truck": [["rect", -190, -90, 240, 160, 18, "accent", 14], ["path", "M50 -90 L130 -90 L180 -30 L180 70 L50 70 Z", "dark"], ["path", "M70 -70 L115 -70 L145 -35 L70 -35 Z", "white"], ["circle", -120, 90, 34, "dark"], ["circle", 110, 90, 34, "dark"]],
    "gift": [["rect", -150, -40, 300, 180, 20, "accent", 16], ["rect", -170, -90, 340, 55, 16, "dark"], ["rect", -25, -90, 50, 230, 0, "white"], ["circle", -45, -115, 30, "white", 14], ["circle", 45, -115, 30, "white", 14]],
    "chart": [["rect", -180, -150, 360, 300, 24, "white", 18], ["path", "M-130 100 L150 100 M-130 100 L-130 -100", "none", 12], ["rect", -90, 20, 44, 80, 6, "accent"], ["rect", -20, -20, 44, 120, 6, "dark"], ["rect", 50, -60, 44, 160, 6, "accent"]],
    "dashboard": [["circle", 0, 20, 150, "white", 18], ["path", "M0 20 L95 -75", "none", 20], ["path", "M-106 -60 L-88 -42 M106 -60 L88 -42 M0 -130 L0 -108", "none", 12], ["circle", 0, 20, 22, "accent"]],
    "paperplane": [["path", "M-180 30 L180 -140 L70 160 L20 80 Z", "accent", 14], ["path", "M180 -140 L-90 50", "none", 12]],
    "scales": [["path", "M0 -170 L0 150 M-120 150 L120 150 M-120 -120 L120 -120", "none", 18], ["circle", 0, -175, 16, "accent"], ["path", "M-120 -120 L-160 -60 M-120 -120 L-80 -60 M-160 -60 C-160 -10 -80 -10 -80 -60", "none", 14], ["path", "M120 -120 L80 -60 M120 -120 L160 -60 M80 -60 C80 -10 160 -10 160 -60", "none", 14]],
    "crown": [["path", "M-160 60 L-160 -60 L-80 -10 L0 -130 L80 -10 L160 -60 L160 60 Z", "accent", 16], ["rect", -160, 60, 320, 50, 12, "dark"], ["circle", -100, 15, 12, "white"], ["circle", 0, 15, 12, "white"], ["circle", 100, 15, 12, "white"]],
    "eye": [["path", "M-170 0 C-90 -110 90 -110 170 0 C90 110 -90 110 -170 0 Z", "white", 18], ["circle", 0, 0, 55, "accent"], ["circle", 0, 0, 22, "dark"]],
    "folder": [["path", "M-170 -120 L-60 -120 L-30 -90 L170 -90 L170 140 L-170 140 Z", "accent", 16], ["path", "M-120 -20 L60 -20 M-120 30 L20 30", "none", 12]],
    "trash": [["rect", -130, -170, 260, 30, 12, "dark"], ["path", "M-40 -170 L-40 -195 L40 -195 L40 -170", "none", 14], ["path", "M-110 -140 L-95 170 L95 170 L110 -140 Z", "white", 16], ["path", "M-45 -90 L-40 120 M45 -90 L40 120 M0 -90 L0 120", "none", 12]],
    "warning": [["path", "M0 -170 L170 150 L-170 150 Z", "accent", 16], ["path", "M0 -70 L0 30", "none", 20], ["circle", 0, 85, 16, "dark"]],
    "info": [["circle", 0, 0, 170, "accent", 16], ["circle", 0, -85, 22, "white"], ["rect", -20, -30, 40, 120, 20, "white"]],
    "question": [["circle", 0, 0, 170, "white", 18], ["path", "M-55 -45 C-55 -115 55 -115 55 -50 C55 -10 0 -20 0 30", "none", 22], ["circle", 0, 95, 18, "dark"]],
    "quote": [["path", "M-150 40 C-150 -60 -90 -110 -30 -110 L-30 -60 C-70 -60 -95 -35 -95 0 L-40 0 L-40 110 L-150 110 Z", "accent"], ["path", "M30 40 C30 -60 90 -110 150 -110 L150 -60 C110 -60 85 -35 85 0 L140 0 L140 110 L30 110 Z", "pale"]],
    "image": [["rect", -170, -130, 340, 260, 24, "white", 18], ["circle", -90, -55, 30, "accent"], ["path", "M-170 130 L-170 80 L-60 -30 L10 40 L80 -20 L170 80 L170 130 Z", "pale"]],
    "palette": [["path", "M0 150 C-120 150 -180 60 -180 -30 C-180 -130 -90 -180 10 -170 C120 -160 180 -80 170 10 C165 55 130 60 100 55 C70 50 45 65 50 95 C55 130 30 150 0 150 Z", "accent", 16], ["circle", -100, -60, 20, "dark"], ["circle", -40, -105, 20, "white"], ["circle", 40, -105, 20, "white"], ["circle", 100, -50, 20, "dark"]],
    "scissors": [["path", "M-60 -150 L60 90 M60 -150 L-60 90", "none", 22], ["circle", -85, 135, 42, "white", 16], ["circle", 85, 135, 42, "white", 16], ["circle", 0, -30, 12, "dark"]],
    "play": [["circle", 0, 0, 170, "accent", 16], ["path", "M-40 -75 L75 0 L-40 75 Z", "white"]],
    "puzzle": [["rect", -150, -60, 300, 200, 20, "accent", 14], ["circle", -30, -60, 40, "accent"], ["circle", 150, 40, 36, "accent"], ["circle", -150, 40, 36, "white"]],
}


def shapes(cv, lst, pale=False):
    for s in lst:
        if s[0] == "circle":
            fill = s[4] if len(s) > 4 else None
            lw = s[5] if len(s) > 5 else 0
            if pale:
                if fill and fill not in ("none", "white"):
                    cv.circle(s[1], s[2], s[3], fill="pale2")
                continue
            cv.circle(s[1], s[2], s[3], fill=fill, lw=lw or 0,
                      stroke="dark" if lw else None)
        elif s[0] == "rect":
            fill = s[6] if len(s) > 6 else None
            lw = s[7] if len(s) > 7 else 0
            if pale:
                if fill and fill not in ("none", "white"):
                    cv.box(s[1], s[2], s[3], s[4], s[5], "pale2")
                continue
            cv.box(s[1], s[2], s[3], s[4], s[5], fill,
                   "dark" if lw else None, lw or 3)
        elif s[0] == "path":
            fill = s[2] if len(s) > 2 else None
            lw = s[3] if len(s) > 3 else 0
            if pale:
                if fill and fill not in ("none", "white"):
                    cv.path(s[1], fill="pale2")
                continue
            cv.path(s[1], fill=fill, lw=lw or 0, stroke="dark" if lw else None)
        elif s[0] == "ellipse":
            cv.ellipse(s[1], s[2], s[3], s[4], s[5] if len(s) > 5 else "pale")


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


def enter3d(cv, l, at, fn, cx=0, cy=0, rise=20, dur=0.5):
    """Entrée « carte 3D » : ouverture en largeur (kx 0.15 -> 1, overshoot)."""
    p = (l - at) / dur
    if p <= 0:
        return
    cv.save()
    k = max(0.04, 0.15 + 0.85 * backC(clamp(p), 1.9))
    cv.translate(cx, cy)
    cv.scale(k, 1.0)
    cv.translate(-cx, -cy)
    cv.translate(0, rise * (1 - outC(p)))
    cv.stack[-1] = (cv.st[0] * clamp(p * 1.7), *cv.st[1:])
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
        enter3d(cv, l, 0, barre, rise=26, dur=0.5)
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
    enter3d(cv, l, 0, entete, rise=20, dur=0.45)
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
    enter3d(cv, l, 0, fn, rise=34, dur=0.55)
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
    enter3d(cv, l, 0, fn, rise=34, dur=0.55)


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
        enter3d(cv, l, at, fn, cx=x, rise=30, dur=0.5)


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


def vis_bars3d(cv, l, v):
    it = (v.get("items") or [])[:4]
    n = len(it)
    mx = max((d.get("value", 0) for d in it), default=1e-9)
    gap = 230 if n > 2 else 300
    ex, ey = 30, -30

    def base():
        cv.line(-452, 300, 472, 300, "dark", 4)
        cv.path("M472 300 L446 288 L446 312 Z", "dark")

    enter(cv, l, 0, base, rise=0)
    for i, d in enumerate(it):
        def fn(i=i, d=d):
            at = 0.1 + i * 0.12
            k = outC((l - at) / 0.9)
            x = (i - (n - 1) / 2) * gap
            h = 520 * (d.get("value", 0) / mx) * k
            hi = i == v.get("highlight", -1)
            if h >= 2:
                cv.path(f"M{x + 60} 300 L{x + 60 + ex} {300 + ey} "
                        f"L{x + 60 + ex} {300 + ey - h} L{x + 60} {300 - h} Z",
                        "#6FC9BC" if hi else "#1C2736")
                cv.path(f"M{x - 60} {300 - h} L{x - 60 + ex} {300 - h + ey} "
                        f"L{x + 60 + ex} {300 - h + ey} L{x + 60} {300 - h} Z",
                        "#C4F2EB" if hi else "#2E3E55")
                cv.box(x - 60, 300 - h, 120, h, 0, "accent" if hi else "dark",
                       None, 0, True)
            line_txt(cv, l, d.get("display", ""), 300 - h - 66, 44, at + 0.45,
                     x=x, w=800, rise=0, max=gap - 40)
            line_txt(cv, l, d.get("label", ""), 364, 46, at, x=x, rise=0, max=gap - 40)
        enter(cv, l, 0.1 + i * 0.12, fn, rise=44, dur=0.5, ease=("back", 1.7))


def vis_podium(cv, l, v):
    labels = v.get("labels") or ["2", "1", "3"]
    steps = [(-290, 190, "dark"), (0, 300, "accent"), (290, 120, "dark")]
    ex, ey = 30, -30

    def base():
        cv.line(-445, 300, 452, 300, "dark", 4)
        cv.path("M452 300 L426 288 L426 312 Z", "dark")

    enter(cv, l, 0, base, rise=0)

    def fn(i, x, h, front):
        at = 0.15 + i * 0.22
        k = backC(clamp((l - at) / 0.55), 1.8)
        hh = max(2, h * k)
        cv.path(f"M{x + 120} 300 L{x + 120 + ex} {300 + ey} "
                f"L{x + 120 + ex} {300 + ey - hh} L{x + 120} {300 - hh} Z",
                "#6FC9BC" if front == "accent" else "#1C2736")
        cv.path(f"M{x - 120} {300 - hh} L{x - 120 + ex} {300 - hh + ey} "
                f"L{x + 120 + ex} {300 - hh + ey} L{x + 120} {300 - hh} Z",
                "#C4F2EB" if front == "accent" else "#2E3E55")
        cv.box(x - 120, 300 - hh, 240, hh, 0, front, None, 0, True)
        line_txt(cv, l, labels[i] if i < len(labels) else str(i + 1),
                 300 - hh / 2 + 26, 84, at + 0.2, x=x, w=800,
                 color="dark" if front == "accent" else "white", rise=0)

    for i, (x, h, front) in enumerate(steps):
        enter(cv, l, 0.15 + i * 0.22,
              lambda i=i, x=x, h=h, front=front: fn(i, x, h, front),
              rise=0, dur=0.55, ease=("back", 1.8))

    def win():
        suit(cv, 0, 0, 0.62)
        cv.save()
        cv.translate(0, -310)
        cv.scale(0.30)
        icon(cv, "star")
        cv.restore()

    enter(cv, l, 0.9, win, rise=26, dur=0.5, ease=("back", 2.0))


def vis_donut(cv, l, v):
    pct = v.get("pct", 75)
    R = 205

    def arc(a0, a1, col, lw):
        n = max(2, int(abs(a1 - a0) / 4))
        pts = "M" + " L".join(
            f"{R * math.cos(math.radians(a0 + (a1 - a0) * k / n)):.1f} "
            f"{R * math.sin(math.radians(a0 + (a1 - a0) * k / n)):.1f}"
            for k in range(n + 1))
        cv.path(pts, None, lw, col)

    def fn():
        arc(-90, 270, "pale2", 62)
        u = outC((l - 0.3) / 1.25)
        if u > 0.004:
            arc(-90, -90 + 360 * u, "accent", 62)

    enter(cv, l, 0, fn, rise=30, dur=0.4)
    line_txt(cv, l, (v.get("prefix") or "") + fmt(pct * outC((l - 0.4) / 1.2)) + "%",
             -10, 128, 0.35, x=0, w=800, rise=0, max=300)
    if v.get("label"):
        line_txt(cv, l, v["label"], 92, 44, 0.8, x=0, rise=0, max=300)
    legend = (v.get("legend") or [])[:2]
    for i, t in enumerate(legend):
        def fl(i=i, t=t):
            x = -230 + i * 270
            cv.box(x, 272, 40, 40, 10, "accent" if i == 0 else "pale")
            line_txt(cv, l, t, 310, 38, 0.9 + i * 0.2, x=x + 62, rise=0, max=200)
        enter(cv, l, 0.9 + i * 0.2, fl, rise=18)


def vis_timeline(cv, l, v):
    it = (v.get("items") or [])[:4]
    n = len(it)
    span = 880 / max(n - 1, 1)
    u = outC((l - 0.15) / 1.1)
    xe = -440 + span * (n - 1) * u
    if xe > -438:
        cv.line(-440, 0, xe, 0, "dark", 8)
    if u > 0.97:
        cv.path(f"M{xe + 26} 0 L{xe - 2} -13 L{xe - 2} 13 Z", "dark")
    for i, d in enumerate(it):
        x = -440 + i * span

        def fn(i=i, d=d, x=x):
            p = outC((l - 0.3 - i * 0.28) / 0.4)
            if p <= 0:
                return
            up = 1 if i % 2 == 0 else -1
            cv.line(x, 0, x, -44 * up, "pale2", 4)
            cv.save()
            cv.stack[-1] = (cv.st[0] * p, *cv.st[1:])
            g = 0.6 + 0.4 * backC((l - 0.3 - i * 0.28) / 0.45, 2.0)
            cv.translate(x, 0)
            cv.scale(g)
            cv.circle(0, 0, 26, "accent" if i == n - 1 else "white", 8)
            cv.restore()
            line_txt(cv, l, d.get("t", ""), -76 * up, 40, 0.3 + i * 0.28,
                     x=x, rise=0, max=span * 0.92)
        enter(cv, l, 0.3 + i * 0.28, fn, rise=0)


def vis_funnel(cv, l, v):
    it = (v.get("items") or [])[:3]
    ex, ey = 30, -26
    for i, d in enumerate(it):
        def fn(i=i, d=d):
            at = 0.15 + i * 0.42
            k = backC(clamp((l - at) / 0.55), 1.7)
            tw = (560 - i * 90) * k
            bw = (470 - i * 90) * k
            y = -300 + i * 200
            h = 165
            cv.path(f"M{tw / 2} {y} L{tw / 2 + ex} {y + ey} "
                    f"L{bw / 2 + ex} {y + h + ey} L{bw / 2} {y + h} Z",
                    "#6FC9BC" if i == 1 else "#1C2736")
            cv.path(f"M{-tw / 2} {y} L{tw / 2} {y} L{bw / 2} {y + h} L{-bw / 2} {y + h} Z",
                    "accent" if i == 1 else "dark")
            col = "dark" if i == 1 else "white"
            line_txt(cv, l, d.get("t", ""), y + h / 2 - 8, 46, at + 0.15, x=0, w=700,
                     color=col, rise=0, max=bw - 80)
            if d.get("display"):
                line_txt(cv, l, d["display"], y + h / 2 + 44, 36, at + 0.3, x=0, w=700,
                         color=col, rise=0, max=bw - 80)
        enter(cv, l, 0.15 + i * 0.42, fn, rise=0, dur=0.55, ease=("back", 1.7))


def vis_rank(cv, l, v):
    it = (v.get("items") or [])[:4]
    n = len(it)
    hi = min(v.get("highlight", 2), n - 1)
    swe = backC(clamp((l - 1.1) / 0.6), 1.6)
    for i, d in enumerate(it):
        def fn(i=i, d=d):
            if i == hi:
                y = -255 + 170 * hi * (1 - swe)
                num = 1 + round(hi * (1 - swe))
            elif i < hi:
                y = -255 + 170 * (i + swe)
                num = 1 + round(i + swe)
            else:
                y = -255 + 170 * i
                num = i + 1
            star = i == hi
            cv.box(-420, y, 840, 140, 34, "accent" if star else "white",
                   "dark" if star else "#a3a8ae", 4 if star else 3, True)
            cv.circle(-352, y + 70, 34, "dark" if star else "pale")
            line_txt(cv, l, str(num), y + 84, 40, 0, x=-352, w=800, rise=0)
            line_txt(cv, l, d.get("t", ""), y + 70, 46, 0, x=-40, rise=0, max=600)
            if star and d.get("badge"):
                cv.box(250, y + 39, 130, 62, 31, "dark")
                line_txt(cv, l, d["badge"], y + 82, 32, 1.15, x=315, w=800,
                         color="white", rise=0, max=110)
        enter(cv, l, 0.12 + i * 0.14, fn, rise=36, dur=0.4,
              ease=("back", 1.8) if i == hi else None)


def vis_browser3d(cv, l, v):
    ex, ey = 34, -34

    def fn():
        cv.path(f"M370 -230 L{370 + ex} {-230 + ey} L{370 + ex} {214 + ey} L370 248 Z",
                "#1C2736")
        cv.path(f"M-370 -230 L{-370 + ex} {-230 + ey} L{370 + ex} {-230 + ey} L370 -230 Z",
                "#2E3E55")
        cv.box(-370, -230, 740, 478, 30, "white", "dark", 3, True)
        cv.box(-370, -230, 740, 74, 30, "dark")
        cv.box(-370, -186, 740, 30, 0, "dark")
        for k, c in enumerate(["#6FC9BC", "pale", "pale"]):
            cv.circle(-322 + k * 44, -193, 13, c)
        cv.box(-230, -208, 520, 46, 23, "white")
        if v.get("url"):
            cv.save()
            cv.translate(-206, -185)
            cv.scale(0.16)
            icon(cv, "lock")
            cv.restore()
            cv.text(v["url"], -160, -172, 30, 600, "dark")
        cv.box(-330, -80, 280, 200, 20, "pale")
        cv.save()
        cv.translate(-190, 20)
        cv.scale(0.42)
        icon(cv, v.get("icon", "page"))
        cv.restore()
        for k, wbar in enumerate([420, 340, 380]):
            p = outC((l - 0.6 - k * 0.18) / 0.3)
            if p > 0:
                cv.save()
                cv.stack[-1] = (cv.st[0] * p, *cv.st[1:])
                cv.box(10, -60 + k * 70, wbar * p, 30, 15,
                       "dark" if k == 0 else "#B5BCC3")
                cv.restore()
        pb = outC((l - 1.25) / 0.3)
        if pb > 0:
            cv.save()
            cv.stack[-1] = (cv.st[0] * pb, *cv.st[1:])
            cv.box(10, 170, 300, 64, 32, "accent", "dark", 3)
            cv.restore()

    enter3d(cv, l, 0, fn, rise=34, dur=0.55)
    if v.get("tag"):
        line_txt(cv, l, v["tag"], 334, 64, 1.1, x=0, w=800)


def vis_phone(cv, l, v):
    it = (v.get("items") or [])[:3]

    def fn():
        cv.box(-320, -335, 224, 670, 46, "dark", None, 0, True)
        cv.box(-298, -308, 180, 616, 30, "white")
        cv.box(-230, -296, 46, 12, 6, "dark")
        cv.save()
        cv.translate(-210, 250)
        cv.scale(0.34)
        icon(cv, v.get("icon", "bell"))
        cv.restore()
        for k in range(3):
            cv.box(-298, 236 + k * 62, 180, 12, 6, "pale2")

    enter3d(cv, l, 0, fn, cx=-208, rise=34, dur=0.55)
    for i, d in enumerate(it):
        def fn2(i=i, d=d):
            at = 0.7 + i * 0.45
            k = backC(clamp((l - at) / 0.5), 1.7)
            x = 560 - 580 * k
            y = -190 + i * 150
            cv.box(x, y, 450, 120, 30, "white", "dark", 3, True)
            cv.circle(x + 56, y + 60, 26, "accent")
            line_txt(cv, l, d.get("t", ""), y + 48, 38, at + 0.1, x=x + 104,
                     rise=0, max=280)
            if d.get("s"):
                line_txt(cv, l, d["s"], y + 94, 30, at + 0.2, x=x + 104,
                         rise=0, max=280)
        enter(cv, l, 0.7 + i * 0.45, fn2, rise=0, dur=0.5)


def vis_ring(cv, l, v):
    R = 230
    val = v.get("value", 80)

    def arc(a0, a1, col, lw):
        n = max(2, int(abs(a1 - a0) / 5))
        pts = "M" + " L".join(
            f"{R * math.cos(math.radians(a)):.1f} {R * math.sin(math.radians(a)):.1f}"
            for a in [a0 + (a1 - a0) * k / n for k in range(n + 1)])
        cv.path(pts, None, lw, col)

    def fn():
        for k in range(12):
            a = math.radians(k * 30 - 90)
            cv.line((R + 42) * math.cos(a), (R + 42) * math.sin(a),
                    (R + 64) * math.cos(a), (R + 64) * math.sin(a), "pale2", 6)
        arc(-90, 270, "pale", 26)
        u = outC((l - 0.35) / 1.2)
        if u > 0.004:
            arc(-90, -90 + 360 * val / 100 * u, "accent", 26)

    enter(cv, l, 0, fn, rise=30, dur=0.4)
    line_txt(cv, l, (v.get("prefix") or "") + fmt(val * outC((l - 0.45) / 1.2))
             + (v.get("suffix") or "%"), 24, 130, 0.4, x=0, w=800, rise=0, max=380)
    if v.get("label"):
        line_txt(cv, l, v["label"], 108, 44, 0.9, x=0, rise=0, max=380)


def vis_gauge(cv, l, v):
    val = v.get("value", 80)
    cx, cy, R = 0, 130, 290

    def pt(a, r):
        return (cx + r * math.cos(math.radians(a)), cy - r * math.sin(math.radians(a)))

    def fn():
        n = 36
        pts = "M" + " L".join(
            f"{pt(180 - 180 * k / n, R)[0]:.1f} {pt(180 - 180 * k / n, R)[1]:.1f}"
            for k in range(n + 1))
        cv.path(pts, None, 30, "pale")
        for k in range(7):
            a = 180 - k * 30
            cv.line(pt(a, R - 52)[0], pt(a, R - 52)[1], pt(a, R - 18)[0],
                    pt(a, R - 18)[1], "pale2", 6)
        u = backC(clamp((l - 0.4) / 1.2), 1.5)
        m = 180 - 180 * val / 100 * u
        if (180 - m) > 1:
            nn = max(2, int((180 - m) / 5))
            pts2 = "M" + " L".join(
                f"{pt(180 - (180 - m) * k / nn, R)[0]:.1f} "
                f"{pt(180 - (180 - m) * k / nn, R)[1]:.1f}" for k in range(nn + 1))
            cv.path(pts2, None, 30, "accent")
        a = 180 - 180 * val / 100 * u
        cv.line(cx, cy, pt(a, R - 96)[0], pt(a, R - 96)[1], "dark", 16)
        cv.circle(cx, cy, 30, "accent", 10)
        line_txt(cv, l, "0", cy + 62, 34, 0.9, x=cx - R, rise=0)
        line_txt(cv, l, "100", cy + 62, 34, 0.9, x=cx + R - 62, rise=0)

    enter(cv, l, 0, fn, rise=30, dur=0.4)
    line_txt(cv, l, (v.get("prefix") or "") + fmt(val * outC((l - 0.5) / 1.2))
             + (v.get("suffix") or ""), cy + 118, 96, 0.5, x=0, w=800, rise=0, max=560)
    if v.get("label"):
        line_txt(cv, l, v["label"], cy + 186, 44, 1.0, x=0, rise=0, max=560)


def vis_network(cv, l, v):
    root = (0, -250)
    mids = [(-220, -30), (220, -30)]
    leaves = [(-330, 200), (-110, 200), (110, 200), (330, 200)]
    labels = v.get("labels") or []

    def wires():
        for m in mids:
            cv.line(root[0], root[1] + 40, m[0], m[1] - 40, "pale2", 6)
        for mi, m in enumerate(mids):
            for li in (2 * mi, 2 * mi + 1):
                if li < len(leaves):
                    cv.line(m[0], m[1] + 40, leaves[li][0], leaves[li][1] - 40,
                            "pale2", 6)

    enter(cv, l, 0, wires, rise=0, dur=0.5)

    def node(x, y, r, col, at, lab=None):
        def fnn():
            p = outC((l - at) / 0.4)
            if p <= 0:
                return
            cv.save()
            cv.stack[-1] = (cv.st[0] * p, *cv.st[1:])
            g = 0.5 + 0.5 * backC((l - at) / 0.5, 2.0)
            cv.translate(x, y)
            cv.scale(g)
            cv.circle(0, 0, r, col, 10)
            cv.restore()
            if lab:
                line_txt(cv, l, lab, y + r + 50, 36, at + 0.1, x=x, rise=0, max=230)
        enter(cv, l, at, fnn, rise=0)

    node(root[0], root[1], 52, "accent", 0.1)
    for i, m in enumerate(mids):
        node(m[0], m[1], 44, "dark", 0.35 + i * 0.2)
    for i, lf in enumerate(leaves):
        node(lf[0], lf[1], 38, "white", 0.75 + i * 0.16,
             labels[i] if i < len(labels) else None)


def vis_notif(cv, l, v):
    it = (v.get("items") or [])[:3]

    def fic():
        cv.save()
        cv.translate(-285, -180)
        cv.scale(0.75)
        icon(cv, "bell")
        cv.restore()

    enter(cv, l, 0.05, fic, rise=26, ease=("back", 2.0))
    for i, d in enumerate(it):
        def fn(i=i, d=d):
            at = 0.55 + i * 0.45
            k = backC(clamp((l - at) / 0.5), 1.6)
            x = 560 - 680 * k
            y = -250 + i * 190
            cv.box(x, y, 560, 160, 36, "white", "dark", 3, True)
            cv.circle(x + 70, y + 80, 30, "accent")
            line_txt(cv, l, d.get("t", ""), y + 66, 42, at + 0.1, x=x + 128,
                     rise=0, max=340)
            if d.get("s"):
                line_txt(cv, l, d["s"], y + 118, 34, at + 0.2, x=x + 128,
                         rise=0, max=340)
        enter(cv, l, 0.55 + i * 0.45, fn, rise=0, dur=0.5)


def vis_map(cv, l, v):
    def fn():
        cv.box(-370, -260, 740, 520, 40, "white", "dark", 3, True)
        for fx in (-123, 123):
            cv.line(fx, -260, fx, 260, "pale2", 3)
        cv.path("M-370 -80 L-123 -140 M-123 60 L123 -20 M123 90 L370 30", None, 16, "pale")
        cv.path("M-370 150 L123 200 M123 -180 L370 -120", None, 12, "pale2")
        for px, py in ((-200, -120), (220, 130)):
            cv.path(f"M{px} {py} C{px - 26} {py - 38} {px - 50} {py - 55} {px - 50} {py - 82} "
                    f"C{px - 50} {py - 118} {px + 50} {py - 118} {px + 50} {py - 82} "
                    f"C{px + 50} {py - 55} {px + 26} {py - 38} {px} {py} Z", "#B5BCC3")
            cv.circle(px, py - 82, 18, "white")
        pk = outC((l - 0.8) / 0.5)
        if pk > 0:
            u = (l * 0.9) % 1
            cv.save()
            cv.stack[-1] = (cv.st[0] * 0.5 * (1 - u) * pk, *cv.st[1:])
            cv.circle(0, -40, 60 + 90 * u, None, 6, "accent")
            cv.restore()
            cv.save()
            cv.translate(0, -40)
            cv.scale(pk)
            cv.translate(0, 40)
            cv.path("M0 120 C-34 72 -78 48 -78 4 C-78 -62 78 -62 78 4 C78 48 34 72 0 120 Z",
                    "accent", 12)
            cv.circle(0, 4, 30, "white")
            cv.restore()
    enter3d(cv, l, 0, fn, rise=34, dur=0.55)
    if v.get("tag"):
        line_txt(cv, l, v["tag"], 334, 64, 1.0, x=0, w=800)


def vis_dashboard(cv, l, v):
    tiles = (v.get("tiles") or [])[:3]

    def fn():
        cv.box(-430, -250, 860, 500, 40, "white", "dark", 3, True)
        cv.box(-430, -250, 860, 70, 40, "dark")
        cv.box(-430, -210, 860, 30, 0, "dark")
        for k in range(3):
            cv.circle(-382 + k * 40, -215, 12, ["#6FC9BC", "pale", "pale"][k])
        for i, d in enumerate(tiles):
            at = 0.3 + i * 0.3
            x = -270 + i * 270
            p = outC((l - at) / 0.4)
            if p <= 0:
                continue
            cv.save()
            cv.stack[-1] = (cv.st[0] * p, *cv.st[1:])
            g = 0.7 + 0.3 * backC((l - at) / 0.5, 1.8)
            cv.translate(x, 25)
            cv.scale(g)
            cv.box(-118, -135, 236, 330, 28, "pale" if i == 1 else "white", "#a3a8ae", 3)
            cv.restore()
            line_txt(cv, l, d.get("label", ""), -75, 34, at + 0.1, x=x, rise=0, max=210)
            if d.get("value"):
                line_txt(cv, l, d["value"], 10, 72, at + 0.2, x=x, w=800, rise=0, max=210)
            if d.get("display"):
                line_txt(cv, l, d["display"], 80, 32, at + 0.3, x=x, rise=0, max=210)
            for bi, bv in enumerate((d.get("bars") or [])[:4]):
                bh = 70 * bv * outC((l - at - 0.3) / 0.5)
                if bh > 1:
                    cv.box(x - 90 + bi * 48, 120 - bh, 34, bh, 8,
                           "accent" if bi == 3 else "dark")
    enter3d(cv, l, 0, fn, rise=34, dur=0.55)
    if v.get("tag"):
        line_txt(cv, l, v["tag"], 330, 62, 1.2, x=0, w=800)


def vis_calendar30(cv, l, v):
    cols, rows = 5, 4
    cw, ch, gx, gy = 150, 112, 160, 122
    done = min(v.get("done", 14), cols * rows)

    def fn():
        cv.box(-430, -290, 860, 580, 40, "white", "dark", 3, True)
        cv.box(-430, -290, 860, 84, 40, "dark")
        cv.box(-430, -236, 860, 30, 0, "dark")
        line_txt(cv, l, v.get("title", "Plan 30 jours"), -248, 40, 0.15, x=0, w=800,
                 color="white", rise=0, max=700)
        x0, y0 = -399, -190
        for i in range(cols * rows):
            r_, c_ = divmod(i, cols)
            x = x0 + c_ * gx
            y = y0 + r_ * gy
            at = 0.4 + i * 0.045
            p = outC((l - at) / 0.25)
            if p <= 0:
                continue
            cv.save()
            cv.stack[-1] = (cv.st[0] * p, *cv.st[1:])
            cv.box(x, y, cw, ch, 18, "pale2" if i < done else "white", "#a3a8ae", 3)
            cv.restore()
            if i < done:
                q = outC((l - at - 0.12) / 0.25)
                if q > 0:
                    cv.save()
                    cv.stack[-1] = (cv.st[0] * q, *cv.st[1:])
                    cv.path(f"M{x + 40} {y + 62} L{x + 68} {y + 90} L{x + 112} {y + 32}",
                            None, 12, "dark")
                    cv.restore()
    enter3d(cv, l, 0, fn, rise=34, dur=0.55)
    if v.get("tag"):
        line_txt(cv, l, v["tag"], 352, 58, 1.5, x=0, w=800)


def vis_stairs(cv, l, v):
    n = min(v.get("steps", 4), 5)
    labels = v.get("labels") or []
    sw = 780 / n

    def fn():
        cv.line(-430, 290, 452, 290, "dark", 4)
        cv.path("M452 290 L426 278 L426 302 Z", "dark")
        for i in range(n):
            at = 0.15 + i * 0.22
            k = backC(clamp((l - at) / 0.5), 1.7)
            hh = (520 / n) * k
            if hh < 2:
                continue
            x = -390 + i * sw
            front = "accent" if i == n - 1 else "dark"
            cv.path(f"M{x + sw - 16} 290 L{x + sw + 14} 260 L{x + sw + 14} {290 - hh} "
                    f"L{x + sw - 16} {290 - hh} Z",
                    "#6FC9BC" if i == n - 1 else "#1C2736")
            cv.path(f"M{x} {290 - hh} L{x + sw - 16} {290 - hh} L{x + sw + 14} {260 - hh} "
                    f"L{x - 16} {260 - hh} Z",
                    "#C4F2EB" if i == n - 1 else "#2E3E55")
            cv.box(x, 290 - hh, sw - 16, hh, 0, front, None, 0, True)
            if i < len(labels):
                line_txt(cv, l, labels[i], 290 - hh / 2 + 12, 34, at + 0.15,
                         x=x + (sw - 16) / 2, w=700,
                         color="dark" if i == n - 1 else "white", rise=0, max=sw - 60)

    fn()

    def climber():
        prog = outC((l - 0.5) / 1.7)
        cs_f = min(prog * n, n - 0.55)
        cs = min(n - 1, int(cs_f))
        frac = clamp((cs_f - cs) * 2)
        cx = -390 + cs_f * sw
        cy = 290 - (cs + frac) * (520 / n)
        suit(cv, cx, cy, 0.5)
        if cs == n - 1 and frac > 0.6:
            cv.save()
            cv.translate(cx, cy - 250)
            cv.scale(0.22)
            icon(cv, "flag")
            cv.restore()

    enter(cv, l, 0.6, climber, rise=26, dur=0.5, ease=("back", 1.8))


def vis_wave(cv, l, v):
    def wave(y0, amp, ph, col, lw):
        pts = "M" + " L".join(
            f"{-420 + i * 12:.0f} {y0 - amp * math.sin(i * 0.09 + ph):.1f}"
            for i in range(71))
        cv.path(pts, None, lw, col)

    def fn():
        wave(30, 70, l * 2.2 + 1.6, "pale2", 14)
        wave(-10, 110, l * 2.2 + 0.7, "accent", 18)
        wave(60, 55, l * 2.2, "dark", 12)
    enter(cv, l, 0, fn, rise=30, dur=0.4)
    if v.get("tag"):
        line_txt(cv, l, v["tag"], 330, 66, 0.8, x=0, w=800)


def vis_chat(cv, l, v):
    it = (v.get("items") or [])[:3]
    for i, d in enumerate(it):
        def fn(i=i, d=d):
            at = 0.4 + i * 0.5
            p = backC(clamp((l - at) / 0.45), 1.7)
            side = 1 if i % 2 == 0 else -1
            bx = (-430 if side == 1 else -190) + side * 600 * (1 - p)
            y = -250 + i * 205
            last = i == len(it) - 1
            cv.box(bx, y, 620, 150, 36, "accent" if last else "white", "dark", 3, True)
            avx = -500 if side == 1 else 500
            cv.circle(avx, y + 75, 40, "pale" if not last else "accent", 8)
            line_txt(cv, l, d.get("t", ""), y + 64, 40, at + 0.1,
                     x=bx + 310, rise=0, max=520)
            if d.get("s"):
                line_txt(cv, l, d["s"], y + 116, 32, at + 0.2,
                         x=bx + 310, rise=0, max=520)
        enter(cv, l, 0.4 + i * 0.5, fn, rise=0, dur=0.5)


VIS = {"icon": vis_icon, "grid": vis_grid, "crowd": vis_crowd, "counter": vis_counter,
       "bars": vis_bars, "curve": vis_curve, "slider": vis_slider, "card": vis_card,
       "list": vis_list, "pills": vis_pills, "compare": vis_compare,
       "bars3d": vis_bars3d, "podium": vis_podium, "donut": vis_donut,
       "timeline": vis_timeline, "funnel": vis_funnel, "rank": vis_rank,
       "browser3d": vis_browser3d, "phone": vis_phone, "ring": vis_ring,
       "gauge": vis_gauge, "network": vis_network, "notif": vis_notif,
       "map": vis_map, "dashboard": vis_dashboard, "calendar30": vis_calendar30,
       "stairs": vis_stairs, "wave": vis_wave, "chat": vis_chat}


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
