#!/usr/bin/env bash
# 방울과 방울 명조를 개인 사이트(Quartz)와 Obsidian 볼트에 올린다. 폰트를 빌드한 뒤 실행한다.
#   .venv/bin/python font/build.py --style bangul && font/publish.sh           # 둘 다
#   .venv/bin/python font/build.py --style myeongjo && font/publish.sh myeongjo  # 하나만
#
# 두 곳 모두 문서 속성에 cssclasses: [bangul] 또는 [myeongjo] 를 넣은 문서의 본문에만 쓰인다.
#   사이트    quartz/static/fonts/ 의 woff2 를 바꾸고, custom.scss 의 ?v= 값을 새로 매긴다
#             (Cloudflare와 브라우저가 옛 파일을 내주지 않게). Quartz는 둘 중 하나만 바뀌어도 전체를 다시 만드는데,
#             그 사이에 또 바뀌면 옛 CSS 이름을 기억하는 감시자가 남아 나중에 글을 고칠 때 화면이 깨진다.
#             그래서 하나 바꿀 때마다 다 만들어지기를 기다린다 (서버의 step)
#             문단 첫 글자를 대문자로 하는 규칙(::first-letter)은 custom.scss에 직접 써 두었다
#   Obsidian  .obsidian/snippets/<이름>.css 에 폰트를 통째로 넣는다 (폰트를 깔지 않은 휴대폰에서도 보이게)
set -euo pipefail
cd "$(dirname "$0")/.."
HOST=${SITE_HOST:-achi@achijaser}
SITE=${SITE_DIR:-quartz}            # 서버의 홈 폴더 기준
VAULT=${VAULT:-$HOME/quartz-content}
tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT

# 서버에서 돌 것. 이미 같은 파일이면 건드리지 않는다
cat > "$tmp/remote.sh" <<'REMOTE'
set -euo pipefail
cd "$1/quartz"; file=$2 v=$3
new=static/fonts/.$file.tmp font=static/fonts/$file.woff2 css=styles/custom.scss
built() { journalctl -u quartz-me --no-pager --since "$since" | grep -c 'Done processing' || true; }
step() {   # 명령 하나를 실행하고 Quartz가 다시 다 만들 때까지 기다린다
  local since i; sleep 1; since=$(date '+%F %T')   # 1초 쉬어 앞 빌드의 기록을 세지 않는다
  "$@"
  for i in $(seq 60); do
    sleep 1; [ "$(built)" -gt 0 ] && return
  done
  echo "Quartz가 1분 안에 다시 만들지 못했다: $*" >&2; exit 1
}
grep -q "/$file.woff2?v=" $css
if cmp -s "$new" "$font"; then rm "$new"; else step mv "$new" "$font"; fi
grep -q "/$file.woff2?v=$v" $css || step sed -i "s/\/$file\.woff2?v=[0-9a-f]*/\/$file.woff2?v=$v/" $css
# 모든 쪽이 실제로 있는 CSS를 부르는지
find ../public -name '*.html' -exec grep -ohE '(index|component)-[0-9a-f]{8}\.css' {} + | sort -u | while read -r f; do
  [ -e "../public/$f" ] || { echo "없는 CSS를 부르는 쪽이 있다: $f" >&2; exit 1; }
done
REMOTE

publish() {   # cssclass, 파일 이름, CSS 글꼴 이름, 우리말 이름
  local class=$1 file=$2 family=$3 label=$4 font v
  cp "build/${file}Proto.otf" "$tmp/$file.otf"
  woff2_compress "$tmp/$file.otf" >/dev/null 2>&1
  font="$tmp/$file.woff2"
  v=$(sha256sum "$font" | cut -c1-8)

  scp -q "$font" "$HOST:$SITE/quartz/static/fonts/.$file.tmp"
  ssh "$HOST" bash -s -- "$SITE" "$file" "$v" < "$tmp/remote.sh"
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
/* 문단의 첫 글자를 대문자로 (폰트의 ss01 기능). 글 전체에 켜면 옵시디언은 줄이 바뀔 때마다 대문자로 만든다.
   편집 화면에서는 커서가 없는 줄에만 켠다 */
.markdown-preview-view.$class :is(p, li, dd, td, th)::first-letter,
.markdown-source-view.mod-cm6.$class .cm-line:not(.cm-active)::first-letter {
  font-feature-settings: "ss01";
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
