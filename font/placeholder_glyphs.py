"""임시 자모 글리프: 직선과 원만으로 된 기하학적 자리표시자.

나중에 직접 그린 글리프로 교체할 부분. 각 자모는 단위 상자(0..1 x 0..1) 안의
획 중심선으로 정의되고, 대문자/소문자 높이에 맞춰 같은 굵기로 그려진다.
"""
import math

# 단위 상자 좌표. ("l", x1, y1, x2, y2) 직선 / ("o", cx, cy, r) 원
L, O = "l", "o"
SHAPES = {
    # 자음
    "ㄱ": (0.75, [(L, 0, 1, 1, 1), (L, 1, 1, 1, 0)]),
    "ㄴ": (0.75, [(L, 0, 1, 0, 0), (L, 0, 0, 1, 0)]),
    "ㄷ": (0.75, [(L, 0, 1, 1, 1), (L, 0, 1, 0, 0), (L, 0, 0, 1, 0)]),
    "ㄹ": (0.75, [(L, 0, 1, 1, 1), (L, 1, 1, 1, .5), (L, 0, .5, 1, .5),
                  (L, 0, .5, 0, 0), (L, 0, 0, 1, 0)]),
    "ㅁ": (0.8, [(L, 0, 1, 1, 1), (L, 0, 0, 1, 0), (L, 0, 0, 0, 1), (L, 1, 0, 1, 1)]),
    "ㅂ": (0.75, [(L, 0, 0, 0, 1), (L, 1, 0, 1, 1), (L, 0, .5, 1, .5), (L, 0, 0, 1, 0)]),
    "ㅅ": (0.85, [(L, .5, 1, 0, 0), (L, .5, 1, 1, 0)]),
    "ㅇ": (1.0, [(O, .5, .5, .5)]),
    "ㅈ": (0.85, [(L, 0, 1, 1, 1), (L, .5, 1, 0, 0), (L, .5, 1, 1, 0)]),
    "ㅊ": (0.85, [(L, .5, 1, .5, .8), (L, 0, .8, 1, .8), (L, .5, .8, 0, 0), (L, .5, .8, 1, 0)]),
    "ㅋ": (0.75, [(L, 0, 1, 1, 1), (L, 1, 1, 1, 0), (L, 0, .5, 1, .5)]),
    "ㅌ": (0.75, [(L, 0, 1, 1, 1), (L, 0, 1, 0, 0), (L, 0, 0, 1, 0), (L, 0, .5, 1, .5)]),
    "ㅍ": (0.9, [(L, 0, 1, 1, 1), (L, 0, 0, 1, 0), (L, .3, 0, .3, 1), (L, .7, 0, .7, 1)]),
    "ㅎ": (0.85, [(L, .5, 1, .5, .85), (L, .1, .85, .9, .85), (O, .5, .3, .3)]),
    # 모음
    "ㅏ": (0.45, [(L, 0, 0, 0, 1), (L, 0, .5, 1, .5)]),
    "ㅑ": (0.45, [(L, 0, 0, 0, 1), (L, 0, .33, 1, .33), (L, 0, .67, 1, .67)]),
    "ㅓ": (0.45, [(L, 1, 0, 1, 1), (L, 0, .5, 1, .5)]),
    "ㅕ": (0.45, [(L, 1, 0, 1, 1), (L, 0, .33, 1, .33), (L, 0, .67, 1, .67)]),
    "ㅗ": (0.9, [(L, 0, 0, 1, 0), (L, .5, 0, .5, .55)]),
    "ㅛ": (0.9, [(L, 0, 0, 1, 0), (L, .3, 0, .3, .55), (L, .7, 0, .7, .55)]),
    "ㅜ": (0.9, [(L, 0, 1, 1, 1), (L, .5, 1, .5, .45)]),
    "ㅠ": (0.9, [(L, 0, 1, 1, 1), (L, .3, 1, .3, .45), (L, .7, 1, .7, .45)]),
    "ㅡ": (0.9, [(L, 0, .5, 1, .5)]),
    "ㅣ": (0.0, [(L, 0, 0, 0, 1)]),
    "ㅐ": (0.5, [(L, 0, 0, 0, 1), (L, 0, .5, 1, .5), (L, 1, 0, 1, 1)]),
    "ㅒ": (0.5, [(L, 0, 0, 0, 1), (L, 0, .33, 1, .33), (L, 0, .67, 1, .67), (L, 1, 0, 1, 1)]),
    "ㅔ": (0.6, [(L, 0, .5, .55, .5), (L, .55, 0, .55, 1), (L, 1, 0, 1, 1)]),
    "ㅖ": (0.6, [(L, 0, .33, .55, .33), (L, 0, .67, .55, .67), (L, .55, 0, .55, 1), (L, 1, 0, 1, 1)]),
}

