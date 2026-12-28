#!/usr/bin/env bash
# 방울 폰트를 개인 사이트(Quartz)와 Obsidian 볼트에 올린다. 폰트를 빌드한 뒤 실행한다.
#   .venv/bin/python font/build.py --style bangul && font/publish.sh
#
# 두 곳 모두 문서 속성에 cssclasses: [bangul] 을 넣은 문서의 본문에만 쓰인다.
#   사이트    quartz/static/fonts/PurasugiBangul.woff2 를 바꾸고, custom.scss 의 ?v= 값을 새로 매긴다
#             (Cloudflare와 브라우저가 옛 파일을 내주지 않게). Quartz는 scss가 바뀌면 스스로 다시 만든다
#   Obsidian  .obsidian/snippets/bangul.css 에 폰트를 통째로 넣는다 (폰트를 깔지 않은 휴대폰에서도 보이게)
set -euo pipefail
cd "$(dirname "$0")/.."
HOST=${SITE_HOST:-achi@achijaser}
SITE=${SITE_DIR:-quartz}            # 서버의 홈 폴더 기준
VAULT=${VAULT:-$HOME/quartz-content}

tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT
cp build/PurasugiBangulProto.otf "$tmp/PurasugiBangul.otf"
woff2_compress "$tmp/PurasugiBangul.otf" >/dev/null 2>&1
font="$tmp/PurasugiBangul.woff2"
v=$(sha256sum "$font" | cut -c1-8)

scp -q "$font" "$HOST:$SITE/quartz/static/fonts/.PurasugiBangul.tmp"
ssh "$HOST" "cd '$SITE/quartz' && grep -q 'PurasugiBangul.woff2?v=' styles/custom.scss \
  && mv static/fonts/.PurasugiBangul.tmp static/fonts/PurasugiBangul.woff2 \
  && sed -i 's/PurasugiBangul\.woff2?v=[0-9a-f]*/PurasugiBangul.woff2?v=$v/' styles/custom.scss"
echo "사이트: PurasugiBangul.woff2?v=$v ($(stat -c %s "$font") 바이트)"

cat > "$tmp/bangul.css" <<CSS
/* 문서 속성에 cssclasses: bangul 을 넣은 문서의 본문을 방울 글꼴로 보여 준다.
   웹사이트는 quartz/styles/custom.scss 의 article.bangul 이 같은 일을 한다.
   ⚠️ purasugi 저장소의 font/publish.sh 가 만드는 파일이라, 직접 고치면 다음에 덮어쓰인다. */
@font-face {
  font-family: "Purasugi Bangul";
  src: url("data:font/woff2;base64,$(base64 -w0 "$font")") format("woff2");
}
.markdown-preview-view.bangul,
.markdown-source-view.mod-cm6.bangul {
  --font-text: "Purasugi Bangul", var(--font-interface);
  --h1-font: var(--font-interface);
  --h2-font: var(--font-interface);
  --h3-font: var(--font-interface);
  --h4-font: var(--font-interface);
  --h5-font: var(--font-interface);
  --h6-font: var(--font-interface);
  --inline-title-font: var(--font-interface);
}
.markdown-preview-view.bangul,
.markdown-source-view.mod-cm6.bangul .cm-content {
  font-family: var(--font-text);
}
/* 풀어쓰기는 낱말 허리에서 줄을 바꾸면 읽기 어렵다 → 띄어쓰기 자리에서만 */
.markdown-preview-view.bangul,
.markdown-source-view.mod-cm6.bangul .cm-line {
  word-break: keep-all;
  overflow-wrap: anywhere;
}
.bangul .inline-title,
.bangul .metadata-container {
  font-family: var(--font-interface);
}
CSS
mv "$tmp/bangul.css" "$VAULT/.obsidian/snippets/bangul.css"
echo "Obsidian: $VAULT/.obsidian/snippets/bangul.css"
