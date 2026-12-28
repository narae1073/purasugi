"""풀어쓰기 폰트 빌드.

    .venv/bin/python font/build.py                 →  build/PurasugiProto.otf + build/PurasugiSerifProto.otf
    .venv/bin/python font/build.py --style serif   →  세리프만

구조
  - 입력 글리프: 한글 음절 11,172자 + 호환 자모 52자 (보통은 낱자모로 바뀌어 화면에 나오지 않는다. draw_inputs 참고)
  - 출력 글리프: 기본 자모 23자 × (소문자 / 대문자 / 소문자고정)
  - GSUB
      ccmp  : 분해 (항상 켜짐)
                기존 글(음절·첫가끝 자모)  → 소문자 (자동 대문자 대상)
                낱자모 글: 호환 자모 ㄱ    → 소문자 고정 (쓴 그대로)
                           반각 자모 ﾡ     → 대문자
      calt  : 자동 대문자 (기존 글에만) — 텍스트 맨 앞 / 문장부호(. ? !) + 공백 다음 첫 자모
"""
import argparse
import copy
import os
import shutil
from dataclasses import dataclass
from pathlib import Path
from types import ModuleType

from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.fontBuilder import FontBuilder
from fontTools.misc.psCharStrings import T2CharString, T2OutlineExtractor
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.t2CharStringPen import T2CharStringPen
from fontTools.ttLib import TTCollection
import ufoLib2

import jamo as J
import placeholder_glyphs
import serif_glyphs
import hook_glyphs
import hand_glyphs
import script_glyphs
import cursive_glyphs
import bangul_glyphs
import myeongjo_glyphs
import spacing
from fontTools.pens.transformPen import TransformPen

ROOT = Path(__file__).resolve().parent.parent
VERSION = "0.200"      # 폰트 안에 적히는 판 번호. 릴리스 꼬리표(v0.2)와 맞춘다
NOTO = Path("/usr/share/fonts/noto-cjk")


@dataclass
class Style:
    family: str
    ps_name: str
    ufo: Path             # 편집기에서 그리는 원본 (make_template.py로 생성)
    placeholder: ModuleType  # UFO에 없는 글자를 그릴 임시 도형
    # 라틴 글자·문장부호는 Noto CJK(OFL)에서 빌려온다.
    # (한글과 같은 폰트 안에 있어야 문장부호를 문맥 규칙이 볼 수 있음)
    latin_source: tuple[Path, str]
    latin_slant: float = 0.0  # 빌려온 라틴을 한글과 같이 기울일 때 (tan 값)

    @property
    def out(self) -> Path:
        return ROOT / "build" / f"{self.ps_name.split('-')[0]}.otf"


