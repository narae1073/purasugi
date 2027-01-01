"""방울 명조 임시 글리프: 방울의 뼈대에 명조의 붓놀림을 입힌 세리프체.

글자의 뼈대(bangul_glyphs.py)는 그대로 두고 획만 바꾼다. 소문자는 둥글고 대문자는 직각인 것도 같다.
  굵기    세로는 굵고 가로는 가늘다. 휘는 획은 기울여 쥔 납작한 펜(타원)으로 그은 것처럼 굵기가 흐른다 (↗ 가늘게, ↘ 굵게)
  부리    기둥 꼭대기는 붓이 들어온 자국처럼 왼쪽으로 삐친다. 라틴 소문자 l n의 깃발 세리프와 같은 모양이라 섞어 써도 어울린다
  발끝    기둥 아래는 받침 없이 오른쪽을 살짝 여민다
  맺음    가로획은 왼쪽에서 뾰족하게 들어와 오른쪽 끝에서 위로 도톰하게 맺는다
  방울점  ㅗ ㅜ ㅡ ㅔ처럼 말린 획의 끝은 둥근 점으로 맺는다 (라틴 a c f r의 끝처럼)
  다리    ㅅ ㅈ ㅊ의 왼다리는 굵게 내려와 가늘게 빠지고, 오른다리는 가늘게 나와 굵게 맺는다
높이는 같이 넣는 라틴 글자(Noto Serif CJK)에 맞춘다. 받침 있는 라틴식 세리프는 serif_glyphs.py에 따로 있다.
"""
import math

import pathops
from fontTools.misc.transform import Identity
from fontTools.pens.qu2cuPen import Qu2CuPen

import hand_glyphs as HG
import jamo as J
import spacing
from bangul_glyphs import OVER, UNIT, VOWELS, _Line, _bent, _box, _clip, _ellipse

LOWER_H, UPPER_H = 537, 728           # 대문자는 Noto Serif CJK의 H. 소문자는 x(516)보다 4% 높게 (까닭은 bangul_glyphs.LOWER_H)
ASCENDER, DESCENDER = 805, 260        # l, p
STEM = {True: 88, False: 80}          # 세로획
HAIR = {True: 46, False: 42}          # 가로획
TILT = math.radians(10)               # 펜을 기울인 각도
CAP_TOP = 935                         # 대문자 ㅎ의 모자, ㆁ의 꼬리가 솟는 한도 (줄 높이 950 안)
SIDEBEARING = {True: 70, False: 60}
NUDGE = {}
PAIR_NUDGE = {("ㄴ", "ㄱ"): -180, ("ㄴ", "ㅋ"): -50, ("ㅡ", "ㅅ"): -49, ("ㅅ", "ㅓ"): -93, ("ㅅ", "ㅔ"): -110, ("ㅅ", "ㄱ"): -92,
              ("ㅅ", "ㅂ"): -50, ("ㅅ", "ㄴ"): -30, ("ㅏ", "ㄱ"): -95, ("ㅇ", "ㅓ"): -37, ("ㄴ", "ㅓ"): -146, ("ㄴ", "ㅔ"): -91,
              ("ㅔ", "ㅡ"): 22, ("ㅁ", "ㅓ"): -44, ("ㅅ", "ㅏ"): 6, ("ㅔ", "ㅅ"): -30, ("ㅅ", "ㅐ"): -38, ("ㅗ", "ㅂ"): -29,
              ("ㄷ", "ㅏ"): 43, ("ㅗ", "ㄱ"): -65, ("ㅓ", "ㅇ"): 4, ("ㅏ", "ㄷ"): 14, ("ㅏ", "ㅌ"): 21, ("ㅇ", "ㅏ"): 22,
              ("ㅓ", "ㅎ"): 10, ("ㅈ", "ㅏ"): 29, ("ㅎ", "ㅏ"): 36, ("ㄴ", "ㅡ"): 14, ("ㄷ", "ㅡ"): 36, ("ㄹ", "ㅡ"): 21,
              ("ㅏ", "ㅏ"): 29, ("ㅣ", "ㅇ"): 7, ("ㅓ", "ㅏ"): 7, ("ㅎ", "ㅗ"): -58, ("ㄴ", "ㅎ"): -36, ("ㅁ", "ㄱ"): -44,
              ("ㅗ", "ㅎ"): -36, ("ㅅ", "ㅣ"): -22, ("ㅁ", "ㅔ"): -29, ("ㄹ", "ㅏ"): 22, ("ㅣ", "ㄹ"): 22, ("ㅁ", "ㅣ"): -29,
              ("ㅏ", "ㆁ"): 14, ("ㆁ", "ㅡ"): 21, ("ㅁ", "ㅏ"): 22, ("ㅁ", "ㅗ"): 7, ("ㅈ", "ㅡ"): 36, ("ㆁ", "ㄱ"): -36,
              ("ㅂ", "ㅏ"): 14, ("ㅣ", "ㄱ"): 22, ("ㅊ", "ㅏ"): 43, ("ㄴ", "ㅂ"): -72, ("ㅏ", "ㅂ"): -29, ("ㅣ", "ㆁ"): 29,
              ("ㅓ", "ㆁ"): 14, ("ㅓ", "ㄷ"): 7, ("ㄴ", "ㅣ"): -22, ("ㅣ", "ㅋ"): 29, ("ㅎ", "ㅡ"): 14, ("ㅈ", "ㅓ"): -65,
              ("ㅡ", "ㄴ"): -21, ("ㄱ", "ㄷ"): 14, ("ㅓ", "ㄹ"): 7, ("ㅇ", "ㅗ"): -29, ("ㄴ", "ㄴ"): -51, ("ㄴ", "ㅁ"): -51,
              ("ㅣ", "ㅍ"): 14, ("ㄱ", "ㅇ"): 7, ("ㄱ", "ㅎ"): 29, ("ㅐ", "ㄷ"): 14, ("ㅏ", "ㅁ"): -22}


