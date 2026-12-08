"""풀어쓰기 폰트 빌드.

    .venv/bin/python font/build.py      →  build/PurasugiProto.otf

구조
  - 입력 글리프: 한글 음절 11,172자 + 호환 자모 51자 (빈 글리프; 화면에 직접 그려지지 않음)
  - 출력 글리프: 기본 자모 28자 × (소문자 / 대문자 / 소문자고정)
  - GSUB
      ss02  : 음절 첫소리 ㅇ 생략 (선택 기능, 기본 꺼짐)
      ccmp  : 음절 → 자모 열 (항상 켜짐).  음절+U+FE00 → 첫 자모 대문자,  음절+U+FE01 → 소문자 고정
      calt  : 자동 대문자 — 텍스트 맨 앞 / 문장부호(. ? !) + 공백 다음 첫 자모
"""
from pathlib import Path

from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.t2CharStringPen import T2CharStringPen
from fontTools.ttLib import TTCollection
import ufoLib2

import jamo as J
import placeholder_glyphs as G

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "build" / "PurasugiProto.otf"
UFO = ROOT / "font" / "Purasugi.ufo"  # 편집기에서 그리는 원본 (make_template.py로 생성)
FAMILY = "Purasugi Proto"
# 라틴 글자·문장부호는 Noto Sans CJK KR(OFL)에서 빌려온다.
# (한글과 같은 폰트 안에 있어야 문장부호를 문맥 규칙이 볼 수 있음)
LATIN_SOURCE = ("/usr/share/fonts/noto-cjk/NotoSansCJK-Regular.ttc", "Noto Sans CJK KR")
BORROWED = [*range(0x20, 0x7F), 0xB7, 0x2013, 0x2014, 0x2018, 0x2019, 0x201C, 0x201D,
            0x2026, 0x3001, 0x3002, 0x300C, 0x300D, 0x300E, 0x300F]

VS_CAP, VS_LOCK = 0xFE00, 0xFE01


def uni(cp): return f"uni{cp:04X}"
def lc(j): return f"hj_{J.ROMAN[j]}"
def uc(j): return f"hj_{J.ROMAN[j]}.uc"
def lk(j): return f"hj_{J.ROMAN[j]}.lk"


def build_glyphs():
    charstrings, widths, cmap = {}, {}, {}

    def add(name, width, drawfn=None, glyphset=None):
        pen = T2CharStringPen(width, glyphset)
        if drawfn:
            drawfn(pen)
        charstrings[name] = pen.getCharString()
        widths[name] = width

    # .notdef
    def notdef(pen):
        for pts in ([(50, 0), (450, 0), (450, 700), (50, 700)], [(100, 50), (100, 650), (400, 650), (400, 50)]):
            pen.moveTo(pts[0]); [pen.lineTo(p) for p in pts[1:]]; pen.closePath()
    add(".notdef", 500, notdef)

    # 자모: 편집기에서 그린 글리프(UFO)가 있으면 그것을, 없거나 비어 있으면 임시 도형을 쓴다.
    ufo = ufoLib2.Font.open(UFO) if UFO.exists() else None
    drawn = []
    for j, _ in J.BASE:
        for name, upper, src_name in ((lc(j), False, lc(j)), (uc(j), True, uc(j)), (lk(j), False, lc(j))):
            g = ufo.get(src_name) if ufo else None
            if g is not None and (g.contours or g.components):
                add(name, round(g.width), lambda pen, g=g: g.draw(pen), glyphset=ufo)
                if name == src_name:
                    drawn.append(name)
            else:
                w = G.draw(j, upper, _NullPen())  # 두 번 그려서 advance를 먼저 얻는다
                add(name, w, lambda pen, j=j, upper=upper: G.draw(j, upper, pen))
    print(f"UFO에서 읽은 글리프 {len(drawn)}/56" + (f" (UFO: {UFO.name})" if ufo else " (UFO 없음 — 전부 임시 도형)"))

    # 입력 글리프 (빈 글리프)
    for cp in [*J.SYLLABLES, *J.COMPAT_JAMO, *J.CONJOINING, VS_CAP, VS_LOCK]:
        add(uni(cp), 0)
        cmap[cp] = uni(cp)

    # 옛한글 호환 자모(ㅥ..ㆎ): 풀어쓰기 대응이 아직 없음 → 상자 글리프로 표시.
    # fontconfig가 이 폰트를 '한국어 폰트'로 인정하려면 이 범위도 있어야 함 (glyph 0은 안 셈).
    add("hj_archaic", 500, notdef)
    for cp in J.ARCHAIC_COMPAT_JAMO:
        cmap[cp] = "hj_archaic"

    # 빌려온 라틴·문장부호
    src = next(f for f in TTCollection(LATIN_SOURCE[0]).fonts if f["name"].getDebugName(1) == LATIN_SOURCE[1])
    scmap, sgs = src.getBestCmap(), src.getGlyphSet()
    for cp in BORROWED:
        g = sgs[scmap[cp]]
        add(uni(cp), g.width, g.draw)
        cmap[cp] = uni(cp)

    return charstrings, widths, cmap


class _NullPen:
    def __getattr__(self, _): return lambda *a, **k: None


