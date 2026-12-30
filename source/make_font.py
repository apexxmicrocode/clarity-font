#!/usr/bin/env python3
"""
Clarity - an original dyslexia-friendly typeface for Autastic,
drawn from scratch as stroked letterforms with fontTools.

Design rules (the same jobs OpenDyslexic does, done our own way):
  * Weighted bottoms: strokes get thicker toward the baseline, and
    bowl bottoms are heavier than bowl tops, so letters sit on the
    line instead of flipping or spinning.
  * No mirrored pairs: b/d, p/q, b/q etc. are NOT mirror images.
    Each carries its own marker - b has a heavy foot, d has a top
    flag, p has a foot on its descender, q has a tail flick,
    capital I has full bars, lowercase l has a foot only,
    the digit 1 has a flag AND a heavy base, 0 is narrow with a
    slash while O is wide and plain.
  * Wide, open shapes: big counters, generous spacing built into
    every advance width.
  * A slight rightward lean in the verticals is avoided on
    purpose; stems are straight so letters do not drift.
"""
import math
import sys

from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen


# ---------------------------------------------------------------- strokes
class GlyphBuilder:
    """Collects filled polygons (contours) for one glyph."""

    def __init__(self, stroke):
        self.stroke = float(stroke)
        self.contours = []  # list of list[(x, y)]

    # -- low level -------------------------------------------------
    def _seg_poly(self, x1, y1, x2, y2, w1, w2):
        dx, dy = x2 - x1, y2 - y1
        length = math.hypot(dx, dy)
        if length == 0:
            return
        ux, uy = dx / length, dy / length
        px, py = -uy, ux
        # square caps, extended a touch so joints close up
        ext1, ext2 = w1 * 0.28, w2 * 0.28
        ax, ay = x1 - ux * ext1, y1 - uy * ext1
        bx, by = x2 + ux * ext2, y2 + uy * ext2
        self.contours.append([
            (ax + px * w1 / 2, ay + py * w1 / 2),
            (bx + px * w2 / 2, by + py * w2 / 2),
            (bx - px * w2 / 2, by - py * w2 / 2),
            (ax - px * w1 / 2, ay - py * w1 / 2),
        ])

    # -- public helpers --------------------------------------------
    def seg(self, x1, y1, x2, y2, w=None, bottom_heavy=False):
        """One straight stroke. bottom_heavy makes the lower end
        of a (mostly vertical) stroke thicker - the anchor."""
        w = self.stroke if w is None else w
        w1 = w2 = w
        if bottom_heavy:
            # first point is the TOP for stems as we define them
            w1, w2 = w * 0.92, w * 1.38
        self._seg_poly(x1, y1, x2, y2, w1, w2)

    def heavy_bar(self, x1, x2, y, w=None):
        """A horizontal bar sitting on the baseline, extra thick."""
        w = (self.stroke if w is None else w) * 1.45
        self._seg_poly(x1, y, x2, y, w, w)

    def poly(self, points, w=None):
        w = self.stroke if w is None else w
        for (x1, y1), (x2, y2) in zip(points, points[1:]):
            self._seg_poly(x1, y1, x2, y2, w, w)

    def arc(self, cx, cy, rx, ry, a1, a2, w=None, steps=28):
        """Stroke along an elliptical arc, degrees, CCW positive.
        If a2 < a1 the arc runs clockwise. The lower half of the
        arc is drawn heavier than the top half (weighted bottom)."""
        w = self.stroke if w is None else w
        if a2 < a1:
            steps = max(steps, 2)
            angles = [a1 + (a2 - a1) * i / steps for i in range(steps + 1)]
        else:
            angles = [a1 + (a2 - a1) * i / steps for i in range(steps + 1)]
        pts = [
            (cx + rx * math.cos(math.radians(a)), cy + ry * math.sin(math.radians(a)))
            for a in angles
        ]
        for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
            mid_y = (y1 + y2) / 2
            # below centre: up to 1.4x; above centre: down to 0.88x
            t = (cy - mid_y) / max(ry, 1)  # +1 at top, -1 at bottom
            factor = 1.0 - 0.26 * t
            ww = w * factor
            self._seg_poly(x1, y1, x2, y2, ww, ww)

    def dot(self, cx, cy, r):
        pts = []
        n = 20
        for i in range(n):
            a = 2 * math.pi * i / n
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
        self.contours.append(pts)

    def to_glyph(self):
        pen = TTGlyphPen(None)
        for contour in self.contours:
            if len(contour) < 3:
                continue
            pen.moveTo(tuple(int(round(v)) for v in contour[0]))
            for p in contour[1:]:
                pen.lineTo(tuple(int(round(v)) for v in p))
            pen.closePath()
        return pen.glyph()