STYLES = {
    "sans": Style("Purasugi Proto", "PurasugiProto-Regular", ROOT / "font" / "Purasugi.ufo",
                  placeholder_glyphs, (NOTO / "NotoSansCJK-Regular.ttc", "Noto Sans CJK KR")),
    "serif": Style("Purasugi Serif Proto", "PurasugiSerifProto-Regular", ROOT / "font" / "PurasugiSerif.ufo",
                   serif_glyphs, (NOTO / "NotoSerifCJK-Regular.ttc", "Noto Serif CJK KR")),
    # 세리프 손편집본: PurasugiSerif.ufo를 복사해 편집기로만 고친다 (make_template.py로 다시 만들지 않음)
    "serifedit": Style("Purasugi Serif Edit Proto", "PurasugiSerifEditProto-Regular",
                       ROOT / "font" / "PurasugiSerifEdit.ufo",
                       serif_glyphs, (NOTO / "NotoSerifCJK-Regular.ttc", "Noto Serif CJK KR")),
    # 갈고리: 모음 기둥 끝이 왼쪽으로 감김 — 흘려 써도 모음이 ㄱ·ㄴ과 헷갈리지 않게
    "hook": Style("Purasugi Hook Proto", "PurasugiHookProto-Regular", ROOT / "font" / "PurasugiHook.ufo",
                  hook_glyphs, (NOTO / "NotoSansCJK-Regular.ttc", "Noto Sans CJK KR")),
    # 손글씨: 갈고리 원칙을 펜으로 쓴 것처럼 (필압, 기울기, 흔들림)
    "hand": Style("Purasugi Hand Proto", "PurasugiHandProto-Regular", ROOT / "font" / "PurasugiHand.ufo",
                  hand_glyphs, (NOTO / "NotoSansCJK-Regular.ttc", "Noto Sans CJK KR"),
                  latin_slant=hand_glyphs.SLANT),
    # 흘림체: 손글씨 펜으로 글자끼리 이어 씀. 모음은 고리로 이어짐
    "script": Style("Purasugi Script Proto", "PurasugiScriptProto-Regular", ROOT / "font" / "PurasugiScript.ufo",
                    script_glyphs, (NOTO / "NotoSansCJK-Regular.ttc", "Noto Sans CJK KR"),
                    latin_slant=script_glyphs.SLANT),
    # 영어 필기체 모양: 둥근 자음, 위로 솟는 고리(ㅏㅓㅣㅐㅔ)·아래로 내려가는 고리(ㅜ)·e 고리(ㅗ)
    "cursive": Style("Purasugi Cursive Proto", "PurasugiCursiveProto-Regular", ROOT / "font" / "PurasugiCursive.ufo",
                     cursive_glyphs, (NOTO / "NotoSansCJK-Regular.ttc", "Noto Sans CJK KR"),
                     latin_slant=cursive_glyphs.SLANT),
    # 방울: 둥글린 자음(ㅁ은 손으로 쓴 멤 모양) + 손으로 쓴 풀어쓰기 모음
    "bangul": Style("Purasugi Bangul Proto", "PurasugiBangulProto-Regular", ROOT / "font" / "PurasugiBangul.ufo",
                    bangul_glyphs, (NOTO / "NotoSansCJK-Regular.ttc", "Noto Sans CJK KR")),
    # 방울 명조: 방울의 뼈대에 명조의 부리·맺음과 굵기 대비를 입힌 세리프체
    "myeongjo": Style("Purasugi Bangul Myeongjo Proto", "PurasugiBangulMyeongjoProto-Regular",
                      ROOT / "font" / "PurasugiBangulMyeongjo.ufo",
                      myeongjo_glyphs, (NOTO / "NotoSerifCJK-Regular.ttc", "Noto Serif CJK KR")),
}
BORROWED = [*range(0x20, 0x7F), 0xB7, 0x2013, 0x2014, 0x2018, 0x2019, 0x201C, 0x201D,
            0x2026, 0x3001, 0x3002, 0x300C, 0x300D, 0x300E, 0x300F]


INPUTS = [*J.SYLLABLES, *J.CONJOINING, *J.COMPAT_JAMO, *J.UPPERCASE]     # 낱자모로 풀리는 글자들


def uni(cp): return f"uni{cp:04X}"
def lc(j): return f"hj_{J.ROMAN[j]}"
def uc(j): return f"hj_{J.ROMAN[j]}.uc"
def lk(j): return f"hj_{J.ROMAN[j]}.lk"


def latin_font(style: Style):
    path, family = style.latin_source
    return next(f for f in TTCollection(str(path)).fonts if f["name"].getDebugName(1) == family)


def build_glyphs(style: Style):
    G, UFO = style.placeholder, style.ufo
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
    print(f"UFO에서 읽은 글리프 {len(drawn)}/{2 * len(J.BASE)}" + (f" (UFO: {UFO.name})" if ufo else " (UFO 없음 — 전부 임시 도형)"))

    # 입력 글리프. 자리만 만들어 두고 그림은 draw_inputs()가 채운다
    for cp in INPUTS:
        add(uni(cp), 0)
        cmap[cp] = uni(cp)

    # 옛한글 호환 자모(ㅥ..ㆎ): 풀어쓰기 대응이 아직 없음 → 상자 글리프로 표시.
    # fontconfig가 이 폰트를 '한국어 폰트'로 인정하려면 이 범위도 있어야 함 (glyph 0은 안 셈).
    add("hj_archaic", 500, notdef)
    for cp in J.ARCHAIC_COMPAT_JAMO:
        cmap[cp] = "hj_archaic"

    # 빌려온 라틴·문장부호
    src = latin_font(style)
    scmap, sgs = src.getBestCmap(), src.getGlyphSet()
    for cp in BORROWED:
        g = sgs[scmap[cp]]
        if style.latin_slant:
            add(uni(cp), g.width, lambda pen, g=g: g.draw(TransformPen(pen, (1, 0, style.latin_slant, 1, 0, 0))))
        else:
            add(uni(cp), g.width, g.draw)
        cmap[cp] = uni(cp)

    cmap[0xA0] = uni(0x20)     # 줄바꿈 없는 빈칸

    return charstrings, widths, cmap


