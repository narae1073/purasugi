"""글자 사이 간격을 윤곽에서 계산한다 (광학 간격).

두 글자 사이의 빈틈을 높이마다 재서 평균이 일정해지도록 거리를 정한다. 글자의 가장 튀어나온 점만 보고
여백을 주면 ㅡ(꼭대기만 오른쪽으로 휨)나 ㄴ(위가 트임) 뒤가 비어 보이기 때문이다.
  1. 모든 글자 쌍의 알맞은 거리를 구한다
  2. 그 거리들을 글자별 좌우 여백(사이드베어링)의 합으로 최대한 맞춘다
  3. 여백만으로 안 맞는 쌍의 나머지를 커닝으로 돌려준다
모양을 고치면 간격도 저절로 다시 계산된다.
"""
from functools import cached_property

from fontTools.misc.bezierTools import cubicPointAtT
from fontTools.pens.basePen import BasePen
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.transformPen import TransformPen

STEP = 10            # 높이를 재는 간격
DEPTH = 87           # 트인 곳은 가장 튀어나온 점에서 이만큼까지만 빈 면적으로 친다
OUTER = 0.35         # 몸통 밖(어센더·디센더) 빈틈의 비중
SLACK = 65           # 몸통 밖으로 뻗은 부분은 옆 글자 몸통 위로 이만큼 더 들어가도 된다
CLEAR = 78           # 두 윤곽은 어느 방향으로든 이보다 가까워지지 않는다
OVERLAP = 70         # 몸통끼리는 가장 튀어나온 점 사이도 이만큼은 떨어진다
OVERHANG = 16        # 몸통 밖으로 뻗은 부분(ㅡ의 갈고리)이 옆 글자 몸통 위를 덮는 한도
MIN_KERN = 6         # 이보다 작은 커닝은 버린다


