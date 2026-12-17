"""해례 임시 글리프: 훈민정음 해례 제자해의 중성(모음) 설명을 모양의 규칙으로 옮긴 실험.

자음은 고딕 그대로다. 해례가 자음을 "땅의 일(地之功)"로, 모음을 "하늘의 쓰임(天之用)"으로 나누므로
자음은 곧고 각진 채 두고, 모음만 휘어 흐르게 한다.

모음은 세 바탕으로 짓는다.
  하늘(ㆍ) = 둥근 호     "形之圓 象乎天"
  땅(ㅡ)   = 평평한 획   "形之平 象乎地"
  사람(ㅣ) = 선 기둥     "形之立 象乎人"

  ㅗ ㅜ  闔(닫힘). 하늘 호가 두 끝을 땅에 대고 닫힌다 — "天地初交", "象取天圓合地平", "洪…尙爲闔"
         ㅗ 둥근 지붕이 땅 위에 얹히고, ㅜ 그릇이 땅에 매달려 디센더까지 내려간다
  ㅏ ㅓ  闢(열림). 닫혀 있던 하늘 호가 사람 허리에서 풀려 끝이 열린다 — "覃…已闢", "發於事物 就人成"
         ㅏ 둥글게 휘었다가 위에서 펴진다 (ㅏ는 木, "木曰曲直")
         ㅓ 납작한 아치로 안쪽(왼쪽) 아래 땅으로 떨어진다
  陽(ㅗ ㅏ, "出天爲陽在上外") = 위로 솟는다.  ㅏ 기둥은 어센더까지, 호는 올라가며 끝난다
  陰(ㅜ ㅓ, "出於地", 下·內) = 아래로 내려간다.  ㅓ 기둥은 디센더까지, 호는 떨어지며 끝난다
  열쇠  ㅓ는 地四生金, 쇠(金)의 자리이고 闢(열림)이다 = 열(闢) + 쇠(金).
         그래서 땅 밑(디센더)으로 내려간 ㅓ·ㅔ 기둥 끝에 열쇠 이빨을 단다 (소문자만)
  ㅡ  땅이 열려(地闢) 하늘을 받는 얕은 접시. 기준선에 놓인다
  ㅣ  사람. 땅을 딛고 하늘로 선다 (어센더까지)
  ㅐ ㅔ  ㅣ는 어느 모음이든 따라붙는다(並能相隨). 따라붙는 ㅣ는 짝의 방향을 따른다:
         ㅐ의 둘째 기둥은 ㅏ처럼 솟고 ㅏ의 호가 그 기둥까지 이어진다. ㅔ의 둘째 기둥은 ㅓ처럼 내려간다
         (그래서 ㅔ는 ㅓ 다음에 ㅣ를 쓴 ㅓㅣ와 모양부터 다르다)
대문자는 어센더·디센더 없이 대문자 높이 안에서 같은 규칙으로 그린다.

굵기는 고딕과 같은 80. 중심선(직선·원호·3차 곡선)에 skia로 굵기를 입히고, 이차 곡선을 3차 곡선으로 바꿔 넣는다.
"""
import math

import pathops
from fontTools.pens.qu2cuPen import Qu2CuPen

import placeholder_glyphs as SANS
from placeholder_glyphs import UPPER_H, LOWER_H, STROKE

SIDEBEARING = {True: 70, False: 55}   # 고딕과 같게
ASCENDER = 750                        # 소문자 기둥 꼭대기 (Noto Sans 라틴 l 796, 몸통 543 비율에 맞춤)
DESCENDER = 220                       # 소문자 음모음이 내려가는 깊이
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

    def arc(self, cx, cy, rx, ry, a0, a1):
        """타원 호. 각도 a0 → a1 (도, 반시계가 +). 호 시작점은 현재 점과 같아야 한다."""
        n = max(1, math.ceil(abs(a1 - a0) / 90))
        for i in range(n):
            t0 = math.radians(a0 + (a1 - a0) * i / n)
            t1 = math.radians(a0 + (a1 - a0) * (i + 1) / n)
            k = 4 / 3 * math.tan((t1 - t0) / 4)
            p0 = (cx + rx * math.cos(t0), cy + ry * math.sin(t0))
            p3 = (cx + rx * math.cos(t1), cy + ry * math.sin(t1))
            self.p.cubicTo(p0[0] - k * rx * math.sin(t0), p0[1] + k * ry * math.cos(t0),
                           p3[0] + k * rx * math.sin(t1), p3[1] - k * ry * math.cos(t1), *p3)
            self.cur = p3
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


def _rect(x0, y0, x1, y1):
    p = pathops.Path()
    p.moveTo(x0, y0)
    p.lineTo(x1, y0)
    p.lineTo(x1, y1)
    p.lineTo(x0, y1)
    p.close()
    return p


