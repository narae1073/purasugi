# purasugi — 한글 풀어쓰기 실험

문자(풀어쓰기 폰트)와 언어(어미 생략, 어순 자유) 두 갈래의 실험.

## 개요

글은 두 종류가 있고, 폰트는 둘 다 풀어쓰기로 보여준다.

| 글 | 저장 형태 | 대소문자 |
|---|---|---|
| 기존 모아쓰기 글 (웹, 남이 쓴 글) | 음절 `가나다` | 정보 없음 → 폰트가 문장 첫 자모를 자동으로 대문자로 |
| 풀어쓰기로 쓴 글 (내 글) | 낱자모 `ﾡㅏㄴㅏㄷㅏ` | 쓴 그대로. 소문자 = 호환 자모(ㄱ U+3131…), 대문자 = 반각 자모(ﾡ U+FFA1…) |

대문자를 별도 문자로 저장하는 것은 영어(A/a)와 같은 방식이다. 보이지 않는 표지 문자는 쓰지 않는다.
이 폰트가 없는 사람에게 내 글은 낱자모로 보인다(대문자는 폭이 좁게). NFKC 정규화를 하면 대·소문자가
같은 문자가 되므로 대소문자 무시 검색이 가능하다.

## 폰트

여덟 가지 스타일이 있다. 규칙(분해·대소문자)은 같고 글리프 모양만 다르다.

| 스타일 | 패밀리 이름 | 글리프 원본 | 임시 도형 | 라틴 |
|---|---|---|---|---|
| 고딕 | Purasugi Proto | `font/Purasugi.ufo` | `placeholder_glyphs.py` (같은 굵기의 직선·원) | Noto Sans CJK |
| 세리프 | Purasugi Serif Proto | `font/PurasugiSerif.ufo` | `serif_glyphs.py` | Noto Serif CJK |
| 세리프 손편집 | Purasugi Serif Edit Proto | `font/PurasugiSerifEdit.ufo` | `serif_glyphs.py` | Noto Serif CJK |
| 갈고리 | Purasugi Hook Proto | `font/PurasugiHook.ufo` | `hook_glyphs.py` | Noto Sans CJK |
| 손글씨 | Purasugi Hand Proto | `font/PurasugiHand.ufo` | `hand_glyphs.py` | Noto Sans CJK (같은 각도로 기울임) |
| 흘림체 | Purasugi Script Proto | `font/PurasugiScript.ufo` | `script_glyphs.py` | Noto Sans CJK (같은 각도로 기울임) |
| 필기체 | Purasugi Cursive Proto | `font/PurasugiCursive.ufo` | `cursive_glyphs.py` | Noto Sans CJK (같은 각도로 기울임) |
| 해례 | Purasugi Haerye Proto | `font/PurasugiHaerye.ufo` (아직 없음) | `haerye_glyphs.py` | Noto Sans CJK |

세리프 손편집본은 세리프 UFO를 복사해 둔 것으로, Fontra로만 고친다. `make_template.py`로 다시 만들지 않으므로
`serif_glyphs.py`를 바꿔도 이 파일은 그대로다 (빈 글리프만 임시 도형으로 채워짐).

세리프 임시 도형은 고딕과 같은 획 뼈대를 라틴 세리프체 원리로 그린다.
- 굵기 대비: 세로획 굵게, 가로획 가늘게. ㅇ은 좌우가 굵고 위아래가 가늘다
- 다른 획에 붙지 않은 끝에만 세리프를 붙인다
  - 세로획 끝: 곡선 브래킷이 달린 받침
  - 가로획 끝: E·F의 팔처럼 부리 모양 돌기
