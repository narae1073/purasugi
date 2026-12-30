"""공개할 사이트를 한 폴더에 만든다. 폰트를 빌드한 뒤 실행한다 (woff2_compress 필요).

    python3 web/site.py 폴더
    python3 -m http.server -d 폴더        # 브라우저에서 localhost:8000 으로 보기

GitHub에 올리면 .github/workflows/pages.yml이 이것으로 https://narae1073.github.io/purasugi/ 를 만든다.

읽을 글은 web/texts/ 에 파일 하나씩 넣는다. 목록, 글자 수, 다음 글 링크는 저절로 만들어진다.
  파일 이름   01-진달래꽃.md      앞의 숫자가 목록 순서, 나머지가 주소(read/진달래꽃/)가 된다
  내용        제목: 진달래꽃        (없으면 파일 이름이 제목이 된다. 붙임표는 빈칸으로)
              지은이: 김소월        (없어도 된다)
              출처: https://…     (없어도 된다)

              첫 문단. 문단은 빈 줄로 나눈다.
              문단 안에서 줄을 바꾸면 그대로 바뀐다 (시).

              * * *               ← 장면이 바뀌는 자리
              대문자를 쓰고 싶으면 그 낱말만 낱자모로 쓴다 (ﾵㅜ원). 「원래 글」에서는 다시 모아 보인다.

개발 노트는 web/note.md 한 파일이다. # 제목, ## 작은 제목, 문단(빈 줄로 나눔)에 그림 세 가지를 쓴다.
  == 고딕 동틀 녘               그 폰트로 쓴 한 줄
  :: 방울 ㅏ ㅓ^ 이_를          글자마다 크게, 밑에 보통 글자. ^는 대문자, _는 빈칸
  !! keyboard.png 설명          images/ 의 그림
문단 안에서 {ㅓㅣ}처럼 묶으면 그 글자만 방울로 보이고, [글](https://…)은 링크가 된다.
"""
import html
import re
import shutil
import subprocess
import sys
from pathlib import Path
from urllib.parse import quote

WEB = Path(__file__).resolve().parent
ROOT = WEB.parent
sys.path.insert(0, str(ROOT / "font"))
import jamo as J  # noqa: E402

FONTS = ["", "Serif", "Hook", "Hand", "Bangul", "BangulMyeongjo"]
e = html.escape
LINKS = re.search(r"<!-- links -->(.*?)<!-- /links -->", (WEB / "index.html").read_text(encoding="utf-8"))[1]      # 내려받기와 GitHub. 모든 화면이 같다


OPEN, CLOSE = "\"'(\\[‘“「『", "\"')\\]’”」』"
SENTENCE = re.compile(rf"(?:^|(?<=[.?!。]\s)|(?<=[.?!。][{CLOSE}]\s))[{OPEN}]?[가-힣]\S*", re.M)


def caps(text):
    """HTML로 바꾸면서, 문장을 시작하는 낱말을 싸서 첫 글자가 대문자로 보이게 한다 (read.css의 .c)"""
    out, end = [], 0
    for m in SENTENCE.finditer(text):
        out += [e(text[end:m.start()]), f'<span class="c">{e(m[0])}</span>']
        end = m.end()
    return "".join(out) + e(text[end:])


class Text:
    def __init__(self, path):
        self.slug = re.sub(r"^\d+-", "", path.stem)
        body = path.read_text(encoding="utf-8-sig").replace("\r\n", "\n").strip()
        info, head = {}, re.match(r"(?:(?:제목|지은이|출처):.*(?:\n|$))+", body)
        if head:
            info = {k: v.strip() for k, v in (line.split(":", 1) for line in head[0].strip().split("\n"))}
            body = body[head.end():]
        if not re.search("[가-힣]", J.compose(body)):
            raise SystemExit(f"{path}: 글이 비어 있다")
        self.title = info.get("제목") or self.slug.replace("-", " ")
        self.plain = J.compose(self.title)                    # 낱자모로 쓴 제목을 보통 글씨로 보일 때
        self.author, self.source = info.get("지은이", ""), info.get("출처", "")
        self.paragraphs = [p.strip() for p in re.split(r"\n\s*\n", body) if p.strip()]
        self.url = quote(self.slug) + "/"

    def length(self):
        n = len(re.sub(r"\s", "", J.compose("\n".join(self.paragraphs))))
        return f"{n:,}자" if n < 1000 else f"{round(n, -2):,}자"

    def first_line(self):
        return next(p for p in self.paragraphs if re.search("[가-힣]", J.compose(p))).split("\n")[0][:80]

    def body(self):
        """모아 쓴 문단은 그대로 넣고 글꼴로 풀어 보인다. 낱자모가 섞인 문단은 보통 글씨로 보일 글을 따로 넣는다"""
        lines, out = (lambda p, html=caps: html(p).replace("\n", "<br>")), []
        for p in self.paragraphs:
            if re.fullmatch(r"[*＊\s]+", p):
                out.append('<p class="break">＊</p>')
            elif (plain := J.compose(p)) == p:
                out.append(f'<p class="t">{lines(p)}</p>')
            else:
                out.append(f'<p class="t"><span class="letters">{lines(p)}</span><span class="plain">{lines(plain, e)}</span></p>')
        return "\n".join(out)