def draw_inputs(cff, widths, kerning):
    """입력 글리프(강, ㄱ…)에 풀어 쓴 모양을 그려 넣는다.

    보통은 ccmp가 입력 글리프를 낱자모 글리프로 바꾸므로 이 그림은 보이지 않는다. ccmp를 쓰지 않는 프로그램에서
    글이 빈칸으로 사라지지 않게 하는 대비책이다. (그때는 자동 대문자와 음절 사이 커닝이 빠진다)
    낱자모의 윤곽을 서브루틴으로 한 번만 담고 음절마다 불러 쓰므로 파일이 크게 늘지 않는다.
    """
    chars, subrs = cff.topDictIndex[0].CharStrings, cff.GlobalSubrs
    letters = {}                 # 글리프 이름 → (서브루틴 번호, 시작점, 끝점, 테두리)
    for j, _ in J.BASE:
        for name in (lc(j), uc(j), lk(j)):
            program = chars[name].program
            i = next(i for i, t in enumerate(program) if t in ("rmoveto", "hmoveto", "vmoveto"))
            start = {"rmoveto": tuple(program[i - 2:i]), "hmoveto": (program[i - 1], 0), "vmoveto": (0, program[i - 1])}[program[i]]
            tracer = T2OutlineExtractor(_NullPen(), [], subrs, 0, 0)
            tracer.execute(chars[name])
            letters[name] = len(subrs), start, tracer.currentPoint, chars[name].calcBounds(None)
            subrs.append(T2CharString(program=[*program[i + 1:-1], "return"]))      # 첫 이동과 endchar를 뺀 나머지
    bias = 107                   # 서브루틴이 1240개보다 적을 때 CFF가 정한 값

    for cp in INPUTS:
        names, form = glyphs_for(cp), uni(cp)
        program, boxes, x, cur = [], [], 0, (0, 0)
        for k, name in enumerate(names):
            number, start, end, (x0, y0, x1, y1) = letters[name]
            boxes.append((x + x0, y0, x + x1, y1))
            program += [x + start[0] - cur[0], start[1] - cur[1], "rmoveto", number - bias, "callgsubr"]
            cur = x + end[0], end[1]
            x += widths[name] + (kerning.get((name, names[k + 1]), 0) if k + 1 < len(names) else 0)
        widths[form] = x
        chars[form].program = [x, *program, "endchar"]
        # 저장할 때까지 테두리를 여러 번 재는데 1만 개를 다시 그려 재면 오래 걸린다 → 아는 값을 바로 돌려준다
        x0, y0, x1, y1 = zip(*boxes) if boxes else [()] * 4
        chars[form].calcBounds = lambda _, box=boxes and (min(x0), min(y0), max(x1), max(y1)) or None: box


class _NullPen:
    def __getattr__(self, _): return lambda *a, **k: None


def glyphs_for(cp):
    """입력 글자 하나를 푼 낱자모 글리프 이름들"""
    if cp in J.UPPERCASE:  # 반각 자모(와 ㆁ의 U+114C) = 대문자. 둘로 풀리는 것은 첫 글자만 크다 (ￄ = Ya)
        return [(lk if k else uc)(j) for k, j in enumerate(J.decompose(cp))]
    if cp in J.COMPAT_JAMO:
        form = lk          # 직접 친 낱자모 = 쓴 그대로 소문자
    else:
        form = lc          # 기존 모아쓰기 글 = 자동 대문자 대상
    return [form(j) for j in J.decompose(cp)]


