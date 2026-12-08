#!/bin/sh
# 풀어쓰기 입력기(fcitx5 애드온)를 빌드해서 사용자 폴더에 설치한다. 시스템 파일은 건드리지 않는다.
set -e
cd "$(dirname "$0")/.."
ROOT="$PWD"

# 1. 배열표 생성 + 빌드
.venv/bin/python keyboard/layout.py >/dev/null
mkdir -p build/fcitx5
g++ -std=c++20 -O2 -shared -fPIC -fvisibility=hidden -Wall -Wextra \
    $(pkg-config --cflags Fcitx5Core) keyboard/fcitx5/purasugi.cpp \
    -o build/fcitx5/libpurasugi.so $(pkg-config --libs Fcitx5Core)

# 2. 애드온 · 입력기 등록 (라이브러리는 절대 경로로 지정)
mkdir -p ~/.local/share/fcitx5/addon ~/.local/share/fcitx5/inputmethod
cat > ~/.local/share/fcitx5/addon/purasugi.conf <<EOF
[Addon]
Name=Purasugi
Comment=풀어쓰기 입력기
Category=InputMethod
Version=0.1
Library=$ROOT/build/fcitx5/libpurasugi
Type=SharedLibrary
OnDemand=True
Configurable=False

[Addon/Dependencies]
0=core:5.1.0
EOF
ln -sf "$ROOT/keyboard/fcitx5/purasugi.conf" ~/.local/share/fcitx5/inputmethod/purasugi.conf

# 3. 예전 방식(XKB 배열) 설치 흔적 정리
rm -f ~/.local/share/fcitx5/inputmethod/keyboard-purasugi.conf
for f in ~/.config/xkb/symbols/custom ~/.config/xkb/symbols/purasugi ~/.config/xkb/rules/evdev.xml; do
  case "$(readlink "$f" 2>/dev/null)" in "$ROOT"/*) rm -f "$f" ;; esac
done

# 4. fcitx5에 입력기 목록 다시 읽게 하기
busctl --user call org.fcitx.Fcitx5 /controller org.fcitx.Fcitx.Controller1 Refresh 2>/dev/null || true
echo "설치 완료. 입력기 목록에 'Purasugi (풀어쓰기)'가 없으면 시스템 설정 > 입력기에서 추가하세요."
