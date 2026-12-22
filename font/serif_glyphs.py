"""세리프 임시 자모 글리프.

고딕(placeholder_glyphs.py)과 같은 획 뼈대(SHAPES)를 쓰되, 라틴 세리프체의 원리로 그린다.
  - 굵기 대비: 세로획 굵게, 가로획 가늘게, 사선은 ↘ 굵게 / ↙ 가늘게, ㅇ은 좌우 굵고 위아래 가늘게
  - 세리프: 다른 획에 붙지 않은 '자유로운 끝'에만 붙인다
      세로획·사선 끝 → 가로 받침(슬래브, 세로획에는 곡선 브래킷)
      가로획 끝      → 부리 모양 돌기 (E·F의 팔 끝처럼). 위쪽 가로획은 아래로, 아래쪽은 위로, 가운데는 양쪽
조각들을 겹쳐 그린 뒤 하나의 윤곽으로 합친다(skia-pathops).
"""
import math

import pathops

from placeholder_glyphs import SHAPES, _ellipse

# 높이 구역: Noto Serif 실측값에 맞춤 (함께 쓰는 라틴과 같은 크기로 보이도록)
LOWER_H = 516      # 소문자 몸통 (x-height)
UPPER_H = 728      # 대문자 높이 (cap height)
ASCENDER = 805     # b d h k l 높이
DESCENDER = 260    # p q g 깊이

# 굵기
STEM = {True: 88, False: 82}       # 굵은 획 (Noto Serif 실측: 대문자 88, 소문자 82)
HAIR = {True: 34, False: 32}       # 가는 획 (Noto Serif 실측: 33–35)

# 소문자는 라틴처럼 위아래 공간도 쓴다. 원칙은 '키 = 모음':
#   위로 솟음  : ㅏ ㅓ ㅣ ㅐ ㅔ 기둥(l·b·d처럼), ㅗ 꼭지, ㅊ·ㅎ 꼭지(i의 점·t 머리처럼), ㆁ 꼬리(자음 중 혼자 끝까지)
#   아래로 내려감: ㅜ 꼭지(p·q처럼)
#   몸통 안    : 나머지 자음과 ㅡ.  ㄱ·ㅋ은 일부러 내리지 않는다 — 내려가면 ㅜ와 윤곽이 같아짐
# 좌표의 "A"·"D"·"TK"·"UT"는 그리는 시점에 위 높이로 바뀐다 (A=어센더, D=디센더, TK=꼭지 끝, UT=대문자 ㆁ 꼬리 끝)
L, O, A, D, TK, UT = "l", "o", "A", "D", "TK", "UT"
# 세로 모음 폭은 세리프 전용 (고딕 SHAPES보다 넓게). 세리프 받침이 양옆으로 나가서 좁으면 기둥끼리 붙어 보인다.
# ㅔ는 첫 기둥을 왼쪽으로 옮겨 두 기둥 사이 빈 공간을 확보한다.
# bar: 짧은 가로획의 높이. 소문자는 x-height 선에 두어 ㄱ·ㄷ의 윗획과 같은 선에 오게 한다 (t의 가로획처럼).
# 다만 수학적으로 같은 높이면 위로 솟는 기둥 옆에 붙은 가로획이 조금 높아 보여서(착시),
# BAR_DROP만큼 내려 눈으로 보기에 나란하게 맞춘다 (시각 보정, 가로획 두께 32의 1/4).
BAR_DROP = 8
def _vowels(top, bar):
    return {
        "ㅏ": (0.6, [(L, 0, 0, 0, top), (L, 0, bar, 1, bar)]),
        "ㅓ": (0.6, [(L, 1, 0, 1, top), (L, 0, bar, 1, bar)]),
        "ㅐ": (0.8, [(L, 0, 0, 0, top), (L, 0, bar, 1, bar), (L, 1, 0, 1, top)]),
        "ㅔ": (1.0, [(L, 0, bar, .4, bar), (L, .4, 0, .4, top), (L, 1, 0, 1, top)]),
    }


