"""윈도우 자판 설치 묶음 만들기.

    python3 keyboard/package_windows.py 폴더    # 폴더 = MSKLC.exe purasugi.klc -build 가 「문서」에 만든 purasugi 폴더

DLL의 대역 글자를 진짜 ㆁ으로 바꾸고(layout.py의 WINDOWS_STANDIN), 설명을 넣어 keyboard/windows/purasugi-keyboard-windows.zip으로 묶는다.
대역 글자는 자료표(.data)에만 나온다: d 키 줄에 한 번, 죽은 키 결합표에 한 줄마다 한 번(ㆁ+ㆁ 줄은 두 번), 키 이름에 한 번.
찾은 수가 이와 다르면 엉뚱한 곳을 고치지 않도록 멈춘다.
"""
import struct
import sys
import zipfile
from pathlib import Path

from layout import WINDOWS_STANDIN, windows_klc

OUT = Path(__file__).parent / "windows" / "purasugi-keyboard-windows.zip"
README = """풀어쓰기 자판 (윈도우)

깔기:   setup.exe를 실행한다. (서명이 없는 파일이라 윈도우가 경고할 수 있다: 추가 정보 → 실행)
        옛 판이 깔려 있으면 먼저 지운다. 옛 판을 쓰던 중이었다면 로그아웃했다 들어와야 새 판으로 바뀐다.
쓰기:   Win+Space로 "Korean (Purasugi linear)"를 고른다. 목록에 없으면 한 번 로그아웃했다 들어온다.
지우기: 설정 → 앱 → 설치된 앱에서 "Korean (Purasugi linear)"를 지운다.

두벌식 자리 그대로이고, 낱자모를 조합하지 않고 친 대로 넣는다. Shift와 Caps Lock은 영어처럼 대문자다.

이응(d)은 두벌식 손버릇대로 치면 된다. 뒤에 모음이 오면 소리 없는 첫소리라 사라지고, 아니면 받침 이응(ㆁ)이 된다.
    아 = ㅇㅏ → ㅏ      강가 = ㄱㅏㅇㄱㅏ → ㄱㅏㆁㄱㅏ      강아지 = ㄱㅏㅇㅇㅏㅈㅣ → ㄱㅏㆁㅏㅈㅣ
    그래서 ㆁ은 다음 글자를 칠 때 화면에 나타난다. 글이 ㆁ으로 끝나면 빈칸이나 마침표까지 친다.
글자 모양은 방울 같은 풀어쓰기 글꼴이 있어야 보인다: https://github.com/narae1073/purasugi/releases
"""


def pe_checksum(data: bytes, at: int) -> int:
    data = data[:at] + bytes(4) + data[at + 4:]
    total = sum(struct.unpack(f"<{len(data) // 2}H", data))
    while total >> 16:
        total = (total & 0xFFFF) + (total >> 16)
    return total + len(data)


def put_real_letters(dll: bytes) -> bytes:
    out = bytearray(dll)
    pe, = struct.unpack_from("<I", dll, 0x3C)
    sections, optional = struct.unpack_from("<H", dll, pe + 6)[0], struct.unpack_from("<H", dll, pe + 20)[0]
    klc = windows_klc()
    for real, standin in WINDOWS_STANDIN.items():
        found = []
        for k in range(sections):
            head = pe + 24 + optional + 40 * k
            if dll[head:head + 8].rstrip(b"\0") == b".data":
                size, start = struct.unpack_from("<II", dll, head + 16)
                found = [i for i in range(start, start + size, 2) if dll[i:i + 2] == standin.encode("utf-16-le")]
        rows = klc.split(f"DEADKEY\t{ord(standin):04x}\n")[1].split("DEADKEY")[0].split("KEYNAME")[0].count("->")
        want = 1 + rows + len(WINDOWS_STANDIN) + 1    # d 키, 결합표의 앞 글자, 두 결합표에서 뒤 글자로, 키 이름
        if len(found) != want:
            raise SystemExit(f"대역 글자 U+{ord(standin):04X}가 {len(found)}번 나온다 (예상 {want}번). DLL이 지금 .klc로 만든 것인지 보라")
        for i in found:
            out[i:i + 2] = real.encode("utf-16-le")
    struct.pack_into("<I", out, pe + 24 + 64, pe_checksum(bytes(out), pe + 24 + 64))
    return bytes(out)


def main(folder: Path):
    files = sorted(f for f in folder.rglob("*") if f.is_file())
    dlls = [f for f in files if f.name == "purasugi.dll"]
    if len(dlls) != 4 or not (folder / "setup.exe").exists():
        raise SystemExit(f"{folder}: MSKLC가 만든 묶음이 아니다")
    with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED) as z:
        for f in files:
            z.writestr(f"purasugi-keyboard/{f.relative_to(folder).as_posix()}", put_real_letters(f.read_bytes()) if f in dlls else f.read_bytes())
        z.writestr("purasugi-keyboard/읽어 보시오.txt", "\ufeff" + README.replace("\n", "\r\n"))
    print("wrote", OUT, f"(DLL {len(dlls)}개 고침)")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
