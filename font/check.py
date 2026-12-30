"""빌드한 폰트 검사.

    .venv/bin/python font/check.py                  # 모든 스타일 (스타일마다 따로 돌려 몇 초면 끝난다)
    .venv/bin/python font/check.py bangul myeongjo  # 고른 스타일만

  - 한글 음절 11,172자가 정서법대로 풀리는지, 낱자모·대문자·문장 첫 글자가 제대로 나오는지
  - 윈도우가 요구하는 이름이 다 있는지, 낱자모로 푸는 규칙을 모르는 프로그램에서도 글자가 비어 보이지 않는지
  - 커닝이 있는 스타일(방울, 방울 명조)은 모든 글자 쌍이 서로 부딪히지 않는지
브라우저에서 실제로 보이는지는 web/check_firefox.py로 본다 (파이어폭스는 한글에 kern을 쓰지 않는 등 다른 점이 있다).
"""
import sys
from concurrent.futures import ProcessPoolExecutor

import pathops
import uharfbuzz as hb
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

import jamo as J
from build import INPUTS, STYLES, glyphs_for


def shaping(style):
    font = TTFont(style.out)
    order, hbfont = font.getGlyphOrder(), hb.Font(hb.Face(hb.Blob.from_file_path(str(style.out))))

    def shape(text, **features):
        buf = hb.Buffer()
        buf.add_str(text)
        buf.guess_segment_properties()
        hb.shape(hbfont, buf, features)
        return [order[i.codepoint] for i in buf.glyph_infos]

    wrong = [chr(cp) for cp in J.SYLLABLES
             if shape("x" + chr(cp), calt=False)[1:] != [f"hj_{J.ROMAN[j]}" for j in J.decompose(cp)]]
    up = J.UPPER_OF
    cases = (("aㆁ", ["hj_ng.lk"]), ("a" + up["ㆁ"], ["hj_ng.uc"]), ("a" + up["ㄱ"] + up["ㅏ"], ["hj_g.uc", "hj_a.uc"]))
    wrong += [t for t, want in cases if shape(t)[1:] != want]
    if shape("강. 강")[-3] != "hj_g.uc" or shape("강", ss01=True)[0] != "hj_g.uc" or shape("“강", ss01=True)[1] != "hj_g.uc":
        wrong.append("문장 첫 글자")
    if shape("강")[0] != "hj_g" or shape("a 강", ss01=True)[2] != "hj_g":        # 크로미엄은 새 줄의 첫 낱말을 이렇게 따로 조판한다
        wrong.append("줄 첫 글자가 대문자")
    names = {n.nameID for n in font["name"].names if n.platformID == 3}
    wrong += [f"이름 {i}번 없음" for i in range(1, 7) if i not in names]      # 3, 4번이 없으면 윈도우가 폰트를 열지 않는다
    cmap = font.getBestCmap()
    wrong += [f"빈 글자 {chr(cp)}" for cp in INPUTS if glyphs_for(cp) and not font["hmtx"][cmap[cp]][0]]
    return wrong


def collisions(G):
    glyphs = {}
    for j, _ in J.BASE:
        for upper in (False, True):
            path = pathops.Path()
            glyphs[j, upper] = path, G.draw(j, upper, path.getPen())
    kern, hit = G.kerning(), []
    for l, (a, width) in glyphs.items():
        for r, (b, _) in glyphs.items():
            if r[1] and not l[1]:
                continue                     # 소문자 다음 대문자는 거의 없다
            moved = pathops.Path()
            b.draw(TransformPen(moved.getPen(), (1, 0, 0, 1, width + kern.get((l, r), 0), 0)))
            if list(pathops.op(a, moved, pathops.PathOp.INTERSECTION).segments):
                hit.append(l[0] + r[0])
    return hit


def check(name):
    style = STYLES[name]
    wrong = shaping(style)
    hit = collisions(style.placeholder) if hasattr(style.placeholder, "kerning") else None
    text = f"{name:10} 음절 {len(J.SYLLABLES)}자 " + (f"틀림 {len(wrong)}: {wrong[:5]}" if wrong else "모두 맞음")
    if hit is not None:
        text += f"   부딪히는 쌍 {len(hit)} {hit[:8] or ''}"
    return not wrong and not hit, text


if __name__ == "__main__":
    with ProcessPoolExecutor(4) as pool:
        results = list(pool.map(check, sys.argv[1:] or STYLES))
    print("\n".join(text for _, text in results))
    sys.exit(not all(ok for ok, _ in results))