UPPER_SHAPES = {**_vowels(1, .5), "ㆁ": (1.0, [(O, .5, .5, .5), (L, .5, 1, .5, UT)])}
LOWER_SHAPES = {
    **_vowels(A, 1 - BAR_DROP / (LOWER_H - HAIR[False])),
    "ㅣ": (0.0, [(L, 0, 0, 0, A)]),
    "ㅗ": (0.9, [(L, 0, 0, 1, 0), (L, .5, 0, .5, A)]),
    "ㅜ": (0.9, [(L, 0, 1, 1, 1), (L, .5, 1, .5, D)]),
    "ㅊ": (0.85, [(L, .5, TK, .5, 1), (L, 0, 1, 1, 1), (L, .5, 1, 0, 0), (L, .5, 1, 1, 0)]),
    "ㅎ": (0.85, [(L, .5, TK, .5, 1), (L, .1, 1, .9, 1), (O, .5, .4, .4)]),
    "ㆁ": (1.0, [(O, .5, .5, .5), (L, .5, 1, .5, A)]),
}

# 굵기 (대문자, 소문자)
SIDEBEARING = {True: 55, False: 45}
EPS = 1e-6


def _is_vertical(s): return abs(s[1] - s[3]) < EPS
def _is_horizontal(s): return abs(s[2] - s[4]) < EPS


def _on_segment(p, s, tol=0.02):
    (px, py), (x1, y1, x2, y2) = p, s[1:]
    dx, dy = x2 - x1, y2 - y1
    L2 = dx * dx + dy * dy
    t = max(0.0, min(1.0, ((px - x1) * dx + (py - y1) * dy) / L2))
    return math.hypot(px - (x1 + t * dx), py - (y1 + t * dy)) < tol


def _free(p, me, strokes):
    """끝점 p가 다른 획(직선/원)에 닿아 있지 않으면 자유로운 끝."""
    for s in strokes:
        if s is me:
            continue
        if s[0] == "l" and _on_segment(p, s):
            return False
        if s[0] == "o":
            _, cx, cy, r = s
            if abs(math.hypot(p[0] - cx, p[1] - cy) - r) < 0.03:
                return False
    return True


def _poly(pen, pts):
    pen.moveTo(pts[0])
    for p in pts[1:]:
        pen.lineTo(p)
    pen.closePath()


def _rect(pen, x0, y0, x1, y1):
    _poly(pen, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)])


def _fillet(pen, corner, dx, dy, ex, ey):
    """세로획 옆 브래킷: corner에서 가로로 ex, 세로로 ey 만큼의 오목한 곡선 삼각형."""
    cx, cy = corner
    a, c = (cx + dx * ex, cy), (cx, cy + dy * ey)
    pen.moveTo(corner)
    pen.lineTo(a)
    pen.curveTo((cx + dx * ex * 0.35, cy), (cx, cy + dy * ey * 0.35), c)
    pen.closePath()


def _beak(pen, x_end, y_edge, outward, down, length, width):
    """가로획 끝 부리 돌기. x_end: 획 바깥 끝, outward: +1(오른쪽 끝)/-1(왼쪽 끝), down: 돌기 방향."""
    sy = -1 if down else 1
    tip = (x_end, y_edge + sy * length)
    root = (x_end - outward * width, y_edge)
    pen.moveTo((x_end, y_edge))
    pen.lineTo(tip)
    pen.curveTo((x_end - outward * width * 0.15, y_edge + sy * length * 0.35),
                (x_end - outward * width * 0.55, y_edge), root)
    pen.closePath()