def _join(*paths):
    out = pathops.Path()
    for p in paths:
        out = pathops.op(out, p, pathops.PathOp.UNION, clockwise=False)
    return out


class _Brush:
    """한 글자를 그리는 붓. 굵기와 끝 모양을 정해 두고 조각을 모은다."""

    def __init__(self, upper):
        self.T, self.t = STEM[upper], HAIR[upper]
        self.parts = []

    def nib(self, tilt=TILT):
        """세로획이 정확히 T, 가로획이 정확히 t가 되는 기울어진 타원 펜의 반지름 둘"""
        c2, s2 = math.cos(tilt) ** 2, math.sin(tilt) ** 2
        T2, t2 = (self.T / 2) ** 2, (self.t / 2) ** 2
        return math.sqrt((T2 * c2 - t2 * s2) / (c2 - s2)), math.sqrt((t2 * c2 - T2 * s2) / (c2 - s2))

    def half(self, dx, dy):
        """(dx, dy) 방향으로 긋는 획의 굵기 절반"""
        a, b = self.nib()
        n = math.atan2(dx, -dy) - TILT
        return math.hypot(a * math.cos(n), b * math.sin(n))

    def add(self, *paths):
        self.parts.extend(paths)
        return self

    def path(self):
        return _join(*self.parts)

    def shape(self, start, *segs):
        """점과 곡선으로 닫힌 도형 하나. segs: (x, y) 또는 (제어점1, 제어점2, 끝점)"""
        p = pathops.Path()
        p.moveTo(*start)
        for s in segs:
            p.lineTo(*s) if not isinstance(s[0], tuple) else p.cubicTo(*s[0], *s[1], *s[2])
        p.close()
        return self.add(pathops.simplify(p, clockwise=False))

    def flow(self, line, tilt=TILT, clip=None):
        """중심선을 타원 펜으로 긋는다: 펜이 원이 되는 좌표로 옮겨 고르게 긋고 되돌린다."""
        a, b = self.nib(tilt)
        k = 40                                        # 원의 반지름을 넉넉히 잡아 계산 오차를 줄인다
        to = Identity.scale(k / a, k / b).rotate(-tilt)
        p = line.p.transform(*to)
        p.stroke(2 * k, pathops.LineCap.BUTT_CAP, pathops.LineJoin.ROUND_JOIN, 4)
        p.convertConicsToQuads(0.05)
        p = pathops.simplify(p.transform(*to.inverse()), clockwise=False)
        return self.add(_clip(p, *clip) if clip else p)

    # ---- 끝 모양 ----
    def stem(self, x, y0, y1, beak=1.0, foot=True):
        """기둥. beak: 꼭대기 부리의 크기 (0이면 평평), foot: 발끝을 여민다"""
        T, h = self.T, self.T / 2
        l, r, k = x - h, x + h, T * beak
        if foot:
            bottom = [(r, y0 + 2.6 * T), ((r, y0 + 1.3 * T), (r - .10 * T, y0 + .5 * T), (r - .30 * T, y0)), (l + .05 * T, y0),
                      (l, y0 + 1.2 * T)]
        else:
            bottom = [(r, y0), (l, y0)]
        if beak:
            top = [(l, y1 - 1.15 * k), ((l - .03 * k, y1 - .88 * k), (l - .38 * k, y1 - .62 * k), (l - .92 * k, y1 - .40 * k)),
                   (l - .72 * k, y1), ((l - .20 * k, y1 - .04 * k), (r - .55 * k, y1 - .18 * k), (r - .10 * k, y1 - .36 * k)),
                   ((r - .03 * k, y1 - .39 * k), (r, y1 - .45 * k), (r, y1 - .56 * k))]
        else:
            top = [(l, y1), (r, y1)]
        return self.shape(*bottom, *top)

    def enter(self, x, y, dip=1.0):
        """가로획이 들어오는 왼쪽 끝. x: 뾰족한 끝, y: 중심선. 폭 1.5T까지 그린다. dip: 아래로 눌린 정도"""
        T, h, d = self.T, self.t / 2, .22 * self.T * dip
        return self.shape((x + .07 * T, y + h + .13 * T),
                          ((x + .30 * T, y + h + .03 * T), (x + .55 * T, y + h), (x + .9 * T, y + h)), (x + 1.5 * T, y + h),
                          (x + 1.5 * T, y - h),
                          ((x + 1.10 * T, y - h), (x + .95 * T, y - h - d), (x + .66 * T, y - h - d)),
                          ((x + .44 * T, y - h - d), (x + .20 * T, y - h + .12 * T), (x, y + h - .08 * T)))

    def leave(self, x, y, k=1.0):
        """가로획이 끝나는 오른쪽 맺음. x: 오른쪽 끝, y: 중심선. 왼쪽 1.8T부터 그린다. k: 솟는 정도"""
        T, h, u = self.T, self.t / 2, .26 * self.T * k
        return self.shape((x - 1.8 * T, y - h), (x - .26 * T, y - h),
                          ((x - .09 * T, y - h), (x, y - h + .08 * T), (x, y - h + .24 * T)),
                          ((x, y + h - .02 * T), (x - .14 * T, y + h + .72 * u), (x - .40 * T, y + h + u)),
                          ((x - .66 * T, y + h + .72 * u), (x - .95 * T, y + h), (x - 1.45 * T, y + h)), (x - 1.8 * T, y + h))

    def bar(self, x0, x1, y, enter=True, leave=True, dip=1.0, k=1.0):
        """가로획. 끝이 다른 획에 붙으면 enter/leave를 끈다"""
        h = self.t / 2
        self.add(_box(x0 + (self.T if enter else 0), y - h, x1 - (self.T if leave else 0), y + h))
        if enter:
            self.enter(x0, y, dip)
        if leave:
            self.leave(x1, y, k)
        return self

    def tick(self, c, y, w):
        """ㅊ ㅎ의 꼭지: 왼쪽에서 뾰족하게 들어와 도톰하게 끝나는 짧은 점획. c: 가운데, y: 아랫변, w: 길이"""
        T, x0, x1 = self.T, c - w / 2, c + w / 2
        return self.shape((x0 + .10 * T, y + .74 * T), ((x0 + .5 * T, y + .60 * T), (x1 - .7 * T, y + .60 * T), (x1 - .16 * T, y + .66 * T)),
                          ((x1 - .04 * T, y + .66 * T), (x1, y + .58 * T), (x1, y + .46 * T)), (x1, y + .16 * T),
                          ((x1, y + .05 * T), (x1 - .06 * T, y), (x1 - .18 * T, y)), (x0 + .78 * T, y),
                          ((x0 + .50 * T, y), (x0 + .24 * T, y + .28 * T), (x0, y + .56 * T)))

    def shoulder(self, x, y):
        """직각으로 꺾이는 오른쪽 위 모서리 (ㄱ). x: 기둥 중심선, y: 가로획 중심선"""
        T, h, H = self.T, self.T / 2, self.t / 2
        return self.shape((x + h, y - H - .8 * T), (x + h, y + H - .10 * T),
                          ((x + h - .08 * T, y + H + .12 * T), (x + .12 * T, y + H + .24 * T), (x + .02 * T, y + H + .28 * T)),
                          ((x - .20 * T, y + H + .14 * T), (x - .5 * T, y + H), (x - 1.0 * T, y + H)), (x - 1.0 * T, y - H),
                          (x - h, y - H), (x - h, y - H - .8 * T))

    def drop(self, end, ctrl, side, r=0.60):
        """말린 획 끝의 방울점. end: 획의 끝, ctrl: 그 앞의 제어점, side: 안쪽이 진행 방향의 오른쪽(+1)인지 왼쪽(-1)인지.
        점의 바깥쪽이 획의 바깥 변과 맞닿도록 안쪽으로 들여 놓는다"""
        dx, dy = end[0] - ctrl[0], end[1] - ctrl[1]
        n, r = math.hypot(dx, dy), r * self.T
        off = side * (r - self.half(dx, dy))
        return self.add(_ellipse(end[0] + dy / n * off, end[1] - dx / n * off, r, r))

    def ring(self, cx, cy, rx, ry):
        """ㅇ. rx, ry: 바깥 반지름"""
        ln = _Line(0, 0)
        ln.p = _ellipse(cx, cy, rx - self.T / 2, ry - self.t / 2)
        return self.flow(ln, tilt=math.radians(4))

    def leg(self, p0, c1, c2, p1, w0, w1, grow=1.0):
        """굵기가 w0에서 w1로 변하는 곡선 다리"""
        p = pathops.Path()
        HG._stroke_outline([(p0, c1, c2, p1)], 1, lambda u, _: w0 + (w1 - w0) * u ** grow)(p.getPen())
        return self.add(pathops.simplify(p, clockwise=False))


