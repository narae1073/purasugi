"""흘림체(이어 쓰기) 임시 글리프.

손글씨 스타일(hand_glyphs)의 펜을 쓰되 글자끼리 이어진다.
  - 모든 글자는 왼쪽 끝 '들어오는 점'(x=0, 높이 JOIN_Y)에서 시작해 오른쪽 끝 '나가는 점'(x=폭, 같은 높이)으로
    끝난다. 글자를 나란히 놓으면 앞 글자의 나가는 획과 다음 글자의 들어오는 획이 같은 점에서 만나 이어진다.
    그래서 문맥 규칙 없이도 이어진다 (영어 흘림체 폰트들과 같은 방식).
  - 이음 획은 영어 필기체처럼 가늘다. 만나는 점에서는 양쪽 굵기가 같아 이음매가 보이지 않는다.
  - 모음은 고리로 이어진다: ㅏ ㅓ ㅣ ㅐ ㅔ ㅜ 는 기둥 아래에서 왼쪽으로 감겼다가 돌아 나가는 고리,
    ㅗ 는 기준선 위로 솟는 고리. 자음은 각지게 꺾여 이어진다. 흘려 써도 '고리 = 모음'이 남는다.
"""
import math
import random
import zlib

import pathops

import hand_glyphs as HG
from placeholder_glyphs import UPPER_H, LOWER_H

PEN = HG.PEN
SLANT = HG.SLANT
JOIN_Y = 46                  # 이어지는 높이 (font 단위, 대·소문자 공통)
LEAD = 76                    # 글자 몸통 앞뒤로 이음 획이 차지하는 폭
JOIN_W = 0.5                 # 이음 획 굵기 (펜 굵기 대비)


def _loop(x, top=1.0, w=0.42):
    """x에서 내려와 아래에서 왼쪽으로 감겼다가, 고리를 그리며 기둥을 건너 오른쪽으로 나가는 획.
    w: 고리 폭(단위 상자 비율). 펜 굵기보다 충분히 커야 고리 안쪽이 메워지지 않는다"""
    return [("M", x, top), ("L", x, 0.44),
            ("C", x, 0.14, x - 0.2 * w, 0.0, x - 0.5 * w, 0.0),
            ("C", x - 0.95 * w, 0.0, x - 1.05 * w, 0.3, x - 0.75 * w, 0.4),
            ("C", x - 0.45 * w, 0.5, x - 0.05 * w, 0.4, x + 0.2 * w, 0.22),
            ("C", x + 0.4 * w, 0.1, x + 0.6 * w, 0.08, x + 0.85 * w, 0.1)]


# (폭 비율, 획들, 들어오는 획 번호, 나가는 획 번호). 자음은 손글씨 모양을 그대로 쓴다
SHAPES = {j: (wf, strokes, 0, len(strokes) - 1) for j, (wf, strokes) in HG.SHAPES.items()}
SHAPES.update({
    "ㅇ": (0.92, [[("Ocw", .5, .5, .5)]], 0, 0),
    "ㆁ": (0.92, [[("M", .48, 1.55), ("L", .5, .98)], [("Ocw", .5, .5, .5)]], 1, 1),   # 꼬리는 따로 긋는다
    "ㅎ": (0.84, [[("M", .4, 1.05), ("L", .58, .93)], [("M", .08, .8), ("L", .92, .81)], [("Ocw", .5, .3, .3)]], 1, 2),
    "ㅣ": (0.62, [_loop(.62)], 0, 0),
    "ㅏ": (0.82, [_loop(.5), [("M", .5, .62), ("L", 1, .64)]], 0, 0),
    "ㅓ": (0.86, [[("M", 0, .62), ("L", .52, .64)], _loop(.52)], 1, 1),
    "ㅗ": (0.95, [[("M", 0, .02), ("L", .3, .02), ("C", .55, .03, .7, .45, .58, .72),
                   ("C", .48, .92, .22, .78, .34, .38), ("C", .41, .12, .6, .02, .8, .02), ("L", 1, .03)]], 0, 0),
    "ㅜ": (0.9, [[("M", 0, 1), ("L", 1, 1.01)], _loop(.56, w=.36)], 0, 1),
    "ㅡ": (0.86, [[("M", 0, .5), ("L", 1, .52)]], 0, 0),
    "ㅐ": (1.0, [_loop(.36, w=.32), [("M", .36, .62), ("L", .76, .64)], _loop(.8, w=.32)], 0, 2),
    "ㅔ": (0.95, [[("M", 0, .62), ("L", .38, .64)], [("M", .38, 1), ("L", .38, .04)], _loop(.78, w=.34)], 1, 2),
})