- 굵기는 Noto Serif 실측값에 맞췄다 (대문자 줄기 88, 소문자 82, 가는 획 34)
- 소문자는 라틴처럼 어센더·디센더 공간도 쓴다. 높이도 Noto Serif 실측값(몸통 516, 어센더 805,
  디센더 -260, 대문자 728)에 맞춰서 라틴 옆에서 작아 보이지 않는다
  - 위로 솟음: ㅏ ㅓ ㅣ ㅐ ㅔ 기둥(l·b·d처럼), ㅗ 꼭지, ㅊ·ㅎ 꼭지(i의 점·t 머리처럼)
  - 아래로 내려감: ㅜ 꼭지(p·q처럼)
  - 몸통 안: 나머지 자음과 ㅡ. ㄱ·ㅋ은 일부러 내리지 않았다 — 내려가면 ㅜ와 윤곽이 같아진다
  - 소문자 ㅏ ㅓ ㅐ ㅔ의 가로획은 x-height 선에 둔다 (ㄱ·ㄷ의 윗획과 같은 선, t의 가로획처럼).
    수학적으로 같은 높이면 솟는 기둥 옆의 가로획이 조금 높아 보여서 `BAR_DROP`(8)만큼 내린다 (시각 보정).
    대문자는 가운데

갈고리 스타일은 손으로 흘려 쓸 때 모음이 자음으로 읽히는 문제(ㅏ·ㅗ → ㄴ, ㅓ·ㅜ → ㄱ)를 줄이기 위한 것이다.
- 자음은 고딕과 같다 (직선, 각진 끝)
- 모음 기둥 끝은 j처럼 **왼쪽으로** 감긴다. ㄴ의 발(오른쪽으로 꺾임)과 반대 방향이라 흘려 써도 섞이지 않는다
- 모음 획의 자유로운 끝은 모두 둥글다. ㅗ의 꼭지는 위에서 오른쪽으로 감기고, ㅜ는 가로대 아래 J 모양
- 곡선은 원호로 만들어 윤곽이 깨끗하다 (편집기에서 고치기 쉬움)

손글씨 스타일은 갈고리 원칙을 펜으로 쓴 것처럼 그린다.
- 획을 쓰는 순서대로 중심선을 정의하고(ㄱ·ㄴ·ㄹ은 한 획), 꺾이는 곳은 살짝 둥글린다
- 필압: 획 시작은 조금 가늘고 가운데가 굵고, 펜을 떼는 끝은 가늘게 빠진다
- 오른쪽으로 9도 기울임. 직선은 살짝 휘고 점이 조금씩 흔들린다 (글자마다 고정된 난수라 늘 같은 모양)
- 굵기·기울기·흔들림 정도는 `hand_glyphs.py` 맨 위 숫자로 조절한다

흘림체는 손글씨 펜으로 글자끼리 이어 쓴다.
- 모든 글자가 왼쪽 끝 같은 높이(`JOIN_Y`)에서 들어와 오른쪽 끝 같은 높이로 나간다.
  나란히 놓으면 앞뒤 이음 획이 한 점에서 만나 저절로 이어진다 (문맥 규칙 불필요)
- 이음 획은 가늘고, 만나는 점에서 양쪽 굵기가 같아 이음매가 보이지 않는다
- **모음은 고리로 이어진다.** ㅏ ㅓ ㅣ ㅐ ㅔ ㅜ는 기둥 아래 고리, ㅗ는 기준선 위로 솟는 고리.
  자음은 각지게 꺾여 이어지므로 흘려 써도 "고리 = 모음"이 남는다
- ㅇ·ㅎ의 원은 바닥에서 시작해 한 바퀴 돌고 오른쪽 아래로 나간다 (영어 흘림체 o처럼)

필기체는 영어 필기체(cursive)의 높이 구역을 한글에 옮긴 것이다. 좌표 단위가 몸통 높이(x-height)다.
- 자음: 낮은 몸통 구역 안에 둥글게 (ㄱ은 n 같은 아치, ㄴ은 u의 반쪽). 고리 없음
- ㅏ ㅓ ㅣ ㅐ ㅔ: 위로 솟은 고리 기둥(ℓ), ㅏ ㅓ의 짧은 획은 t처럼 가로로 긋는다
- ㅜ: j처럼 기준선 아래로 내려가는 고리. ㅗ: 기준선에서 솟는 e 모양 고리. ㅡ: 가볍게 물결
- **고리 + 위아래로 뻗는 키 = 모음**이라 둥근 글씨체에서도 자음과 구분된다
- 거의 같은 굵기의 펜(모노라인), 16도 기울기. 흘림체처럼 글자끼리 이어진다
- 획을 짧은 조각들로 그려 합친다. 급하게 휘는 곳에서 윤곽 안쪽이 접혀 생기는 홈을 막기 위해서다

