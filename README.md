# purasugi — 한글 풀어쓰기 실험

문자(풀어쓰기 폰트)와 언어(관계를 표시하지 않는 문법) 두 갈래의 실험.

**폰트 내려받기: [릴리스](https://github.com/narae1073/purasugi/releases/latest).** 처음이면 방울(`PurasugiBangulProto.otf`)부터.

![방울 읽는 법](images/bangul-guide.png)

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

아홉 가지 스타일이 있다. 규칙(분해·대소문자)은 같고 글리프 모양만 다르다.

| 스타일 | 패밀리 이름 | 글리프 원본 | 임시 도형 | 라틴 |
|---|---|---|---|---|
| 고딕 | Purasugi Proto | `font/Purasugi.ufo` | `placeholder_glyphs.py` (같은 굵기의 직선·원) | Noto Sans CJK |
| 세리프 | Purasugi Serif Proto | `font/PurasugiSerif.ufo` | `serif_glyphs.py` | Noto Serif CJK |
| 세리프 손편집 | Purasugi Serif Edit Proto | `font/PurasugiSerifEdit.ufo` | `serif_glyphs.py` | Noto Serif CJK |
| 갈고리 | Purasugi Hook Proto | `font/PurasugiHook.ufo` | `hook_glyphs.py` | Noto Sans CJK |
| 손글씨 | Purasugi Hand Proto | `font/PurasugiHand.ufo` | `hand_glyphs.py` | Noto Sans CJK (같은 각도로 기울임) |
| 흘림체 | Purasugi Script Proto | `font/PurasugiScript.ufo` | `script_glyphs.py` | Noto Sans CJK (같은 각도로 기울임) |
| 필기체 | Purasugi Cursive Proto | `font/PurasugiCursive.ufo` | `cursive_glyphs.py` | Noto Sans CJK (같은 각도로 기울임) |
| 방울 | Purasugi Bangul Proto | `font/PurasugiBangul.ufo` (아직 없음) | `bangul_glyphs.py` | Noto Sans CJK |
| 방울 명조 | Purasugi Bangul Myeongjo Proto | `font/PurasugiBangulMyeongjo.ufo` (아직 없음) | `myeongjo_glyphs.py` | Noto Serif CJK |

크기는 스타일마다 같이 들어 있는 라틴 글자에 맞춘다. 소문자는 x, 대문자는 H의 높이다(고딕 계열 543/733, 세리프 516/728).
처음에는 세리프 말고는 500/700(필기체 320/430)이라 라틴과 섞어 쓰면 작아 보였다.
방울과 방울 명조는 소문자 몸통을 거기서 4% 더 키웠다(565, 537). 높이가 같아도 한글이 작아 보였기 때문이다. 실제 글에서 몸통 밖으로 뻗는 글자가
영어는 45%인데 방울은 28%뿐이고, 자음만 보면 9%다. 둥근 획(ㅇ, ㅗ의 갈고리, ㅜ의 배, ㅔ의 지붕)도 라틴 o처럼 위아래로 12씩 넘치게 그린다.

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
  - 위로 솟음: ㅏ ㅓ ㅣ ㅐ ㅔ 기둥(l·b·d처럼), ㅗ 꼭지, ㅊ·ㅎ 꼭지(i의 점·t 머리처럼), ㆁ 꼬리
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
- 고리는 몸통에 견주어 납작하다. 몸통이 라틴 x만큼 커서 고리까지 두 배로 솟으면 줄 높이를 넘는다
- 거의 같은 굵기의 펜(모노라인), 16도 기울기. 흘림체처럼 글자끼리 이어진다
- 획을 짧은 조각들로 그려 합친다. 급하게 휘는 곳에서 윤곽 안쪽이 접혀 생기는 홈을 막기 위해서다

방울은 모음을 새로 디자인하고 자음을 둥글린 스타일이다. 모음은 **종이에 펜으로 쓴 풀어쓰기 모양**을 고딕 굵기로 옮긴 것이다.
모음마다 모양이 뚜렷이 다르고 손으로 쓰기 쉬운 것이 목표다. 이름은 줄에 매달린 방울처럼 생긴 ㆁ에서 왔다.
(처음에는 훈민정음 해례의 모음 설명에서 출발해 "해례", Purasugi Haerye라고 불렀다)
- 자음은 고딕의 폭과 획 구성을 그대로 두고 꺾이는 모서리를 둥글렸다. 완전한 반원까지는 가지 않는다. ㅅ ㅈ ㅊ은 두 다리가 휘어 벌어진다
- ㅊ의 산은 ㅅ, ㅎ의 동그라미는 ㅇ과 모양도 크기도 같다. ㅊ의 가로획은 ㅈ과 같은 높이에 있고 꼭지만 몸통 위에 뜬다. ㅎ은 모자(가로획과 꼭지) 전체를 동그라미 위에 써서 어센더까지 솟는다. 꼭지는 둘 다 짧은 가로획이다
- ㅁ은 히브리어 멤(מ)에서 출발해 손으로 쓴 ㅁ 일곱 개의 펜 길을 평균 낸 뒤 다듬은 모양이다. 수직 기둥에서 아치가 솟아 오른쪽을 돌고, 수평 가로선과 2처럼 만난다. ㅍ은 고딕과 같은 모양이고 ㅇ ㆁ은 거의 정원이다
- 모음 높이는 원안에 같이 쓴 ㄱ을 자로 삼아 쟀다. 손글씨의 기울기는 곧게 선 자음에 맞춰 세웠다
- ㅏ: 어센더까지 솟은 기둥. 바닥에서 꺾어 올라가 낮은 언덕을 넘는다. ㅓ: ㅏ를 180° 돌린 모양이라 디센더로 내려간다
- ㅡ: 꼭대기가 오른쪽으로 휜 기둥(어센더까지). ㅗ: 그 기둥을 x높이로 줄여 땅(가로획) 위에 세운 모양
- ㅜ: 가로획 끝에서 꺾어 허리가 들어갔다가 왼쪽으로 말린다. ㅣ: x높이의 짧은 기둥
- ㅐ: 곧은 기둥 둘을 가운데 가로획으로 잇는다(H). 처음에는 원안대로 사선(И)이었다. ㅔ: 둥근 지붕에 기둥이 매달려 디센더로 내려간다
- 대문자 ㄱ ㄴ ㄷ ㄹ ㅁ ㅂ ㅋ ㅌ은 둥글리지 않고 직각이다(고딕 대문자와 같음). 모음 가운데는 ㅡ와 ㅔ의 대문자가 직각이다. ㅡ는 갈고리를 곧은 가로획으로 편 키릴 Г 모양, ㅔ는 지붕을 직각으로 꺾은 모양이다. 라틴 E와 e처럼 대소문자가 모양으로도 구분된다
- 대문자는 어센더·디센더 없이 대문자 높이 안에 그린다. ㆁ의 꼬리, ㅎ의 모자, ㅊ의 꼭지만 그 위로 솟는다 (줄 높이 950 안)
- 어센더 796, 디센더 229도 라틴 l과 p에 맞췄다. 굵기는 고딕과 같은 88로 라틴(92)보다 조금 가늘다
- 글자 사이 간격은 윤곽에서 계산한다(`font/spacing.py`). 두 글자 사이의 빈 면적이 고르게 되도록 글자별 좌우 여백을 정하고,
  여백만으로 안 맞는 쌍은 커닝(GPOS `kern`·`dist`)으로 보정한다. 파이어폭스는 한글에 `kern`을 기본으로 꺼 두므로 늘 켜져 있는 `dist`에도 같은 표를 등록한다. 모양을 고치면 간격도 저절로 다시 계산된다.
  간격을 손보려면 `bangul_glyphs.py`의 `SIDEBEARING`(전체), `NUDGE`(글자 하나의 왼쪽·오른쪽), `PAIR_NUDGE`(두 글자 사이. 지금은 ㄴㄱ, ㄴㅋ, ㅡㅅ, ㅅㅓ, ㅅㅔ, ㅏㄱ을 좁힌다)나 `spacing.py` 맨 위의 값(`OVERHANG` = ㅡ의 갈고리가 옆 글자를 덮는 한도 등)을 고친다
- 아직 UFO를 만들지 않았다. 모양을 `bangul_glyphs.py`에서 다듬는 중이라서다. 손으로 고칠 때가 되면 `make_template.py --style bangul`로 만든다

방울 명조는 방울의 뼈대에 명조의 붓놀림을 입힌 세리프체다. 글자의 짜임은 방울과 같고 획만 다르다.
- 세로획은 굵고(80) 가로획은 가늘다(42). 휘는 획은 기울여 쥔 납작한 펜으로 그은 것처럼 굵기가 흐른다
- 기둥 꼭대기에는 왼쪽으로 삐친 **부리**가 있고(라틴 l·n의 깃발 세리프와 같은 모양), 발끝은 받침 없이 살짝 여민다.
  가로획은 뾰족하게 들어와 오른쪽 끝에서 도톰하게 **맺는다**. 받침이 달린 라틴식 세리프와는 여기서 갈린다
- ㅗ ㅜ ㅡ ㅔ처럼 말린 획의 끝은 둥근 점으로 맺는다 (라틴 a·f·r의 끝처럼)
- ㅅ ㅈ ㅊ은 왼다리가 가늘게 빠지고 오른다리가 굵게 맺는다
- 굵기는 `myeongjo_glyphs.py` 맨 위의 `STEM`(세로), `HAIR`(가로)로 조절한다. 간격은 방울과 같은 방법으로 계산한다

### 정서법 (현재)

| 항목 | 결정 | 예 |
|---|---|---|
| **ㅇ** | **y 소리를 내는 글자** | |
| 첫소리 ㅇ (소리 없음) | 쓰지 않음 | 아 → ㅏ |
| **받침 ㅇ (ng)** | **ㆁ** (위에 꼬리가 달린 ㅇ, 독립 글자) | 강 → ㄱㅏㆁ, 영양 → ㅇㅓㆁㅇㅏㆁ |
| ㅑ ㅕ ㅛ ㅠ ㅒ ㅖ | ㅇ + 모음 | 야 → ㅇㅏ, 얘 → ㅇㅐ |
| 쌍자음 ㄲㄸㅃㅆㅉ | 풂 | ㄲ → ㄱㄱ |
| 겹받침 ㄳㄺ… | 풂 | ㄺ → ㄹㄱ |
| 이중모음 ㅘㅙㅚㅝㅞㅟㅢ | 풂 | ㅘ → ㅗㅏ |
| ㅐ ㅔ | 독립 글자 | |
| 받침 | 초성과 같은 글리프 | |

결과적으로 **자음 15(ㆁ 포함) + 모음 8(ㅏㅓㅗㅜㅡㅣㅐㅔ) = 23자**, 각각 대문자와 소문자가 있다.
규칙은 `font/jamo.py` 한 곳에만 있고, 폰트·키보드·웹 도구가 모두 여기서 가져간다.

ㆁ은 옛이응(U+3181)이다. 훈민정음에서도 ng 소리를 적던 글자라 뜻과 모양이 모두 맞는다.
받침 ㅇ은 전에 ㄴㄱ으로 적었는데(강 → ㄱㅏㄴㄱ), 강아와 간가가 똑같이 ㄱㅏㄴㄱㅏ가 되어 바꿨다. 이제 ㄱㅏㆁㅏ / ㄱㅏㄴㄱㅏ로 구분된다.
전에 낱자모로 써 둔 ㄴㄱ은 어느 쪽인지 알 수 없어 자동으로 바꾸지 않는다.

새 정서법에서 생기는 동음 표기 (모아쓰기로 되돌릴 때 구분이 안 되는 것):
- 첫소리 ㅇ이 사라진 모음 연쇄: 오이 / 외 → ㅗㅣ, 오아 / 와 → ㅗㅏ, 우이 / 위 → ㅜㅣ, 으이 / 의 → ㅡㅣ

### 대문자 / 소문자

| 입력 | 표시 |
|---|---|
| 호환 자모 `ㄱ` | 소문자 (자동 대문자 안 됨) |
| 반각 자모 `ﾡ` (ㆁ만 `ᅌ` U+114C) | 대문자 |
| 음절 `가` (기존 글) | 소문자. 단 텍스트 맨 앞, `. ? !` + 공백 다음(따옴표·괄호 포함) 첫 자모는 자동 대문자 (`calt`) |

소문자↔대문자 짝은 계산식이 아니라 표(`font/jamo.py`의 `UPPER_OF`)로 찾는다.
반각 블록 중간에 빈 번호가 있어 차이 값이 자음 +0xCE70, 모음 +0xCE73~0xCE79로 제각각이기 때문이다.
ㆁ은 반각 자모가 없어서, ㆁ을 NFKC로 정규화하면 나오는 첫가끝 자모 U+114C를 대문자로 쓴다. 그래서 정규화하면
대·소문자가 같아지는 성질은 그대로다. 이 폰트가 없는 곳에서는 대문자 ㆁ이 작고 납작하게 보인다.


### 글리프 그리기

```sh
./draw.sh     # Fontra 편집기가 브라우저로 열림 → Purasugi.ufo 선택. 끝낼 때는 터미널에서 Ctrl+C
./apply.sh    # 그린 글리프로 다시 빌드하고 시스템에 반영 (열린 앱은 재시작)
```

- `font/Purasugi.ufo`(고딕), `font/PurasugiSerif.ufo`(세리프), `font/PurasugiSerifEdit.ufo`(세리프 손편집), `font/PurasugiHook.ufo`(갈고리), `font/PurasugiHand.ufo`(손글씨), `font/PurasugiScript.ufo`(흘림체), `font/PurasugiCursive.ufo`(필기체)가 원본이다 (방울은 아직 UFO 없이 임시 도형으로만 빌드한다). Fontra 시작 화면에서 고른다. 처음에는 임시 도형이 들어 있으니 그 위에 덮어 그리면 된다.
- 글리프 이름: `hj_g` = ㄱ 소문자, `hj_g.uc` = ㄱ 대문자 (로마자 대응표는 `font/jamo.py`)
- 기준선: 소문자 높이 543, 대문자 높이 733 (세리프는 516, 728. 안내선으로 표시)
- 회색 `ref.*` 글리프는 크기 비교용 라틴 글자이며 빌드에 쓰이지 않는다.
- 소문자 글리프에는 ㄱㅏ… 코드를 붙여 두었다. 편집기 미리보기 창에서 `ㄱㅏㄴㅏ`를 쳐서 바로 볼 수 있다.
  대문자는 `/hj_g.uc`처럼 글리프 이름으로 입력한다.
- 정서법에 글자가 늘면 `.venv/bin/python font/make_template.py --add-missing`으로 모든 UFO에 새 글자만 더한다 (그려 둔 글리프는 그대로).
- 글리프를 비워 두면 그 글자는 임시 도형으로 빌드된다.
- 템플릿을 다시 만들려면 해당 UFO를 지우고 `.venv/bin/python font/make_template.py [--style serif|hook|hand|script|cursive|bangul]`를 실행한다.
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
.venv/bin/python font/preview.py out.png --font bangul "방울 미리보기"
.venv/bin/python font/preview.py out.png --font myeongjo "방울 명조 미리보기"
.venv/bin/python font/check.py                    # 음절이 제대로 풀리는지, 글자가 부딪히지 않는지
python3 web/check_firefox.py bangul "한글 친구"    # 웹 도구에서 실제로 보이는지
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
| `font/bangul_glyphs.py` | 방울 임시 글리프 (둥글린 자음, 손으로 쓴 풀어쓰기 모음) |
| `font/spacing.py` | 글자 사이 간격과 커닝 계산 (방울에서 사용) |
| `font/build.py` | 폰트와 OpenType 규칙(GSUB) 생성 |
| `font/preview.py` | HarfBuzz 조판 + PNG 렌더 |
| `font/fontconfig/99-purasugi.conf` | 시스템 적용 설정 |
| `keyboard/layout.py` | **키 배열 원본** → fcitx5 배열표·웹 데이터·XKB 파일 생성 |
| `keyboard/package_windows.py` | 윈도우 제작기가 만든 자판 묶음을 고쳐 `keyboard/windows/purasugi-keyboard-windows.zip`으로 묶는다 |
| `keyboard/fcitx5/purasugi.cpp` | fcitx5 입력기 애드온 |
| `keyboard/install.sh` | 입력기 빌드·설치 |
| `font/guide.py` | 방울을 처음 보는 사람을 위한 안내 그림(`images/bangul-guide.png`)을 그린다. 방울 모양을 고치면 빌드한 뒤 다시 실행한다 |
| `font/publish.sh` | 방울과 방울 명조를 개인 사이트(Quartz)와 Obsidian 볼트에 올린다. 문서 속성에 `cssclasses: bangul`이나 `cssclasses: myeongjo`를 넣은 문서의 본문에 쓰인다 |
| `.github/workflows/release.yml` | `v0.1` 같은 꼬리표를 올리면 GitHub이 폰트를 빌드해 릴리스에 올린다. 설명은 `.github/release.md` |
| `web/index.html` | 웹 글쓰기 도구 |

라틴 글자와 문장부호 글리프는 Noto Sans CJK와 Noto Serif CJK(SIL OFL 1.1)에서 가져왔다. UFO의 `ref.*` 글리프(크기 비교용)도 그렇다.
저작권 표시와 라이선스 전문은 `licenses/NotoCJK-OFL.txt`에 있다. 이 글리프가 들어간 폰트를 나누어 줄 때는 폰트도 같은 라이선스를 따라야 한다.

## 키보드 (리눅스 fcitx5)

fcitx5 입력기 애드온(`keyboard/fcitx5/purasugi.cpp`)이다. 두벌식 자리 그대로, 영어 키보드처럼 동작한다.

- **Shift = 대문자**, **Caps Lock = 대문자 고정**, Shift+Caps Lock = 소문자
- 조합하지 않는다. 키 하나 = 자모 하나. 쌍자음은 두 번 친다 (ㄲ = ㄱㄱ)
- `d` 키는 받침 이응 ㆁ. 두벌식에서 받침 ㅇ을 치던 자리라 강은 그대로 `r k d`
- ㅇ(y)은 보통 아래 두 글자 단축키로 친다. 따로 칠 때는 `\` 키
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
이 파일 하나가 애드온 배열표, 웹 도구 데이터, XKB 배열 파일(`keyboard/xkb/`, 다른 데스크톱용), 윈도우 자판 원본(`keyboard/windows/purasugi.klc`)을 함께 생성한다.

## 키보드 (윈도우)

`keyboard/windows/purasugi-keyboard-windows.zip`을 풀어 `setup.exe`를 실행하고, Win+Space로 **Korean (Purasugi linear)**를 고른다.
자리는 리눅스와 같고, 다른 점은 셋이다.

- **`d`는 뒤에 오는 글자를 보고 정해진다.** 두벌식 손버릇대로 「아」를 ㅇㅏ로 쳐도 ㅏ가 되게 하기 위해서다.
  뒤가 모음이면 소리 없는 첫소리 ㅇ이라 사라지고, 아니면 받침 ㆁ이 된다. ㆁ 바로 뒤에 모음을 쓰려면 `d`를 두 번 친다.

  | 치는 순서 | 나오는 글 |
  |---|---|
  | ㅇ ㅏ (아) | ㅏ |
  | ㄱ ㅏ ㅇ ㄱ ㅏ (강가) | ㄱㅏㆁㄱㅏ |
  | ㄱ ㅏ ㅇ ㅇ ㅏ ㅈ ㅣ (강아지) | ㄱㅏㆁㅏㅈㅣ |
  | Shift+ㅇ ㅏ, 또는 ㅇ Shift+ㅏ | 대문자 ㅏ |

  윈도우의 "죽은 키" 기능이라 ㆁ은 다음 글자를 칠 때 화면에 나타난다. 글이 ㆁ으로 끝나면 빈칸이나 마침표까지 쳐야 들어간다.
- ㅑ ㅕ ㅛ ㅠ ㅒ ㅖ 자리는 두 글자(ㅇㅏ)가 아니라 한 글자(ㅑ U+3151)를 낸다. 죽은 키의 결과는 한 글자여야 하기 때문이다. 폰트는 똑같이 ㅇㅏ로 보여 준다.
- Caps Lock을 켠 채 ㅑ 자리를 치면 "YA"가 아니라 "Ya"가 된다.

옛 판을 쓰고 있었다면 그것을 지우고 새 판을 깐 뒤 **로그아웃했다 들어와야** 바뀐다. 윈도우가 로그인해 있는 동안은 먼저 읽은 자판을 계속 쓴다.

윈도우에서 대문자를 쓰려면 이 자판이 필요하다. 대문자는 소문자와 다른 문자라서 윈도우의 한글 입력기로는 칠 수 없고,
메모장과 워드는 폰트의 자동 대문자 규칙(`calt`)을 한글에 쓰지 않는다 (워드에서 「문맥 대체」를 켜도 같다).

배열을 고치면 설치 파일도 다시 만들어야 한다. 윈도우에 Microsoft Keyboard Layout Creator 1.4를 깔고, 이 자판이 깔려 있으면 지운다(깔려 있으면 제작기가 창을 띄운 채 멈춘다).
로그인한 화면에서 아래를 실행하면 「문서」 폴더에 `purasugi` 폴더가 생긴다.

```bat
"C:\Program Files (x86)\Microsoft Keyboard Layout Creator 1.4\MSKLC.exe" C:\경로\purasugi.klc -build
```

그 폴더를 가져와 `python3 keyboard/package_windows.py 폴더`로 묶는다. **이 단계를 건너뛰면 `d`가 ㆁ 대신 태국 글자를 낸다**:
제작기는 번호가 U+1000 이상인 글자를 죽은 키로 만들지 못해서, 원본에는 대역 글자를 적어 두고 묶을 때 DLL에서 ㆁ으로 바꾼다.

## 웹 글쓰기 도구

`web/index.html`을 브라우저로 연다 (폰트 빌드 시 `web/`에 폰트가 복사됨). 페이지는 열 때마다 폰트를 새로 읽으므로 새로고침하면 새 빌드가 보인다.

- 풀어쓰기 배열로 바로 입력 (Shift/Caps Lock 대소문자). 켜고 끄기는 `Ctrl+.`
- **모아쓰기 → 풀어쓰기 변환**: 붙여 넣은 기존 글을 낱자모 글로 바꿈. 문장 첫 자모는 대문자, 이미 낱자모인 글자는 그대로
- 화면 키보드 (클릭으로 입력, Shift·Caps 포함)
- "다른 사람에게 보이는 모습" 미리보기
- 고딕/세리프/갈고리/손글씨/흘림체/필기체/방울 전환
- 시스템 한글 입력기는 끄고(영문 상태) 쓴다

## 언어

`grammar/`: 화자와 청자의 관계를 문장마다 표시하지 않는 한국어 실험. SVO 어순, 어미 없는 동사, 띄어 쓴 조사, 관사와 엄격한 복수.
규칙과 예문은 [grammar/README.md](grammar/README.md)에 있다.

## 라이선스

- **폰트: SIL Open Font License 1.1** (`OFL.txt`). 글자 모양을 담은 것, 곧 `font/*.ufo`와 `font/*_glyphs.py`, 그리고 이것으로 빌드한 폰트가 여기에 든다.
  빌려 온 Noto 라틴 글자의 저작권 표시는 `licenses/NotoCJK-OFL.txt`에 있다
- **코드: MIT** (`LICENSE`). 나머지 빌드·검사 스크립트, 키보드, 웹 글쓰기 도구
- `grammar/`의 글은 폰트도 코드도 아니어서 아직 정하지 않았다
