"""방울 임시 글리프: 둥글린 자음 + 손으로 쓴 풀어쓰기 모음.

모음 여덟 자는 종이에 펜으로 쓴 원안(2026-12)을 고딕 굵기로 옮긴 것이다. 원안의 높이는 같이 쓴 ㄱ을 자로 삼아 쟀고,
손글씨의 기울기는 곧게 선 자음에 맞춰 세웠다.

  ㅏ  어센더까지 솟은 기둥. 바닥에서 꺾어 올라가 낮은 언덕을 넘어 내려온다
  ㅓ  ㅏ를 180° 돌린 모양. 그릇을 지나 꼭대기에서 꺾어 디센더까지 내려간다
  ㅡ  꼭대기가 오른쪽으로 휜 기둥 (어센더까지)
  ㅗ  x높이로 줄인 ㅡ를 땅(가로획) 위에 세운 모양
  ㅜ  가로획 끝에서 꺾어 허리가 들어갔다가 왼쪽으로 말리는 모양
  ㅣ  x높이의 짧은 기둥
  ㅐ  곧은 기둥 둘을 왼쪽 아래에서 오른쪽 위로 잇는 사선 (И)
  ㅔ  둥근 지붕에 기둥이 매달려 디센더까지 내려간다. 지붕 오른쪽 끝은 중간에서 멈춰 안으로 살짝 말린다
대문자는 어센더·디센더 없이 대문자 높이 안에서 같은 모양으로 그린다. ㅡ와 ㅔ만 직각으로 꺾는다 (ㅡ는 키릴 Г 모양).

자음은 고딕의 폭과 획 구성을 그대로 두고 꺾이는 모서리를 둥글린다. ㅍ ㅇ ㆁ은 고딕 그대로다.
ㄱ ㄴ ㄷ ㄹ ㅁ ㅂ ㅋ ㅌ은 소문자만 둥글고 대문자는 직각이다 (라틴 E와 e처럼).
  ㄱ ㄴ ㄷ ㄹ ㅂ ㅋ ㅌ   반원까지는 가지 않게, 모서리 사이에 곧은 부분을 남긴다
  ㅅ ㅈ ㅊ      두 다리가 꼭대기에서 곧게 내려오다 양옆으로 휘어 벌어진다
  ㅊ           산은 ㅅ과 똑같고 가로획은 ㅈ과 같은 높이다. 꼭지는 그 위에 뜬 짧은 가로획
  ㅎ           동그라미는 ㅇ과 똑같고, 모자(가로획과 그 위의 짧은 가로획)를 그 위에 쓴다 (꼭대기는 어센더, 대문자는 948)
  ㅁ           손으로 쓴 ㅁ 일곱 개의 펜 길을 평균 낸 뒤 다듬은 모양 (히브리어 멤 מ에서 출발). 정확히 수직인 기둥에서
               아치가 솟아 오른쪽을 돌고, 왼쪽 아래로 내려와 정확히 수평인 가로선과 2처럼 만난다

높이와 굵기는 고딕과 같고, 어센더와 디센더는 같이 들어 있는 라틴 글자(Noto Sans CJK)의 l과 p에 맞춘다.
코드의 치수는 소문자 높이가 500(UNIT)일 때의 값이고 s를 곱해 키운다.
중심선(직선·3차 곡선)에 skia로 굵기를 입히고, 이차 곡선을 3차 곡선으로 바꿔 넣는다.
"""
import math
from functools import lru_cache

import pathops
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.qu2cuPen import Qu2CuPen

import jamo as J
import placeholder_glyphs as SANS
import spacing
from placeholder_glyphs import UPPER_H, LOWER_H, STROKE

UNIT = 500                            # 아래 도형 치수의 기준이 되는 소문자 높이
ASCENDER = 796                        # 소문자 기둥 꼭대기 (라틴 l)
DESCENDER = 229                       # 소문자 ㅓㅔ 기둥이 내려가는 깊이 (라틴 p)
HAT_STROKE = 78                       # ㅊ ㅎ의 꼭지와 ㅎ의 모자. 가로획이 겹겹이 쌓이므로 조금 가늘게
TICK_GAP, TICK_W = 62, 0.42           # 꼭지(짧은 가로획)와 그 아래 가로획 사이의 틈, 가로획에 대한 꼭지의 길이
HAT = {False: (HAT_STROKE, 35, TICK_GAP),  # ㅎ의 모자: (굵기, 동그라미와의 틈, 꼭지와의 틈). 꼭지 윗변이 어센더에 닿는다
       True: (70, 25, 50)}            # 대문자는 줄 높이(950)를 넘지 않게 더 촘촘히
