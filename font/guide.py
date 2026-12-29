"""README에 넣는 그림: 방울을 처음 보는 사람을 위한 안내(bangul-guide.png), 글꼴마다의 미리보기(preview-*.png), 자판(keyboard.png).

    .venv/bin/python font/guide.py

글자는 모두 윤곽으로 그려 넣으므로, 글자 모양을 고치면 빌드한 뒤 다시 실행하면 된다.
"""
import subprocess
import sys

import uharfbuzz as hb
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTCollection

import jamo as J
from build import NOTO, ROOT, STYLES

sys.path.insert(0, str(ROOT / "keyboard"))
import layout  # noqa: E402

IMAGES = ROOT / "images"
SAMPLE = "다람쥐 헌 쳇바퀴에 타고파"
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
    # 모음 여덟: 짝끼리는 붙이고 짝 사이는 벌린다
    pair, gap = 176, (W - 2 * PAD - 4 * 176) / 3
    for i, v in enumerate("ㅏㅓㅗㅜㅡㅣㅐㅔ"):
        x, y = PAD + (pair + gap) * (i % 4), 156 + 160 * (i // 4)
        s.text(OLD, v, x + 24, y + 2, 58, SOFT, "middle")
        s.arrow(x + 62, y - 22)
        s.text(NEW, v, x + 144, y, 108, anchor="middle")
    s.rule(396)

    # 이응 셋: 쓰는 글자, 뜻, 보기
    rows = (("ㆁ", "받침 이응", "옛이응 모양", "강"), ("ㅇ", "y 소리", "야 여 요 유", "야"), (None, "소리 없는 첫 이응", "쓰지 않음", "아"))
    for i, (sign, head, note, ex) in enumerate(rows):
        y = 516 + 126 * i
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
    s.rule(834)

    # 보기: 음절마다 색을 번갈아 원문과 짝을 보인다
    word = "안녕하세요"
    parts = [linear(c) for c in word]
    s.text(OLD, word, W / 2, 922, 56, anchor="middle", colors=[TONES[i % 2] for i in range(len(word))])
    s.text(NEW, "".join(parts), W / 2, 1058, 124, anchor="middle", colors=[TONES[i % 2] for i, p in enumerate(parts) for _ in p])
    s.save(path, 1150)


def preview(style):
    """글꼴 하나로 쓴 한 줄. 견주어 볼 수 있게 글자 크기와 기준선이 모두 같다. 첫 글자는 폰트가 대문자로 바꾼다"""
    s = Sheet()
    s.text(load(STYLES[style].out), SAMPLE, 40, 84, 62)
    s.save(IMAGES / f"preview-{style}.png", 124)


def keyboard(path):
    """키마다 방울 글자를 크게, 영어 글자와 보통 낱자모를 작게. 두벌식과 다른 자리(ㆁ, ㅇ)는 색을 달리한다"""
    s, accent = Sheet(), TONES[1]
    letters = {code: j for _, code, j in layout.KEYS}
    size, high, gap, left, top = 68, 88, 8, 46, 40
    for r, (row, shift) in enumerate((("qwertyuiop[]\\", 0), ("asdfghjkl", 0.25), ("zxcvbnm", 0.75))):
        for c, key in enumerate(row):
            x, y = left + (c + shift) * (size + gap), top + r * (high + gap)
            j = letters.get("Key" + key.upper())
            new = j in ("ㆁ", "ㅇ")
            empty = key.isalpha() and not j
            s.out.append(f'<rect x="{x}" y="{y}" width="{size}" height="{high}" rx="10" fill="{"#f3f4f6" if empty else "#e6f3f1" if new else "#fff"}" '
                         f'stroke="{accent if new else LINE}" stroke-width="2"/>')
            if not key.isalpha():
                s.text(NEW, key, x + size / 2, y + 58, 38, INK, "middle")
                continue
            s.text(OLD, key, x + 10, y + 22, 17, SOFT)
            if j:
                s.text(NEW, j, x + size / 2, y + 60, 44, accent if new else INK, "middle")
                s.text(OLD, j, x + size - 9, y + high - 9, 15, SOFT, "end")
    y = top + 3 * (high + gap) + 24
    for x, fill, edge, note in ((left, "#e6f3f1", accent, "두벌식과 다른 자리: d는 받침 이응, i는 y 소리 이응"), (left + 560, "#f3f4f6", LINE, "비운 자리")):
        s.out.append(f'<rect x="{x}" y="{y - 15}" width="18" height="18" rx="4" fill="{fill}" stroke="{edge}" stroke-width="2"/>')
        s.text(OLD, note, x + 28, y, 20, SOFT)
    s.save(path, y + 34)


if __name__ == "__main__":
    IMAGES.mkdir(exist_ok=True)
    draw(IMAGES / "bangul-guide.png")
    for name in STYLES:
        if name != "serifedit":                    # 손으로 고치는 중인 사본
            preview(name)
    keyboard(IMAGES / "keyboard.png")
    print(f"wrote {IMAGES}")