FACES = {"고딕": "S", "세리프": "R", "갈고리": "K", "손글씨": "H", "방울": "B", "방울명조": "M"}     # read.css의 글꼴 이름


def letters_of(text):
    """낱자모로 풀어 넣는다. 모아 쓴 글이면 폰트가 첫 글자를 대문자로 바꾼다"""
    return "".join("".join(J.decompose(ord(c))) if ord(c) in J.SYLLABLES else c for c in text)


def figure(lines):
    """개발 노트의 그림 줄들 (== 와 ::). 이어진 줄은 한 상자에 담는다"""
    out = []
    for line in lines:
        kind, face, rest = line.split(maxsplit=2)
        style = f'style="font-family:{FACES[face]}"'
        if kind == "==":
            out.append(f'<div class="line"><small>{face}</small><span {style}>{e(rest)}</span></div>')
            continue
        items = []
        for token in rest.split():
            plain = token.rstrip("^").replace("_", " ")
            letters = letters_of(plain)
            if token.endswith("^"):
                letters = "".join(J.UPPER_OF[c] for c in letters)
            items.append(f'<span class="item"><span {style}>{e(letters)}</span><small>{e(plain)}</small></span>')
        out.append(f'<div class="glyphs"><small>{face}</small>{"".join(items)}</div>')
    return '<div class="figure">' + "".join(out) + "</div>"


def note_page(source):
    blocks = [b.strip() for b in re.split(r"\n\s*\n", source.replace("\r\n", "\n")) if b.strip()]
    title, out, images = "개발 노트", [], []
    for b in blocks:
        if b.startswith("## "):
            out.append(f"<h2>{e(b[3:])}</h2>")
        elif b.startswith("# "):
            title = b[2:]
            out.append(f"<h1>{e(title)}</h1>")
        elif b.startswith(("== ", ":: ")):
            out.append(figure(b.split("\n")))
        elif b.startswith("!! "):
            name, alt = b[3:].split(maxsplit=1)
            images.append(name)
            out.append(f'<img src="../{name}" alt="{e(alt)}">')
        else:
            text = re.sub(r"\{([^}]+)\}", lambda m: f'<span class="b">{letters_of(m[1])}</span>', e(b).replace("\n", "<br>"))
            text = re.sub(r"\[([^\]]+)\]\((https?://[^)\s]+)\)", r'<a href="\2">\1</a>', text)
            out.append(f"<p>{text}</p>")
    return page(f"{title} — 풀어쓰기", "풀어쓰기 폰트 방울을 만들며 적은 글", "../", '<article class="note">\n' + "\n".join(out) + "\n</article>", on="note"), images


def tabs(up, on):
    """읽을 글이나 노트가 없으면 그 탭도 없다"""
    items = [("write", up or "./", "써보기", True), ("read", f"{up}read/", "읽기", any((WEB / "texts").glob("*.md"))),
             ("note", f"{up}note/", "개발 노트", (WEB / "note.md").exists())]
    return "".join(f'<a href="{url}"{" class=" + chr(34) + "on" + chr(34) if name == on else ""}>{label}</a>' for name, url, label, there in items if there)


def page(title, description, up, main, tools="", on="read"):
    """up = 사이트 첫 화면까지의 상대 주소"""
    return f"""<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(description)}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(description)}">
<link rel="preload" href="{up}PurasugiBangulMyeongjoProto.woff2" as="font" type="font/woff2" crossorigin>
<link rel="icon" href="{up}icon.svg">
<link rel="stylesheet" href="{up}read.css">
</head>
<body>
<header><div class="in"><nav>{tabs(up, on)}</nav>{tools}{LINKS}</div></header>
<main>
{main}
</main>
<script src="{up}purasugi-data.js"></script>
<script src="{up}read.js"></script>
</body>
</html>
"""