def build_features(glyph_names):
    def cls(names): return "[" + " ".join(names) + "]"

    lcs = [lc(j) for j, _ in J.BASE]
    ucs = [uc(j) for j, _ in J.BASE]

    def ms_lookup(name, cps, per_subtable=1500):
        # 분해 결과가 비면(홀로 쓰인 첫소리 ㅇ) 규칙을 만들지 않는다 → 폭 0인 빈 글리프로 남아 안 보임
        rules = [f"  sub {uni(cp)} by {' '.join(g)};" for cp in cps if (g := glyphs_for(cp))]
        # 하위 표 하나는 64KB 오프셋 한계가 있다. 1만 개 넘는 규칙을 한 표에 넣으면 넘쳐서
        # fontTools가 저장할 때 표를 하나씩 쪼개느라 몇 분이 걸린다 → 미리 나눠 둔다.
        chunks = ["\n".join(rules[i:i + per_subtable]) for i in range(0, len(rules), per_subtable)]
        return f"lookup {name} useExtension {{\n" + "\n  subtable;\n".join(chunks) + f"\n}} {name};\n"

    any_ = [g for g in glyph_names if g != ".notdef"]
    fea = [
        "languagesystem DFLT dflt;", "languagesystem hang dflt;", "languagesystem latn dflt;",
        f"@LC = {cls(lcs)};",
        f"@UC = {cls(ucs)};",
        f"@ANY = {cls(any_)};",
        f"@END = {cls(uni(c) for c in (0x2E, 0x3F, 0x21, 0x3002))};",
        f"@OPEN = {cls(uni(c) for c in (0x22, 0x27, 0x28, 0x5B, 0x2018, 0x201C, 0x300C, 0x300E))};",
        f"@CLOSE = {cls(uni(c) for c in (0x22, 0x27, 0x29, 0x5D, 0x2019, 0x201D, 0x300D, 0x300F))};",
        "@SP = [uni0020];",
        # --- ccmp: 기본 분해 ---
        ms_lookup("PLAIN", INPUTS),
        # --- calt: 자동 대문자 ---
        "lookup AUTOCAP_START {\n"
        "  ignore sub @ANY @OPEN @LC';\n  sub @OPEN @LC' by @UC;\n"
        "  ignore sub @ANY @LC';\n  sub @LC' by @UC;\n} AUTOCAP_START;",
        "lookup AUTOCAP_SENTENCE {\n"
        "  sub @END @SP @LC' by @UC;\n"
        "  sub @END @CLOSE @SP @LC' by @UC;\n"
        "  sub @END @SP @OPEN @LC' by @UC;\n} AUTOCAP_SENTENCE;",
        "feature ccmp {\n  lookup PLAIN;\n} ccmp;",
        "feature calt {\n  lookup AUTOCAP_START;\n  lookup AUTOCAP_SENTENCE;\n} calt;",
    ]
    return "\n".join(fea)


def build_kerning(font, G):
    """커닝(GPOS). 직접 친 소문자(.lk)는 소문자와 같은 묶음이다.

    같은 표를 kern과 dist 두 기능에 등록한다. 파이어폭스는 한글에는 kern을 기본으로 꺼 두지만(font-kerning: auto)
    dist는 늘 켜 둔다. 같은 lookup이므로 둘 다 켜져도 한 번만 적용된다."""
    def cls(g): return f"[{lc(g[0])} {lk(g[0])}]" if not g[1] else f"[{uc(g[0])}]"
    rules = [f"  pos {cls(l)} {cls(r)} {v};" for (l, r), v in sorted(G.kerning().items())]
    # 빌려온 라틴·문장부호와는 부딪히지 않게만 한다 (ㅡ의 갈고리와 느낌표 등)
    gs, own = font.getGlyphSet(), [(j, u) for j, _ in J.BASE for u in (False, True)]
    shape = {n: spacing.profile(gs[n].draw) for n in [*(uc(j) if u else lc(j) for j, u in own), *map(uni, BORROWED)]
             if (b := BoundsPen(gs), gs[n].draw(b), b.bounds)[2]}
    side = {n: (font["hmtx"][n][1], font["hmtx"][n][0] - font["hmtx"][n][1] - shape[n][1]) for n in shape}
    for g in own:
        name = uc(g[0]) if g[1] else lc(g[0])
        for other in map(uni, BORROWED):
            if other not in shape:
                continue
            for l, r, pair in ((name, other, f"{cls(g)} [{other}]"), (other, name, f"[{other}] {cls(g)}")):
                v = round(spacing.clearance(shape[l], shape[r]) - side[l][1] - side[r][0])
                if v >= spacing.MIN_KERN:
                    rules.append(f"  pos {pair} {v};")
    fea = ("languagesystem DFLT dflt;\nlanguagesystem hang dflt;\nlanguagesystem latn dflt;\n"
           "lookup PAIRS {\n" + "\n".join(rules) + "\n} PAIRS;\n"
           "feature kern { lookup PAIRS; } kern;\nfeature dist { lookup PAIRS; } dist;")
    addOpenTypeFeaturesFromString(font, fea, tables=["GPOS"])
    print(f"커닝 {len(rules)}쌍")


