"""방울과 방울 명조의 글자 사이를 마우스로 고치는 화면.

    .venv/bin/python font/spacing_tool.py        # 브라우저가 열린다. 끝낼 때는 터미널에서 Ctrl+C

글자를 좌우로 끌면 그 쌍의 간격이 바뀐다. 저장하면 bangul_glyphs.py / myeongjo_glyphs.py의 PAIR_NUDGE를 고쳐 쓰고
폰트를 다시 만든다. 커밋하거나 올리지는 않는다. 화면은 spacing_tool.html이고, 이 컴퓨터에서만 열린다.
"""
import ast
import json
import re
import secrets
import subprocess
import sys
import threading
import webbrowser
from functools import cache
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

from fontTools.pens.svgPathPen import SVGPathPen

import bangul_glyphs
import jamo as J
import myeongjo_glyphs
import spacing

HERE = Path(__file__).resolve().parent
STYLES = {"myeongjo": myeongjo_glyphs, "bangul": bangul_glyphs}
PORT, TOKEN, BUILDING = 8127, secrets.token_urlsafe(16), threading.Lock()
BLOCK = re.compile(r"^PAIR_NUDGE = (\{.*?\})$", re.M | re.S)


def source(style):
    return HERE / f"{style}_glyphs.py"


def read_pairs(style):
    """파일에 적힌 값. 편집기로 고쳤을 수도 있으므로 늘 새로 읽는다"""
    return ast.literal_eval(BLOCK.search(source(style).read_text(encoding="utf-8"))[1])


def write_pairs(style, pairs):
    lines, line = [], "PAIR_NUDGE = {"
    for (l, r), v in pairs.items():
        item = f'("{l}", "{r}"): {v}, '
        if len(line) + len(item) > 124:
            lines.append(line.rstrip())
            line = " " * 14
        line += item
    lines.append(line.rstrip(", ") + "}")
    text = source(style).read_text(encoding="utf-8")
    source(style).write_text(BLOCK.sub(lambda _: "\n".join(lines), text, count=1), encoding="utf-8")


@cache
def shapes(style):
    """글자 모양과, 쌍마다 더한 값(PAIR_NUDGE)을 빼고 계산한 간격"""
    G = STYLES[style]
    s = G._spaced
    profiles, side, kern = spacing.Spaced(s.jamos, s.outline, s.half, s.body, s.nudge, {}).solved
    name = lambda g: g[0] + ("^" if g[1] else "")
    glyphs = {}
    for g in side:
        pen = SVGPathPen(None)
        width = G.draw(*g, pen)
        glyphs[name(g)] = {"d": pen.getCommands(), "w": width, "l": side[g][0], "r": side[g][1]}
    pairs = {}
    for l in side:
        for r in side:
            if not r[1] or l[1]:                    # 소문자 다음 대문자는 다루지 않는다
                near = round(spacing.clearance(profiles[l], profiles[r]) - side[l][1] - side[r][0])
                pairs[name(l) + name(r)] = [kern.get((l, r), 0), near]
    return {"glyphs": glyphs, "pairs": pairs, "ratio": s.body[True] / s.body[False]}


def letters(text):
    """글을 풀어 [글자, …]로. 대문자는 뒤에 ^가 붙고, 문장의 첫 글자는 대문자가 된다. 모르는 글자는 뺀다"""
    out, start = [], True
    for c in text:
        cp = ord(c)
        if c in " \n":
            out.append(c)
            start = start or c == "\n"
        elif c in ".?!":
            start = True
        elif cp in J.UPPERCASE:
            out, start = out + [J.UPPERCASE[cp] + "^"], False
        elif cp in J.COMPAT_JAMO:
            out, start = out + J.decompose(cp), False
        elif cp in J.SYLLABLES:
            first, *rest = J.decompose(cp)
            out, start = out + [first + "^" * start, *rest], False
    return out


def save(style, changed):
    known = {j for j, _ in J.BASE}
    if any(len(k) != 2 or not set(k) <= known or type(v) is not int or abs(v) > 400 for k, v in changed.items()):
        raise ValueError("이상한 값")
    pairs = read_pairs(style)
    for k, v in changed.items():
        pairs[k[0], k[1]] = v
    write_pairs(style, {k: v for k, v in pairs.items() if v})
    for job in ("build.py", "--style", style), ("check.py", style):
        run = subprocess.run([sys.executable, HERE / job[0], *job[1:]], capture_output=True, text=True)
        if run.returncode:
            raise RuntimeError((run.stdout + run.stderr)[-600:])
    return run.stdout.strip()


class Handler(BaseHTTPRequestHandler):
    def reply(self, body, kind="application/json", status=200):
        body = body.encode() if isinstance(body, str) else json.dumps(body, ensure_ascii=False).encode()
        self.send_response(status)
        self.send_header("Content-Type", kind + "; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def allowed(self):
        """다른 웹사이트가 이 서버로 요청을 보내지 못하게 한다"""
        return self.headers.get("Host") in (f"localhost:{PORT}", f"127.0.0.1:{PORT}")

    def do_GET(self):
        url = urlsplit(self.path)
        q = {k: v[0] for k, v in parse_qs(url.query).items()}
        if not self.allowed():
            self.reply("안 됨", "text/plain", 403)
        elif url.path == "/":
            self.reply((HERE / "spacing_tool.html").read_text(encoding="utf-8").replace("@TOKEN@", TOKEN), "text/html")
        elif url.path == "/font" and q.get("style") in STYLES:
            self.reply(shapes(q["style"]) | {"nudge": {l + r: v for (l, r), v in read_pairs(q["style"]).items()}})
        elif url.path == "/letters":
            self.reply(letters(q.get("text", "")))
        else:
            self.reply("없음", "text/plain", 404)

    def do_POST(self):
        if not self.allowed() or self.headers.get("X-Token") != TOKEN or self.path != "/save":
            return self.reply({"error": "안 됨"}, status=403)
        try:
            want = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            if want["style"] not in STYLES:
                raise ValueError("모르는 글꼴")
            with BUILDING:
                self.reply({"ok": save(want["style"], want["pairs"])})
        except Exception as e:
            self.reply({"error": str(e)}, status=500)

    def log_message(self, *_):
        pass


if __name__ == "__main__":
    try:
        server = ThreadingHTTPServer(("127.0.0.1", PORT), Handler)
    except OSError:
        sys.exit(f"이미 켜져 있는 것 같다. http://localhost:{PORT} 를 열어 볼 것")
    print(f"http://localhost:{PORT}  (끝내려면 Ctrl+C)", flush=True)
    if "--no-browser" not in sys.argv:
        webbrowser.open(f"http://localhost:{PORT}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print()