SIDEBEARING = {True: 84, False: 71}   # 곧은 기둥 옆 여백의 목표. 글자별 여백과 커닝은 여기서 계산한다 (spacing.py)
NUDGE = {("ㅔ", False): (-22, 0),     # 계산된 여백에 눈으로 보고 더하는 값: (자모, 대문자?) → (왼쪽, 오른쪽)
         ("ㅡ", True): (0, 31)}
# 이 쌍의 커닝에만 더하는 값. 소문자 기준이고 대문자끼리는 키에 맞춰 커진다
PAIR_NUDGE = {("ㄴ", "ㄱ"): -125, ("ㄴ", "ㅋ"): -76, ("ㅡ", "ㅅ"): -40, ("ㅅ", "ㅓ"): -35}
VOWELS = set("ㅏㅓㅗㅜㅡㅣㅐㅔ")
ROUNDED = set("ㄱㄴㄷㄹㅁㅂㅅㅈㅊㅋㅌㅎ")
SQUARE_CAPS = set("ㄱㄴㄷㄹㅁㅂㅋㅌ")         # 대문자는 직각 (고딕 대문자 그대로)


# ---------- 중심선 → 윤곽 ----------
class _Line:
    """중심선 하나. 메서드를 이어 붙여 그린다 (끝은 평평)."""

    def __init__(self, x, y):
        self.p = pathops.Path()
        self.p.moveTo(x, y)
        self.cur = (x, y)

    def to(self, x, y):
        self.p.lineTo(x, y)
        self.cur = (x, y)
        return self

    def curve(self, c1, c2, end):
        self.p.cubicTo(*c1, *c2, *end)
        self.cur = end
        return self

    def outline(self, sw):
        q = pathops.Path()
        q.addPath(self.p)
        q.stroke(sw, pathops.LineCap.BUTT_CAP, pathops.LineJoin.ROUND_JOIN, 4)
        q.convertConicsToQuads()
        return q


def _bent(*pts):
    """꺾은선. 점이 (x, y, r)이면 그 모서리를 r만큼 앞뒤에서 잘라 원호로 잇는다."""
    ln = _Line(*pts[0])
    for i in range(1, len(pts)):
        x, y, *r = pts[i]
        if not r:
            ln.to(x, y)
            continue
        r = r[0]
        (ax, ay), (bx, by) = pts[i - 1][:2], pts[i + 1][:2]
        d0, d1 = math.hypot(x - ax, y - ay), math.hypot(bx - x, by - y)
        ux, uy, vx, vy = (x - ax) / d0, (y - ay) / d0, (bx - x) / d1, (by - y) / d1
        turn = math.acos(max(-1, min(1, ux * vx + uy * vy)))
        k = r * (1 - 4 / 3 * math.tan(turn / 4) / math.tan(turn / 2))     # 꼭짓점에서 제어점까지
        ln.to(x - ux * r, y - uy * r)
        ln.curve((x - ux * k, y - uy * k), (x + vx * k, y + vy * k), (x + vx * r, y + vy * r))
    return ln


def _union(lines, sw):
    path = pathops.Path()
    for ln in lines:
        path = pathops.op(path, ln.outline(sw), pathops.PathOp.UNION, clockwise=False)
    return path


def _box(x0, y0, x1, y1):
    box = pathops.Path()
    box.moveTo(x0, y0)
    box.lineTo(x1, y0)
    box.lineTo(x1, y1)
    box.lineTo(x0, y1)
    box.close()
    return box


def _clip(path, x0, y0, x1, y1):
    """상자 밖으로 삐져나온 사선 끝을 평평하게 자른다."""
    return pathops.op(path, _box(x0, y0, x1, y1), pathops.PathOp.INTERSECTION, clockwise=False)


# ---------- 자음 ----------
def _tick(c, half, y):
    """ㅊ ㅎ의 꼭지: 가로획(가운데 c, 반폭 half) 위에 뜬 짧은 가로획의 중심선"""
    return _Line(c - half * TICK_W, y).to(c + half * TICK_W, y)