# 대문자 ㆁ의 꼬리는 줄 높이를 넘지 않게 짧다
UPPER_SHAPES = {"ㆁ": (0.92, [[("M", .48, 1.32), ("L", .5, .98)], [("Ocw", .5, .5, .5)]], 1, 1)}


def _join_width(s, base):
    """이음 획: 가늘고 거의 일정한 굵기 (만나는 점에서 앞뒤 글자의 굵기가 같아야 이음매가 안 보임)"""
    return base * JOIN_W * (1 + 0.15 * math.sin(math.pi * s))


def draw(jamo: str, upper: bool, pen) -> int:
    wf, strokes, entry_i, exit_i = (upper and UPPER_SHAPES.get(jamo)) or SHAPES[jamo]
    H = UPPER_H if upper else LOWER_H
    base = PEN[upper]
    W = max(wf * H, base)
    rng = random.Random(zlib.crc32(f"script{jamo}{upper}".encode()))
    X = lambda u: LEAD + base / 2 + u * (W - base)
    Y = lambda v: base / 2 + v * (H - base)
    adv = round(LEAD + W + LEAD)

    centerlines = [HG._centerline(cmds, X, Y, rng, H) for cmds in strokes]
    return connect_and_draw(centerlines, entry_i, exit_i, adv, base, SLANT, pen)


def _simplify(path):
    """skia는 아주 급하게 휜 조각에서 드물게 실패한다. 그때는 좌표를 0.1 단위로 반올림해 다시 한다"""
    try:
        return pathops.simplify(path, clockwise=False)
    except pathops.PathOpsError:
        rounded = pathops.Path()
        pen = rounded.getPen()
        for op, pts in path.segments:
            getattr(pen, op)(*[(round(x, 1), round(y, 1)) for x, y in pts])
        return pathops.simplify(rounded, clockwise=False)


def connect_and_draw(centerlines, entry_i, exit_i, adv, base, slant, pen, join_y=JOIN_Y, join_width=None,
                     body_width=None, piecewise=False):
    """획 중심선들에 들어오는/나가는 이음 획을 붙이고, 기울여서, 펜 윤곽으로 그린다 (흘림체 공용)"""
    join_width = join_width or _join_width
    # 들어오는 획: (0, join_y) → 첫 획의 시작점. 나가는 획: 마지막 획의 끝점 → (adv, join_y)
    s = centerlines[entry_i][0][0]
    e = (0.0, join_y)
    entry = [(e, (e[0] + 0.5 * (s[0] - e[0]), e[1]), (s[0] - 0.3 * (s[0] - e[0]), s[1] - 0.3 * (s[1] - e[1])), s)]
    l = centerlines[exit_i][-1][3]
    x = (float(adv), join_y)
    exit_ = [(l, (l[0] + 0.3 * (x[0] - l[0]), l[1] - 0.45 * (l[1] - x[1])), (x[0] - 0.45 * (x[0] - l[0]), x[1]), x)]

    path = pathops.Path()
    parts = [(c, body_width) for c in centerlines] + [(entry, join_width), (exit_, join_width)]
    for segs, width in parts:
        # 기울이기. 이음 높이의 점이 x=0과 x=adv에 오도록 join_y만큼 민 양을 되돌린다
        segs = [tuple((px + (py - join_y) * slant, py) for px, py in sg) for sg in segs]
        # piecewise: 급하게 휘는 획도 윤곽이 접히지 않게 짧은 조각들로 그려 합친다 (cursive)
        draws = HG._stroke_pieces(segs, base, width) if piecewise else [HG._stroke_outline(segs, base, width)]
        for d in draws:
            piece = pathops.Path()
            d(piece.getPen())
            path = pathops.op(path, _simplify(piece), pathops.PathOp.UNION, clockwise=False)
    path.draw(pen)
    return adv