해례는 훈민정음 해례 제자해의 중성(모음) 설명을 읽고, 그 논리를 모음 모양의 규칙으로 옮긴 실험이다. 자음은 고딕 그대로다.
- 해례는 모음을 "하늘의 쓰임(天之用)", 자음을 "땅의 일(地之功)"로 나눈다 (中是天用陰陽分 / 初迺地功剛柔彰).
  그래서 자음은 곧고 각진 채 두고 모음만 휘어 흐르게 했다
- 바탕은 셋이다. 하늘 ㆍ는 둥글고(形之圓), 땅 ㅡ는 평평하고(形之平), 사람 ㅣ는 서 있다(形之立). 둥근 하늘을 점이 아니라 **호(弧)**로 그린다
- **闔(닫힘) ㅗ ㅜ**: 하늘 호가 두 끝을 땅에 대고 닫힌다 (天地初交, 象取天圓合地平). ㅗ는 땅 위에 얹힌 둥근 지붕, ㅜ는 땅에 매달린 그릇이다
- **闢(열림) ㅏ ㅓ**: ㅗ·ㅜ에서 닫혀 있던 호가 사람 허리에서 풀려 끝이 열린다 (洪…尙爲闔 / 覃…已闢, 發於事物就人成).
  ㅏ의 호는 둥글게 휘었다 펴지고(ㅏ는 木 자리, 木曰曲直), ㅓ의 호는 납작한 아치를 그리며 안쪽 아래 땅으로 떨어진다
- **陽 ㅗ ㅏ는 위로, 陰 ㅜ ㅓ는 아래로 간다** (出天爲陽在上外 / 出於地, 下·內). ㅏ 기둥은 어센더로 솟고, ㅓ 기둥과 ㅜ 그릇은 디센더로 내려간다.
  그래서 ㅏ와 ㅓ, ㅗ와 ㅜ가 서로 거울에 비친 모양이 아니다
- **열쇠**: ㅓ는 地四生金, 곧 쇠(金)의 자리이고 闢(열림)이다. 열(闢) + 쇠(金) = 열쇠. 그래서 땅 밑으로 내려간 ㅓ·ㅔ 기둥 끝에
  열쇠 이빨을 달았다 (소문자만). 이 정서법에서 ㅕ는 ㅇㅓ로 쓰므로, 고리(ㅇ)와 이빨 달린 날(ㅓ)이 나란히 서면 열쇠 모양이 된다
- ㅡ는 땅이 열려(地闢) 하늘을 받는 얕은 접시이고, ㅣ는 땅을 딛고 하늘로 선 사람이다 (어센더까지)
- ㅐ ㅔ: ㅣ는 어느 모음에나 따라붙는다(並能相隨). 따라붙는 ㅣ는 짝의 방향을 따라 ㅐ에서는 솟고 ㅔ에서는 내려간다.
  그래서 ㅔ는 ㅓ 다음에 ㅣ를 쓴 ㅓㅣ와 모양부터 다르다
- 모음 폭을 자음과 비슷하게 넓혔다. ㅣ만 라틴 l처럼 좁다
- 아직 UFO를 만들지 않았다. 모양을 `haerye_glyphs.py`에서 다듬는 중이라서다. 손으로 고칠 때가 되면 `make_template.py --style haerye`로 만든다

### 정서법 (현재)