XH = 500    # x-height
CAP = 700   # cap height
ASC = 720   # ascender
DESC = -260  # descender


def glyphs(S):
    """Returns {char: (advance, build_fn)} for stroke width S."""
    G = {}

    def reg(ch, adv):
        def deco(fn):
            G[ch] = (adv, fn)
            return fn
        return deco

    # ---------------------------------------------------------- lowercase
    @reg("a", 600)
    def _(g):
        g.arc(290, 250, 200, 250, 0, 360)
        g.seg(490, 500, 490, 10, bottom_heavy=True)

    @reg("b", 600)
    def _(g):
        g.seg(110, ASC, 110, 0, bottom_heavy=True)
        g.arc(320, 230, 200, 230, 0, 360)
        g.heavy_bar(105, 250, 0)  # b's own marker: a heavy foot

    @reg("c", 560)
    def _(g):
        g.arc(300, 250, 210, 250, 55, 305)

    @reg("d", 600)
    def _(g):
        g.arc(280, 230, 195, 230, 0, 360)
        g.seg(480, ASC, 480, 0, bottom_heavy=True)
        g.seg(480, 712, 408, 648)  # d's own marker: a top flag

    @reg("e", 580)
    def _(g):
        g.arc(295, 230, 200, 230, 25, 335)
        g.seg(105, 285, 495, 285)

    @reg("f", 390)
    def _(g):
        g.seg(200, 90, 200, 690, bottom_heavy=True)
        g.arc(200, 605, 125, 95, 90, 5)
        g.seg(105, 465, 335, 465)

    @reg("g", 600)
    def _(g):
        g.arc(290, 270, 200, 230, 0, 360)
        g.seg(490, 500, 490, -150, bottom_heavy=True)
        g.arc(370, -150, 120, 110, 0, -180)

    @reg("h", 620)
    def _(g):
        g.seg(110, ASC, 110, 0, bottom_heavy=True)
        g.arc(315, 290, 205, 210, 180, 0)
        g.seg(520, 290, 520, 0, bottom_heavy=True)

    @reg("i", 280)
    def _(g):
        g.seg(140, XH, 140, 0, bottom_heavy=True)
        g.dot(140, 645, 62)

    @reg("j", 300)
    def _(g):
        g.seg(195, XH, 195, -140, bottom_heavy=True)
        g.arc(115, -140, 80, 85, 0, -180)
        g.dot(195, 645, 62)

    @reg("k", 580)
    def _(g):
        g.seg(110, ASC, 110, 0, bottom_heavy=True)
        g.seg(485, XH, 165, 235)
        g.seg(205, 275, 505, 0)

    @reg("l", 300)
    def _(g):
        g.seg(145, ASC, 145, 20, bottom_heavy=True)
        g.heavy_bar(140, 295, 12)  # l's own marker: a foot, no bars

    @reg("m", 850)
    def _(g):
        g.seg(85, XH, 85, 0, bottom_heavy=True)
        g.arc(250, 330, 165, 170, 180, 0)
        g.seg(415, 330, 415, 0, bottom_heavy=True)
        g.arc(580, 330, 165, 170, 180, 0)
        g.seg(745, 330, 745, 0, bottom_heavy=True)

    @reg("n", 620)
    def _(g):
        g.seg(110, XH, 110, 0, bottom_heavy=True)
        g.arc(315, 290, 205, 210, 180, 0)
        g.seg(520, 290, 520, 0, bottom_heavy=True)

    @reg("o", 620)
    def _(g):
        g.arc(310, 250, 230, 250, 0, 360)

    @reg("p", 600)
    def _(g):
        g.seg(110, XH, 110, DESC, bottom_heavy=True)
        g.arc(320, 270, 210, 230, 0, 360)
        g.heavy_bar(105, 235, DESC)  # p's own marker: foot below the line

    @reg("q", 600)
    def _(g):
        g.arc(280, 270, 200, 230, 0, 360)
        g.seg(480, XH, 480, DESC, bottom_heavy=True)
        g.seg(480, -185, 565, -285)  # q's own marker: a tail flick

    @reg("r", 540)
    def _(g):
        g.seg(110, XH, 110, 0, bottom_heavy=True)
        g.arc(290, 365, 165, 140, 180, 15)

    @reg("s", 540)
    def _(g):
        # A hand-plotted spine: two stacked arcs never connected at
        # the waist and read as a 3, so the S is one continuous
        # curve through the middle instead.
        g.poly([(430, 470), (350, 500), (230, 495), (140, 440), (115, 360),
                (150, 290), (240, 245), (350, 205), (425, 150), (430, 75),
                (360, 15), (220, 0), (115, 35)])

    @reg("t", 430)
    def _(g):
        g.seg(205, 690, 205, 95, bottom_heavy=True)
        g.arc(290, 95, 85, 90, 180, 355)
        g.seg(85, 465, 350, 465)

    @reg("u", 620)
    def _(g):
        g.seg(110, XH, 110, 180)
        g.arc(315, 180, 205, 180, 180, 360)
        g.seg(520, XH, 520, 10, bottom_heavy=True)

    @reg("v", 580)
    def _(g):
        g.seg(70, XH, 290, 5)
        g.seg(290, 5, 510, XH)

    @reg("w", 790)
    def _(g):
        g.seg(50, XH, 205, 5)
        g.seg(205, 5, 360, XH)
        g.seg(360, XH, 515, 5)
        g.seg(515, 5, 670, XH)

    @reg("x", 540)
    def _(g):
        g.seg(95, XH, 445, 0)
        g.seg(445, XH, 95, 0)

    @reg("y", 580)
    def _(g):
        g.seg(70, XH, 290, 195)
        g.seg(510, XH, 290, 195)
        g.seg(290, 195, 255, -170)
        g.arc(175, -170, 80, 85, 0, -170)

    @reg("z", 540)
    def _(g):
        g.seg(90, XH, 460, XH)
        g.seg(460, XH, 90, 0)
        g.heavy_bar(90, 460, 0)

    # ---------------------------------------------------------- uppercase
    @reg("A", 650)
    def _(g):
        g.seg(95, 0, 325, CAP, w=S * 1.15)
        g.seg(325, CAP, 555, 0, w=S * 1.15)
        g.seg(185, 255, 465, 255)

    @reg("B", 630)
    def _(g):
        g.seg(110, CAP, 110, 0, bottom_heavy=True)
        g.seg(110, CAP, 295, CAP)
        g.arc(295, 525, 180, 175, 90, -90)
        g.seg(110, 350, 295, 350)
        g.arc(300, 175, 200, 175, 90, -90)
        g.heavy_bar(110, 300, 0)

    @reg("C", 650)
    def _(g):
        g.arc(325, 350, 235, 350, 55, 305)

    @reg("D", 670)
    def _(g):
        g.seg(110, CAP, 110, 0, bottom_heavy=True)
        g.seg(110, CAP, 305, CAP)
        g.arc(305, 350, 215, 350, 90, -90)
        g.heavy_bar(110, 305, 0)

    @reg("E", 580)
    def _(g):
        g.seg(110, CAP, 110, 0, bottom_heavy=True)
        g.seg(110, CAP, 485, CAP)
        g.seg(110, 350, 425, 350)
        g.heavy_bar(110, 505, 0)

    @reg("F", 560)
    def _(g):
        g.seg(110, CAP, 110, 0, bottom_heavy=True)
        g.seg(110, CAP, 485, CAP)
        g.seg(110, 350, 405, 350)

    @reg("G", 680)
    def _(g):
        g.arc(335, 350, 245, 350, 48, 332)
        g.seg(345, 295, 575, 295)
        g.seg(575, 295, 575, 35, bottom_heavy=True)

    @reg("H", 670)
    def _(g):
        g.seg(110, CAP, 110, 0, bottom_heavy=True)
        g.seg(560, CAP, 560, 0, bottom_heavy=True)
        g.seg(110, 350, 560, 350)

    @reg("I", 370)
    def _(g):
        g.seg(185, CAP, 185, 0, bottom_heavy=True)
        g.seg(70, CAP, 300, CAP)
        g.heavy_bar(70, 300, 0)  # capital I: full bars, top and bottom

    @reg("J", 540)
    def _(g):
        g.seg(295, CAP, 525, CAP)
        g.seg(410, CAP, 410, 125, bottom_heavy=True)
        g.arc(250, 125, 160, 125, 0, -180)

    @reg("K", 630)
    def _(g):
        g.seg(110, CAP, 110, 0, bottom_heavy=True)
        g.seg(505, CAP, 165, 335)
        g.seg(205, 380, 525, 0)

    @reg("L", 550)
    def _(g):
        g.seg(110, CAP, 110, 0, bottom_heavy=True)
        g.heavy_bar(110, 490, 0)

    @reg("M", 900)
    def _(g):
        g.seg(85, 0, 85, CAP, bottom_heavy=True)
        g.seg(85, CAP, 450, 175)
        g.seg(450, 175, 815, CAP)
        g.seg(815, CAP, 815, 0, bottom_heavy=True)

    @reg("N", 690)
    def _(g):
        g.seg(110, 0, 110, CAP, bottom_heavy=True)
        g.seg(110, CAP, 580, 0)
        g.seg(580, 0, 580, CAP, bottom_heavy=True)

    @reg("O", 710)
    def _(g):
        g.arc(355, 350, 275, 350, 0, 360)

    @reg("P", 610)
    def _(g):
        g.seg(110, CAP, 110, 0, bottom_heavy=True)
        g.seg(110, CAP, 295, CAP)
        g.arc(295, 525, 185, 175, 90, -90)
        g.seg(110, 350, 295, 350)

    @reg("Q", 710)
    def _(g):
        g.arc(355, 350, 275, 350, 0, 360)
        g.seg(465, 185, 625, -55)

    @reg("R", 630)
    def _(g):
        g.seg(110, CAP, 110, 0, bottom_heavy=True)
        g.seg(110, CAP, 295, CAP)
        g.arc(295, 525, 185, 175, 90, -90)
        g.seg(110, 350, 295, 350)
        g.seg(305, 350, 545, 0)

    @reg("S", 590)
    def _(g):
        g.poly([(445, 660), (360, 700), (235, 690), (145, 615), (120, 505),
                (155, 405), (245, 345), (360, 290), (440, 210), (445, 105),
                (370, 20), (225, 0), (115, 50)])

    @reg("T", 610)
    def _(g):
        g.seg(70, CAP, 540, CAP)
        g.seg(305, CAP, 305, 0, bottom_heavy=True)

    @reg("U", 690)
    def _(g):
        g.seg(110, CAP, 110, 185)
        g.arc(345, 185, 235, 185, 180, 360)
        g.seg(580, 185, 580, CAP)

    @reg("V", 650)
    def _(g):
        g.seg(70, CAP, 325, 5)
        g.seg(325, 5, 580, CAP)

    @reg("W", 950)
    def _(g):
        g.seg(60, CAP, 255, 5)
        g.seg(255, 5, 450, CAP)
        g.seg(450, CAP, 645, 5)
        g.seg(645, 5, 840, CAP)

    @reg("X", 610)
    def _(g):
        g.seg(105, CAP, 505, 0)
        g.seg(505, CAP, 105, 0)

    @reg("Y", 630)
    def _(g):
        g.seg(80, CAP, 315, 350)
        g.seg(550, CAP, 315, 350)
        g.seg(315, 350, 315, 0, bottom_heavy=True)

    @reg("Z", 590)
    def _(g):
        g.seg(95, CAP, 495, CAP)
        g.seg(495, CAP, 95, 0)
        g.heavy_bar(95, 495, 0)

    # ---------------------------------------------------------- digits
    @reg("0", 570)
    def _(g):
        g.arc(285, 350, 195, 350, 0, 360)
        g.seg(185, 95, 385, 605, w=S * 0.62)  # narrow + slashed: never an O

    @reg("1", 530)
    def _(g):
        g.seg(150, 545, 285, CAP)   # the flag
        g.seg(285, CAP, 285, 0, bottom_heavy=True)
        g.heavy_bar(115, 455, 0)    # and a heavy base: never an I or an l

    @reg("2", 590)
    def _(g):
        g.arc(295, 520, 195, 180, 180, -15)
        g.seg(478, 470, 105, 0)
        g.heavy_bar(105, 495, 0)

    @reg("3", 590)
    def _(g):
        g.seg(120, CAP, 285, CAP)
        g.arc(285, 520, 180, 180, 90, -90)
        g.seg(140, 350, 290, 350)
        g.arc(295, 180, 200, 180, 90, -90)
        g.heavy_bar(120, 295, 0)

    @reg("4", 630)
    def _(g):
        g.seg(385, CAP, 115, 245)
        g.seg(115, 245, 545, 245)
        g.seg(385, CAP, 385, 0, bottom_heavy=True)

    @reg("5", 590)
    def _(g):
        g.seg(475, CAP, 135, CAP)
        g.seg(135, CAP, 135, 385)
        g.arc(295, 195, 195, 195, 90, -115)

    @reg("6", 590)
    def _(g):
        g.seg(475, 665, 205, 305)
        g.arc(295, 195, 200, 195, 0, 360)

    @reg("7", 570)
    def _(g):
        g.seg(90, CAP, 495, CAP)
        g.seg(495, CAP, 225, 0)
        g.seg(185, 335, 385, 335)  # a cross stroke: never a 1

    @reg("8", 610)
    def _(g):
        g.arc(305, 525, 160, 175, 0, 360)
        g.arc(305, 180, 205, 180, 0, 360)

    @reg("9", 590)
    def _(g):
        g.arc(295, 510, 200, 190, 0, 360)
        g.seg(495, 510, 495, 45, bottom_heavy=True)
        g.arc(375, 45, 120, 105, 0, -180)

    # ---------------------------------------------------------- punctuation
    @reg(" ", 280)
    def _(g):
        pass

    @reg(".", 280)
    def _(g):
        g.dot(140, 35, 58)

    @reg(",", 280)
    def _(g):
        g.dot(145, 45, 55)
        g.seg(160, 30, 105, -95)

    @reg("!", 280)
    def _(g):
        g.seg(140, CAP, 140, 185, bottom_heavy=True)
        g.dot(140, 35, 58)

    @reg("?", 530)
    def _(g):
        g.arc(270, 545, 170, 160, 185, -48)
        g.seg(382, 425, 272, 215)
        g.dot(270, 35, 58)

    @reg("'", 240)
    def _(g):
        g.seg(135, CAP, 108, 555)

    @reg('"', 420)
    def _(g):
        g.seg(120, CAP, 93, 555)
        g.seg(300, CAP, 273, 555)

    @reg(":", 280)
    def _(g):
        g.dot(140, 330, 56)
        g.dot(140, 35, 56)

    @reg(";", 280)
    def _(g):
        g.dot(140, 345, 56)
        g.dot(145, 45, 53)
        g.seg(160, 30, 105, -95)

    @reg("-", 430)
    def _(g):
        g.seg(80, 300, 350, 300)

    @reg("\u2013", 530)
    def _(g):
        g.seg(70, 300, 460, 300)

    @reg("\u2014", 770)
    def _(g):
        g.seg(60, 300, 710, 300)

    @reg("(", 370)
    def _(g):
        g.arc(305, 350, 185, 430, 108, 252)

    @reg(")", 370)
    def _(g):
        g.arc(65, 350, 185, 430, 72, -72)

    @reg("[", 360)
    def _(g):
        g.seg(305, 725, 135, 725)
        g.seg(135, 725, 135, -25, bottom_heavy=True)
        g.heavy_bar(135, 305, -25)

    @reg("]", 360)
    def _(g):
        g.seg(55, 725, 225, 725)
        g.seg(225, 725, 225, -25, bottom_heavy=True)
        g.heavy_bar(55, 225, -25)

    @reg("/", 430)
    def _(g):
        g.seg(345, 725, 85, -25)

    @reg("\\", 430)
    def _(g):
        g.seg(85, 725, 345, -25)

    @reg("&", 690)
    def _(g):
        g.arc(320, 545, 120, 130, 0, 360)
        g.seg(435, 430, 145, 25)
        g.seg(305, 175, 520, 20)
        g.seg(520, 20, 445, 130)

    @reg("@", 800)
    def _(g):
        g.arc(375, 335, 315, 340, 25, 348)
        g.arc(365, 335, 135, 160, 0, 360, w=S * 0.82)
        g.seg(500, 495, 500, 200, w=S * 0.82)

    @reg("#", 650)
    def _(g):
        g.seg(250, 725, 205, -25)
        g.seg(455, 725, 410, -25)
        g.seg(95, 475, 565, 475)
        g.seg(85, 225, 555, 225)

    @reg("$", 570)
    def _(g):
        g.poly([(430, 600), (350, 640), (230, 630), (140, 565), (115, 460),
                (150, 370), (240, 315), (350, 265), (425, 195), (430, 100),
                (360, 20), (220, 5), (115, 45)])
        g.seg(285, 770, 285, -70)

    @reg("%", 780)
    def _(g):
        g.arc(175, 565, 115, 115, 0, 360)
        g.arc(605, 135, 115, 115, 0, 360)
        g.seg(650, 725, 130, -25)

    @reg("*", 450)
    def _(g):
        g.seg(225, 650, 225, 310)
        g.seg(95, 585, 355, 375)
        g.seg(355, 585, 95, 375)

    @reg("+", 490)
    def _(g):
        g.seg(245, 115, 245, 565)
        g.seg(80, 340, 410, 340)

    @reg("=", 490)
    def _(g):
        g.seg(80, 430, 410, 430)
        g.seg(80, 210, 410, 210)

    @reg("<", 490)
    def _(g):
        g.poly([(405, 565), (105, 340), (405, 115)])

    @reg(">", 490)
    def _(g):
        g.poly([(85, 565), (385, 340), (85, 115)])

    @reg("_", 570)
    def _(g):
        g.heavy_bar(60, 510, -65)

    @reg("~", 530)
    def _(g):
        g.arc(150, 330, 85, 55, 180, 360)
        g.arc(320, 330, 85, 55, 0, 180)
        g.seg(235, 330, 235, 330)

    @reg("^", 430)
    def _(g):
        g.poly([(85, 415), (215, 600), (345, 415)])

    @reg("`", 240)
    def _(g):
        g.seg(108, CAP, 152, 555)

    @reg("|", 240)
    def _(g):
        g.seg(120, 725, 120, -25, bottom_heavy=True)

    @reg("\u2026", 640)
    def _(g):
        g.dot(90, 35, 52)
        g.dot(320, 35, 52)
        g.dot(550, 35, 52)

    @reg("\u2019", 240)
    def _(g):
        g.seg(135, CAP, 108, 555)

    @reg("\u2018", 240)
    def _(g):
        g.seg(108, 555, 135, CAP)

    @reg("\u201c", 420)
    def _(g):
        g.seg(120, CAP, 93, 555)
        g.seg(300, CAP, 273, 555)

    @reg("\u201d", 420)
    def _(g):
        g.seg(93, 555, 120, CAP)
        g.seg(273, 555, 300, CAP)

    @reg("\u2022", 320)
    def _(g):
        g.dot(160, 320, 62)

    return G


