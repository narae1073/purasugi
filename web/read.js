// 글 화면의 단추들. 고른 글꼴과 글자 크기는 이 브라우저에만 적어 둔다
const $ = (id) => document.getElementById(id);
if ($("font")) {
  const root = document.documentElement, keep = { get: (k) => { try { return localStorage[k]; } catch { return null; } },
                                                  set: (k, v) => { try { localStorage[k] = v; } catch {} } };
  const setFont = (f) => { $("font").value = f; root.style.setProperty("--face", `"${f}"`); };
  $("font").onchange = (e) => { setFont(e.target.value); keep.set("font", e.target.value); };
  if (keep.get("font") === "B") setFont("B"); else $("font").value = "M";

  const base = parseFloat(getComputedStyle(root).getPropertyValue("--size"));
  let step = Number(keep.get("step")) || 0;
  const setSize = () => { step = Math.max(-3, Math.min(6, step)); root.style.setProperty("--size", base * 1.1 ** step + "px"); keep.set("step", step); };
  $("smaller").onclick = () => { step--; setSize(); };
  $("larger").onclick = () => { step++; setSize(); };
  if (step) setSize();

  // 모아 쓴 글이 그대로 들어 있고 글꼴만 바꾸는 것이라, 원래 글을 보이는 것도 글꼴을 되돌리는 일이다
  document.querySelector("article").onclick = (e) => {
    const p = e.target.closest(".t");
    if (p && getSelection().isCollapsed) p.classList.toggle("flip");         // 글을 끌어 고르는 중이면 바꾸지 않는다
  };
  $("orig").onclick = () => {
    document.querySelectorAll(".flip").forEach((p) => p.classList.remove("flip"));
    $("orig").classList.toggle("on", document.body.classList.toggle("orig"));
  };

  const NOTE = { "ㅇ": "y 소리", "ㆁ": "받침 ㅇ" };
  for (const c of "ㅏㅓㅗㅜㅡㅣㅐㅔㄱㄴㄷㄹㅁㅂㅅㅈㅊㅋㅌㅍㅎㆁㅇ") {
    const d = document.createElement("div"), s = document.createElement("small");
    s.textContent = NOTE[c] || c; d.append(c, s); $("letters").append(d);
  }
  if (innerWidth >= 1500) $("table").classList.add("open");                  // 본문을 가리지 않을 만큼 넓을 때만 펴 둔다
  $("tabletoggle").onclick = () => $("table").classList.toggle("open");
}