class _Flatten(BasePen):
    """윤곽 → 높이 y마다 (가장 왼쪽 x, 가장 오른쪽 x)"""

    def __init__(self):
        super().__init__(None)
        self.lines = []

    def _moveTo(self, p): self.start = p
    def _lineTo(self, p): self.lines.append((self._getCurrentPoint(), p))

    def _curveToOne(self, a, b, c):
        p0, prev = self._getCurrentPoint(), self._getCurrentPoint()
        for i in range(1, 13):
            q = cubicPointAtT(p0, a, b, c, i / 12)
            self.lines.append((prev, q))
            prev = q

    def _closePath(self): self.lines.append((self._getCurrentPoint(), self.start))

    def profile(self):
        out = {}
        for (x0, y0), (x1, y1) in self.lines:
            if y0 == y1:
                continue
            if y0 > y1:
                x0, y0, x1, y1 = x1, y1, x0, y0
            for y in range(int(y0 // STEP) * STEP + STEP // 2, int(y1) + STEP, STEP):
                if y0 <= y < y1:
                    x = x0 + (x1 - x0) * (y - y0) / (y1 - y0)
                    lo, hi = out.get(y, (x, x))
                    out[y] = (min(lo, x), max(hi, x))
        return out


def profile(draw):
    """draw(pen)이 그리는 글자의 옆모습. x는 글자 왼쪽 끝을 0으로 옮긴다. (옆모습, 폭)"""
    pen = _Flatten()
    draw(pen)
    prof = pen.profile()
    x0 = min(a for a, _ in prof.values())
    return {y: (a - x0, b - x0) for y, (a, b) in prof.items()}, max(b for _, b in prof.values()) - x0


def _distance(left, right, target, body):
    """왼쪽 글자의 오른쪽 끝에서 오른쪽 글자의 왼쪽 끝까지 알맞은 거리."""
    (lp, lw), (rp, _) = left, right
    gaps, core = [], []                      # (빈틈 - 거리, 비중)
    l_body = max(b for y, (_, b) in lp.items() if 0 <= y < body) - lw
    r_body = min(a for y, (a, _) in rp.items() if 0 <= y < body)
    for y in set(lp) | set(rp) | set(range(STEP // 2, body, STEP)):
        l = lp[y][1] - lw if y in lp else None
        r = rp[y][0] if y in rp else None
        if 0 <= y < body:
            l = max(l, l_body - DEPTH) if l is not None else l_body - DEPTH
            r = min(r, r_body + DEPTH) if r is not None else r_body + DEPTH
            gaps.append((r - l, 1.0))
        else:
            if l is None and r is None:
                continue
            l = l if l is not None else l_body - SLACK
            r = r if r is not None else r_body + SLACK
            gaps.append((min(r - l, 2 * DEPTH), OUTER if min(r - l, 2 * DEPTH) < r_body - l_body else 0))
    total = sum(w for _, w in gaps)
    t = target - sum(g * w for g, w in gaps) / total
    t = max(t, OVERLAP - (r_body - l_body))
    # ㅡ의 갈고리 같은 부분이 옆 글자를 너무 덮지 않게
    outside = [y for y in lp if not 0 <= y < body]
    if outside:
        t = max(t, max(lp[y][1] for y in outside) - lw - r_body - OVERHANG)
    outside = [y for y in rp if not 0 <= y < body]
    if outside:
        t = max(t, l_body - min(rp[y][0] for y in outside) - OVERHANG)
    return max(t, clearance(left, right))


def clearance(left, right):
    """비스듬한 방향까지 보아 두 윤곽이 CLEAR보다 가까워지지 않는 최소 거리."""
    (lp, lw), (rp, _) = left, right
    t = -1000
    for yl, (_, b) in lp.items():
        for dy in range(-CLEAR // STEP * STEP, CLEAR + 1, STEP):
            if yl + dy in rp and abs(dy) < CLEAR:
                t = max(t, (CLEAR ** 2 - dy ** 2) ** .5 - (rp[yl + dy][0] - (b - lw)))
    return t


def solve(shapes, half, body):
    """shapes: {(자모, 대문자?): 옆모습}, half/body: {대문자?: 값}.
    반환: 여백 {(자모, 대문자?): (왼쪽, 오른쪽)}, 커닝 {(왼쪽 글자, 오른쪽 글자): 값}"""
    pairs = {}
    for l in shapes:
        for r in shapes:
            if r[1] and not l[1]:
                continue                     # 소문자 다음 대문자는 거의 없다
            pairs[l, r] = _distance(shapes[l], shapes[r], half[l[1]] + half[r[1]], body[l[1] and r[1]])
    # 여백의 합으로 근사 (번갈아 평균)
    left = {g: half[g[1]] for g in shapes}
    right = dict(left)
    for _ in range(60):
        for g in shapes:
            d = [t - left[r] for (l, r), t in pairs.items() if l == g]
            right[g] = sum(d) / len(d)
        for g in shapes:
            d = [t - right[l] for (l, r), t in pairs.items() if r == g]
            left[g] = sum(d) / len(d)
    # 좌우 어느 쪽에 줄지는 정해지지 않는다 → ㅣ의 왼쪽과 오른쪽이 같아지게 한다
    k = (left["ㅣ", False] - right["ㅣ", False]) / 2
    side = {g: (round(left[g] - k), round(right[g] + k)) for g in shapes}
    kern = {}
    for (l, r), t in pairs.items():
        v = round(t - side[l][1] - side[r][0])
        if abs(v) >= MIN_KERN:
            kern[l, r] = v
    return side, kern


class Spaced:
    """여백 없이 윤곽만 그리는 함수에 여백과 커닝을 붙인다 (방울, 방울 명조가 함께 쓴다).

    outline(자모, 대문자?, pen): 왼쪽 끝 위치는 글자마다 달라도 된다
    half, body: {대문자?: 여백 목표}, {대문자?: 글자 높이}
    nudge: {(자모, 대문자?): (왼쪽, 오른쪽)}   계산된 여백에 눈으로 보고 더하는 값
    pairs: {(왼쪽 자모, 오른쪽 자모): 값}      그 쌍의 커닝에만 더하는 값. 소문자 기준이고 대문자끼리는 키에 맞춰 커진다.
                                              좁히더라도 두 윤곽이 CLEAR보다 가까워지지는 않는다
    """

    def __init__(self, jamos, outline, half, body, nudge, pairs):
        self.jamos, self.outline, self.half, self.body, self.nudge, self.pairs = jamos, outline, half, body, nudge, pairs

    @cached_property
    def solved(self):
        """(옆모습, 글자별 좌우 여백, 커닝). 윤곽에서 계산하므로 모양을 고치면 저절로 바뀐다."""
        shapes = {(j, u): profile(lambda pen, j=j, u=u: self.outline(j, u, pen)) for j in self.jamos for u in (False, True)}
        side, kern = solve(shapes, self.half, self.body)
        for g, (dl, dr) in self.nudge.items():
            side[g] = (side[g][0] + dl, side[g][1] + dr)
        for (l, r), v in self.pairs.items():
            for lu, ru in ((False, False), (True, False), (True, True)):
                pair = (l, lu), (r, ru)
                nearest = clearance(shapes[l, lu], shapes[r, ru]) - side[l, lu][1] - side[r, ru][0]
                kern[pair] = max(kern.get(pair, 0) + round(v * (self.body[True] / self.body[False] if ru else 1)), round(nearest))
        return shapes, side, kern

    def draw(self, jamo, upper, pen):
        left, right = self.solved[1][jamo, upper]
        bounds = BoundsPen(None)
        self.outline(jamo, upper, bounds)
        xmin, _, xmax, _ = bounds.bounds
        self.outline(jamo, upper, TransformPen(pen, (1, 0, 0, 1, left - xmin, 0)))
        return round(xmax - xmin) + left + right

    def kerning(self):
        """{((왼쪽 자모, 대문자?), (오른쪽 자모, 대문자?)): 값}"""
        return self.solved[2]