def draw(jamo: str, upper: bool, pen) -> int:
    wf, strokes = (UPPER_SHAPES if upper else LOWER_SHAPES).get(jamo, SHAPES[jamo])
    H = UPPER_H if upper else LOWER_H
    T, t = STEM[upper], HAIR[upper]
    W = max(wf * H, T)
    slab_ext = T * 0.55              # 받침이 획 밖으로 나가는 길이
    beak_len, beak_w = T * 0.95, T * 0.7

    def X(u): return T / 2 + u * (W - T)
    def Y(v): return t / 2 + v * (H - t)

    # "A"·"D"·"TK" → 세로획 끝 가장자리가 정확히 그 높이에 오는 v 값
    edge_v = {"A": (ASCENDER - t) / (H - t), "D": -DESCENDER / (H - t),
              "TK": (H + (ASCENDER - H) * 0.6 - t) / (H - t), "UT": (H + 190 - t) / (H - t)}
    strokes = [tuple(edge_v.get(c, c) if isinstance(c, str) and c in edge_v else c for c in st) for st in strokes]

    path = pathops.Path()
    pp = path.getPen()

    for s in strokes:
        if s[0] == "o":
            _, cx, cy, r = s
            rx, ry = r * (W - T), r * (H - t)
            _ellipse(pp, X(cx), Y(cy), rx + T / 2, ry + t / 2)
            _ellipse(pp, X(cx), Y(cy), rx - T / 2, ry - t / 2, clockwise=True)
            continue

        _, u1, v1, u2, v2 = s
        ends = [(u1, v1), (u2, v2)]

        if _is_vertical(s):
            x = X(u1)
            lo, hi = sorted((v1, v2))
            y0, y1 = Y(lo) - t / 2, Y(hi) + t / 2
            _rect(pp, x - T / 2, y0, x + T / 2, y1)
            short = (hi - lo) < 0.7              # 짧은 획(ㅗ·ㅜ의 꼭지 등)은 받침을 작게
            ext = slab_ext * (0.6 if short else 1)
            for (u, v) in ends:
                if not _free((u, v), s, strokes):
                    continue
                at_bottom = v == lo
                ys = y0 if at_bottom else y1 - t
                _rect(pp, x - T / 2 - ext, ys, x + T / 2 + ext, ys + t)
                edge_y = ys + t if at_bottom else ys
                dy = 1 if at_bottom else -1
                for side in (-1, 1):
                    _fillet(pp, (x + side * T / 2, edge_y), side, dy, ext * 0.9, T * 0.5)

        elif _is_horizontal(s):
            y = Y(v1)
            a, b = sorted((u1, u2))
            x0, x1 = X(a) - T / 2, X(b) + T / 2
            _rect(pp, x0, y - t / 2, x1, y + t / 2)
            for (u, v) in ends:
                if not _free((u, v), s, strokes):
                    continue
                outward = 1 if u == b else -1
                x_end = x1 if outward == 1 else x0
                if v >= 0.75:     # 위쪽 가로획 → 아래로
                    _beak(pp, x_end, y - t / 2, outward, True, beak_len, beak_w)
                elif v <= 0.25:   # 아래쪽 가로획 → 위로
                    _beak(pp, x_end, y + t / 2, outward, False, beak_len, beak_w)
                else:             # 가운데 → 양쪽으로 작게
                    _beak(pp, x_end, y - t / 2, outward, True, beak_len * 0.6, beak_w * 0.8)
                    _beak(pp, x_end, y + t / 2, outward, False, beak_len * 0.6, beak_w * 0.8)

        else:  # 사선: 끝을 수평으로 자른 평행사변형
            p1 = (X(u1), 0 if v1 == 0 else H if v1 == 1 else Y(v1))
            p2 = (X(u2), 0 if v2 == 0 else H if v2 == 1 else Y(v2))
            top, bot = (p1, p2) if p1[1] > p2[1] else (p2, p1)
            going_right = bot[0] > top[0]           # ↘ 굵게, ↙ 가늘게
            w = T if going_right else t * 1.4
            sin = abs(top[1] - bot[1]) / math.hypot(top[0] - bot[0], top[1] - bot[1])
            hw = (w / 2) / sin
            bu, bv = (u1, v1) if bot is p1 else (u2, v2)
            tu, tv = (u2, v2) if bot is p1 else (u1, v1)
            tx = top[0]
            if not going_right and not _free((tu, tv), s, strokes):
                # 가는 획의 바깥 모서리를 굵은 획의 바깥 모서리에 맞춰 꼭짓점의 홈을 없앤다 (A의 꼭짓점처럼)
                tx -= (T / 2) / sin - hw
            _poly(pp, [(bot[0] - hw, bot[1]), (bot[0] + hw, bot[1]), (tx + hw, top[1]), (tx - hw, top[1])])
            if bv == 0 and _free((bu, bv), s, strokes):
                _rect(pp, bot[0] - hw - slab_ext * 0.8, 0, bot[0] + hw + slab_ext * 0.8, t)

    path = pathops.simplify(path, clockwise=False)
    xmin, _, xmax, _ = path.bounds
    sb = SIDEBEARING[upper]
    dx = sb - xmin

    class _Shift:
        def __init__(self, out): self.out = out
        def moveTo(self, p): self.out.moveTo((p[0] + dx, p[1]))
        def lineTo(self, p): self.out.lineTo((p[0] + dx, p[1]))
        def curveTo(self, *ps): self.out.curveTo(*[(p[0] + dx, p[1]) for p in ps])
        def qCurveTo(self, *ps): self.out.qCurveTo(*[(p[0] + dx, p[1]) if p else None for p in ps])
        def closePath(self): self.out.closePath()
        def endPath(self): self.out.endPath()

    path.draw(_Shift(pen))
    return round(xmax - xmin + 2 * sb)