def _key_bit(x, bottom):
    """열쇠 날 끝의 이빨. 디센더로 내려간 기둥(중심 x, 바닥 bottom)의 오른쪽에 홈 하나 판 깃발.
    ㅓ = 地四生金(쇠) + 闢(열림) = 열쇠. 음모음 기둥이 땅 밑(디센더)으로 들어가는 것이 열쇠 구멍에 꽂히는 모양."""
    h = STROKE / 2
    bit = _rect(x + h - 1, bottom, x + h + 100, bottom + 120)
    notch = _rect(x + h + 50, bottom + 35, x + h + 101, bottom + 80)
    return pathops.op(bit, notch, pathops.PathOp.DIFFERENCE, clockwise=False)


# ---------- 모음 ----------
def _vowel(j, upper):
    """(본체 윤곽, 덧붙는 열쇠 이빨 또는 None). 이빨은 옆 글자 아래로 내밀어도 되므로 폭 계산에서 뺀다."""
    sw, h = STROKE, STROKE / 2
    H = UPPER_H if upper else LOWER_H
    s = H / LOWER_H                                   # 소문자 기준 치수를 대문자로 키우는 비율
    top = H if upper else ASCENDER                    # 양: 솟는 기둥 꼭대기
    low = 0 if upper else -DESCENDER                  # 음: 내려가는 기둥 바닥 (대문자는 기준선)
    W = 440 * s                                       # 땅(ㅡ)의 폭
    L, bit = [], None

    def stem(x, y0, y1):
        L.append(_Line(x, y0).to(x, y1))

    def wood(x0, x1):
        """ㅏ의 하늘: 사람 허리에서 나와 둥글게 휘었다가 위에서 펴진다 (木曰曲直)"""
        y0, y1, m = 210 * s, 400 * s, (x0 + x1) / 2
        L.append(_Line(x0, y0).curve((m, y0), (m, y1), (x1, y1)))

    def metal(x0):
        """ㅓ의 하늘: 사람 허리에서 안쪽(왼쪽)으로 납작한 아치를 그리며 땅으로 떨어진다"""
        y0 = 230 * s
        L.append(_Line(x0, y0).curve((x0 - 100 * s, y0 + 150 * s), (x0 - 260 * s, y0 + 150 * s),
                                     (x0 - 330 * s, 60 * s)))

    if j == "ㅣ":
        stem(0, 0, top)
    elif j == "ㅡ":                                    # 땅이 열려 하늘을 받는 얕은 접시 (地闢)
        d, W = 110 * s, W - 40 * s                    # 접시 끝이 올라가며 바깥으로 퍼지므로 조금 좁게
        L.append(_Line(0, h + d).curve((10 * s, h + d * 0.3), (60 * s, h), (150 * s, h))
                 .to(W - 150 * s, h).curve((W - 60 * s, h), (W - 10 * s, h + d * 0.3), (W, h + d)))
    elif j == "ㅗ":                                    # 둥근 지붕이 땅 위에 두 끝을 대고 닫힘 (天地初交)
        L.append(_Line(0, h).to(W, h))
        rx, ry = 190 * s, 300 * s
        L.append(_Line(W / 2 - rx, h).arc(W / 2, h, rx, ry, 180, 0))
    elif j == "ㅜ":                                    # 그릇이 땅에 매달려 닫힘. 소문자는 디센더까지
        y = H - h
        L.append(_Line(0, y).to(W, y))
        rx = 190 * s
        ry = y - (60 * s + h) if upper else y + 100
        L.append(_Line(W / 2 - rx, y).arc(W / 2, y, rx, ry, 180, 360))
    elif j == "ㅏ":
        stem(0, 0, top)
        wood(0, 340 * s)
    elif j == "ㅐ":                                    # ㅏ의 호가 따라붙은 ㅣ까지 이어진다
        g = 400 * s
        stem(0, 0, top)
        stem(g, 0, top)
        wood(0, g)
    elif j == "ㅓ":
        stem(0, low, H)
        metal(0)
        if not upper:
            bit = _key_bit(0, low)
    elif j == "ㅔ":                                    # 따라붙은 ㅣ도 ㅓ처럼 내려가고, 열쇠 이빨은 마지막 기둥에
        g = 150 * s
        stem(0, low, H)
        stem(g, low, H)
        metal(0)
        if not upper:
            bit = _key_bit(g, low)
    else:
        raise KeyError(j)
    return _union(L, sw), bit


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
    path, bit = _vowel(jamo, upper)
    xmin, _, xmax, _ = path.bounds
    if bit is not None:
        path = pathops.op(path, bit, pathops.PathOp.UNION, clockwise=False)
    sb = SIDEBEARING[upper]
    path.draw(Qu2CuPen(_Shift(pen, sb - xmin), max_err=1.0, all_cubic=True))
    return round(xmax - xmin + 2 * sb)
