"""손글씨(펜) 임시 글리프.

갈고리 스타일의 원칙(자음은 각지게, 모음은 왼쪽으로 감기는 갈고리)을 펜으로 쓴 것처럼 그린다.
  - 획을 쓰는 순서대로 중심선을 정의한다. ㄱ·ㄴ·ㄹ처럼 한 획으로 쓰는 글자는 꺾임까지 한 획이고,
    꺾이는 곳은 살짝 둥글린다(펜이 방향을 바꾸는 자리)
  - 필압: 획 시작은 조금 가늘고, 가운데가 굵고, 펜을 떼는 끝은 가늘게 빠진다
  - 오른쪽으로 기울임, 직선은 살짝 휘고 점 위치가 조금씩 흔들림 (글자마다 고정된 난수 → 늘 같은 모양)
윤곽은 중심선을 잘게 나눈 3차 베지어 조각들을 굵기만큼 양옆으로 밀어 만든다 (곡선 그대로라 윤곽이 매끄럽다).
"""
import math
import random
import zlib

import pathops

from placeholder_glyphs import UPPER_H, LOWER_H

PEN = {True: 77, False: 72}          # 기본 펜 굵기 (대문자, 소문자)
SIDEBEARING = {True: 63, False: 52}
SLANT = math.tan(math.radians(9))     # 오른쪽 기울기
WOBBLE = 0.018                        # 점 흔들림 (단위 상자 비율)
BOW = 0.025                           # 직선이 휘는 정도
CORNER = 0.07                         # 꺾임을 둥글리는 반지름 (단위 상자 비율)

# ---------- 획 정의 (단위 상자: x 0..1, y 0..1이 글자 높이. 쓰는 순서대로) ----------
# 각 획은 명령 목록: ("M",x,y) 시작, ("L",x,y) 직선, ("C",x1,y1,x2,y2,x,y) 곡선, ("O",cx,cy,r) 원 한 바퀴


def _hook(x, top=1.0):
    """x에서 내려와 바닥에서 왼쪽으로 감기는 기둥 (갈고리 모음)"""
    return [("M", x, top), ("L", x, 0.3), ("C", x, 0.0, x - 0.17, -0.03, x - 0.44, 0.07)]


