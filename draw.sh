#!/bin/sh
# 폰트 편집기(Fontra)를 브라우저로 연다. 끝낼 때는 이 터미널에서 Ctrl+C.
cd "$(dirname "$0")"
exec .tools/fontra/venv/bin/fontra --launch filesystem font
