"""영어 필기체(cursive) 모양 임시 글리프.

영어 필기체의 높이 구역을 한글에 옮긴다. 좌표의 단위는 '몸통 높이(x-height)'다.
  - 자음: 몸통 구역(0..1) 안에 둥글게. 꺾임을 크게 둥글려 ㄱ은 n 같은 아치, ㄴ은 u의 반쪽. 고리 없음
  - 세로 모음 ㅏ ㅓ ㅣ ㅐ ㅔ: 위로 솟은 고리 기둥(ℓ). ㅏ ㅓ는 t처럼 가로획을 긋는다
  - ㅜ: j처럼 기준선 아래로 내려가는 고리.  ㅗ: 기준선에서 솟는 e 모양 고리
  → '고리 + 위아래로 뻗는 키 = 모음'. 둥근 글씨체에서도 자음과 섞이지 않는다
  - 거의 같은 굵기의 펜(모노라인), 16도 기울기, 흔들림은 아주 작게. 글자끼리 이어짐 (흘림체와 같은 방식)
  - 대문자는 같은 모양을 더 큰 구역에 쓴다
"""
import math
import random
import zlib

import hand_glyphs as HG
import script_glyphs as SG

XH = {True: 733, False: 543}      # 몸통 높이 (대문자, 소문자). 같이 들어 있는 라틴(Noto Sans CJK) H와 x의 높이
LOWER_H, UPPER_H = XH[False], XH[True]   # 편집기 안내선·폰트 정보용 (소문자 몸통, 대문자 몸통)
WIDTH = 0.85                      # 글자 폭 배율. 평균 폭이 라틴과 비슷해지게 한다
PEN = {True: 76, False: 70}
SLANT = math.tan(math.radians(16))
LEAD = 68
JOIN_Y = 54
CORNER, WOBBLE, BOW = 0.32, 0.006, 0.01   # 꺾임을 크게 둥글리고, 흔들림은 작게


def _asc_loop(x, w, h):
    """ℓ: 왼쪽 아래에서 올라가 꼭대기에서 왼쪽으로 돌아 고리를 만들고, 곧게 내려와 오른쪽으로 꺾여 나감.
    w, h: 고리의 폭과 높이 배율 (1이면 몸통의 두 배로 솟는다)"""
    return [("M", x - 0.05 * w, 0.55 * h),
            ("C", x + 0.25 * w, 1.05 * h, x + 0.42 * w, 1.95 * h, x + 0.12 * w, 2.05 * h),
            ("C", x - 0.12 * w, 2.12 * h, x - 0.12 * w, 1.55 * h, x, 1.1 * h),
            ("L", x, 0.2),
            ("C", x, 0.05, x + 0.1, 0.0, x + 0.3, 0.04)]


def _desc_loop(x, w, h):
    """j: 몸통 위에서 기준선 아래로 내려가 왼쪽으로 돌아 고리를 만들고, 기준선 근처에서 기둥을 건너 오른쪽으로 나감"""
    return [("M", x, 1.0),
            ("L", x, -0.35 * h),
            ("C", x, -0.78 * h, x - 0.32 * w, -0.86 * h, x - 0.38 * w, -0.62 * h),
            ("C", x - 0.44 * w, -0.38 * h, x - 0.05, -0.08 * h, x + 0.35, 0.06)]


def _shapes(asc, desc, tail):
    """(폭 비율, 획들, 들어오는 획, 나가는 획). 폭 비율은 몸통 높이 기준. asc·desc: 위·아래 고리의 크기, tail: ㆁ 꼬리 끝"""
    up = lambda x, wide=1: _asc_loop(x, asc[0] * wide, asc[1])
    down = lambda x: _desc_loop(x, *desc)
    shapes = {j: (wf * 1.05, strokes, 0, len(strokes) - 1) for j, (wf, strokes) in HG.SHAPES.items()}
    shapes.update({
        "ㅇ": (0.9, [[("Ocw", .5, .5, .5)]], 0, 0),
        "ㆁ": (0.9, [[("M", .5, tail), ("L", .5, .97)], [("Ocw", .5, .5, .5)]], 1, 1),   # 고리 없는 곧은 꼬리 (자음)
        "ㅎ": (0.9, [[("M", .4, 1.15), ("L", .58, 1.02)], [("M", .08, .85), ("L", .92, .86)], [("Ocw", .5, .3, .3)]], 1, 2),
        "ㅣ": (0.55, [up(.42, 1.45)], 0, 0),   # 글자 폭이 좁아 고리가 메워지지 않게 넓힌다
        "ㅏ": (0.95, [up(.3), [("M", .3, .62), ("L", 1, .66)]], 0, 0),
        "ㅓ": (0.95, [[("M", 0, .62), ("L", .62, .66)], up(.62)], 1, 1),
        "ㅐ": (1.25, [up(.22), [("M", .22, .62), ("L", .7, .66)], up(.74)], 0, 2),
        "ㅔ": (1.25, [[("M", 0, .62), ("L", .4, .66)], up(.42), up(.84)], 1, 2),
        "ㅗ": (1.1, [[("M", 0, .02), ("L", .3, .02), ("C", .56, .03, .72, .5, .58, .82),
                      ("C", .48, 1.02, .2, .88, .33, .42), ("C", .4, .14, .6, .02, .82, .02), ("L", 1, .03)]], 0, 0),
        "ㅜ": (1.0, [[("M", 0, 1), ("L", 1, 1.02)], down(.55)], 0, 1),
        "ㅡ": (1.0, [[("M", 0, .5), ("C", .3, .62, .7, .42, 1, .54)]], 0, 0),
    })
    return shapes


# 고리 크기 (폭, 높이). 몸통이 커서 고리까지 두 배로 키우면 줄 높이(950/-250)를 넘으므로 납작하게 한다.
# 솟는 고리의 끝은 소문자 890, 대문자 940쯤이고 내려가는 고리의 끝은 둘 다 -230쯤이다
SHAPES = {True: _shapes(asc=(0.85, 0.64), desc=(0.9, 0.46), tail=1.3),
          False: _shapes(asc=(1.05, 0.84), desc=(1.1, 0.64), tail=1.5)}


def _mono(s, base):
    """거의 일정한 굵기 (펜 끝을 뗄 때만 조금 가늘어짐)"""
    return base * (0.97 + 0.06 * math.sin(math.pi * s)) * (1 - 0.2 * s ** 6)


def _join_width(s, base):
    return base * 0.8


def draw(jamo: str, upper: bool, pen) -> int:
    wf, strokes, entry_i, exit_i = SHAPES[upper][jamo]
    xh, base = XH[upper], PEN[upper]
    W = max(wf * xh * WIDTH, base)
    rng = random.Random(zlib.crc32(f"cursive{jamo}{upper}".encode()))
    X = lambda u: LEAD + base / 2 + u * (W - base)
    Y = lambda v: base / 2 + v * (xh - base)
    adv = round(LEAD + W + LEAD)
    centerlines = [HG._centerline(cmds, X, Y, rng, xh, CORNER, WOBBLE, BOW) for cmds in strokes]
    return SG.connect_and_draw(centerlines, entry_i, exit_i, adv, base, SLANT, pen,
                               join_y=JOIN_Y, join_width=_join_width, body_width=_mono, piecewise=True)