def _consonant(j, upper):
    """둥글린 자음의 윤곽."""
    sw, h = STROKE, STROKE / 2
    H = UPPER_H if upper else LOWER_H
    s = H / UNIT
    top, mid = H - h, H / 2                           # 위 가로획, 가운데 가로획의 중심선
    w = 0.75 * H - sw                                 # 고딕과 같은 폭 (세로획 중심선 사이)
    # 모서리 반지름. 완전한 반원(ㄷ 210, ㄹ 105, ㅂ 147)의 80%쯤이라 가운데에 곧은 부분이 남는다
    R, r_bar, r_cup = 160 * s, 84 * s, 116 * s        # ㄱㄴㄷㅋㅌ, ㄹ, ㅂ

    if j == "ㄱ":
        return _union([_bent((-h, top), (w, top, R), (w, 0))], sw)
    if j == "ㅋ":
        return _union([_bent((-h, top), (w, top, R), (w, 0)), _bent((-h, mid), (w, mid))], sw)
    if j == "ㄴ":
        return _union([_bent((0, H), (0, h, R), (w + h, h))], sw)
    if j in "ㄷㅌ":
        lines = [_bent((w + h, top), (0, top, R), (0, h, R), (w + h, h))]
        if j == "ㅌ":
            lines.append(_bent((0, mid), (w + h - 10 * s, mid)))
        return _union(lines, sw)
    if j == "ㄹ":
        return _union([_bent((-h, top), (w, top, r_bar), (w, mid, r_bar),
                             (0, mid, r_bar), (0, h, r_bar), (w + h, h))], sw)
    if j == "ㅂ":
        return _union([_bent((0, H), (0, h, r_cup), (w, h, r_cup), (w, H)),
                       _bent((0, mid + 10 * s), (w, mid + 10 * s))], sw)
    if j == "ㅎ":                                      # ㅇ 그대로에 모자를 띄워 씌운다
        ring = pathops.Path()
        SANS.draw("ㅇ", upper, ring.getPen())
        x0, _, x1, _ = ring.bounds
        c, half, (t, gap, tick_gap) = (x0 + x1) / 2, 0.85 * H / 2, HAT[upper]      # 가로획의 폭은 ㅅ ㅈ ㅊ과 같다
        y = H + gap + t / 2
        hat = _union([_Line(c - half, y).to(c + half, y), _tick(c, half, y + t + tick_gap)], t)
        return pathops.op(ring, hat, pathops.PathOp.UNION, clockwise=False)
    if j in "ㅅㅈㅊ":
        w = 0.85 * H - sw
        c, y = w / 2, top if j == "ㅈ" else H             # 두 다리가 갈라지는 꼭대기. ㅊ의 산은 ㅅ과 같다
        lines = []
        for side in (-1, 1):
            foot, bend = (c + side * c, 0), (c + side * c * .48, y * .30)
            dx, dy = foot[0] - bend[0], foot[1] - bend[1]
            lines.append(_Line(c, y).curve((c, y * .62), bend, foot)
                         .to(foot[0] + dx * .5, foot[1] + dy * .5))       # 기준선 아래까지 늘였다가 자른다
        if j != "ㅅ":                                  # ㅊ의 가로획은 ㅈ과 같은 높이. 꼭지만 몸통 위에 뜬다
            lines.append(_bent((-h, top), (w + h, top)))
        path = _clip(_union(lines, sw), -100 * s, 0, w + 100 * s, H)
        if j == "ㅊ":
            tick = _tick(c, w / 2 + h, H + TICK_GAP + HAT_STROKE / 2).outline(HAT_STROKE)
            path = pathops.op(path, tick, pathops.PathOp.UNION, clockwise=False)
        return path
    if j == "ㅁ":                                      # 손으로 쓴 ㅁ 일곱 개의 평균을 다듬은 것
        apex, right, bow = 0.936 * H - h, 380 * s, 298 * s       # 아치 꼭대기, 오른쪽 끝과 그 높이
        x0, x1 = 112 * s, 440 * s                                # 아래 가로선의 왼쪽·오른쪽 끝
        a = math.radians(37)                                     # 사선이 가로선에 닿는 각도
        cos, sin = math.cos(a), math.sin(a)
        # 사선의 윗변이 가로선 왼쪽 끝의 윗모서리를 지나게 한다 (숫자 2의 왼쪽 아래처럼)
        qx, qy = x0 + h * sin, sw - h * cos
        vy = qy + (right - qx) * sin / cos                       # 사선을 늘이면 오른쪽 끝 수직선과 만나는 높이
        bend = 165 * s                                           # 그 만나는 점에서 굽이가 끝나는 곳까지
        arch = (_Line(0, 200 * s).curve((45 * s, 335 * s), (125 * s, apex), (228 * s, apex))
                .curve((312 * s, apex), (right, bow + (apex - bow) * .55), (right, bow))
                .curve((right, bow - (bow - vy) * .72), (right - bend * .42 * cos, vy - bend * .42 * sin),
                       (right - bend * cos, vy - bend * sin))
                .to(qx - 90 * cos, qy - 90 * sin))
        two = pathops.op(_clip(arch.outline(sw), -h, 0, right + h, H),       # 사선이 왼쪽·아래로 삐져나온 부분을
                         _box(h, -10, x0, qy + 40), pathops.PathOp.DIFFERENCE, clockwise=False)      # 잘라 낸다
        return pathops.op(_union([_Line(0, 0).to(0, H), _Line(x0, h).to(x1, h)], sw), two,
                          pathops.PathOp.UNION, clockwise=False)
    raise KeyError(j)


