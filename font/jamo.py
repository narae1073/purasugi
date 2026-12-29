"""자모 목록과 음절 분해 규칙 (풀어쓰기 정서법).

이 파일이 "어떻게 푸는가"의 유일한 출처다. 폰트·키보드·웹 도구가 모두 여기서 규칙을 가져간다.

정서법
  - 글자 23자: 자음 15 + 모음 8 (ㅏ ㅓ ㅗ ㅜ ㅡ ㅣ ㅐ ㅔ)
  - ㅇ은 y 소리를 내는 글자다.
      ㅑ ㅕ ㅛ ㅠ ㅒ ㅖ  →  ㅇㅏ ㅇㅓ ㅇㅗ ㅇㅜ ㅇㅐ ㅇㅔ
      첫소리 ㅇ(소리 없음) →  쓰지 않음        (아 → ㅏ)
  - 받침 ㅇ(ng)은 위에 꼬리가 달린 글자 ㆁ로 쓴다 (강 → ㄱㅏㆁ). 옛이응 자리(U+3181)를 쓴다
  - 쌍자음·겹받침·이중모음은 푼다 (ㄲ → ㄱㄱ, ㄺ → ㄹㄱ, ㅘ → ㅗㅏ)
"""
import re

# (자모, 글리프 이름용 로마자)
CONSONANTS = [
    ("ㄱ", "g"), ("ㄴ", "n"), ("ㄷ", "d"), ("ㄹ", "r"), ("ㅁ", "m"),
    ("ㅂ", "b"), ("ㅅ", "s"), ("ㅇ", "y"), ("ㆁ", "ng"), ("ㅈ", "j"), ("ㅊ", "ch"),
    ("ㅋ", "k"), ("ㅌ", "t"), ("ㅍ", "p"), ("ㅎ", "h"),
]
VOWELS = [
    ("ㅏ", "a"), ("ㅓ", "eo"), ("ㅗ", "o"), ("ㅜ", "u"),
    ("ㅡ", "eu"), ("ㅣ", "i"), ("ㅐ", "ae"), ("ㅔ", "e"),
]
BASE = CONSONANTS + VOWELS
ROMAN = dict(BASE)

# 복합 자모 → 기본 자모 열
_COMPOUND = {
    # 쌍자음
    "ㄲ": "ㄱㄱ", "ㄸ": "ㄷㄷ", "ㅃ": "ㅂㅂ", "ㅆ": "ㅅㅅ", "ㅉ": "ㅈㅈ",
    # 겹받침
    "ㄳ": "ㄱㅅ", "ㄵ": "ㄴㅈ", "ㄶ": "ㄴㅎ", "ㄺ": "ㄹㄱ", "ㄻ": "ㄹㅁ",
    "ㄼ": "ㄹㅂ", "ㄽ": "ㄹㅅ", "ㄾ": "ㄹㅌ", "ㄿ": "ㄹㅍ", "ㅀ": "ㄹㅎ",
    "ㅄ": "ㅂㅅ",
    # y 이중모음: ㅇ(y) + 모음
    "ㅑ": "ㅇㅏ", "ㅕ": "ㅇㅓ", "ㅛ": "ㅇㅗ", "ㅠ": "ㅇㅜ", "ㅒ": "ㅇㅐ", "ㅖ": "ㅇㅔ",
    # w 이중모음과 ㅢ
    "ㅘ": "ㅗㅏ", "ㅙ": "ㅗㅐ", "ㅚ": "ㅗㅣ", "ㅝ": "ㅜㅓ", "ㅞ": "ㅜㅔ",
    "ㅟ": "ㅜㅣ", "ㅢ": "ㅡㅣ",
}
ATOMS = {j: [j] for j, _ in BASE}
ATOMS.update({k: list(v) for k, v in _COMPOUND.items()})


# 음절 안에서의 위치에 따라 달라지는 것은 ㅇ뿐이다
def initial_atoms(c: str) -> list[str]:
    return [] if c == "ㅇ" else ATOMS[c]          # 소리 없는 첫소리 ㅇ은 쓰지 않음


def final_atoms(c: str) -> list[str]:
    return ["ㆁ"] if c == "ㅇ" else ATOMS[c]       # 받침 ㅇ(ng) → ㆁ


# 유니코드 음절 구성 순서
_L = "ㄱㄲㄴㄷㄸㄹㅁㅂㅃㅅㅆㅇㅈㅉㅊㅋㅌㅍㅎ"
_V = "ㅏㅐㅑㅒㅓㅔㅕㅖㅗㅘㅙㅚㅛㅜㅝㅞㅟㅠㅡㅢㅣ"
_T = ["", *"ㄱㄲㄳㄴㄵㄶㄷㄹㄺㄻㄼㄽㄾㄿㅀㅁㅂㅄㅅㅆㅇㅈㅊㅋㅌㅍㅎ"]

SYLLABLES = range(0xAC00, 0xD7A4)
COMPAT_JAMO = (*range(0x3131, 0x3164), 0x3181)  # ㄱ..ㅣ, ㆁ (나머지 옛한글 제외)
ARCHAIC_COMPAT_JAMO = [cp for cp in range(0x3165, 0x318F) if cp != 0x3181]  # ㅥ..ㆎ

# 첫가끝 조합형 자모(U+1100 블록, 현대 자모만): (호환 자모, 위치)
CONJOINING = {
    **{0x1100 + i: (c, "L") for i, c in enumerate(_L)},
    **{0x1161 + i: (c, "V") for i, c in enumerate(_V)},
    **{0x11A8 + i: (c, "T") for i, c in enumerate(_T[1:])},
}


