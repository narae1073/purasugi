"""풀어쓰기 키보드 배열 — 유일한 출처. 여기서 XKB·fcitx5(리눅스), 윈도우, 웹 배열 파일을 생성한다.

    .venv/bin/python keyboard/layout.py

두벌식 자리를 그대로 쓰되:
  - Shift = 대문자 (반각 자모),  Caps Lock = 대문자 고정.  영어 키보드와 같은 방식
  - 쌍자음은 ㄱㄱ처럼 두 번 치므로 Shift+ㄱ=ㄲ은 없음
  - d 키는 받침 이응 ㆁ(ng). 두벌식에서 받침 ㅇ을 치는 자리라 "강"은 그대로 r k d
  - ㅇ(y)만 따로 칠 때는 \\ 키. 보통은 아래 두 글자 단축키로 치므로 거의 쓸 일이 없다
  - ㅑ ㅕ ㅛ ㅠ 자리(i u y b)와 [ ] 키는 두 글자 단축키: ㅇㅏ ㅇㅓ ㅇㅗ ㅇㅜ ㅇㅐ ㅇㅔ
    (정서법에서 ㅑ = ㅇ(y) + ㅏ). 대소문자는 영어와 같이
      Shift → 첫 글자만 대문자 ("Ya"),  Caps Lock → 둘 다 대문자 ("YA")
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT / "font"))
import jamo as J  # noqa: E402

# (XKB 키 이름, 웹 KeyboardEvent.code, 자모). 자모가 복합이면(ㅑ) 정서법대로 풀어 여러 글자를 낸다
KEYS = [
    ("AD01", "KeyQ", "ㅂ"), ("AD02", "KeyW", "ㅈ"), ("AD03", "KeyE", "ㄷ"), ("AD04", "KeyR", "ㄱ"),
    ("AD05", "KeyT", "ㅅ"), ("AD06", "KeyY", "ㅛ"), ("AD07", "KeyU", "ㅕ"), ("AD08", "KeyI", "ㅑ"),
    ("AD09", "KeyO", "ㅐ"), ("AD10", "KeyP", "ㅔ"), ("AD11", "BracketLeft", "ㅒ"), ("AD12", "BracketRight", "ㅖ"),
    ("BKSL", "Backslash", "ㅇ"),
    ("AC01", "KeyA", "ㅁ"), ("AC02", "KeyS", "ㄴ"), ("AC03", "KeyD", "ㆁ"), ("AC04", "KeyF", "ㄹ"),
    ("AC05", "KeyG", "ㅎ"), ("AC06", "KeyH", "ㅗ"), ("AC07", "KeyJ", "ㅓ"), ("AC08", "KeyK", "ㅏ"),
    ("AC09", "KeyL", "ㅣ"),
    ("AB01", "KeyZ", "ㅋ"), ("AB02", "KeyX", "ㅌ"), ("AB03", "KeyC", "ㅊ"), ("AB04", "KeyV", "ㅍ"),
    ("AB05", "KeyB", "ㅠ"), ("AB06", "KeyN", "ㅜ"), ("AB07", "KeyM", "ㅡ"),
]

NAME = "purasugi"
DESCRIPTION = "Korean (Purasugi linear)"


def check():
    singles = {j for _, _, j in KEYS if len(J.ATOMS[j]) == 1}
    base = {j for j, _ in J.BASE}
    assert singles == base, f"한 키로 치는 글자가 기본 자모와 다름: {singles ^ base}"


def outputs(j):
    """키 하나가 내는 글자: (첫 글자 소문자, 첫 글자 대문자, 나머지 소문자, 나머지 대문자)"""
    atoms = J.ATOMS[j]
    first, rest = atoms[0], atoms[1:]
    return first, J.UPPER_OF[first], "".join(rest), "".join(J.UPPER_OF[a] for a in rest)


def xkb_symbols() -> str:
    lines = [
        "// 생성 파일 — keyboard/layout.py를 고칠 것",
        "default partial alphanumeric_keys",
        'xkb_symbols "basic" {',
        '    include "us(basic)"',
        f'    name[Group1] = "{DESCRIPTION}";',
    ]
    for key, _, j in KEYS:
        # XKB 키는 문자 하나만 낼 수 있다 → 복합 키는 ㅑ(U+3151) 그대로. 폰트가 ㅇㅏ로 풀어 보여 준다
        lo, up = ord(j), ord(J.UPPER_OF[j])
        # ALPHABETIC: Shift 또는 Caps Lock → 2단(대문자), Shift+Caps Lock → 1단. 영어와 동일
        lines.append(f'    key <{key}> {{ type[Group1] = "ALPHABETIC", [ U{lo:04X}, U{up:04X} ] }};  // {j} {chr(up)}')
    lines += [
        '    include "kr(ralt_hangul)"   // 오른쪽 Alt = 한/영',
        '    include "kr(rctrl_hanja)"   // 오른쪽 Ctrl = 한자',
        "};",
        "",
    ]
    return "\n".join(lines)


def fcitx5_conf() -> str:
    return "\n".join([
        "[InputMethod]",
        "Name=Purasugi (풀어쓰기)",
        "Icon=input-keyboard",
        "Label=ㄱㅏ",
        "LangCode=ko",
        "Addon=purasugi",
        "Configurable=False",
        "",
    ])


# XKB 키 이름 → XKB 키코드 (evdev + 8). fcitx5가 넘겨주는 rawKey().code()가 이 값이다.
XKB_KEYCODE = {
    **{f"AD{i:02d}": 23 + i for i in range(1, 13)},   # q..]  24..35
    **{f"AC{i:02d}": 37 + i for i in range(1, 10)},   # a..l  38..46
    "BKSL": 51,                                       # \
    **{f"AB{i:02d}": 51 + i for i in range(1, 8)},    # z..m  52..58
}


def fcitx5_table() -> str:
    rows = []
    for key, code, j in KEYS:
        fl, fu, rl, ru = outputs(j)
        rows.append(f'    {{{XKB_KEYCODE[key]}, "{fl}", "{fu}", "{rl}", "{ru}"}},  // {code} {j}')
    return "\n".join([
        "// 생성 파일 — keyboard/layout.py를 고칠 것",
        "#pragma once",
        "// first: 첫 글자(Shift xor Caps로 대소문자), rest: 나머지 글자(Caps Lock으로만 대소문자)",
        "struct PurasugiKey { int code; const char *first_lower, *first_upper, *rest_lower, *rest_upper; };",
        "static const PurasugiKey PURASUGI_KEYS[] = {",
        *rows,
        "};",
        "",
    ])


def xkb_registry() -> str:
    # ~/.config/xkb/rules/evdev.xml — libxkbregistry가 시스템 목록에 합쳐 읽음 (KDE 설정 화면 등)
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE xkbConfigRegistry SYSTEM "xkb.dtd">
<xkbConfigRegistry version="1.1">
  <layoutList>
    <layout>
      <configItem>
        <name>{NAME}</name>
        <shortDescription>ko</shortDescription>
        <description>{DESCRIPTION}</description>
        <languageList><iso639Id>kor</iso639Id></languageList>
      </configItem>
    </layout>
  </layoutList>
</xkbConfigRegistry>
"""


