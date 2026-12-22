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