| 항목 | 결정 | 예 |
|---|---|---|
| **ㅇ** | **y 소리를 내는 글자** | |
| 첫소리 ㅇ (소리 없음) | 쓰지 않음 | 아 → ㅏ |
| 받침 ㅇ (ng) | ㄴㄱ | 강 → ㄱㅏㄴㄱ |
| ㅑ ㅕ ㅛ ㅠ ㅒ ㅖ | ㅇ + 모음 | 야 → ㅇㅏ, 얘 → ㅇㅐ |
| 쌍자음 ㄲㄸㅃㅆㅉ | 풂 | ㄲ → ㄱㄱ |
| 겹받침 ㄳㄺ… | 풂 | ㄺ → ㄹㄱ |
| 이중모음 ㅘㅙㅚㅝㅞㅟㅢ | 풂 | ㅘ → ㅗㅏ |
| ㅐ ㅔ | 독립 글자 | |
| 받침 | 초성과 같은 글리프 | |

결과적으로 **자음 14 + 모음 8(ㅏㅓㅗㅜㅡㅣㅐㅔ) = 22자**, 각각 대문자와 소문자가 있다.
규칙은 `font/jamo.py` 한 곳에만 있고, 폰트·키보드·웹 도구가 모두 여기서 가져간다.

새 정서법에서 생기는 동음 표기 (모아쓰기로 되돌릴 때 구분이 안 되는 것):
- 받침 ㅇ과 ㄴ+ㄱ: 강아 / 간가 → 둘 다 ㄱㅏㄴㄱㅏ (영어 "ng"와 같은 상황)
- 첫소리 ㅇ이 사라진 모음 연쇄: 오이 / 외 → ㅗㅣ, 오아 / 와 → ㅗㅏ, 우이 / 위 → ㅜㅣ, 으이 / 의 → ㅡㅣ

### 대문자 / 소문자

| 입력 | 표시 |
|---|---|
| 호환 자모 `ㄱ` | 소문자 (자동 대문자 안 됨) |
| 반각 자모 `ﾡ` | 대문자 |
| 음절 `가` (기존 글) | 소문자. 단 텍스트 맨 앞, `. ? !` + 공백 다음(따옴표·괄호 포함) 첫 자모는 자동 대문자 (`calt`) |

소문자↔대문자 짝은 계산식이 아니라 표(`font/jamo.py`의 `UPPER_OF`)로 찾는다.
반각 블록 중간에 빈 번호가 있어 차이 값이 자음 +0xCE70, 모음 +0xCE73~0xCE79로 제각각이기 때문이다.


### 글리프 그리기

```sh
./draw.sh     # Fontra 편집기가 브라우저로 열림 → Purasugi.ufo 선택. 끝낼 때는 터미널에서 Ctrl+C
./apply.sh    # 그린 글리프로 다시 빌드하고 시스템에 반영 (열린 앱은 재시작)
```

- `font/Purasugi.ufo`(고딕), `font/PurasugiSerif.ufo`(세리프), `font/PurasugiSerifEdit.ufo`(세리프 손편집), `font/PurasugiHook.ufo`(갈고리), `font/PurasugiHand.ufo`(손글씨), `font/PurasugiScript.ufo`(흘림체), `font/PurasugiCursive.ufo`(필기체)가 원본이다 (해례는 아직 UFO 없이 임시 도형으로만 빌드한다). Fontra 시작 화면에서 고른다. 처음에는 임시 도형이 들어 있으니 그 위에 덮어 그리면 된다.
- 글리프 이름: `hj_g` = ㄱ 소문자, `hj_g.uc` = ㄱ 대문자 (로마자 대응표는 `font/jamo.py`)
- 기준선: 소문자 높이 500, 대문자 높이 700 (안내선으로 표시)
- 회색 `ref.*` 글리프는 크기 비교용 라틴 글자이며 빌드에 쓰이지 않는다.
- 소문자 글리프에는 ㄱㅏ… 코드를 붙여 두었다. 편집기 미리보기 창에서 `ㄱㅏㄴㅏ`를 쳐서 바로 볼 수 있다.
  대문자는 `/hj_g.uc`처럼 글리프 이름으로 입력한다.