def build(stroke, style_name, out_ttf, out_woff2):
    defs = glyphs(stroke)
    chars = sorted(defs.keys())
    glyph_names = {".notdef": ".notdef"}
    order = [".notdef"]
    for ch in chars:
        name = f"uni{ord(ch):04X}" if len(ch) == 1 else ch
        glyph_names[ch] = name
        order.append(name)

    fb = FontBuilder(1000, isTTF=True)
    fb.setupGlyphOrder(order)
    cmap = {ord(ch): glyph_names[ch] for ch in chars if len(ch) == 1}
    fb.setupCharacterMap(cmap)

    glyph_objs = {}
    metrics = {}
    # .notdef: an open box
    b = GlyphBuilder(stroke)
    b.poly([(90, 0), (90, 700), (520, 700), (520, 0), (90, 0)])
    glyph_objs[".notdef"] = b.to_glyph()
    metrics[".notdef"] = (610, 90)
    for ch in chars:
        adv, fn = defs[ch]
        b = GlyphBuilder(stroke)
        fn(b)
        glyph_objs[glyph_names[ch]] = b.to_glyph()
        metrics[glyph_names[ch]] = (adv, 0)

    fb.setupGlyf(glyph_objs)
    fb.setupHorizontalMetrics(metrics)
    fb.setupHorizontalHeader(ascent=840, descent=-340, lineGap=220)
    family = "Clarity"
    fb.setupNameTable({
        "familyName": family,
        "styleName": style_name,
        "uniqueFontIdentifier": f"Clarity {style_name}; Apexx Microcode",
        "fullName": f"{family} {style_name}",
        "psName": f"Clarity-{style_name}",
        "version": "Version 1.000",
        "copyright": "Copyright 2026 Apexx Microcode. An original typeface drawn for Autastic.",
        "manufacturer": "Apexx Microcode",
        "designer": "Apexx Microcode",
        "description": "An original dyslexia-friendly typeface: weighted bottoms, no mirrored letter pairs, wide open shapes.",
        "licenseDescription": "Made for Autastic and the Apexx Microcode apps.",
    })
    fb.setupOS2(
        sTypoAscender=840, sTypoDescender=-340, sTypoLineGap=220,
        usWinAscent=840, usWinDescent=340,
        sxHeight=500, sCapHeight=700,
    )
    fb.setupPost()
    font = fb.font
    font.save(out_ttf)
    font.flavor = "woff2"
    font.save(out_woff2)
    print("wrote", out_ttf, out_woff2)


if __name__ == "__main__":
    assets = sys.argv[1]
    build(118, "Regular", "/tmp/fontbuild/Clarity-Regular.ttf",
          f"{assets}/clarity-regular.woff2")
    build(172, "Bold", "/tmp/fontbuild/Clarity-Bold.ttf",
          f"{assets}/clarity-bold.woff2")
