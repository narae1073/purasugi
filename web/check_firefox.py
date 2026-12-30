"""웹 글쓰기 도구를 보이지 않는 파이어폭스에서 열어 폰트가 실제로 쓰이는지 본다 (표준 라이브러리만 쓴다).

    python3 web/check_firefox.py bangul "한글 친구 안개" [화면.png]

글자 폭을 재서 커닝이 듣는지, 직접 그린 커서가 글자 경계와 맞는지 확인한다. 쓰던 파이어폭스와는 다른 임시 프로필로 돈다.
"""
import base64
import json
import socket
import subprocess
import sys
import tempfile
import time
from pathlib import Path

PORT = 28391
SCRIPT = """
const [style, text, done] = arguments; (async () => {
  const $ = (id) => document.getElementById(id), ed = $("ed"), sel = $("style");
  sel.value = style; if (sel.value !== style) throw "없는 스타일 " + style;
  sel.dispatchEvent(new Event("change"));
  const cs = getComputedStyle(ed), family = cs.fontFamily.split(",")[0];
  const faces = await document.fonts.load("30px " + family, "ㄴㄱ");
  ed.focus(); ed.readOnly = false; ed.value = text; ed.readOnly = true; ed.setSelectionRange(0, 0); $("convert").click();
  const d = document.createElement("div"); d.style.cssText = "position:absolute;visibility:hidden;white-space:pre";
  for (const p of ["fontFamily", "fontSize", "lineHeight", "fontFeatureSettings"]) d.style[p] = cs[p];   // ss01을 켜 두어 cs.font는 비어 있다
  d.textContent = ed.value; document.body.append(d);
  const r = document.createRange(), width = (n) => { r.setStart(d.firstChild, 0); r.setEnd(d.firstChild, n); return n ? r.getBoundingClientRect().width : 0; };
  const left = parseFloat(cs.paddingLeft) + parseFloat(cs.borderLeftWidth); let caret = 0;
  for (let n = 0; n < ed.value.length; n++) {
    ed.setSelectionRange(n, n); ed.dispatchEvent(new Event("select"));
    await new Promise((q) => requestAnimationFrame(() => requestAnimationFrame(q)));
    caret = Math.max(caret, Math.abs(parseFloat($("caret").style.left) - left - width(n)));
  }
  const kerned = width(ed.value.length); d.style.fontFeatureSettings = "'ss01', 'dist' 0"; const plain = width(ed.value.length); d.remove();
  return { 글꼴: family, 읽힘: faces.map((f) => f.status).join(), 폭: Math.round(kerned), "커닝 없는 폭": Math.round(plain), "커서 오차(px)": +caret.toFixed(2) };
})().then(done, (e) => done("오류 " + e));
"""


def main(style, text, shot=None):
    page = (Path(__file__).resolve().parent / "index.html").as_uri()
    with tempfile.TemporaryDirectory() as profile:
        Path(profile, "user.js").write_text(f'user_pref("marionette.port", {PORT});\nuser_pref("app.update.enabled", false);\n'
                                            'user_pref("datareporting.policy.dataSubmissionEnabled", false);\n')
        firefox = subprocess.Popen(["firefox", "--headless", "--no-remote", "--marionette", "--profile", profile],
                                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        try:
            for _ in range(100):
                try:
                    sock = socket.create_connection(("127.0.0.1", PORT), 1)
                    break
                except OSError:
                    time.sleep(0.2)
            sock.settimeout(20)
            stream, count = sock.makefile("rb"), 0

            def receive():
                size = b""
                while (c := stream.read(1)) != b":":
                    size += c
                return json.loads(stream.read(int(size)))

            def command(name, **params):
                nonlocal count
                count += 1
                message = json.dumps([0, count, name, params]).encode()
                sock.sendall(str(len(message)).encode() + b":" + message)
                _, _, error, result = receive()
                if error:
                    raise RuntimeError(error["message"])
                return result

            receive()
            command("WebDriver:NewSession", capabilities={})
            command("WebDriver:Navigate", url=page)
            print(command("WebDriver:ExecuteAsyncScript", script=SCRIPT, args=[style, text])["value"])
            if shot:
                Path(shot).write_bytes(base64.b64decode(command("WebDriver:TakeScreenshot", full=False)["value"]))
        finally:
            firefox.terminate()
            firefox.wait(10)


if __name__ == "__main__":
    main(*sys.argv[1:])
