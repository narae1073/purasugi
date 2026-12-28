"""방울 글꼴을 처음 보는 사람을 위한 안내 그림.

    .venv/bin/python font/guide.py images/bangul-guide.png

글자는 모두 윤곽으로 그려 넣으므로, 글자 모양을 고치면 빌드한 뒤 다시 실행하면 된다.
"""
import subprocess
import sys
from pathlib import Path

import uharfbuzz as hb
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTCollection

import jamo as J
from build import NOTO, STYLES

W, PAD = 1080, 84
INK, SOFT, LINE = "#17181c", "#8b8f98", "#dfe1e6"
TONES = (INK, "#0f7a72")                # 보기 낱말의 음절을 번갈아 칠한다


def load(path, family=None):
    index = 0
    if family:
        index = next(i for i, f in enumerate(TTCollection(str(path), lazy=True).fonts) if f["name"].getDebugName(1) == family)
    return hb.Font(hb.Face(hb.Blob.from_file_path(str(path)), index))


NEW = load(STYLES["bangul"].out)
OLD = load(NOTO / "NotoSansCJK-Regular.ttc", "Noto Sans CJK KR")
BOLD = load(NOTO / "NotoSansCJK-Bold.ttc", "Noto Sans CJK KR")


def linear(text):
    """모아쓴 글 → 낱자모 (직접 친 낱자모는 자동 대문자가 되지 않는다)"""
    return "".join("".join(J.decompose(ord(c))) if ord(c) in J.SYLLABLES else c for c in text)


class Sheet:
    def __init__(self):
        self.out = []

    def text(self, font, text, x, y, size, color=INK, anchor="start", colors=None):
        """기준선 (x, y)에 글을 놓고 폭을 돌려준다. colors: 글자마다 다른 색"""
        buf = hb.Buffer()
        buf.add_str(text)
        buf.guess_segment_properties()
        hb.shape(font, buf)
        s = size / font.face.upem
        width = sum(p.x_advance for p in buf.glyph_positions) * s
        x -= {"start": 0, "middle": width / 2, "end": width}[anchor]
        for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
            pen = SVGPathPen(None)
            font.draw_glyph_with_pen(info.codepoint, pen)
            if d := pen.getCommands():
                fill = colors[info.cluster] if colors else color
                self.out.append(f'<path fill="{fill}" transform="translate({x + pos.x_offset * s:.2f},{y}) scale({s:.5f},{-s:.5f})" d="{d}"/>')
            x += pos.x_advance * s
        return width

    def arrow(self, x, y, length=36):
        self.out.append(f'<path d="M{x},{y}h{length}m-11,-9l11,9l-11,9" fill="none" stroke="{SOFT}" stroke-width="3.5" '
                        'stroke-linecap="round" stroke-linejoin="round"/>')

    def rule(self, y):
        self.out.append(f'<path d="M{PAD},{y}H{W - PAD}" stroke="{LINE}" stroke-width="2"/>')

    def save(self, path, height):
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{height}"><rect width="100%" height="100%" fill="#fff"/>'
               + "".join(self.out) + "</svg>")
        subprocess.run(["rsvg-convert", "-o", str(path)], input=svg.encode(), check=True)


def draw(path):
    s = Sheet()
    # 제목: 이름을 그 글꼴로 쓴다
    s.text(NEW, linear("방울"), PAD - 7, 182, 140)
    s.text(BOLD, "방울 글꼴 읽는 법", W - PAD, 134, 42, anchor="end")
    s.text(OLD, "한글을 한 줄로 풀어 쓰는 글꼴", W - PAD, 180, 29, SOFT, "end")
    s.rule(230)

    # 모음 여덟: 짝끼리는 붙이고 짝 사이는 벌린다
    pair, gap = 176, (W - 2 * PAD - 4 * 176) / 3
    for i, v in enumerate("ㅏㅓㅗㅜㅡㅣㅐㅔ"):
        x, y = PAD + (pair + gap) * (i % 4), 356 + 160 * (i // 4)
        s.text(OLD, v, x + 24, y + 2, 58, SOFT, "middle")
        s.arrow(x + 62, y - 22)
        s.text(NEW, v, x + 144, y, 108, anchor="middle")
    s.rule(596)

    # 이응 셋: 쓰는 글자, 뜻, 보기
    rows = (("ㆁ", "받침 이응", "옛이응 모양", "강"), ("ㅇ", "y 소리", "야 여 요 유", "야"), (None, "소리 없는 첫 이응", "쓰지 않음", "아"))
    for i, (sign, head, note, ex) in enumerate(rows):
        y = 716 + 126 * i
        if sign:
            s.text(NEW, sign, PAD + 34, y, 84, anchor="middle")
        else:
            s.text(NEW, "ㅇ", PAD + 34, y, 84, LINE, "middle")
            s.out.append(f'<path d="M{PAD + 7},{y + 4}L{PAD + 61},{y - 50}" stroke="{SOFT}" stroke-width="5" stroke-linecap="round"/>')
        w = s.text(BOLD, head, PAD + 100, y - 6, 38)
        s.text(OLD, note, PAD + 100 + w + 18, y - 6, 31, SOFT)
        s.text(OLD, ex, 736, y + 2, 62, SOFT, "middle")
        s.arrow(784, y - 22)
        s.text(NEW, linear(ex), 844, y, 92)
    s.rule(1034)

    # 보기: 음절마다 색을 번갈아 원문과 짝을 보인다
    word = "안녕하세요"
    parts = [linear(c) for c in word]
    s.text(OLD, word, W / 2, 1122, 56, anchor="middle", colors=[TONES[i % 2] for i in range(len(word))])
    s.text(NEW, "".join(parts), W / 2, 1258, 124, anchor="middle", colors=[TONES[i % 2] for i, p in enumerate(parts) for _ in p])
    s.save(path, 1350)


if __name__ == "__main__":
    out = Path(sys.argv[1])
    out.parent.mkdir(exist_ok=True)
    draw(out)
    print(f"wrote {out}")
