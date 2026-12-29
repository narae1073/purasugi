"""윈도우 자판 설치 묶음의 DLL과 설명을 새것으로 바꾼다.

    python3 keyboard/windows/package.py 폴더    # 폴더 = build.ps1이 만든 dll 폴더 (amd64, i386, ia64, wow64)

setup.exe와 msi는 제작기(MSKLC.exe purasugi.klc -build)가 한 번 만든 것을 그대로 쓴다.
거기에는 이름과 파일 자리만 있고 배열은 DLL에만 있어서, 배열을 고칠 때 다시 만들 필요가 없다.
"""
import sys
import zipfile
from pathlib import Path

ZIP = Path(__file__).parent / "purasugi-keyboard-windows.zip"
README = """풀어쓰기 자판 (윈도우)

깔기:   setup.exe를 실행한다. (서명이 없는 파일이라 윈도우가 경고할 수 있다: 추가 정보 → 실행)
        옛 판이 깔려 있으면 먼저 지운다. 깐 뒤에는 로그아웃했다 들어온다.
쓰기:   Win+Space로 "Korean (Purasugi linear)"를 고른다.
지우기: 설정 → 앱 → 설치된 앱에서 "Korean (Purasugi linear)"를 지운다.

두벌식 자리 그대로이고, 낱자모를 조합하지 않고 친 대로 넣는다. Shift와 Caps Lock은 영어처럼 대문자다.
키 하나가 글자 하나다. 받침 이응(ㆁ)은 d, ㅇ(y 소리)은 i.
ㅑ ㅕ ㅛ ㅠ ㅒ ㅖ는 ㅇ과 모음으로 나누어 친다: 여 = i j (ㅇㅓ). 그래서 y u b 자리는 비어 있다.

한/영:  오른쪽 Alt. 한 번 누르면 영어, 다시 누르면 한글이다. 처음에는 한글이다.
        영어일 때는 Caps Lock이 듣지 않는다. 대문자는 Shift로 친다. (윈도우 자판 파일의 한계)

글자 모양은 방울 같은 풀어쓰기 글꼴이 있어야 보인다: https://github.com/narae1073/purasugi/releases
"""


def main(dlls: Path):
    with zipfile.ZipFile(ZIP) as old:
        files = {name: old.read(name) for name in old.namelist()}
    for name in files:
        if name.endswith("purasugi.dll"):
            files[name] = (dlls / name.split("/")[-2] / "purasugi.dll").read_bytes()
    files["purasugi-keyboard/읽어 보시오.txt"] = ("\ufeff" + README.replace("\n", "\r\n")).encode()
    with zipfile.ZipFile(ZIP, "w", zipfile.ZIP_DEFLATED) as new:
        for name, data in files.items():
            new.writestr(name, data)
    print("wrote", ZIP, len(files), "개")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
