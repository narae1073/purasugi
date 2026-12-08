"""갈고리 꼬리 임시 글리프.

손으로 흘려 쓸 때 모음이 ㄱ·ㄴ으로 읽히는 문제(ㅏ→ㄴ, ㅓ→ㄱ 등)를 줄이기 위한 스타일.
  - 자음: 고딕과 같음 (직선, 각진 끝)
  - 모음: 기둥 끝이 왼쪽으로 감기는 갈고리(j처럼). ㄴ의 오른쪽으로 꺾인 발과 반대 방향이다.
          획의 자유로운 끝은 모두 둥글다. ㅗ의 꼭지는 위에서 오른쪽으로 감기고, ㅜ는 가로대 아래 J 모양.
곡선은 원호로 만들어(동심원 호 두 개 = 정확한 굵기) 윤곽이 깨끗하고 편집기에서 고치기 쉽다.
"""
import math

import pathops

import placeholder_glyphs as SANS
from placeholder_glyphs import UPPER_H, LOWER_H, STROKE

SIDEBEARING = SANS.SIDEBEARING
K = 0.5523  # 원을 3차 베지어로 근사하는 상수 (90도당)


# ---------- 기본 도형: 각각 따로 정리한 뒤 합친다 (방향이 다른 윤곽끼리 구멍을 내지 않도록) ----------
def _piece(draw):
    p = pathops.Path()
    draw(p.getPen())
    return pathops.simplify(p, clockwise=False)


def _segment(p0, p1, sw):
    """끝이 평평한 직선 획"""
    (x0, y0), (x1, y1) = p0, p1
    L = math.hypot(x1 - x0, y1 - y0)
    nx, ny = -(y1 - y0) / L * sw / 2, (x1 - x0) / L * sw / 2
    pts = [(x0 + nx, y0 + ny), (x1 + nx, y1 + ny), (x1 - nx, y1 - ny), (x0 - nx, y0 - ny)]

    def d(pen):
        pen.moveTo(pts[0])
        for q in pts[1:]:
            pen.lineTo(q)
        pen.closePath()
    return _piece(d)


def _dot(c, r):
    """원 (둥근 획 끝)"""
    x, y = c
    k = K * r

    def d(pen):
        pen.moveTo((x + r, y))
        pen.curveTo((x + r, y + k), (x + k, y + r), (x, y + r))
        pen.curveTo((x - k, y + r), (x - r, y + k), (x - r, y))
        pen.curveTo((x - r, y - k), (x - k, y - r), (x, y - r))
        pen.curveTo((x + k, y - r), (x + r, y - k), (x + r, y))
        pen.closePath()
    return _piece(d)


def _arc_points(cx, cy, r, a0, a1):
    """중심 (cx,cy), 반지름 r, 각도 a0→a1(도)의 원호를 90도 이하 베지어 조각들로"""
    n = max(1, math.ceil(abs(a1 - a0) / 90))
    segs = []
    for i in range(n):
        t0 = math.radians(a0 + (a1 - a0) * i / n)
        t1 = math.radians(a0 + (a1 - a0) * (i + 1) / n)
        k = 4 / 3 * math.tan((t1 - t0) / 4)
        p0 = (cx + r * math.cos(t0), cy + r * math.sin(t0))
        p3 = (cx + r * math.cos(t1), cy + r * math.sin(t1))
        p1 = (p0[0] - k * r * math.sin(t0), p0[1] + k * r * math.cos(t0))
        p2 = (p3[0] + k * r * math.sin(t1), p3[1] - k * r * math.cos(t1))
        segs.append((p0, p1, p2, p3))
    return segs


def _arc(c, r, a0, a1, sw):
    """굵기 sw인 원호 획 (중심선 반지름 r). 바깥 호 → 안쪽 호(역방향)로 닫는다"""
    cx, cy = c
    outer = _arc_points(cx, cy, r + sw / 2, a0, a1)
    inner = _arc_points(cx, cy, r - sw / 2, a1, a0)

    def d(pen):
        pen.moveTo(outer[0][0])
        for _, p1, p2, p3 in outer:
            pen.curveTo(p1, p2, p3)
        pen.lineTo(inner[0][0])
        for _, p1, p2, p3 in inner:
            pen.curveTo(p1, p2, p3)
        pen.closePath()
    return _piece(d)


def _pt(c, r, a):
    return (c[0] + r * math.cos(math.radians(a)), c[1] + r * math.sin(math.radians(a)))