- 글리프를 비워 두면 그 글자는 임시 도형으로 빌드된다.
- 템플릿을 다시 만들려면 해당 UFO를 지우고 `.venv/bin/python font/make_template.py [--style serif|hook|hand|script|cursive|haerye]`를 실행한다.
- Fontra는 `.tools/fontra`에 소스로 설치되어 있다.

### 빌드 · 미리보기

```sh
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python font/build.py                     # → build/ 에 모든 스타일
.venv/bin/python font/build.py --style serif       # 세리프만
.venv/bin/python font/preview.py out.png "기존 글. ﾵㅓㅇㅜㄹㅇㅔ ㄱㅏㅅㅅㄷㅏ."
.venv/bin/python font/preview.py out.png --font serif "세리프 미리보기"
.venv/bin/python font/preview.py out.png --font hook "갈고리 미리보기"
.venv/bin/python font/preview.py out.png --font hand "손글씨 미리보기"
.venv/bin/python font/preview.py out.png --font script "흘림체 미리보기"
.venv/bin/python font/preview.py out.png --font cursive "필기체 미리보기"
.venv/bin/python font/preview.py out.png --font haerye "해례 미리보기"
```

### 시스템 전체 적용 (리눅스)

```sh
mkdir -p ~/.local/share/fonts ~/.config/fontconfig/conf.d
ln -sf "$PWD"/build/Purasugi*.otf ~/.local/share/fonts/
cp font/fontconfig/99-purasugi.conf ~/.config/fontconfig/conf.d/
fc-cache -f
fc-match ':lang=ko'         # → Purasugi Proto
fc-match 'serif:lang=ko'    # → Purasugi Serif Proto
```

한국어는 기본적으로 고딕으로 표시된다. 세리프 계열을 요청한 곳(serif, Noto Serif CJK KR 등 바탕·명조 계열)에는 세리프가 쓰인다.
되돌리기: conf 파일을 지우고 `fc-cache -f`.

### 알려진 한계

- 웹폰트를 쓰는 웹페이지나 폰트를 내장한 앱(일부 게임, PDF)에는 적용되지 않는다.
- 자동 대문자는 텍스트 덩어리(run)의 맨 앞을 기준으로 판단한다. 그런데 GTK 등은 문자 체계가 바뀌는 곳에서 run을 나눈다.
  그래서 `Apple을`처럼 라틴 단어 바로 뒤에 붙은 한글은 대문자로 잘못 시작할 수 있다.
- 옛한글 자모(ㆍ, ㅿ 등)는 아직 상자로 표시된다.

### 파일

| 파일 | 역할 |
|---|---|
| `font/jamo.py` | 자모 목록과 분해 규칙 (정서법) |
| `font/Purasugi.ufo` | **글리프 원본** (편집기로 그리는 파일) |
| `font/make_template.py` | UFO 템플릿 생성 |
| `font/PurasugiSerif.ufo` | **세리프 글리프 원본** |
| `font/placeholder_glyphs.py` | 고딕 임시 글리프 + 획 뼈대(`SHAPES`) |
| `font/PurasugiSerifEdit.ufo` | **세리프 손편집본** (세리프 UFO 복사본, 편집기로만 고침) |
| `font/serif_glyphs.py` | 세리프 임시 글리프 (같은 뼈대를 세리프로) |
| `font/PurasugiHook.ufo` | **갈고리 글리프 원본** |
| `font/hook_glyphs.py` | 갈고리 임시 글리프 (자음은 고딕, 모음은 원호 갈고리) |
| `font/PurasugiHand.ufo` | **손글씨 글리프 원본** |
| `font/hand_glyphs.py` | 손글씨 임시 글리프 (획 순서·필압·기울기·흔들림) |
| `font/PurasugiScript.ufo` | **흘림체 글리프 원본** |
| `font/script_glyphs.py` | 흘림체 임시 글리프 (이음 획, 모음 고리) |
| `font/PurasugiCursive.ufo` | **필기체 글리프 원본** |
| `font/cursive_glyphs.py` | 필기체 임시 글리프 (높이 구역, ℓ·j·e 고리) |
| `font/haerye_glyphs.py` | 해례 임시 글리프 (자음은 고딕, 모음은 해례 제자해의 天地人·闔闢·陰陽) |
| `font/build.py` | 폰트와 OpenType 규칙(GSUB) 생성 |
| `font/preview.py` | HarfBuzz 조판 + PNG 렌더 |
| `font/fontconfig/99-purasugi.conf` | 시스템 적용 설정 |
| `keyboard/layout.py` | **키 배열 원본** → fcitx5 배열표·웹 데이터·XKB 파일 생성 |
| `keyboard/fcitx5/purasugi.cpp` | fcitx5 입력기 애드온 |
| `keyboard/install.sh` | 입력기 빌드·설치 |
| `web/index.html` | 웹 글쓰기 도구 |

