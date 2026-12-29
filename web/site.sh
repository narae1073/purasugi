#!/bin/sh
# 공개할 웹 글쓰기 도구를 한 폴더에 모은다. 폰트를 빌드한 뒤 실행한다 (woff2_compress 필요).
#   web/site.sh 폴더
# GitHub에 올리면 .github/workflows/pages.yml이 이것으로 https://narae1073.github.io/purasugi/ 를 만든다.
set -e
out=$(mkdir -p "$1" && cd "$1" && pwd)
cd "$(dirname "$0")/.."
sed 's|\.\./images/||' web/index.html > "$out/index.html"
cp web/purasugi-data.js images/bangul-guide.png OFL.txt licenses/NotoCJK-OFL.txt "$out/"
for n in "" Serif Hook Hand Bangul BangulMyeongjo; do
  cp "build/Purasugi${n}Proto.otf" "$out/"
  woff2_compress "$out/Purasugi${n}Proto.otf" >/dev/null 2>&1
  rm "$out/Purasugi${n}Proto.otf"
done