def build(style: Style, gsub=None):
    """gsub: 다른 스타일에서 이미 컴파일한 GSUB. 글리프 순서가 같으므로 그대로 재사용 (빌드 시간 절반)."""
    G = style.placeholder
    charstrings, widths, cmap = build_glyphs(style)
    order = list(charstrings)

    fb = FontBuilder(1000, isTTF=False)
    fb.setupGlyphOrder(order)
    fb.setupCharacterMap(cmap)
    fb.setupCFF(style.ps_name, {"FullName": f"{style.family} Regular"}, charstrings,
                # 획 끝이 맞춰지는 높이(기준선, 소문자, 대문자)와 넘침. 비워 두면 까다롭게 보는 프로그램이 있을 수 있다
                {"BlueValues": [-12, 0, G.LOWER_H, G.LOWER_H + 12, G.UPPER_H, G.UPPER_H + 12]})
    kerning = G.kerning() if hasattr(G, "kerning") else {}
    draw_inputs(fb.font["CFF "].cff, widths,
                {(form(l[0]), form(r[0])): v for (l, r), v in kerning.items() if not l[1] and not r[1] for form in (lc, lk)})
    fb.setupHorizontalMetrics({g: (w, 0) for g, w in widths.items()})
    fb.setupHorizontalHeader(ascent=950, descent=-250)
    fb.font["head"].fontRevision = float(VERSION)
    # 고유 이름(3)과 전체 이름(4)을 빼면 안 된다. 이것이 없던 v0.1은 윈도우가 "올바른 글꼴 파일이 아니"라며 열지 않았고,
    # 이름과 몇 가지 흠을 고친 v0.2는 메모장과 워드에서 잘 된다
    fb.setupNameTable({"familyName": style.family, "styleName": "Regular", "psName": style.ps_name,
                       "uniqueFontIdentifier": f"{VERSION};{style.ps_name}", "fullName": f"{style.family} Regular",
                       "version": f"Version {VERSION}",
                       # 라틴·문장부호를 OFL 폰트에서 빌려 왔으므로 배포할 때 저작권 표시와 라이선스를 함께 담아야 한다
                       "copyright": "Copyright 2026 narae1073 (https://github.com/narae1073/purasugi). "
                                    f"Latin and punctuation glyphs from {style.latin_source[1]}, "
                                    f"{latin_font(style)['name'].getDebugName(0).rstrip('.')}, with Reserved Font Name 'Source'.",
                       "licenseDescription": "This Font Software is licensed under the SIL Open Font License, Version 1.1.",
                       "licenseInfoURL": "https://openfontlicense.org"}, mac=False)
    fb.setupOS2(sTypoAscender=950, sTypoDescender=-250, sTypoLineGap=0,
                usWinAscent=1000, usWinDescent=300, sxHeight=G.LOWER_H, sCapHeight=G.UPPER_H,
                achVendID="NONE", fsType=0, fsSelection=0x40)      # 0x40 = 보통 굵기
    fb.setupPost()
    font = fb.font
    # hmtx의 lsb를 실제 윤곽 기준으로 채움
    cs = font["CFF "].cff[0].CharStrings
    for g, w in widths.items():
        bounds = cs[g].calcBounds(None)
        font["hmtx"].metrics[g] = (w, round(bounds[0]) if bounds else 0)
    # 윈도우는 usWinAscent/Descent 밖을 잘라 그린다 → 실제 글리프 높이에 맞춘다 (필기체 고리가 아래로 깊음)
    ys = [b for g in widths if (b := cs[g].calcBounds(None))]
    font["OS/2"].usWinAscent = max(1000, round(max(b[3] for b in ys)))
    font["OS/2"].usWinDescent = max(300, round(-min(b[1] for b in ys)))
    font["OS/2"].recalcUnicodeRanges(font)
    font["OS/2"].recalcCodePageRanges(font)

    if gsub is not None:
        font["GSUB"] = copy.deepcopy(gsub)
    else:
        addOpenTypeFeaturesFromString(font, build_features(order))
    if hasattr(G, "kerning"):
        build_kerning(font, G)
    style.out.parent.mkdir(exist_ok=True)
    # 설치된 폰트는 이 파일을 가리키는 링크다. 실행 중인 앱들은 폰트 파일을 메모리에 매핑해 두므로
    # 제자리에서 덮어쓰면 그 앱들이 바뀐 파일을 읽다가 죽는다(실제로 fcitx5가 죽었음).
    # 임시 파일에 쓴 뒤 rename으로 바꿔치기하면, 이미 열린 앱은 옛 파일을 계속 안전하게 읽는다.
    tmp = style.out.with_suffix(".otf.tmp")
    font.save(tmp)
    os.replace(tmp, style.out)
    print(f"wrote {style.out}  ({len(order)} glyphs)")
    web_copy = ROOT / "web" / style.out.name  # 웹 글쓰기 도구용 사본
    shutil.copy(style.out, web_copy.with_suffix(".otf.tmp"))
    os.replace(web_copy.with_suffix(".otf.tmp"), web_copy)
    return font


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--style", choices=[*STYLES, "all"], default="all")
    a = ap.parse_args()
    gsub = None
    for name in (STYLES if a.style == "all" else [a.style]):
        font = build(STYLES[name], gsub)
        gsub = font["GSUB"]


if __name__ == "__main__":
    main()
