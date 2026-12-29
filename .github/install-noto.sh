#!/usr/bin/env bash
# GitHub Actions에서 라틴 글자를 빌려 올 Noto CJK와 woff2 도구를 깐다 (pages.yml, release.yml).
# 우분투 저장소가 가끔 십몇 분씩 멈춘다 → 한 번 받은 묶음을 ~/debs에 두었다가(actions/cache) 다시 쓴다.
set -euo pipefail
fetch() {
  sudo timeout -k 5 60 apt-get update -q &&
  sudo timeout -k 5 120 apt-get install -yq --no-install-recommends --download-only \
    -o Dir::Cache::archives="$HOME/debs" fonts-noto-cjk woff2
}
if ! ls ~/debs/*.deb; then
  mkdir -p ~/debs/partial
  # 멈추면 끊고, 가까운 저장소(priority:1)를 빼서 우분투 본래 저장소로 두 번 더 해 본다
  fetch || { sudo sed -i '/priority:1/d' /etc/apt/apt-mirrors.txt; fetch; } || fetch
  sudo rm -rf ~/debs/partial ~/debs/lock
  sudo chown -R "$USER" ~/debs
fi
sudo apt-get install -yq --no-install-recommends ~/debs/*.deb
sudo ln -s /usr/share/fonts/opentype/noto /usr/share/fonts/noto-cjk
