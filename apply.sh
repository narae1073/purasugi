#!/bin/sh
# 그린 글리프로 폰트를 다시 빌드하고 시스템에 반영한다. (열려 있는 앱은 재시작해야 보임)
set -e
cd "$(dirname "$0")"
.venv/bin/python font/build.py 2>&1 | grep -v "hb.repack"
fc-cache -f
echo "반영 완료"