라틴 글자와 문장부호 글리프는 Noto Sans CJK(SIL OFL 1.1)에서 가져왔다.

## 키보드 (리눅스 fcitx5)

fcitx5 입력기 애드온(`keyboard/fcitx5/purasugi.cpp`)이다. 두벌식 자리 그대로, 영어 키보드처럼 동작한다.

- **Shift = 대문자**, **Caps Lock = 대문자 고정**, Shift+Caps Lock = 소문자
- 조합하지 않는다. 키 하나 = 자모 하나. 쌍자음은 두 번 친다 (ㄲ = ㄱㄱ)
- `d` 키(ㅇ)는 y 글자
- ㅑ ㅕ ㅛ ㅠ 자리(`i u y b`)와 `[` `]`는 두 글자 단축키: ㅇㅏ ㅇㅓ ㅇㅗ ㅇㅜ ㅇㅐ ㅇㅔ.
  Shift는 첫 글자만 대문자("Ya"), Caps Lock은 둘 다 대문자("YA")
- 숫자·문장부호·공백·Ctrl 단축키는 그대로 앱에 전달된다

```sh
keyboard/install.sh   # 빌드(g++) 후 ~/.local/share/fcitx5 에 등록. 시스템 파일은 안 건드림
```

그다음 시스템 설정 > 입력기(fcitx5)에서 **Purasugi (풀어쓰기)**를 추가한다.

키 배열(XKB) 대신 애드온을 쓰는 이유: KDE Wayland의 fcitx5는 입력기마다 키 배열을 바꾸지 못한다.
애드온은 배열과 상관없이 물리 키 위치(키코드)와 Shift/Caps Lock 상태만 보고 자모를 낸다.

배열을 고치려면 `keyboard/layout.py`를 수정하고 `keyboard/install.sh`를 다시 실행한다.
이 파일 하나가 애드온 배열표, 웹 도구 데이터, XKB 배열 파일(`keyboard/xkb/`, 다른 데스크톱용)을 함께 생성한다.

## 웹 글쓰기 도구

`web/index.html`을 브라우저로 연다 (폰트 빌드 시 `web/`에 폰트가 복사됨).

- 풀어쓰기 배열로 바로 입력 (Shift/Caps Lock 대소문자). 켜고 끄기는 `Ctrl+.`
- **모아쓰기 → 풀어쓰기 변환**: 붙여 넣은 기존 글을 낱자모 글로 바꿈. 문장 첫 자모는 대문자, 이미 낱자모인 글자는 그대로
- 화면 키보드 (클릭으로 입력, Shift·Caps 포함)
- "다른 사람에게 보이는 모습" 미리보기
- 고딕/세리프/갈고리/손글씨/흘림체/필기체/해례 전환
- 시스템 한글 입력기는 끄고(영문 상태) 쓴다

## 언어 (예정)

`grammar/`: 종결어미 생략, 이형태 통합, SVO/SOV 자유 어순 실험.