# ---------- 모음 ----------
def _vowel(j, upper):
    """모음 하나의 윤곽."""
    sw, h = STROKE, STROKE / 2
    H = UPPER_H if upper else LOWER_H
    s = H / UNIT                                      # 도형 치수를 실제 크기로 키우는 비율
    top = H if upper else ASCENDER                    # ㅏㅡ 기둥 꼭대기
    low = 0 if upper else -DESCENDER                  # ㅓㅔ 기둥 바닥 (대문자는 기준선)

    if j in "ㅏㅓ":
        # ㅏ를 그리고, ㅓ는 180° 돌린다. ㅓ의 기둥 길이는 디센더에 맞춘다
        length = top if j == "ㅏ" else H - low
        w, peak, m = 320 * s, 300 * s, 1.28           # 언덕의 폭, 높이(중심선), 오르막 기울기
        y0 = h * ((1 + m * m) ** .5 - m)              # 오르막 아랫변이 기둥의 바닥 모서리에서 시작하는 높이
        path = _clip(_union([
            _Line(0, 0).to(0, length),
            _Line(-20, y0 - 20 * m).to(w * .5, y0 + m * w * .5)
            .curve((w * .68, y0 + m * w * .68), (w, peak * 1.12), (w, peak * .52)).to(w, 0),
        ], sw), -h, 0, w + h, length)
        return path if j == "ㅏ" else path.transform(-1, 0, 0, -1, 0, H)
    if j == "ㅣ":
        return _union([_Line(0, 0).to(0, H)], sw)
    if j == "ㅡ":
        if upper:                                     # 대문자는 직각 (키릴 Г). 오른쪽이 트여 있어 ㄱ보다 좁게
            return _union([_Line(0, 0).to(0, H), _Line(-h, H - h).to(260 * s, H - h)], sw)
        r, y = 105 * s, top - h
        return _union([_Line(r + 90 * s, y - 75 * s).curve((r + 75 * s, y - 20 * s), (r + 45 * s, y), (r, y))
                       .curve((r * .4, y), (0, y - r * .4), (0, y - r)).to(0, 0)], sw)
    if j == "ㅗ":
        W, y, c = 440 * s, H - h, 215 * s             # c = 기둥이 땅에 닿는 자리
        return _union([
            _Line(0, h).to(W, h),
            _Line(c + 115 * s, y - 100 * s).curve((c + 90 * s, y - 30 * s), (c + 45 * s, y), (c - 5 * s, y))
            .curve((c - 75 * s, y), (c - 115 * s, y - 50 * s), (c - 95 * s, y - 125 * s))
            .curve((c - 70 * s, y - 215 * s), (c + 10 * s, y - 240 * s), (c + 10 * s, h)),
        ], sw)
    if j == "ㅜ":
        y = H - h
        corner, waist = (330 * s, y), (185 * s, 270 * s)
        dx, dy = corner[0] - waist[0], corner[1] - waist[1]
        return _clip(_union([
            _Line(0, y).to(corner[0], y),
            _Line(corner[0] + dx * .5, corner[1] + dy * .5).to(waist[0] + dx * .35, waist[1] + dy * .35)
            .curve((waist[0] + dx * .08, waist[1] + dy * .08), (waist[0] - 5 * s, 235 * s), (235 * s, 215 * s))
            .curve((330 * s, 180 * s), (325 * s, h), (165 * s, h))
            .curve((105 * s, h), (55 * s, h + 12 * s), (10 * s, h + 45 * s)),
        ], sw), -100, 0, 500 * s, H)
    if j == "ㅐ":
        # 곧은 기둥 둘을 사선으로 잇는다. 사선의 아랫변은 왼쪽 기둥 바닥 모서리에서, 윗변은 오른쪽 기둥 꼭대기 모서리에서 시작
        w = 350 * s
        a = math.atan2(H, w - sw) - math.asin(sw / math.hypot(w - sw, H))
        dx, dy = math.cos(a) * H, math.sin(a) * H
        return _clip(_union([
            _Line(0, 0).to(0, H),
            _Line(w / 2 - dx, H / 2 - dy).to(w / 2 + dx, H / 2 + dy),
            _Line(w, 0).to(w, H),
        ], sw), -h, 0, w + h, H)
    if j == "ㅔ":
        y, x = H - h, 165 * s                         # x = 매달린 기둥 자리
        if upper:                                     # 대문자는 직각. 지붕 오른쪽 끝이 곧게 내려오다 중간에서 멈춘다
            w = 390 * s
            return _union([_Line(0, y).to(w + h, y), _Line(x, y).to(x, 0), _Line(w, y).to(w, 0.38 * H)], sw)
        return _union([
            _Line(0, y - 55 * s).curve((55 * s, y - 15 * s), (110 * s, y), (195 * s, y))
            .curve((340 * s, y), (400 * s, y - 80 * s), (400 * s, y - 185 * s))
            .curve((400 * s, y - 235 * s), (385 * s, y - 265 * s), (340 * s, y - 285 * s)),
            _Line(x, y).to(x, low),
        ], sw)
    raise KeyError(j)