# 대문자 부호 → 호환 자모.  반각 자모(U+FFA1..FFDC) = 대문자.
# 반각 블록은 중간에 빈 번호가 있어 계산 대신 NFKC(둘 다 같은 첫가끝 자모로 정규화)로 짝을 찾는다.
# ㆁ만 반각 자모가 없다 → ㆁ를 NFKC로 정규화한 첫가끝 자모 U+114C를 대문자로 쓴다.
# 그래서 "NFKC 정규화를 하면 대·소문자가 같은 문자가 된다"는 성질은 ㆁ에서도 그대로다.
def _uppercase_map():
    import unicodedata as u
    by_nfkc = {u.normalize("NFKC", chr(cp)): chr(cp) for cp in COMPAT_JAMO}
    out = {}
    for cp in range(0xFFA1, 0xFFDD):
        c = chr(cp)
        if u.category(c) == "Lo" and u.normalize("NFKC", c) in by_nfkc:
            out[cp] = by_nfkc[u.normalize("NFKC", c)]
    out[ord(u.normalize("NFKC", "ㆁ"))] = "ㆁ"
    return out


UPPERCASE = _uppercase_map()
UPPER_OF = {compat: chr(up) for up, compat in UPPERCASE.items()}  # 'ㄱ' → 'ﾡ'


def decompose(cp: int) -> list[str]:
    """코드포인트 하나를 기본 자모 열로 푼다. 빈 목록일 수 있다(홀로 쓰인 첫소리 ㅇ)."""
    if cp in SYLLABLES:
        s = cp - 0xAC00
        l, v, t = _L[s // 588], _V[(s % 588) // 28], _T[s % 28]
        return initial_atoms(l) + ATOMS[v] + (final_atoms(t) if t else [])
    if cp in CONJOINING:
        c, pos = CONJOINING[cp]
        return initial_atoms(c) if pos == "L" else final_atoms(c) if pos == "T" else ATOMS[c]
    if cp in UPPERCASE:
        return ATOMS[UPPERCASE[cp]]
    return ATOMS[chr(cp)]  # 낱자모로 직접 쓴 ㅇ은 y


# ---------- 되모으기 (보통 글씨로 보여 줄 때) ----------
# 풀면 사라지는 음절 경계는 어림한다: 모음 앞의 자음 하나는 다음 음절의 첫소리로 본다 (걸음도 '거름'이 된다).
# 겹친 자음은 ㅅㅅ이면 받침(있어), y 앞이면 갈라서(학교), 나머지는 된소리로 본다(아까).
# 어떻게 모으든 다시 풀면 처음과 같은 글자들이 된다.
_L_OF = {"".join(initial_atoms(l)): l for l in _L}                # '' → ㅇ (소리 없는 첫소리)
_V_OF = {"".join(v): k for k, v in ATOMS.items() if k in _V}
_T_OF = {"".join(ATOMS[t]) if t != "ㅇ" else "ㆁ": t for t in _T[1:]}
_LETTER = {**{chr(cp): c for cp, c in UPPERCASE.items()}, **{chr(cp): chr(cp) for cp in COMPAT_JAMO}}
_VOWEL = re.compile("|".join(sorted(_V_OF, key=len, reverse=True)))
_RUN = re.compile("[가-힣%s]+" % "".join(_LETTER))


def _split(cluster: str, y: bool):
    """두 모음 사이의 자음들 → (앞 음절의 받침, 뒤 음절의 첫소리)"""
    if cluster[-1:] in ("", "ㆁ") or cluster == "ㅅㅅ" and not y:
        return cluster, ""
    n = 2 if cluster[-2:] in ("ㄱㄱ", "ㄷㄷ", "ㅂㅂ", "ㅅㅅ", "ㅈㅈ") and not y else 1
    return cluster[:-n], cluster[-n:]


def _regroup(run: str) -> str:
    letters = "".join(_LETTER.get(c, c) for c in run)  # 음절로 모을 수 없으면 이대로 둔다
    out, i = [], 0                                    # out: [첫소리, 가운뎃소리, 받침을 푼 것]
    while i < len(run):
        if run[i] not in _LETTER:                     # 이미 모여 있는 음절
            s = ord(run[i]) - 0xAC00
            out.append([_L[s // 588], _V[s % 588 // 28], "".join(final_atoms(_T[s % 28])) if s % 28 else ""])
            i += 1
            continue
        j = i
        while j < len(run) and run[j] in _LETTER:
            j += 1
        text, i = "".join(a for c in run[i:j] for a in ATOMS[_LETTER[c]]), j
        found = list(_VOWEL.finditer(text))
        ends = [0] + [m.end() for m in found]
        for k, m in enumerate(found):                 # 모음마다: 그 앞의 자음들을 앞 음절과 나눈다
            cluster = text[ends[k]:m.start()]
            tail, onset = _split(cluster, m[0][0] == "ㅇ")
            if not out:                               # 낱말 첫머리에는 앞 음절이 없다
                tail, onset = "", cluster
            if tail:
                out[-1][2] += tail
            out.append([_L_OF.get(onset), _V_OF[m[0]], ""])
        rest = text[ends[-1]:]
        if rest:
            if not out:
                return letters                        # 모음 없이 자음으로 시작한다
            out[-1][2] += rest
    if any(l is None or t and t not in _T_OF for l, _, t in out):
        return letters
    return "".join(chr(0xAC00 + _L.index(l) * 588 + _V.index(v) * 28 + (_T.index(_T_OF[t]) if t else 0)) for l, v, t in out)


def compose(text: str) -> str:
    """낱자모로 쓴 낱말을 음절로 모은다. 이미 모아 쓴 글은 그대로 둔다 ('ﾵㅜ원' → '수원', 'ㅕ' → '여')."""
    return _RUN.sub(lambda m: _regroup(m[0]) if any(c in _LETTER for c in m[0]) else m[0], text)