UPPER_H, LOWER_H = 700, 500
STROKE = 80
SIDEBEARING = {True: 70, False: 55}  # upper, lower


def _ccw(pts):
    area = sum(x1 * y2 - x2 * y1 for (x1, y1), (x2, y2) in zip(pts, pts[1:] + pts[:1]))
    return pts if area > 0 else pts[::-1]


def _line(pen, p, q, sw):
    (x1, y1), (x2, y2) = p, q
    dx, dy = x2 - x1, y2 - y1
    n = math.hypot(dx, dy)
    dx, dy = dx / n, dy / n
    h = sw / 2
    # 수평·수직 획은 끝을 반 획만큼 늘려 모서리를 채움. 사선은 늘리지 않음.
    ext = h if (abs(dx) < 1e-9 or abs(dy) < 1e-9) else 0
    ax, ay, bx, by = x1 - dx * ext, y1 - dy * ext, x2 + dx * ext, y2 + dy * ext
    nx, ny = -dy * h, dx * h
    pts = _ccw([(ax + nx, ay + ny), (bx + nx, by + ny), (bx - nx, by - ny), (ax - nx, ay - ny)])
    pen.moveTo(pts[0])
    for pt in pts[1:]:
        pen.lineTo(pt)
    pen.closePath()


def _ellipse(pen, cx, cy, rx, ry, clockwise=False):
    k = 0.5523
    a, b = k * rx, k * ry
    # 반시계 방향 사분원 4개: (제어점1, 제어점2, 끝점)
    segs = [
        ((cx + rx, cy + b), (cx + a, cy + ry), (cx, cy + ry)),
        ((cx - a, cy + ry), (cx - rx, cy + b), (cx - rx, cy)),
        ((cx - rx, cy - b), (cx - a, cy - ry), (cx, cy - ry)),
        ((cx + a, cy - ry), (cx + rx, cy - b), (cx + rx, cy)),
    ]
    start = (cx + rx, cy)
    if clockwise:
        # 각 구간을 뒤집어 역순으로
        rev = []
        ends = [start] + [s[2] for s in segs]
        for i in range(4, 0, -1):
            c1, c2, _ = segs[i - 1]
            rev.append((c2, c1, ends[i - 1]))
        segs = rev
    pen.moveTo(start)
    for c1, c2, p in segs:
        pen.curveTo(c1, c2, p)
    pen.closePath()


def draw(jamo: str, upper: bool, pen) -> int:
    """pen에 자모를 그리고 advance width를 돌려준다."""
    wf, strokes = SHAPES[jamo]
    H = UPPER_H if upper else LOWER_H
    sw, sb = STROKE, SIDEBEARING[upper]
    W = max(wf * H, sw)

    def X(u): return sb + sw / 2 + u * (W - sw)
    def Y(v): return sw / 2 + v * (H - sw)

    for s in strokes:
        if s[0] == L:
            _, x1, y1, x2, y2 = s
            _line(pen, (X(x1), Y(y1)), (X(x2), Y(y2)), sw)
        else:
            _, cx, cy, r = s
            rx, ry = r * (W - sw), r * (H - sw)
            _ellipse(pen, X(cx), Y(cy), rx + sw / 2, ry + sw / 2)
            _ellipse(pen, X(cx), Y(cy), rx - sw / 2, ry - sw / 2, clockwise=True)
    return round(W + 2 * sb)