SHAPES = {
    # 자음 (폭 비율, 획들)
    "ㄱ": (0.72, [[("M", .03, .97), ("L", .97, 1), ("L", .9, 0)]]),
    "ㄴ": (0.72, [[("M", .05, 1), ("L", .04, .02), ("L", .98, 0)]]),
    "ㄷ": (0.72, [[("M", .05, .99), ("L", .95, 1)], [("M", .05, 1), ("L", .04, .02), ("L", .98, 0)]]),
    "ㄹ": (0.72, [[("M", .04, 1), ("L", .95, 1), ("L", .94, .52), ("L", .05, .5), ("L", .05, .02), ("L", .98, 0)]]),
    "ㅁ": (0.78, [[("M", .04, 1), ("L", .04, 0)], [("M", .04, 1), ("L", .96, 1), ("L", .95, 0)], [("M", .04, 0), ("L", .96, .01)]]),
    "ㅂ": (0.74, [[("M", .04, 1), ("L", .04, 0)], [("M", .95, 1), ("L", .95, 0)], [("M", .04, .5), ("L", .95, .52)], [("M", .04, 0), ("L", .96, .01)]]),
    "ㅅ": (0.84, [[("M", .55, 1), ("C", .48, .62, .32, .25, .02, 0)], [("M", .43, .56), ("L", .98, 0)]]),
    "ㅇ": (0.95, [[("O", .5, .5, .5)]]),
    "ㆁ": (0.95, [[("M", .48, 1.55), ("L", .5, .98)], [("O", .5, .5, .5)]]),   # 꼬리를 내려긋고 원을 돈다
    "ㅈ": (0.84, [[("M", .04, 1), ("L", .92, 1)], [("M", .55, .99), ("C", .48, .62, .32, .25, .02, 0)], [("M", .43, .56), ("L", .98, 0)]]),
    "ㅊ": (0.84, [[("M", .42, 1.05), ("L", .58, .92)], [("M", .04, .8), ("L", .92, .8)], [("M", .55, .79), ("C", .48, .5, .32, .2, .02, 0)], [("M", .43, .45), ("L", .98, 0)]]),
    "ㅋ": (0.72, [[("M", .03, .97), ("L", .97, 1), ("L", .9, 0)], [("M", .08, .5), ("L", .92, .52)]]),
    "ㅌ": (0.72, [[("M", .05, .99), ("L", .95, 1)], [("M", .05, .5), ("L", .93, .51)], [("M", .05, 1), ("L", .04, .02), ("L", .98, 0)]]),
    "ㅍ": (0.88, [[("M", .02, 1), ("L", .98, 1)], [("M", .3, .98), ("L", .32, .03)], [("M", .7, .98), ("L", .68, .03)], [("M", .02, 0), ("L", .98, .01)]]),
    "ㅎ": (0.84, [[("M", .4, 1.05), ("L", .58, .93)], [("M", .08, .8), ("L", .92, .81)], [("O", .5, .3, .3)]]),
    # 모음: 갈고리
    "ㅣ": (0.32, [_hook(.62)]),
    "ㅏ": (0.5, [_hook(.46), [("M", .46, .56), ("L", 1, .58)]]),
    "ㅓ": (0.52, [[("M", 0, .56), ("L", .56, .58)], _hook(1)]),
    "ㅗ": (0.86, [[("M", .82, .72), ("C", .68, .82, .5, .78, .5, .52), ("L", .5, .04)], [("M", 0, 0), ("L", 1, .02)]]),
    "ㅜ": (0.86, [[("M", 0, 1), ("L", 1, 1.01)], [("M", .52, 1), ("L", .52, .32), ("C", .52, 0, .36, -.03, .12, .07)]]),
    "ㅡ": (0.86, [[("M", 0, .5), ("L", 1, .52)]]),
    "ㅐ": (0.62, [_hook(.44), [("M", .44, .56), ("L", 1, .57)], [("M", 1, 1), ("L", 1, 0)]]),
    "ㅔ": (0.68, [[("M", 0, .56), ("L", .5, .57)], [("M", .5, 1), ("L", .5, 0)], _hook(1)]),
}


# 대문자 ㆁ의 꼬리는 줄 높이를 넘지 않게 짧다
UPPER_SHAPES = {"ㆁ": (0.95, [[("M", .48, 1.32), ("L", .5, .98)], [("O", .5, .5, .5)]])}


