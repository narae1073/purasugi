# 풀어쓰기

한글 풀어쓰기 폰트를 만들어보는 중입니다.

한글의 자음 글자는 서로 모양 구분이 뚜렷하게 되는데, 모음 글자는 디자인이 너무 단순해서 손으로 풀어쓰기로 흘려 쓰면 눈으로 보기에 다른 글자들과 헷갈립니다(ㅏ가 ㄴ을 닮고 ㅓ가 ㄱ을 닮게 되는 등). 그래서 모음의 디자인을 조금 더 복잡하게 해보자고 만든 것이 방울 폰트입니다. 방울 폰트 모음들의 디자인은 제가 직접 했습니다. 그리고 제일 고민을 많이 한 폰트입니다. 그런 이유들로 해서 메인 폰트로 삼았습니다.

방울 폰트의 이름은 옛이응(ㆁ)의 모양에서 따왔습니다. 

[grammar/](grammar/README.md)는 사이드 프로젝트입니다. 한국어를 SVO 언어로 다시 써보는 실험인데, 아직 이건 그냥 재미 단계이고 완벽하지 않습니다.

**폰트 내려받기: [릴리스](https://github.com/narae1073/purasugi/releases/latest).** 처음이면 방울(`PurasugiBangulProto.otf`)부터 써 보세요.

**설치하지 않고 써 보기: [narae1073.github.io/purasugi](https://narae1073.github.io/purasugi/)**

![방울 읽는 법](images/bangul-guide.png)

## 폰트

「동틀 녘 나무에 햇빛 포개짐」을 쓴 모습입니다. 기본 글자 23개가 모두 들어 있습니다. 평소처럼 쓴 한글에 폰트만 바꾸면 이렇게 보입니다.

**방울** — 모음을 새로 디자인하고 자음을 둥글렸습니다.

![방울](images/preview-bangul.png)

**방울 명조** — 방울에 명조의 붓놀림을 입혔습니다.

![방울 명조](images/preview-myeongjo.png)

**고딕** — 굵기가 고른 곧은 획입니다.

![고딕](images/preview-sans.png)

**세리프** — 라틴 글자처럼 획 끝에 받침이 있습니다.

![세리프](images/preview-serif.png)

**갈고리** — 모음 기둥을 왼쪽으로 감아 ㄱ, ㄴ과 구별합니다.

![갈고리](images/preview-hook.png)

**손글씨** — 갈고리를 펜으로 쓴 모양입니다.

![손글씨](images/preview-hand.png)

## 적는 법

글자는 자음 15개와 모음 8개(ㅏ ㅓ ㅗ ㅜ ㅡ ㅣ ㅐ ㅔ)이고, 저마다 대문자와 소문자가 있습니다.

| 모아쓰기 | 풀어쓰기 | 보기 |
|---|---|---|
| 소리 없는 첫소리 ㅇ | 쓰지 않음 | 아 → ㅏ |
| 받침 ㅇ | ㆁ | 강 → ㄱㅏㆁ |
| ㅑ ㅕ ㅛ ㅠ ㅒ ㅖ | ㅇ(y 소리) + 모음 | 야 → ㅇㅏ |
| 쌍자음, 겹받침, 이중모음 | 낱낱이 풂 | 까 → ㄱㄱㅏ, 와 → ㅗㅏ |

마침표, 물음표, 느낌표 다음에 오는 문장의 첫 글자는 폰트가 대문자로 바꿔 줍니다. 다만 워드와 메모장처럼 이 기능을 한글에 쓰지 않는 프로그램에서는 바뀌지 않습니다. 글의 맨 첫 글자까지 대문자로 하려면 폰트 기능 `ss01`을 켭니다. 웹에서는 `p::first-letter { font-feature-settings: "ss01"; }`라고 쓰면 됩니다.

유니코드에는 한글 대문자가 없습니다. 그래서 거의 쓰이지 않는 반각 자모를 대문자 자리로 빌려 씁니다. 소문자 ㅂ은 U+3142이고, 대문자 ㅂ은 반각 자모 `ﾲ`(U+FFB2)입니다. ㆁ은 반각 자모가 없어서 첫가끝 자모 U+114C를 씁니다. 직접 친 대문자는 이렇게 소문자와 다른 문자이므로, 다른 폰트로 보면 대문자가 아니라 반각 자모로 보입니다. 폰트가 바꿔 준 문장 첫 글자는 모양만 대문자이고 문자는 그대로입니다.

## 자판

모아쓰지 않고 낱자모와 대문자를 직접 치고 싶을 때만 필요합니다. 두벌식 자리에서 누른 키가 그대로 한 글자로 찍힙니다.

![풀어쓰기 자판](images/keyboard.png)

- Shift와 Caps Lock은 대문자입니다. 쌍자음은 두 번 칩니다.
- ㅑ ㅕ ㅛ ㅠ ㅒ ㅖ는 ㅇ과 모음으로 나누어 칩니다. 여 = `i` `j` (ㅇㅓ)

**윈도우**: [릴리스](https://github.com/narae1073/purasugi/releases/latest)의 `purasugi-keyboard-windows.zip`을 풀어 `setup.exe`를 실행하고, 로그아웃했다 들어와 Win+Space로 **Korean (Purasugi linear)**를 고릅니다. 오른쪽 Alt가 한/영 키이고, 영어일 때는 Caps Lock이 듣지 않습니다.

**리눅스(fcitx5)**: 빌드 환경을 갖춘 뒤(아래) `keyboard/install.sh`를 실행하고, 입력기 설정에서 **Purasugi (풀어쓰기)**를 더합니다.

**웹**: [풀어쓰기 써보기](https://narae1073.github.io/purasugi/)에서 설치하지 않고 바로 쳐 볼 수 있습니다. 평소 쓰던 자판으로 쳐도 풀어서 보여 줍니다. 풀어쓴 글을 읽어 보는 [읽기](https://narae1073.github.io/purasugi/read/)와 [개발 노트](https://narae1073.github.io/purasugi/note/)도 있습니다.

## 직접 빌드하기

Python과 [Noto CJK](https://github.com/notofonts/noto-cjk) 폰트(`/usr/share/fonts/noto-cjk`)가 필요합니다.

```sh
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python font/build.py                   # build/에 모든 폰트. 하나만: --style bangul
.venv/bin/python font/spacing_tool.py            # 방울과 방울 명조의 글자 사이를 마우스로 고치는 화면
.venv/bin/python font/check.py                   # 검사
.venv/bin/python font/preview.py out.png "안녕하세요" --font bangul
```

| 고치고 싶은 것 | 파일 |
|---|---|
| 적는 법 | `font/jamo.py` |
| 글자 모양 | `font/*_glyphs.py`, `font/*.ufo` (UFO에 그린 글자가 먼저 쓰입니다) |
| 글자 사이 간격 | `font/spacing.py` |
| 사이트에서 읽을 글 | `web/texts/` (글 하나에 파일 하나. 쓰는 법은 `web/site.py` 맨 위) |
| 자판 배열 | `keyboard/layout.py` (윈도우용은 `keyboard/windows/build.ps1`로 다시 컴파일) |

자세한 설명은 파일마다 맨 위에 있습니다.

## 라이선스

- **폰트**(`font/*.ufo`, `font/*_glyphs.py`, 빌드한 폰트): [SIL Open Font License 1.1](OFL.txt). 라틴 글자와 문장부호는 Noto Sans CJK와 Noto Serif CJK에서 가져왔습니다([저작권 표시](licenses/NotoCJK-OFL.txt)).
- **코드**: [MIT](LICENSE)
- `grammar/`의 글은 아직 정하지 않았습니다.