# XKB 키 이름 → (윈도우 스캔 코드, 가상 키)
WINDOWS_KEY = {
    **{f"AD{i:02d}": (0x0F + i, vk) for i, vk in enumerate([*"QWERTYUIOP", "OEM_4", "OEM_6"], 1)},
    **{f"AC{i:02d}": (0x1D + i, vk) for i, vk in enumerate("ASDFGHJKL", 1)},
    "BKSL": (0x2B, "OEM_5"),
    **{f"AB{i:02d}": (0x2B + i, vk) for i, vk in enumerate("ZXCVBNM", 1)},
}
# 자모가 없는 키는 미국 배열 그대로: (스캔 코드, 가상 키, 그냥, Shift)
WINDOWS_US = [
    *((0x02 + i, d, d, u) for i, (d, u) in enumerate(zip("1234567890", "!@#$%^&*()"))),
    (0x0C, "OEM_MINUS", "-", "_"), (0x0D, "OEM_PLUS", "=", "+"), (0x27, "OEM_1", ";", ":"), (0x28, "OEM_7", "'", '"'),
    (0x29, "OEM_3", "`", "~"), (0x33, "OEM_COMMA", ",", "<"), (0x34, "OEM_PERIOD", ".", ">"), (0x35, "OEM_2", "/", "?"),
    (0x39, "SPACE", " ", " "), (0x56, "OEM_102", "\\", "|"), (0x53, "DECIMAL", ".", "."),
]
WINDOWS_KEYNAMES = """KEYNAME

01	Esc
0e	Backspace
0f	Tab
1c	Enter
1d	Ctrl
2a	Shift
36	"Right Shift"
37	"Num *"
38	Alt
39	Space
3a	"Caps Lock"
45	Pause
46	"Scroll Lock"
4e	"Num +"
53	"Num Del"
54	"Sys Req"

KEYNAME_EXT

1c	"Num Enter"
1d	"Right Ctrl"
35	"Num /"
37	"Prnt Scrn"
38	"Right Alt"
45	"Num Lock"
47	Home
48	Up
49	"Page Up"
4b	Left
4d	Right
4f	End
50	Down
51	"Page Down"
52	Insert
53	Delete
"""


# 자판 제작기(kbdutool)는 U+1000 이상인 글자를 죽은 키로 만들지 못하고 그 글자를 두 번 찍는 키로 바꿔 버린다.
# 그래서 .klc에는 번호가 작은 대역 글자(태국 문자)를 적고, package_windows.py가 만들어진 DLL에서 진짜 글자로 바꾼다.
WINDOWS_STANDIN = {"ㆁ": "\u0e01", J.UPPER_OF["ㆁ"]: "\u0e02"}