# ---------- 중심선: 명령 → 3차 베지어 조각들 (font 단위) ----------
def _centerline(cmds, X, Y, rng, unit, corner=CORNER, wobble=WOBBLE, bow=BOW):
    """흔들림·휨·꺾임 둥글리기를 적용해 [(p0,p1,p2,p3), ...] 로 만든다"""
    jit = lambda: rng.uniform(-wobble, wobble) * unit
    if cmds[0][0] in ("O", "Ocw"):
        _, cx, cy, r = cmds[0]
        c = (X(cx) + jit(), Y(cy) + jit())
        rx, ry = r * (X(1) - X(0)), r * (Y(1) - Y(0))
        start = 100 + rng.uniform(-10, 10)
        if cmds[0][0] == "Ocw":   # 흘림체 ㅇ: 바닥에서 시작해 반시계로 한 바퀴 돌고 오른쪽 아래로 빠져나감
            return _ellipse_arc(c, rx, ry, 270, 270 + 400)
        return _ellipse_arc(c, rx, ry, start, start + 375)   # 한 바퀴보다 조금 더 → 펜 끝이 겹침

    # 점 목록과 각 구간 종류
    pts, kinds = [], []
    for c in cmds:
        if c[0] == "M":
            pts.append((X(c[1]) + jit(), Y(c[2]) + jit()))
        elif c[0] == "L":
            pts.append((X(c[1]) + jit(), Y(c[2]) + jit())); kinds.append(("L",))
        else:
            _, x1, y1, x2, y2, x, y = c
            pts.append((X(x) + jit(), Y(y) + jit())); kinds.append(("C", (X(x1), Y(y1)), (X(x2), Y(y2))))

    segs = []
    for i, k in enumerate(kinds):
        a, b = pts[i], pts[i + 1]
        if k[0] == "C":
            segs.append([a, k[1], k[2], b])
        else:  # 직선 → 살짝 휜 곡선
            dx, dy = b[0] - a[0], b[1] - a[1]
            L = math.hypot(dx, dy) or 1
            bow_d = rng.uniform(-bow, bow) * L
            nx, ny = -dy / L * bow_d, dx / L * bow_d
            segs.append([a, (a[0] + dx / 3 + nx, a[1] + dy / 3 + ny), (a[0] + 2 * dx / 3 + nx, a[1] + 2 * dy / 3 + ny), b])

    # 직선-직선 꺾임을 둥글린다: 꺾이는 점 앞뒤를 잘라 작은 곡선으로 잇는다
    out = []
    for i, s in enumerate(segs):
        if out and kinds[i][0] == "L" and kinds[i - 1][0] == "L":
            prev = out[-1]
            r = min(corner * unit, _len(prev) * 0.35, _len(s) * 0.35)
            p_cut = _point_back(prev, r)
            s_cut = _point_fwd(s, r)
            vertex = s[0]
            prev[3] = p_cut
            prev[2] = _lerp(prev[2], p_cut, 0.5)
            out.append([p_cut, _lerp(p_cut, vertex, 0.6), _lerp(s_cut, vertex, 0.6), s_cut])
            s = [s_cut, _lerp(s[1], s_cut, 0.3), s[2], s[3]]
        out.append(list(s))
    return [tuple(s) for s in out]


def _len(s): return math.hypot(s[3][0] - s[0][0], s[3][1] - s[0][1])
def _lerp(a, b, t): return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
def _point_back(s, r): return _lerp(s[3], s[0], r / (_len(s) or 1))
def _point_fwd(s, r): return _lerp(s[0], s[3], r / (_len(s) or 1))


def _ellipse_arc(c, rx, ry, a0, a1):
    n = max(1, math.ceil(abs(a1 - a0) / 90))
    out = []
    for i in range(n):
        t0 = math.radians(a0 + (a1 - a0) * i / n); t1 = math.radians(a0 + (a1 - a0) * (i + 1) / n)
        k = 4 / 3 * math.tan((t1 - t0) / 4)
        p0 = (c[0] + rx * math.cos(t0), c[1] + ry * math.sin(t0))
        p3 = (c[0] + rx * math.cos(t1), c[1] + ry * math.sin(t1))
        p1 = (p0[0] - k * rx * math.sin(t0), p0[1] + k * ry * math.cos(t0))
        p2 = (p3[0] + k * rx * math.sin(t1), p3[1] - k * ry * math.cos(t1))
        out.append((p0, p1, p2, p3))
    return out


# ---------- 굵기가 변하는 펜으로 윤곽 만들기 ----------
def _split(s, t=0.5):
    p0, p1, p2, p3 = s
    a, b, c = _lerp(p0, p1, t), _lerp(p1, p2, t), _lerp(p2, p3, t)
    d, e = _lerp(a, b, t), _lerp(b, c, t)
    m = _lerp(d, e, t)
    return (p0, a, d, m), (m, e, c, p3)


def _width(s, base):
    """필압: 시작 0.85, 가운데 1.15, 끝 0.6배쯤"""
    return base * (0.85 + 0.3 * math.sin(math.pi * s)) * (1 - 0.3 * s ** 4)


