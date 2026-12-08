"""풀어쓰기 키보드 배열 — 유일한 출처. 여기서 XKB(리눅스)·웹 배열 파일을 생성한다.

    .venv/bin/python keyboard/layout.py

두벌식 자리를 그대로 쓰되:
  - Shift = 대문자 (반각 자모),  Caps Lock = 대문자 고정.  영어 키보드와 같은 방식
  - 쌍자음은 ㄱㄱ처럼 두 번 치므로 Shift+ㄱ=ㄲ은 없음
  - ㅒ ㅖ는 ㅐ(o) ㅔ(p) 오른쪽의 [ ] 키로 옮김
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
    ("AD05", "KeyT", "ㅅ"), ("AD06", "KeyY", "ㅛ"), ("AD07", "KeyU", "ㅕ"), ("AD08", "KeyI", "ㅑ"),
    ("AD09", "KeyO", "ㅐ"), ("AD10", "KeyP", "ㅔ"), ("AD11", "BracketLeft", "ㅒ"), ("AD12", "BracketRight", "ㅖ"),
    ("AC01", "KeyA", "ㅁ"), ("AC02", "KeyS", "ㄴ"), ("AC03", "KeyD", "ㅇ"), ("AC04", "KeyF", "ㄹ"),
    ("AC05", "KeyG", "ㅎ"), ("AC06", "KeyH", "ㅗ"), ("AC07", "KeyJ", "ㅓ"), ("AC08", "KeyK", "ㅏ"),
    ("AC09", "KeyL", "ㅣ"),
    ("AB01", "KeyZ", "ㅋ"), ("AB02", "KeyX", "ㅌ"), ("AB03", "KeyC", "ㅊ"), ("AB04", "KeyV", "ㅍ"),
    ("AB05", "KeyB", "ㅠ"), ("AB06", "KeyN", "ㅜ"), ("AB07", "KeyM", "ㅡ"),
]

NAME = "purasugi"
DESCRIPTION = "Korean (Purasugi linear)"


def check():
    used = [j for _, _, j in KEYS]
    base = [j for j, _ in J.BASE]
    assert sorted(used) == sorted(base), f"배열이 기본 자모 28자와 다름: {set(base) ^ set(used)}"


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
    **{f"AB{i:02d}": 51 + i for i in range(1, 8)},    # z..m  52..58
}


def fcitx5_table() -> str:
    rows = [f'    {{{XKB_KEYCODE[key]}, "{j}", "{J.UPPER_OF[j]}"}},  // {code}' for key, code, j in KEYS]
    return "\n".join([
        "// 생성 파일 — keyboard/layout.py를 고칠 것",
        "#pragma once",
        "struct PurasugiKey { int code; const char *lower; const char *upper; };",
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


def web_data() -> str:
    """웹 도구용: 키 배열 + 정서법(분해 규칙). 폰트·키보드와 같은 출처."""
    data = {
        "layout": {code: [j, J.UPPER_OF[j]] for _, code, j in KEYS},
        "upper": J.UPPER_OF,
        "lower": {up: lo for lo, up in J.UPPER_OF.items()},
        "atoms": {k: "".join(v) for k, v in J.ATOMS.items()},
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
        ROOT / "web" / "purasugi-data.js": web_data(),
    }
    for path, text in out.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)
        print(f"wrote {path.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
