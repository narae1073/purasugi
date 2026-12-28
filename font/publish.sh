#!/usr/bin/env bash
# 방울과 방울 명조를 개인 사이트(Quartz)와 Obsidian 볼트에 올린다. 폰트를 빌드한 뒤 실행한다.
#   .venv/bin/python font/build.py --style bangul && font/publish.sh           # 둘 다
#   .venv/bin/python font/build.py --style myeongjo && font/publish.sh myeongjo  # 하나만
#
# 두 곳 모두 문서 속성에 cssclasses: [bangul] 또는 [myeongjo] 를 넣은 문서의 본문에만 쓰인다.
#   사이트    quartz/static/fonts/ 의 woff2 를 바꾸고, custom.scss 의 ?v= 값을 새로 매긴다
#             (Cloudflare와 브라우저가 옛 파일을 내주지 않게). Quartz는 scss가 바뀌면 스스로 다시 만든다
#   Obsidian  .obsidian/snippets/<이름>.css 에 폰트를 통째로 넣는다 (폰트를 깔지 않은 휴대폰에서도 보이게)
set -euo pipefail
cd "$(dirname "$0")/.."
HOST=${SITE_HOST:-achi@achijaser}
SITE=${SITE_DIR:-quartz}            # 서버의 홈 폴더 기준
VAULT=${VAULT:-$HOME/quartz-content}
tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT

publish() {   # cssclass, 파일 이름, CSS 글꼴 이름, 우리말 이름
  local class=$1 file=$2 family=$3 label=$4 font v
  cp "build/${file}Proto.otf" "$tmp/$file.otf"
  woff2_compress "$tmp/$file.otf" >/dev/null 2>&1
  font="$tmp/$file.woff2"
  v=$(sha256sum "$font" | cut -c1-8)

  scp -q "$font" "$HOST:$SITE/quartz/static/fonts/.$file.tmp"
  ssh "$HOST" "cd '$SITE/quartz' && grep -q '/$file.woff2?v=' styles/custom.scss \
    && mv static/fonts/.$file.tmp static/fonts/$file.woff2 \
    && sed -i 's/\/$file\.woff2?v=[0-9a-f]*/\/$file.woff2?v=$v/' styles/custom.scss"
  echo "$label → 사이트: $file.woff2?v=$v ($(stat -c %s "$font") 바이트)"

  cat > "$tmp/$class.css" <<CSS
/* 문서 속성에 cssclasses: $class 를 넣은 문서의 본문을 $label 글꼴로 보여 준다.
   웹사이트는 quartz/styles/custom.scss 의 article.$class 이 같은 일을 한다.
   ⚠️ purasugi 저장소의 font/publish.sh 가 만드는 파일이라, 직접 고치면 다음에 덮어쓰인다. */
@font-face {
  font-family: "$family";
  src: url("data:font/woff2;base64,$(base64 -w0 "$font")") format("woff2");
}
.markdown-preview-view.$class,
.markdown-source-view.mod-cm6.$class {
  --font-text: "$family", var(--font-interface);
  --h1-font: var(--font-interface);
  --h2-font: var(--font-interface);
  --h3-font: var(--font-interface);
  --h4-font: var(--font-interface);
  --h5-font: var(--font-interface);
  --h6-font: var(--font-interface);
  --inline-title-font: var(--font-interface);
}
.markdown-preview-view.$class,
.markdown-source-view.mod-cm6.$class .cm-content {
  font-family: var(--font-text);
}
/* 풀어쓰기는 낱말 허리에서 줄을 바꾸면 읽기 어렵다 → 띄어쓰기 자리에서만 */
.markdown-preview-view.$class,
.markdown-source-view.mod-cm6.$class .cm-line {
  word-break: keep-all;
  overflow-wrap: anywhere;
}
.$class .inline-title,
.$class .metadata-container {
  font-family: var(--font-interface);
}
CSS
  mv "$tmp/$class.css" "$VAULT/.obsidian/snippets/$class.css"
  echo "$label → Obsidian: $VAULT/.obsidian/snippets/$class.css"
}

for name in "${@:-bangul myeongjo}"; do
  for class in $name; do
    case $class in
      bangul)   publish bangul PurasugiBangul "Purasugi Bangul" 방울 ;;
      myeongjo) publish myeongjo PurasugiBangulMyeongjo "Purasugi Bangul Myeongjo" "방울 명조" ;;
      *) echo "모르는 이름: $class (bangul, myeongjo)" >&2; exit 1 ;;
    esac
  done
done