def _unit(v):
    L = math.hypot(*v) or 1
    return (v[0] / L, v[1] / L)


def _stroke_outline(segs, base, width=None, caps=None):
    """caps=None이면 한 덩어리 윤곽(조각마다 4개로 나눔, 양 끝 둥글게).
    caps=(시작, 끝)이면 받은 조각을 더 나누지 않고, 각 끝을 둥글게 할지 평평하게 할지 정한다 (_stroke_pieces용)"""
    width = width or _width
    if caps is None:
        pieces = []
        for s in segs:
            a, b = _split(s)
            for h in (a, b):
                pieces.extend(_split(h))
        caps = (True, True)
    else:
        pieces = list(segs)
    lens = [_len(p) for p in pieces]
    total = sum(lens) or 1
    left, right, acc = [], [], 0.0
    first_t = last_t = (1.0, 0.0)
    first_d = last_d = base / 2
    for p, L in zip(pieces, lens):
        s0, s1 = acc / total, (acc + L) / total
        acc += L
        p0, p1, p2, p3 = p
        t0 = _unit((p1[0] - p0[0], p1[1] - p0[1]) if p1 != p0 else (p2[0] - p0[0], p2[1] - p0[1]))
        t3 = _unit((p3[0] - p2[0], p3[1] - p2[1]) if p3 != p2 else (p3[0] - p1[0], p3[1] - p1[1]))
        n0, n3 = (-t0[1], t0[0]), (-t3[1], t3[0])
        d0, d3 = width(s0, base) / 2, width(s1, base) / 2
        d1, d2 = d0 + (d3 - d0) / 3, d0 + 2 * (d3 - d0) / 3
        off = lambda q, n, d, sg: (q[0] + sg * n[0] * d, q[1] + sg * n[1] * d)
        left.append((off(p0, n0, d0, 1), off(p1, n0, d1, 1), off(p2, n3, d2, 1), off(p3, n3, d3, 1)))
        right.append((off(p0, n0, d0, -1), off(p1, n0, d1, -1), off(p2, n3, d2, -1), off(p3, n3, d3, -1)))
        if len(left) == 1:
            first_t, first_d = t0, d0
        last_t, last_d = t3, d3
    end, start = pieces[-1][3], pieces[0][0]

    def draw(pen):
        pen.moveTo(left[0][0])
        for _, a, b, c in left:                      # 왼쪽 가장자리: 시작 → 끝
            pen.curveTo(a, b, c)
        if caps[1]:
            _cap(pen, end, last_t, last_d)           # 끝 둥근 마무리 (왼쪽 → 오른쪽)
        else:
            pen.lineTo(right[-1][3])
        for r0, r1, r2, _ in reversed(right):        # 오른쪽 가장자리: 끝 → 시작 (조각을 뒤집어서)
            pen.curveTo(r2, r1, r0)
        if caps[0]:
            _cap(pen, start, (-first_t[0], -first_t[1]), first_d)   # 시작 둥근 마무리
        pen.closePath()
    return draw


def _stroke_pieces(segs, base, width=None, splits=3):
    """_stroke_outline과 같은 획을, 짧은 조각 여러 개의 윤곽으로 나눠 그린다 (그리는 함수들의 목록).

    한 덩어리 윤곽은 곡선이 펜 굵기의 절반보다 급하게 휘는 곳에서 안쪽 가장자리가 접혀
    작은 홈·쐐기가 생긴다. 조각을 짧게(거의 직선) 하면 접힐 수 없고, 조각들을 합치면 매끄럽다.
    조각 사이 이음매에는 원을 하나씩 놓아 방향이 꺾이는 곳의 바깥쪽 틈을 메운다."""
    width = width or _width
    pieces = [s for s in segs]
    for _ in range(splits):
        pieces = [h for p in pieces for h in _split(p)]
    lens = [_len(p) for p in pieces]
    total = sum(lens) or 1
    draws, acc = [], 0.0
    for i, (p, L) in enumerate(zip(pieces, lens)):
        s0, s1 = acc / total, (acc + L) / total
        acc += L
        first, last = i == 0, i == len(pieces) - 1
        span = lambda s, s0=s0, s1=s1: s0 + (s1 - s0) * s     # 조각 안의 위치 → 획 전체 위치
        w = lambda s, b, span=span: width(span(s), b)
        draws.append(_stroke_outline([p], base, w, caps=(first, last)))
        if not last:   # 이음매 원
            r = width(s1, base) / 2
            draws.append(lambda pen, c=p[3], r=r: _circle(pen, c, r))
    return draws


