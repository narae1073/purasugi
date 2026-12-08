"""자모 목록과 음절 분해 규칙 (풀어쓰기 정서법).

이 파일이 "어떻게 푸는가"의 유일한 출처다. 정서법을 바꾸고 싶으면 ATOMS만 고치면 된다.
"""

# 기본 자모 28자: 자음 14 + 모음 14 (ㅐㅒㅔㅖ는 독립 글자)
# (자모, 글리프 이름용 로마자)
CONSONANTS = [
    ("ㄱ", "g"), ("ㄴ", "n"), ("ㄷ", "d"), ("ㄹ", "r"), ("ㅁ", "m"),
    ("ㅂ", "b"), ("ㅅ", "s"), ("ㅇ", "ng"), ("ㅈ", "j"), ("ㅊ", "ch"),
    ("ㅋ", "k"), ("ㅌ", "t"), ("ㅍ", "p"), ("ㅎ", "h"),
]
VOWELS = [
    ("ㅏ", "a"), ("ㅑ", "ya"), ("ㅓ", "eo"), ("ㅕ", "yeo"), ("ㅗ", "o"),
    ("ㅛ", "yo"), ("ㅜ", "u"), ("ㅠ", "yu"), ("ㅡ", "eu"), ("ㅣ", "i"),
    ("ㅐ", "ae"), ("ㅒ", "yae"), ("ㅔ", "e"), ("ㅖ", "ye"),
]
BASE = CONSONANTS + VOWELS
ROMAN = dict(BASE)

# 복합 자모 → 기본 자모 열
_COMPOUND = {
    # 쌍자음: 풂
    "ㄲ": "ㄱㄱ", "ㄸ": "ㄷㄷ", "ㅃ": "ㅂㅂ", "ㅆ": "ㅅㅅ", "ㅉ": "ㅈㅈ",
    # 겹받침: 풂
    "ㄳ": "ㄱㅅ", "ㄵ": "ㄴㅈ", "ㄶ": "ㄴㅎ", "ㄺ": "ㄹㄱ", "ㄻ": "ㄹㅁ",
    "ㄼ": "ㄹㅂ", "ㄽ": "ㄹㅅ", "ㄾ": "ㄹㅌ", "ㄿ": "ㄹㅍ", "ㅀ": "ㄹㅎ",
    "ㅄ": "ㅂㅅ",
    # 이중모음: 풂 (ㅐㅒㅔㅖ는 제외 — 독립 글자)
    "ㅘ": "ㅗㅏ", "ㅙ": "ㅗㅐ", "ㅚ": "ㅗㅣ", "ㅝ": "ㅜㅓ", "ㅞ": "ㅜㅔ",
    "ㅟ": "ㅜㅣ", "ㅢ": "ㅡㅣ",
}
ATOMS = {j: [j] for j, _ in BASE}
ATOMS.update({k: list(v) for k, v in _COMPOUND.items()})

# 유니코드 음절 구성 순서
_L = "ㄱㄲㄴㄷㄸㄹㅁㅂㅃㅅㅆㅇㅈㅉㅊㅋㅌㅍㅎ"
_V = "ㅏㅐㅑㅒㅓㅔㅕㅖㅗㅘㅙㅚㅛㅜㅝㅞㅟㅠㅡㅢㅣ"
_T = ["", *"ㄱㄲㄳㄴㄵㄶㄷㄹㄺㄻㄼㄽㄾㄿㅀㅁㅂㅄㅅㅆㅇㅈㅊㅋㅌㅍㅎ"]

SYLLABLES = range(0xAC00, 0xD7A4)
COMPAT_JAMO = range(0x3131, 0x3164)  # ㄱ..ㅣ (옛한글 제외)
ARCHAIC_COMPAT_JAMO = range(0x3165, 0x318F)  # ㅥ..ㆎ


# 첫가끝 조합형 자모(U+1100 블록, 현대 자모만) → 호환 자모
CONJOINING = {
    **{0x1100 + i: c for i, c in enumerate(_L)},
    **{0x1161 + i: c for i, c in enumerate(_V)},
    **{0x11A8 + i: c for i, c in enumerate(_T[1:])},
}


# 반각 자모(U+FFA1..FFDC) → 호환 자모.  B 방식에서 반각 = 대문자.
# 반각 블록은 중간에 빈 번호가 있어 계산 대신 NFKC(둘 다 같은 첫가끝 자모로 정규화)로 짝을 찾는다.
def _halfwidth_map():
    import unicodedata as u
    by_nfkc = {u.normalize("NFKC", chr(cp)): chr(cp) for cp in COMPAT_JAMO}
    out = {}
    for cp in range(0xFFA1, 0xFFDD):
        c = chr(cp)
        if u.category(c) == "Lo" and u.normalize("NFKC", c) in by_nfkc:
            out[cp] = by_nfkc[u.normalize("NFKC", c)]
    return out


HALFWIDTH = _halfwidth_map()
UPPER_OF = {compat: chr(hw) for hw, compat in HALFWIDTH.items()}  # 'ㄱ' → 'ﾡ'


def decompose(cp: int, drop_silent_ieung: bool = False) -> list[str]:
    """코드포인트 하나를 기본 자모 열로 푼다."""
    if cp in SYLLABLES:
        s = cp - 0xAC00
        l, v, t = _L[s // 588], _V[(s % 588) // 28], _T[s % 28]
        out = [] if (drop_silent_ieung and l == "ㅇ") else ATOMS[l]
        return out + ATOMS[v] + (ATOMS[t] if t else [])
    if cp in CONJOINING:
        return ATOMS[CONJOINING[cp]]
    if cp in HALFWIDTH:
        return ATOMS[HALFWIDTH[cp]]
    return ATOMS[chr(cp)]


def starts_with_ieung(cp: int) -> bool:
    return cp in SYLLABLES and (cp - 0xAC00) // 588 == 11