class _Shift:
    def __init__(self, out, dx): self.out, self.dx = out, dx
    def moveTo(self, p): self.out.moveTo((p[0] + self.dx, p[1]))
    def lineTo(self, p): self.out.lineTo((p[0] + self.dx, p[1]))
    def curveTo(self, *ps): self.out.curveTo(*[(p[0] + self.dx, p[1]) for p in ps])
    def qCurveTo(self, *ps): self.out.qCurveTo(*[(p[0] + self.dx, p[1]) if p else None for p in ps])
    def closePath(self): self.out.closePath()
    def endPath(self): self.out.endPath()


def _outline(jamo, upper, pen):
    """여백을 정하기 전의 윤곽을 그린다 (왼쪽 끝 위치는 글자마다 다르다)."""
    if jamo in VOWELS:
        path = _vowel(jamo, upper)
    elif jamo in ROUNDED and not (upper and jamo in SQUARE_CAPS):
        path = _consonant(jamo, upper)
    else:
        SANS.draw(jamo, upper, pen)              # ㅍ ㅇ ㆁ과 직각 대문자는 고딕 그대로
        return
    path.draw(Qu2CuPen(pen, max_err=1.0, all_cubic=True))


@lru_cache(maxsize=None)
def _spacing():
    """(옆모습, 글자별 좌우 여백, 커닝). 윤곽에서 계산하므로 모양을 고치면 저절로 바뀐다."""
    shapes = {(j, u): spacing.profile(lambda pen, j=j, u=u: _outline(j, u, pen)) for j, _ in J.BASE for u in (False, True)}
    side, kern = spacing.solve(shapes, SIDEBEARING, {False: LOWER_H, True: UPPER_H})
    for g, (dl, dr) in NUDGE.items():
        side[g] = (side[g][0] + dl, side[g][1] + dr)
    for (l, r), v in PAIR_NUDGE.items():
        for lu, ru in ((False, False), (True, False), (True, True)):
            pair = (l, lu), (r, ru)
            kern[pair] = kern.get(pair, 0) + round(v * (UPPER_H / LOWER_H if ru else 1))
    return shapes, side, kern


def draw(jamo: str, upper: bool, pen) -> int:
    shapes, side, _ = _spacing()
    left, right = side[jamo, upper]
    bounds = BoundsPen(None)
    _outline(jamo, upper, bounds)
    xmin, _, xmax, _ = bounds.bounds
    _outline(jamo, upper, _Shift(pen, left - xmin))
    return round(xmax - xmin) + left + right


def kerning():
    """{((왼쪽 자모, 대문자?), (오른쪽 자모, 대문자?)): 값}"""
    return _spacing()[2]
