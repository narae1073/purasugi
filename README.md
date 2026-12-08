# purasugi — 한글 풀어쓰기 실험

문자(풀어쓰기 폰트)와 언어(어미 생략, 어순 자유) 두 갈래의 실험.

## 폰트

일반 한글 텍스트(`가나다`)를 그대로 두고, 화면에서만 `ㄱㅏㄴㅏㄷㅏ`로 풀어 보여준다.
텍스트 자체는 바뀌지 않으므로 복사, 검색, 맞춤법 검사가 그대로 동작한다.

### 정서법 (현재)

| 항목 | 결정 |
|---|---|
| 쌍자음 ㄲㄸㅃㅆㅉ | 풂 (ㄱㄱ …) |
| 겹받침 ㄳㄺ… | 풂 (ㄱㅅ …) |
| 이중모음 ㅘㅙㅚㅝㅞㅟㅢ | 풂 (ㅗㅏ …) |
| ㅐ ㅒ ㅔ ㅖ | 독립 글자 |
| 받침 | 초성과 같은 글리프 |
| 초성 ㅇ | 쓰는 사람 자유 (아래 참고) |

결과적으로 **자음 14 + 모음 14 = 28자**, 각각 대문자와 소문자가 있다.
규칙은 `font/jamo.py`의 `ATOMS` 한 곳에만 있다.

### 대문자 / 소문자

| 방법 | 동작 |
|---|---|
| 자동 (`calt`) | 텍스트 맨 앞, `. ? !` + 공백 다음(따옴표·괄호 포함)의 첫 자모가 대문자 |
| 대문자 표지 `U+FE00` | 음절 뒤에 붙이면 그 음절의 첫 자모가 대문자. 예: `서◌울` → **ㅅ**ㅓㅇㅜㄹ |
| 소문자 고정 `U+FE01` | 음절 뒤에 붙이면 자동 대문자가 되지 않음 |

표지는 보이지 않는 문자(이체자 선택자)라서 다른 폰트로 보면 그냥 사라진다.

### 초성 ㅇ

- 음절로 쓰면(`아`) ㅇㅏ로 풀린다. 이 상태에서는 원래 음절로 100% 복원할 수 있다.
- 낱자모로 쓰면(`ㅏ`) 쓴 그대로 보인다. 즉 글자마다 ㅇ을 넣을지 쓰는 사람이 정한다.
- 문서 전체에서 첫소리 ㅇ을 생략하려면 `ss02` 기능을 켠다.

### 글리프 그리기

```sh
./draw.sh     # Fontra 편집기가 브라우저로 열림 → Purasugi.ufo 선택. 끝낼 때는 터미널에서 Ctrl+C
./apply.sh    # 그린 글리프로 다시 빌드하고 시스템에 반영 (열린 앱은 재시작)
```

- `font/Purasugi.ufo`가 원본이다. 처음에는 임시 도형이 들어 있으니 그 위에 덮어 그리면 된다.
- 글리프 이름: `hj_g` = ㄱ 소문자, `hj_g.uc` = ㄱ 대문자 (로마자 대응표는 `font/jamo.py`)
- 기준선: 소문자 높이 500, 대문자 높이 700 (안내선으로 표시)
- 회색 `ref.*` 글리프는 크기 비교용 라틴 글자이며 빌드에 쓰이지 않는다.
- 소문자 글리프에는 ㄱㅏ… 코드를 붙여 두었다. 편집기 미리보기 창에서 `ㄱㅏㄴㅏ`를 쳐서 바로 볼 수 있다.
  대문자는 `/hj_g.uc`처럼 글리프 이름으로 입력한다.
- 글리프를 비워 두면 그 글자는 임시 도형으로 빌드된다.
- 템플릿을 다시 만들려면 `font/Purasugi.ufo`를 지우고 `.venv/bin/python font/make_template.py`를 실행한다.
- Fontra는 `.tools/fontra`에 소스로 설치되어 있다.

### 빌드 · 미리보기

```sh
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python font/build.py                     # → build/PurasugiProto.otf
.venv/bin/python font/preview.py out.png "서{C}울에 갔다. 가{l}나다."
.venv/bin/python font/preview.py out.png --features ss02 "아이 우유"
```

`{C}` = 대문자 표지, `{l}` = 소문자 고정 표지.

### 시스템 전체 적용 (리눅스)

```sh
mkdir -p ~/.local/share/fonts ~/.config/fontconfig/conf.d
cp build/PurasugiProto.otf ~/.local/share/fonts/
cp font/fontconfig/99-purasugi.conf ~/.config/fontconfig/conf.d/
fc-cache -f
fc-match ':lang=ko'        # → "Purasugi Proto" 이면 성공
```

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
| `font/placeholder_glyphs.py` | 임시 기하학 글리프 (UFO에 없는 글자의 대체용) |
| `font/build.py` | 폰트와 OpenType 규칙(GSUB) 생성 |
| `font/preview.py` | HarfBuzz 조판 + PNG 렌더 |
| `font/fontconfig/99-purasugi.conf` | 시스템 적용 설정 |

라틴 글자와 문장부호 글리프는 Noto Sans CJK(SIL OFL 1.1)에서 가져왔다.

## 언어 (예정)

`grammar/`: 종결어미 생략, 이형태 통합, SVO/SOV 자유 어순 실험.