# ---------- 자음 ----------
def _mountain(b, c, y, half, start):
    """ㅅ의 두 다리. c: 가운데, y: 꼭대기, half: 발이 벌어진 폭의 절반, start: 왼다리가 기둥에서 이어지는 높이.
    발은 기준선 아래까지 늘여 두었다가 _outline에서 평평하게 자른다"""
    T = b.T
    foot = lambda side: ((c + side * half * .48, y * .30), (c + side * half * 1.045, -y * .026))
    b.leg((c, start), (c, y * .62), *foot(-1), T, T * .36, 1.2)
    b.leg((c + .02 * T, y * .62), (c + .10 * T, y * .50), *foot(1), T * .50, T * 1.06, .75)


def _consonant(j, upper):
    b = _Brush(upper)
    T, t = b.T, b.t
    H = UPPER_H if upper else LOWER_H
    s = H / UNIT
    top, bot, mid = H - t / 2, t / 2, H / 2 + (0 if upper else 8 * s)      # 가로획의 중심선
    w = 0.75 * H - T * .9                                                 # 기둥 중심선 사이의 폭
    l, r = -T / 2 - .55 * T, w + T / 2 + .25 * T                          # 가로획이 뻗는 왼쪽·오른쪽 끝
    R, r_bar, r_cup = 160 * s, 88 * s, 118 * s
    foot = 3 * T                                                          # 여민 발끝을 따로 그리는 높이

    if j in "ㄱㅋ":
        if upper:
            b.bar(l, w, top, leave=False).shoulder(w, top).stem(w, 0, top - t / 2, beak=0)
        else:
            b.enter(l, top).flow(_bent((l + 1.2 * T, top), (w, top, R), (w, foot - 10))).stem(w, 0, foot, beak=0)
        if j == "ㅋ":
            b.bar(l, w, mid, leave=False)
        return b.path()
    if j == "ㄴ":
        if upper:
            return b.stem(0, 0, H, foot=False).bar(0, r, bot, enter=False).path()
        return (b.stem(0, H - 1.5 * T, H, foot=False).flow(_bent((0, H - 1.4 * T), (0, bot, R), (r - 1.2 * T, bot)))
                .leave(r, bot).path())
    if j in "ㄷㅌ":
        if upper:
            b.bar(l, r, top).bar(0, r, bot, enter=False).stem(0, 0, H - t / 2, beak=0, foot=False)
        else:
            b.flow(_bent((r - 1.2 * T, top), (0, top, R), (0, bot, R), (r - 1.2 * T, bot))).leave(r, top).leave(r, bot)
        if j == "ㅌ":
            b.bar(0, r - .15 * T, mid, enter=False, k=.7)
        return b.path()
    if j == "ㄹ":
        if upper:
            b.bar(l, w, top, leave=False).shoulder(w, top).add(_box(w - T / 2, mid - t / 2, w + T / 2, top))
            b.add(_box(-T / 2, mid - t / 2, w, mid + t / 2)).add(_box(-T / 2, 0, T / 2, mid)).bar(0, r, bot, enter=False)
            return b.path()
        return (b.enter(l, top).flow(_bent((l + 1.2 * T, top), (w, top, r_bar), (w, mid, r_bar), (0, mid, r_bar),
                                           (0, bot, r_bar), (r - 1.2 * T, bot))).leave(r, bot).path())
    if j == "ㅂ":
        if upper:
            b.stem(0, 0, H, foot=False).stem(w, 0, H, foot=False).bar(0, w, bot, enter=False, leave=False)
        else:
            b.stem(0, H - 1.5 * T, H, foot=False).stem(w, H - 1.5 * T, H, foot=False)
            b.flow(_bent((0, H - 1.4 * T), (0, bot, r_cup), (w, bot, r_cup), (w, H - 1.4 * T)))
        return b.bar(0, w, mid, enter=False, leave=False).path()
    if j == "ㅁ":
        if upper:
            b.bar(l, w, top, leave=False).shoulder(w, top).stem(w, 0, top - t / 2, beak=0, foot=False)
            return b.stem(0, 0, H - t / 2, beak=0, foot=False).bar(0, w, bot, enter=False, leave=False).path()
        # 손으로 쓴 ㅁ(멤): 기둥에서 아치가 솟아 오른쪽을 돌고 2처럼 가로획에 닿는다
        apex, right, bow = 0.94 * H - t / 2, 384 * s, 306 * s
        x0, x1 = 118 * s, 470 * s
        b.stem(0, 0, H)
        b.flow(_Line(0, 215 * s).curve((45 * s, 345 * s), (130 * s, apex), (232 * s, apex))
               .curve((318 * s, apex), (right, bow + (apex - bow) * .55), (right, bow))
               .curve((right, bow - 92 * s), (300 * s, 150 * s), (x0 + 34 * s, bot + 4 * s)))
        b.add(_box(x0 + 5 * s, 0, x1 - T, t)).leave(x1, bot)
        return _clip(b.path(), -2 * T, 0, x1 + T, H)
    if j in "ㅅㅈㅊ":
        half = (0.85 * H - T) / 2
        c = half
        if j == "ㅅ":
            _mountain(b, c, H, half, H - 1.5 * T)
            b.stem(c, H - 1.6 * T, H, beak=.9, foot=False)
        else:
            _mountain(b, c, H, half, H - 1.2 * T)
            b.add(_box(c - T / 2, H - 1.3 * T, c + T / 2, top)).bar(-T * .7, 2 * half + T * .7, top)
            if j == "ㅊ":
                b.tick(c, H + .62 * T, 2.1 * T)
        return _clip(b.path(), -2 * T, 0, 2 * half + 2 * T, 2 * H)
    if j == "ㅍ":
        W = 0.92 * H - T
        b.bar(-T * .7, W + T * .7, top).bar(-T * .7, W + T * .7, bot, dip=.35)
        for x in (W * .28, W * .72):
            b.add(_box(x - T / 2, bot, x + T / 2, top))
        return b.path()
    if j in "ㅇㆁㅎ":
        rx = H / 2
        b.ring(rx, H / 2, rx + 4, H / 2 + OVER)
        if j == "ㆁ":
            b.stem(rx, H - t / 2, CAP_TOP if upper else ASCENDER, beak=.9, foot=False)
        elif j == "ㅎ":
            half, y = 0.44 * H, H + OVER + (28 if upper else 36) + t / 2
            b.bar(rx - half, rx + half, y).tick(rx, (CAP_TOP if upper else ASCENDER) - .74 * T, 2.1 * T)
        return b.path()
    raise KeyError(j)


