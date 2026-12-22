"""편집기용 시작 템플릿(UFO) 생성.

    .venv/bin/python font/make_template.py                 →  font/Purasugi.ufo
    .venv/bin/python font/make_template.py --style serif   →  font/PurasugiSerif.ufo
    .venv/bin/python font/make_template.py --add-missing   →  이미 있는 모든 UFO에 빠진 자모만 추가

- 자모 23자 × 대문자/소문자 = 46 글리프. 임시 도형이 들어 있으므로 그 위에 덮어 그리면 된다.
- 소문자 글리프에는 호환 자모 코드(ㄱ=U+3131…)를 붙여 두었다. 편집기 미리보기 창에 ㄱㅏㄴㅏ를 바로 칠 수 있다.
- 비교용 라틴 A–Z a–z(스타일에 맞는 Noto CJK)도 넣었다. 크기와 굵기 비교용이며 빌드에는 쓰이지 않는다.
- 이미 파일이 있으면 그린 것을 덮어쓰지 않도록 중단한다.
- --add-missing은 정서법에 글자가 늘었을 때 쓴다. 새 글리프 파일과 목록(contents.plist, glyphOrder)만 쓰고
  이미 있는 글리프 파일은 건드리지 않는다.
"""
import argparse
import sys

import ufoLib2
from fontTools.misc import plistlib
from fontTools.ufoLib.glifLib import GlyphSet
from ufoLib2.objects import Guideline

import jamo as J
from build import STYLES, latin_font, lc, uc


COMPAT = {chr(cp): cp for cp in J.COMPAT_JAMO}


def add_missing(style):
    G, UFO = style.placeholder, style.ufo
    glyphs = GlyphSet(str(UFO / "glyphs"), expectContentsFile=True)
    names = [(uc(j) if upper else lc(j), j, upper) for upper in (False, True) for j, _ in J.BASE]
    new = [n for n in names if n[0] not in glyphs]
    if not new:
        print(f"{UFO.name}: 빠진 글자 없음")
        return
    for name, j, upper in new:
        g = ufoLib2.objects.Glyph(name)
        g.width = G.draw(j, upper, g.getPen())
        if not upper:
            g.unicodes = [COMPAT[j]]
        glyphs.writeGlyph(name, g, g.drawPoints)
    glyphs.writeContents()

    lib_path = UFO / "lib.plist"
    lib = plistlib.loads(lib_path.read_bytes())
    order = lib["public.glyphOrder"]
    for name, _, _ in new:   # 자모 순서에서 바로 앞 글자 뒤에 끼운다
        i = [n for n, _, _ in names].index(name)
        order.insert(order.index(names[i - 1][0]) + 1, name)
    lib_path.write_bytes(plistlib.dumps(lib, sort_keys=False))
    print(f"{UFO.name}: {' '.join(n for n, _, _ in new)} 추가")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--style", choices=list(STYLES), default="sans")
    ap.add_argument("--add-missing", action="store_true", help="이미 있는 모든 UFO에 빠진 자모만 추가")
    a = ap.parse_args()
    if a.add_missing:
        for style in STYLES.values():
            if style.ufo.exists():
                add_missing(style)
        return
    style = STYLES[a.style]
    G, OUT = style.placeholder, style.ufo
    if OUT.exists():
        sys.exit(f"{OUT} 이미 있음 — 그린 글리프를 보호하기 위해 중단합니다.")

    ufo = ufoLib2.Font()
    info = ufo.info
    info.familyName, info.styleName = style.family.removesuffix(" Proto"), "Regular"
    info.unitsPerEm = 1000
    info.xHeight, info.capHeight = G.LOWER_H, G.UPPER_H
    info.ascender, info.descender = 950, -250
    info.guidelines = [
        Guideline(y=G.LOWER_H, name="소문자 높이"),
        Guideline(y=G.UPPER_H, name="대문자 높이"),
        Guideline(y=G.LOWER_H / 2, name="소문자 중간"),
        Guideline(y=G.UPPER_H / 2, name="대문자 중간"),
    ]
    if hasattr(G, "ASCENDER"):
        info.guidelines += [Guideline(y=G.ASCENDER, name="어센더"), Guideline(y=-G.DESCENDER, name="디센더")]

    order = []
    for upper in (False, True):
        for j, _ in J.BASE:
            name = uc(j) if upper else lc(j)
            g = ufo.newGlyph(name)
            g.width = G.draw(j, upper, g.getPen())
            if not upper:
                g.unicodes = [COMPAT[j]]
            order.append(name)

    src = latin_font(style)
    scmap, sgs = src.getBestCmap(), src.getGlyphSet()
    for c in "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz":
        name = f"ref.{c}"
        g = ufo.newGlyph(name)
        sgs[scmap[ord(c)]].draw(g.getPen())
        g.width = sgs[scmap[ord(c)]].width
        g.unicodes = [ord(c)]
        g.markColor = "0.6,0.6,0.6,1"
        order.append(name)

    ufo.glyphOrder = order
    ufo.save(OUT)
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