def _circle(pen, c, r):
    x, y = c
    k = 0.5523 * r
    pen.moveTo((x + r, y))
    pen.curveTo((x + r, y + k), (x + k, y + r), (x, y + r))
    pen.curveTo((x - k, y + r), (x - r, y + k), (x - r, y))
    pen.curveTo((x - r, y - k), (x - k, y - r), (x, y - r))
    pen.curveTo((x + k, y - r), (x + r, y - k), (x + r, y))
    pen.closePath()


def _cap(pen, c, t, r):
    """중심 c, 진행 방향 t인 끝에 반원을 그린다 (왼쪽 가장자리 → 앞 → 오른쪽 가장자리)"""
    n = (-t[1], t[0])
    k = 0.5523 * r
    p_left = (c[0] + n[0] * r, c[1] + n[1] * r)
    tip = (c[0] + t[0] * r, c[1] + t[1] * r)
    p_right = (c[0] - n[0] * r, c[1] - n[1] * r)
    pen.curveTo((p_left[0] + t[0] * k, p_left[1] + t[1] * k), (tip[0] + n[0] * k, tip[1] + n[1] * k), tip)
    pen.curveTo((tip[0] - n[0] * k, tip[1] - n[1] * k), (p_right[0] + t[0] * k, p_right[1] + t[1] * k), p_right)


# ---------- 조립 ----------
class _Shift:
    def __init__(self, out, dx): self.out, self.dx = out, dx
    def moveTo(self, p): self.out.moveTo((p[0] + self.dx, p[1]))
    def lineTo(self, p): self.out.lineTo((p[0] + self.dx, p[1]))
    def curveTo(self, *ps): self.out.curveTo(*[(p[0] + self.dx, p[1]) for p in ps])
    def qCurveTo(self, *ps): self.out.qCurveTo(*[(p[0] + self.dx, p[1]) if p else None for p in ps])
    def closePath(self): self.out.closePath()
    def endPath(self): self.out.endPath()


def draw(jamo: str, upper: bool, pen) -> int:
    wf, strokes = (upper and UPPER_SHAPES.get(jamo)) or SHAPES[jamo]
    H = UPPER_H if upper else LOWER_H
    base = PEN[upper]
    W = max(wf * H, base)
    rng = random.Random(zlib.crc32(f"{jamo}{upper}".encode()))
    # 단위 상자 → font 단위. 획 중심선이 상자 안쪽에 오도록 펜 굵기 절반만큼 들임
    X = lambda u: base / 2 + u * (W - base)
    Y = lambda v: base / 2 + v * (H - base)
    path = pathops.Path()
    for cmds in strokes:
        segs = _centerline(cmds, X, Y, rng, H)
        # 기울이기 (y에 비례해 x를 민다) — 베지어 제어점에 적용해도 곡선이 그대로 유지됨
        segs = [tuple((x + y * SLANT, y) for x, y in s) for s in segs]
        piece = pathops.Path()
        _stroke_outline(segs, base)(piece.getPen())
        path = pathops.op(path, pathops.simplify(piece, clockwise=False), pathops.PathOp.UNION, clockwise=False)
    xmin, _, xmax, _ = path.bounds
    sb = SIDEBEARING[upper]
    path.draw(_Shift(pen, sb - xmin))
    return round(xmax - xmin + 2 * sb)