# ---------- 획 조합 ----------
class _Glyph:
    def __init__(self, H, sw):
        self.H, self.sw, self.parts = H, sw, []

    def line(self, p0, p1, round_ends=(True, True)):
        self.parts.append(_segment(p0, p1, self.sw))
        for p, rnd in zip((p0, p1), round_ends):
            if rnd:
                self.parts.append(_dot(p, self.sw / 2))

    def hook(self, x, top, r, sweep=110, round_top=True):
        """x에서 top부터 내려와 바닥에서 왼쪽으로 감기는 기둥. 호의 가장 낮은 곳이 기준선에 닿는다"""
        sw = self.sw
        turn_y = sw / 2 + r                      # 호가 시작되는 높이
        c = (x - r, turn_y)                      # 호의 중심 (기둥 왼쪽)
        self.line((x, top), (x, turn_y), (round_top, False))
        self.parts.append(_arc(c, r, 0, -sweep, sw))       # 0°(기둥 끝)에서 시계 방향으로 감김
        self.parts.append(_dot(_pt(c, r, -sweep), sw / 2))

    def curl_up(self, x, bottom, top, r, sweep=110):
        """x에서 bottom부터 올라가 꼭대기에서 오른쪽으로 감기는 꼭지 (ㅗ). 호 꼭대기가 top"""
        sw = self.sw
        turn_y = top - r
        c = (x + r, turn_y)
        self.line((x, bottom), (x, turn_y), (False, False))
        self.parts.append(_arc(c, r, 180, 180 - sweep, sw))
        self.parts.append(_dot(_pt(c, r, 180 - sweep), sw / 2))

    def union(self):
        path = pathops.Path()
        for p in self.parts:
            path = pathops.op(path, p, pathops.PathOp.UNION, clockwise=False)
        return path


def _vowel(j, H, sw):
    g = _Glyph(H, sw)
    top, mid = H - sw / 2, H * 0.55        # 기둥 꼭대기 중심선, 짧은 획 높이
    R, r_small = H * 0.26, H * 0.19        # 갈고리 반지름 (ㅐㅔ처럼 기둥이 둘이면 작게)
    stub, bar = H * 0.42, H * 0.86
    if j == "ㅣ":
        g.hook(0, top, R)
    elif j == "ㅏ":
        g.hook(0, top, R)
        g.line((0, mid), (stub, mid), (False, True))
    elif j == "ㅓ":
        g.line((-stub, mid), (0, mid), (True, False))
        g.hook(0, top, R)
    elif j == "ㅗ":
        g.line((0, sw / 2), (bar, sw / 2))
        g.curl_up(bar / 2, sw / 2, H * 0.62, H * 0.16)
    elif j == "ㅜ":
        g.line((0, top), (bar, top))
        g.hook(bar / 2, top, R, round_top=False)
    elif j == "ㅡ":
        g.line((0, H / 2), (bar, H / 2))
    elif j == "ㅐ":
        gap = H * 0.5
        g.hook(0, top, r_small)
        g.line((0, mid), (gap, mid), (False, False))
        g.line((gap, top), (gap, sw / 2))
    elif j == "ㅔ":
        gap = H * 0.5
        g.line((0, mid), (stub, mid), (True, False))
        g.line((stub, top), (stub, sw / 2))
        g.hook(stub + gap, top, r_small)
    else:
        raise KeyError(j)
    return g.union()


class _Shift:
    def __init__(self, out, dx): self.out, self.dx = out, dx
    def moveTo(self, p): self.out.moveTo((p[0] + self.dx, p[1]))
    def lineTo(self, p): self.out.lineTo((p[0] + self.dx, p[1]))
    def curveTo(self, *ps): self.out.curveTo(*[(p[0] + self.dx, p[1]) for p in ps])
    def qCurveTo(self, *ps): self.out.qCurveTo(*[(p[0] + self.dx, p[1]) if p else None for p in ps])
    def closePath(self): self.out.closePath()
    def endPath(self): self.out.endPath()


VOWELS = set("ㅏㅓㅗㅜㅡㅣㅐㅔ")


def draw(jamo: str, upper: bool, pen) -> int:
    if jamo not in VOWELS:
        return SANS.draw(jamo, upper, pen)       # 자음은 고딕 그대로
    H = UPPER_H if upper else LOWER_H
    path = _vowel(jamo, H, STROKE)
    xmin, _, xmax, _ = path.bounds
    sb = SIDEBEARING[upper]
    path.draw(_Shift(pen, sb - xmin))
    return round(xmax - xmin + 2 * sb)
