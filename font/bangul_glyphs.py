"""방울 임시 글리프: 자음은 고딕 그대로, 모음은 손으로 쓴 풀어쓰기 모양.

모음 여덟 자는 종이에 펜으로 쓴 원안(2026-12)을 고딕 굵기로 옮긴 것이다. 원안의 높이는 같이 쓴 ㄱ을 자로 삼아 쟀고,
손글씨의 기울기는 곧은 고딕 자음에 맞춰 세웠다.

  ㅏ  어센더까지 솟은 기둥. 바닥에서 꺾어 올라가 낮은 언덕을 넘어 내려온다
  ㅓ  ㅏ를 180° 돌린 모양. 그릇을 지나 꼭대기에서 꺾어 디센더까지 내려간다
  ㅡ  꼭대기가 오른쪽으로 휜 기둥 (어센더까지)
  ㅗ  x높이로 줄인 ㅡ를 땅(가로획) 위에 세운 모양
  ㅜ  가로획 끝에서 꺾어 허리가 들어갔다가 왼쪽으로 말리는 모양
  ㅣ  x높이의 짧은 기둥
  ㅐ  곧은 기둥 둘을 왼쪽 아래에서 오른쪽 위로 잇는 사선 (И)
  ㅔ  둥근 지붕에 기둥이 매달려 디센더까지 내려간다. 지붕 오른쪽 끝은 중간에서 멈춰 안으로 살짝 말린다
대문자는 어센더·디센더 없이 대문자 높이 안에서 같은 모양으로 그린다.

굵기는 고딕과 같은 80. 중심선(직선·3차 곡선)에 skia로 굵기를 입히고, 이차 곡선을 3차 곡선으로 바꿔 넣는다.
"""
import math

import pathops
from fontTools.pens.qu2cuPen import Qu2CuPen

import placeholder_glyphs as SANS
from placeholder_glyphs import UPPER_H, LOWER_H, STROKE

SIDEBEARING = {True: 70, False: 55}   # 고딕과 같게
ASCENDER = 750                        # 소문자 기둥 꼭대기 (Noto Sans 라틴 l 796, 몸통 543 비율에 맞춤)
DESCENDER = 220                       # 소문자 ㅓㅔ 기둥이 내려가는 깊이
VOWELS = set("ㅏㅓㅗㅜㅡㅣㅐㅔ")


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


def _union(lines, sw):
    path = pathops.Path()
    for ln in lines:
        path = pathops.op(path, ln.outline(sw), pathops.PathOp.UNION, clockwise=False)
    return path


def _clip(path, x0, y0, x1, y1):
    """상자 밖으로 삐져나온 사선 끝을 평평하게 자른다."""
    box = pathops.Path()
    box.moveTo(x0, y0)
    box.lineTo(x1, y0)
    box.lineTo(x1, y1)
    box.lineTo(x0, y1)
    box.close()
    return pathops.op(path, box, pathops.PathOp.INTERSECTION, clockwise=False)


# ---------- 모음 ----------
def _vowel(j, upper):
    """모음 하나의 윤곽."""
    sw, h = STROKE, STROKE / 2
    H = UPPER_H if upper else LOWER_H
    s = H / LOWER_H                                   # 소문자 기준 치수를 대문자로 키우는 비율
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
        r, y = (150 if upper else 105), top - h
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


def draw(jamo: str, upper: bool, pen) -> int:
    if jamo not in VOWELS:
        return SANS.draw(jamo, upper, pen)       # 자음은 고딕 그대로
    path = _vowel(jamo, upper)
    xmin, _, xmax, _ = path.bounds
    sb = SIDEBEARING[upper]
    path.draw(Qu2CuPen(_Shift(pen, sb - xmin), max_err=1.0, all_cubic=True))
    return round(xmax - xmin + 2 * sb)