def build_features(glyph_names):
    def cls(names): return "[" + " ".join(names) + "]"

    lcs = [lc(j) for j, _ in J.BASE]
    ucs = [uc(j) for j, _ in J.BASE]
    inputs = [*J.SYLLABLES, *J.COMPAT_JAMO, *J.CONJOINING]
    ng_inputs = [cp for cp in J.SYLLABLES if J.starts_with_ieung(cp)]

    def ms_lookup(name, cps, drop_ng, first):
        rules = []
        for cp in cps:
            seq = J.decompose(cp, drop_ng)
            out = [first(seq[0])] + [lc(x) for x in seq[1:]]
            rules.append(f"  sub {uni(cp)} by {' '.join(out)};")
        return f"lookup {name} {{\n" + "\n".join(rules) + f"\n}} {name};\n"

    any_ = [g for g in glyph_names if g != ".notdef"]
    fea = [
        "languagesystem DFLT dflt;", "languagesystem hang dflt;", "languagesystem latn dflt;",
        f"@IN = {cls(uni(c) for c in inputs)};",
        f"@IN_NG = {cls(uni(c) for c in ng_inputs)};",
        f"@LC = {cls(lcs)};",
        f"@UC = {cls(ucs)};",
        f"@ANY = {cls(any_)};",
        f"@END = {cls(uni(c) for c in (0x2E, 0x3F, 0x21, 0x3002))};",
        f"@OPEN = {cls(uni(c) for c in (0x22, 0x27, 0x28, 0x5B, 0x2018, 0x201C, 0x300C, 0x300E))};",
        f"@CLOSE = {cls(uni(c) for c in (0x22, 0x27, 0x29, 0x5D, 0x2019, 0x201D, 0x300D, 0x300F))};",
        "@SP = [uni0020];",
        # --- ss02: ㅇ 생략 (lookup 목록 순서 = 적용 순서이므로 ccmp보다 먼저 정의) ---
        ms_lookup("NG_CAP", ng_inputs, True, uc),
        ms_lookup("NG_LOCK", ng_inputs, True, lk),
        f"lookup NG_MARKED {{\n  sub @IN_NG' lookup NG_CAP {uni(VS_CAP)};\n"
        f"  sub @IN_NG' lookup NG_LOCK {uni(VS_LOCK)};\n}} NG_MARKED;",
        ms_lookup("NG_PLAIN", ng_inputs, True, lc),
        # --- ccmp: 기본 분해 ---
        ms_lookup("CAP", inputs, False, uc),
        ms_lookup("LOCK", inputs, False, lk),
        f"lookup MARKED {{\n  sub @IN' lookup CAP {uni(VS_CAP)};\n"
        f"  sub @IN' lookup LOCK {uni(VS_LOCK)};\n}} MARKED;",
        ms_lookup("PLAIN", inputs, False, lc),
        # --- calt: 자동 대문자 ---
        "lookup AUTOCAP_START {\n"
        "  ignore sub @ANY @OPEN @LC';\n  sub @OPEN @LC' by @UC;\n"
        "  ignore sub @ANY @LC';\n  sub @LC' by @UC;\n} AUTOCAP_START;",
        "lookup AUTOCAP_SENTENCE {\n"
        "  sub @END @SP @LC' by @UC;\n"
        "  sub @END @CLOSE @SP @LC' by @UC;\n"
        "  sub @END @SP @OPEN @LC' by @UC;\n} AUTOCAP_SENTENCE;",
        "feature ss02 {\n  featureNames { name \"Drop silent ieung\"; };\n"
        "  lookup NG_MARKED;\n  lookup NG_PLAIN;\n} ss02;",
        "feature ccmp {\n  lookup MARKED;\n  lookup PLAIN;\n} ccmp;",
        "feature calt {\n  lookup AUTOCAP_START;\n  lookup AUTOCAP_SENTENCE;\n} calt;",
    ]
    return "\n".join(fea)


def main():
    charstrings, widths, cmap = build_glyphs()
    order = list(charstrings)

    fb = FontBuilder(1000, isTTF=False)
    fb.setupGlyphOrder(order)
    fb.setupCharacterMap(cmap)
    fb.setupCFF("PurasugiProto-Regular", {"FullName": f"{FAMILY} Regular"}, charstrings, {})
    fb.setupHorizontalMetrics({g: (w, 0) for g, w in widths.items()})
    fb.setupHorizontalHeader(ascent=950, descent=-250)
    fb.setupNameTable({"familyName": FAMILY, "styleName": "Regular",
                       "version": "Version 0.1", "copyright": "Latin glyphs from Noto Sans CJK (SIL OFL 1.1)"})
    fb.setupOS2(sTypoAscender=950, sTypoDescender=-250, sTypoLineGap=0,
                usWinAscent=1000, usWinDescent=300, sxHeight=G.LOWER_H, sCapHeight=G.UPPER_H,
                achVendID="NONE", fsType=0)
    fb.setupPost()
    font = fb.font
    # hmtx의 lsb를 실제 윤곽 기준으로 채움
    cs = font["CFF "].cff[0].CharStrings
    for g, w in widths.items():
        bounds = cs[g].calcBounds(None)
        font["hmtx"].metrics[g] = (w, round(bounds[0]) if bounds else 0)
    font["OS/2"].recalcUnicodeRanges(font)
    font["OS/2"].recalcCodePageRanges(font)

    addOpenTypeFeaturesFromString(font, build_features(order))
    OUT.parent.mkdir(exist_ok=True)
    font.save(OUT)
    print(f"wrote {OUT}  ({len(order)} glyphs)")


if __name__ == "__main__":
    main()