# ---------- 모음 ----------
def _vowel(j, upper):
    b = _Brush(upper)
    T, t = b.T, b.t
    H = UPPER_H if upper else LOWER_H
    s = H / UNIT
    top = H if upper else ASCENDER
    low = 0 if upper else -DESCENDER
    foot = 3 * T

    if j == "ㅏ":
        w, peak, m = 322 * s, 305 * s, 1.28
        y0 = b.half(1, m) * math.hypot(1, m) - m * T / 2         # 오르막 아랫변이 기둥의 오른쪽 아래 모서리에서 시작하게
        b.stem(0, 0, top, foot=False)
        b.flow(_Line(-10, y0 - 10 * m).to(w * .46, y0 + m * w * .46)
               .curve((w * .66, y0 + m * w * .66), (w, peak * 1.14), (w, peak * .60)).to(w, min(foot, peak * .55) - 10))
        b.stem(w, 0, min(foot, peak * .55), beak=0)
        return _clip(b.path(), -2 * T, 0, w + T, top)
    if j == "ㅓ":                                      # ㅏ를 돌린 뼈대. 끝 모양은 돌리지 않고 제자리에 둔다
        w, peak, m = 322 * s, 305 * s, 1.28
        y0 = H - b.half(1, m) * math.hypot(1, m) + m * T / 2
        b.stem(w, low, H, beak=0)
        b.flow(_Line(w + 10, y0 + 10 * m).to(w * .54, y0 - m * w * .46)
               .curve((w * .34, y0 - m * w * .66), (0, H - peak * 1.14), (0, H - peak * .60)).to(0, H - 1.4 * T))
        b.stem(0, H - 1.5 * T, H, foot=False)
        return _clip(b.path(), -2 * T, low, w + T, H)
    if j == "ㅣ":
        return b.stem(0, 0, H).path()
    if j == "ㅡ":
        if upper:
            return b.bar(-T / 2 - .55 * T, 270 * s, top - t / 2).stem(0, 0, H - t / 2, beak=0).path()
        r, y = 112 * s, top - t / 2
        b.stem(0, 0, foot, beak=0)
        b.flow(_Line(0, foot - 10).to(0, y - r * 1.15).curve((0, y - r * .45), (r * .42, y), (r * 1.08, y))
               .curve((r * 1.45, y), (r * 1.72, y - 12 * s), (r * 1.84, y - 46 * s)))
        return b.drop((r * 1.84, y - 46 * s), (r * 1.72, y - 12 * s), 1).path()
    if j == "ㅗ":
        W, y, c = 452 * s, H + OVER - t / 2, 215 * s
        b.bar(-T * .1, W, t / 2, dip=.35)
        end, ctrl = (c + 118 * s, y - 78 * s), (c + 98 * s, y - 24 * s)
        b.flow(_Line(*end).curve(ctrl, (c + 48 * s, y), (c - 2 * s, y))
               .curve((c - 78 * s, y), (c - 116 * s, y - 52 * s), (c - 96 * s, y - 130 * s))
               .curve((c - 72 * s, y - 215 * s), (c + 12 * s, y - 250 * s), (c + 12 * s, t / 2)))
        return b.drop(end, ctrl, 1).path()
    if j == "ㅜ":
        y = H - t / 2
        corner, waist = (340 * s, y), (186 * s, 282 * s)
        dx, dy = corner[0] - waist[0], corner[1] - waist[1]
        low = t / 2 - OVER                            # 배의 바닥 (둥그니 넘친다)
        end, ctrl = (22 * s, low + 66 * s), (44 * s, low + 14 * s)
        b.bar(-T * .35, corner[0], y, leave=False)
        b.flow(_Line(corner[0] + dx * .3, y + dy * .3).to(waist[0] + dx * .30, waist[1] + dy * .30)
               .curve((waist[0] + dx * .05, waist[1] + dy * .05), (waist[0] + 4 * s, 250 * s), (232 * s, 236 * s))
               .curve((322 * s, 208 * s), (348 * s, 176 * s), (348 * s, 140 * s))
               .curve((348 * s, 62 * s), (262 * s, low), (160 * s, low))
               .curve((104 * s, low), ctrl, end), clip=(-2 * T, -OVER, 600 * s, H))
        return b.drop(end, ctrl, 1).path()
    if j == "ㅐ":
        w, y = 322 * s, H / 2 + (0 if upper else 8 * s)
        return b.stem(0, 0, H).stem(w, 0, H).bar(0, w, y, enter=False, leave=False).path()
    if j == "ㅔ":
        y, x = H - t / 2, 168 * s
        if upper:
            w = 392 * s
            return (b.bar(-T * .6, w, y, leave=False).shoulder(w, y).stem(x, 0, y, beak=0)
                    .stem(w, 0.36 * H, y - t / 2, beak=0).path())
        y += OVER
        end, ctrl = (366 * s, y - 268 * s), (400 * s, y - 246 * s)
        b.leg((-8 * s, y - 66 * s), (44 * s, y - 16 * s), (112 * s, y), (198 * s, y), .30 * T, t)
        b.flow(_Line(190 * s, y).to(198 * s, y).curve((342 * s, y), (412 * s, y - 78 * s), (412 * s, y - 176 * s))
               .curve((412 * s, y - 212 * s), ctrl, end))
        b.stem(x, low, y, beak=0)
        return b.drop(end, ctrl, 1).path()
    raise KeyError(j)


def _outline(jamo, upper, pen):
    path = (_vowel if jamo in VOWELS else _consonant)(jamo, upper)
    path.draw(Qu2CuPen(pen, max_err=0.8, all_cubic=True))


_spaced = spacing.Spaced([j for j, _ in J.BASE], _outline, SIDEBEARING, {False: LOWER_H, True: UPPER_H}, NUDGE, PAIR_NUDGE)
draw, kerning = _spaced.draw, _spaced.kerning