def windows_klc() -> str:
    """마이크로소프트 Keyboard Layout Creator의 원본 파일 (UTF-16으로 저장해야 한다).

    d 키(ㆁ)는 뒤에 오는 글자를 보고 정해지는 "죽은 키"다. 두벌식 손버릇대로 ㅇㅏ를 쳐도 되게 하기 위해서다.
      d + 모음 → 모음만 (아 → ㅏ).  Shift+d + 모음 → 대문자 모음 (소리 없는 ㅇ 대신 모음이 커진다)
      d + d    → ㆁ 하나 (강아지 = ㄱㅏ ㅇㅇ ㅏㅈㅣ: 받침 ㅇ과 첫소리 ㅇ)
      그 밖    → ㆁ과 그 글자 (강가 → ㄱㅏㆁㄱㅏ)
    윈도우의 죽은 키는 다음 키를 칠 때까지 화면에 나오지 않고, 결과로 글자 하나만 낼 수 있다.
    그래서 ㅑ 자리는 두 글자(ㅇㅏ)가 아니라 ㅑ(U+3151) 하나를 내고, 폰트가 ㅇㅏ로 풀어 보여 준다.
    Caps Lock은 Shift와 같은 일을 한다(Cap 칸이 1).
    """
    def code(c): return f"{ord(WINDOWS_STANDIN.get(c, c)):04x}"

    rows = []
    for sc, vk, lo, up in WINDOWS_US:
        rows.append((sc, f"{sc:02x}\t{vk}\t0\t{ord(lo):04x}\t{ord(up):04x}\t{'0020' if vk == 'SPACE' else '-1'}"))
    control = {"OEM_4": "001b", "OEM_6": "001d", "OEM_5": "001c"}
    for key, _, j in KEYS:
        sc, vk = WINDOWS_KEY[key]
        lo, up = (f"{code(c)}{'@' if c in WINDOWS_STANDIN else ''}" for c in (j, J.UPPER_OF[j]))
        rows.append((sc, f"{sc:02x}\t{vk}\t1\t{lo}\t{up}\t{control.get(vk, '-1')}\t// {j}"))

    ng, NG = "ㆁ", J.UPPER_OF["ㆁ"]
    vowels = [j for _, _, j in KEYS if J.ATOMS[j][-1] in dict(J.VOWELS)]
    dead_keys = []
    for first in (ng, NG):
        pairs = [(j, j if first == ng else J.UPPER_OF[j]) for j in vowels] + [(J.UPPER_OF[j], J.UPPER_OF[j]) for j in vowels]
        pairs += [(ng, first), (NG, first)]
        dead_keys += [f"DEADKEY\t{code(first)}", "", *(f"{code(a)}\t{ord(b):04x}\t// {a} -> {b}" for a, b in pairs), ""]
    lines = [
        f'KBD\t{NAME}\t"{DESCRIPTION}"', "", 'COPYRIGHT\t"(c) 2026 narae1073"', "", 'COMPANY\t"narae1073"', "",
        'LOCALENAME\t"ko-KR"', "", 'LOCALEID\t"00000412"', "", "VERSION\t1.1", "",
        "SHIFTSTATE", "", "0", "1", "2", "", "LAYOUT", "", *(row for _, row in sorted(rows)), "",
        *dead_keys, WINDOWS_KEYNAMES,
        "KEYNAME_DEAD", "", f'{code(ng)}\t"IEUNG"', f'{code(NG)}\t"CAPITAL IEUNG"', "",
        "DESCRIPTIONS", "", f"0412\t{DESCRIPTION}", "", "LANGUAGENAMES", "", "0412\tKorean (Korea)", "", "ENDKBD", "",
    ]
    return "\n".join(lines)


def web_data() -> str:
    """웹 도구용: 키 배열 + 정서법(분해 규칙). 폰트·키보드와 같은 출처."""
    data = {
        # code → [첫 글자 소, 첫 글자 대, 나머지 소, 나머지 대]
        "layout": {code: list(outputs(j)) for _, code, j in KEYS},
        "upper": J.UPPER_OF,
        "lower": {up: lo for lo, up in J.UPPER_OF.items()},
        "atoms": {k: "".join(v) for k, v in J.ATOMS.items()},
        # 음절 분해용: 위치별 자모 (첫소리 ㅇ은 빈 문자열, 받침 ㅇ은 ㆁ)
        "initial": {c: "".join(J.initial_atoms(c)) for c in J._L},
        "final": {c: "".join(J.final_atoms(c)) for c in J._T if c},
        "L": J._L, "V": J._V, "T": J._T,
    }
    return ("// 생성 파일 — keyboard/layout.py를 고칠 것\nconst PURASUGI = "
            + json.dumps(data, ensure_ascii=False) + ";\n")


def main():
    check()
    out = {
        HERE / "xkb" / "symbols" / NAME: xkb_symbols(),
        HERE / "fcitx5" / f"{NAME}.conf": fcitx5_conf(),
        HERE / "fcitx5" / "layout_table.h": fcitx5_table(),
        HERE / "xkb" / "rules" / "evdev.xml": xkb_registry(),
        HERE / "windows" / f"{NAME}.klc": windows_klc(),
        ROOT / "web" / "purasugi-data.js": web_data(),
    }
    for path, text in out.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        if path.suffix == ".klc":
            path.write_text(text, encoding="utf-16", newline="\r\n")
        else:
            path.write_text(text)
        print(f"wrote {path.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