TOOLS = """<div class="tools"><select id="font" title="글꼴"><option value="M">방울 명조</option><option value="B">방울</option></select>
<button id="smaller" title="글자 작게">가−</button><button id="larger" title="글자 크게">가+</button><button id="orig">원래 글</button></div>"""


def text_page(text, following):
    source = f'<a href="{e(text.source)}">출처</a>' if text.source.startswith("http") else e(text.source)
    onward = (f'<a class="next" href="../{following.url}"><small>다음 글</small><span class="h">{caps(following.title)}</span>'
              f'<small>{e(following.plain)}</small></a>' if following else "")
    return page(f"{text.plain} — 풀어쓰기로 읽기", f"{text.author} {text.plain}. {J.compose(text.first_line())}".strip(), "../../", f"""<article>
<h1>{caps(text.title)}</h1>
<p class="by">{" · ".join(x for x in (e(text.plain), e(text.author), text.length()) if x)}</p>
<p class="hint">문단을 누르면 원래 글이 보입니다.</p>
{text.body()}
</article>
<footer>{onward}<p><a href="../">목록으로</a>{" · " + source if source else ""}</p></footer>
<button id="tableshow">글자표</button>
<aside id="table" aria-label="글자표"><div class="bar"><button id="tablesize" title="끌어서 크기 바꾸기" aria-label="글자표 크기 (위아래 화살표로도 바꿈)"><svg viewBox="0 0 12 12"><path d="M1.5 5V1.5H5M1.5 1.5l9 9M10.5 7v3.5H7"/></svg></button>
<span>글자표</span><button id="tablecase" title="대문자와 소문자 바꾸기" aria-pressed="false">대문자</button><button id="tablehide" title="숨기기" aria-label="글자표 숨기기">−</button></div><div id="letters"></div></aside>""", TOOLS)


def list_page(texts):
    rows = "\n".join(f"""<a class="row" href="{t.url}"><span class="h">{caps(t.title)}</span><span class="o">{e(t.plain)}</span>
<span class="l">{caps(t.first_line())}</span><span class="m">{" · ".join(x for x in (e(t.author), t.length()) if x)}</span></a>"""
                     for t in texts)
    return page("풀어쓰기로 읽기", "한글을 낱자모로 풀어 한 줄로 쓴 글을 읽어 보는 곳", "../",
                f'<p class="lead">풀어쓰기로 읽는 글입니다. 막히면 문단을 눌러 원래 글을 볼 수 있습니다.</p>\n{rows}')


def main(out):
    out.mkdir(parents=True, exist_ok=True)
    texts = [Text(p) for p in sorted((WEB / "texts").glob("*.md"))]
    index = (WEB / "index.html").read_text().replace("../images/", "")
    index = re.sub(r"<!-- tabs -->.*?<!-- /tabs -->", lambda _: tabs("", "write"), index, flags=re.S)
    (out / "index.html").write_text(index)
    for f in (WEB / "purasugi-data.js", WEB / "read.css", WEB / "read.js", WEB / "icon.svg", ROOT / "images" / "bangul-guide.png",
              ROOT / "OFL.txt", ROOT / "licenses" / "NotoCJK-OFL.txt"):
        shutil.copy(f, out)
    if texts:
        (out / "read").mkdir(exist_ok=True)
        (out / "read" / "index.html").write_text(list_page(texts))
    for text, following in zip(texts, [*texts[1:], None]):
        (out / "read" / text.slug).mkdir(exist_ok=True)
        (out / "read" / text.slug / "index.html").write_text(text_page(text, following))
    if (WEB / "note.md").exists():
        body, images = note_page((WEB / "note.md").read_text(encoding="utf-8-sig"))
        (out / "note").mkdir(exist_ok=True)
        (out / "note" / "index.html").write_text(body)
        for name in images:
            shutil.copy(ROOT / "images" / name, out)
    jobs = []
    for n in FONTS:
        otf = Path(shutil.copy(ROOT / "build" / f"Purasugi{n}Proto.otf", out))
        jobs.append((otf, subprocess.Popen(["woff2_compress", otf], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)))
    for otf, job in jobs:
        if job.wait():
            raise SystemExit(f"woff2로 바꾸지 못함: {otf.name}")
        otf.unlink()
    print(f"wrote {out} (글 {len(texts)}편)")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
