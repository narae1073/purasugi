"""풀어쓰기 키보드 배열 — 유일한 출처. 여기서 XKB·fcitx5(리눅스), 윈도우, 웹 배열 파일을 생성한다.

    .venv/bin/python keyboard/layout.py

두벌식 자리를 그대로 쓰되:
  - Shift = 대문자 (반각 자모),  Caps Lock = 대문자 고정.  영어 키보드와 같은 방식
  - 키 하나 = 글자 하나. 누른 키가 그대로 찍힌다. 기본 자모 23개가 키 23개에 하나씩 있다
  - 쌍자음은 ㄱㄱ처럼 두 번 치므로 Shift+ㄱ=ㄲ은 없음
  - d 키는 받침 이응 ㆁ(ng). 두벌식에서 받침 ㅇ을 치는 자리라 "강"은 그대로 r k d
  - i 키(ㅑ 자리)는 ㅇ(y). ㅑ ㅕ ㅛ ㅠ ㅒ ㅖ는 정서법대로 ㅇㅏ ㅇㅓ …로 친다. ㅇ 다음에는 늘 모음이 오는데,
    y u b 자리에 두면 가장 흔한 ㅇㅓ를 같은 손가락으로 치거나 앞 자음과 손가락이 겹친다
  - 그래서 비는 y u b 키는 한글일 때 아무것도 내지 않는다. [ ] \\ 키는 제 기호를 낸다
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT / "font"))
import jamo as J  # noqa: E402

# (XKB 키 이름, 웹 KeyboardEvent.code, 자모)
KEYS = [
    ("AD01", "KeyQ", "ㅂ"), ("AD02", "KeyW", "ㅈ"), ("AD03", "KeyE", "ㄷ"), ("AD04", "KeyR", "ㄱ"),
    ("AD05", "KeyT", "ㅅ"), ("AD08", "KeyI", "ㅇ"), ("AD09", "KeyO", "ㅐ"), ("AD10", "KeyP", "ㅔ"),
    ("AC01", "KeyA", "ㅁ"), ("AC02", "KeyS", "ㄴ"), ("AC03", "KeyD", "ㆁ"), ("AC04", "KeyF", "ㄹ"),
    ("AC05", "KeyG", "ㅎ"), ("AC06", "KeyH", "ㅗ"), ("AC07", "KeyJ", "ㅓ"), ("AC08", "KeyK", "ㅏ"),
    ("AC09", "KeyL", "ㅣ"),
    ("AB01", "KeyZ", "ㅋ"), ("AB02", "KeyX", "ㅌ"), ("AB03", "KeyC", "ㅊ"), ("AB04", "KeyV", "ㅍ"),
    ("AB06", "KeyN", "ㅜ"), ("AB07", "KeyM", "ㅡ"),
]
EMPTY = [("AD06", "KeyY"), ("AD07", "KeyU"), ("AB05", "KeyB")]    # 두벌식의 ㅛ ㅕ ㅠ 자리. 비워 둔다

NAME = "purasugi"
DESCRIPTION = "Korean (Purasugi linear)"


def check():
    letters = [j for _, _, j in KEYS]
    assert sorted(letters) == sorted(j for j, _ in J.BASE), "기본 자모마다 키가 하나씩 있어야 한다"


def xkb_symbols() -> str:
    lines = [
        "// 생성 파일 — keyboard/layout.py를 고칠 것",
        "default partial alphanumeric_keys",
        'xkb_symbols "basic" {',
        '    include "us(basic)"',
        f'    name[Group1] = "{DESCRIPTION}";',
    ]
    for key, _, j in KEYS:
        lo, up = ord(j), ord(J.UPPER_OF[j])
        # ALPHABETIC: Shift 또는 Caps Lock → 2단(대문자), Shift+Caps Lock → 1단. 영어와 동일
        lines.append(f'    key <{key}> {{ type[Group1] = "ALPHABETIC", [ U{lo:04X}, U{up:04X} ] }};  // {j} {chr(up)}')
    lines += [f"    key <{key}> {{ [ VoidSymbol, VoidSymbol ] }};  // {code} 비움" for key, code in EMPTY]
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
    **{f"AD{i:02d}": 23 + i for i in range(1, 11)},   # q..p  24..33
    **{f"AC{i:02d}": 37 + i for i in range(1, 10)},   # a..l  38..46
    **{f"AB{i:02d}": 51 + i for i in range(1, 8)},    # z..m  52..58
}


def fcitx5_table() -> str:
    rows = [f'    {{{XKB_KEYCODE[key]}, "{j}", "{J.UPPER_OF[j]}"}},  // {code}' for key, code, j in KEYS]
    rows += [f'    {{{XKB_KEYCODE[key]}, "", ""}},  // {code} 비움' for key, code in EMPTY]
    return "\n".join([
        "// 생성 파일 — keyboard/layout.py를 고칠 것",
        "#pragma once",
        "struct PurasugiKey { int code; const char *lower, *upper; };",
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
    **{f"AD{i:02d}": (0x0F + i, vk) for i, vk in enumerate("QWERTYUIOP", 1)},
    **{f"AC{i:02d}": (0x1D + i, vk) for i, vk in enumerate("ASDFGHJKL", 1)},
    **{f"AB{i:02d}": (0x2B + i, vk) for i, vk in enumerate("ZXCVBNM", 1)},
}
# 자모가 없는 키는 미국 배열 그대로: (스캔 코드, 가상 키, 그냥, Shift)
WINDOWS_US = [
    *((0x02 + i, d, d, u) for i, (d, u) in enumerate(zip("1234567890", "!@#$%^&*()"))),
    (0x0C, "OEM_MINUS", "-", "_"), (0x0D, "OEM_PLUS", "=", "+"), (0x27, "OEM_1", ";", ":"), (0x28, "OEM_7", "'", '"'),
    (0x29, "OEM_3", "`", "~"), (0x33, "OEM_COMMA", ",", "<"), (0x34, "OEM_PERIOD", ".", ">"), (0x35, "OEM_2", "/", "?"),
    (0x1A, "OEM_4", "[", "{"), (0x1B, "OEM_6", "]", "}"), (0x2B, "OEM_5", "\\", "|"),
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


def windows_klc() -> str:
    """마이크로소프트 Keyboard Layout Creator의 원본 파일 (UTF-16으로 저장해야 한다).

    한글 자리만 적는다. 영어 자리와 한/영 키는 windows/build.ps1이 더한다. Caps Lock은 Shift와 같은 일을 한다(Cap 칸이 1).
    """
    rows = []
    control = {"OEM_4": "001b", "OEM_6": "001d", "OEM_5": "001c", "SPACE": "0020"}
    for sc, vk, lo, up in WINDOWS_US:
        rows.append((sc, f"{sc:02x}\t{vk}\t0\t{ord(lo):04x}\t{ord(up):04x}\t{control.get(vk, '-1')}"))
    for key, _, j in KEYS:
        sc, vk = WINDOWS_KEY[key]
        rows.append((sc, f"{sc:02x}\t{vk}\t1\t{ord(j):04x}\t{ord(J.UPPER_OF[j]):04x}\t-1\t// {j}"))
    for key, _ in EMPTY:
        sc, vk = WINDOWS_KEY[key]
        rows.append((sc, f"{sc:02x}\t{vk}\t1\t-1\t-1\t-1"))
    lines = [
        f'KBD\t{NAME}\t"{DESCRIPTION}"', "", 'COPYRIGHT\t"(c) 2026 narae1073"', "", 'COMPANY\t"narae1073"', "",
        'LOCALENAME\t"ko-KR"', "", 'LOCALEID\t"00000412"', "", "VERSION\t1.0", "",
        "SHIFTSTATE", "", "0", "1", "2", "", "LAYOUT", "", *(row for _, row in sorted(rows)), "",
        WINDOWS_KEYNAMES,
        "DESCRIPTIONS", "", f"0412\t{DESCRIPTION}", "", "LANGUAGENAMES", "", "0412\tKorean (Korea)", "", "ENDKBD", "",
    ]
    return "\n".join(lines)


def web_data() -> str:
    """웹 도구용: 키 배열 + 정서법(분해 규칙). 폰트·키보드와 같은 출처."""
    data = {
        # code → [소문자, 대문자]. 비워 둔 키는 빈 글자
        "layout": {**{code: [j, J.UPPER_OF[j]] for _, code, j in KEYS}, **{code: ["", ""] for _, code in EMPTY}},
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
