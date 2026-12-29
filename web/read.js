// 글 화면의 단추들. 고른 글꼴과 글자 크기는 이 브라우저에만 적어 둔다
const $ = (id) => document.getElementById(id);
if ($("font")) {
  const root = document.documentElement, keep = { get: (k) => { try { return localStorage[k]; } catch { return null; } },
                                                  set: (k, v) => { try { localStorage[k] = v; } catch {} } };
  const setFont = (f) => { $("font").value = f; root.style.setProperty("--face", `"${f}", "Plain", serif`); };
  $("font").onchange = (e) => { setFont(e.target.value); keep.set("font", e.target.value); };
  if (keep.get("font") === "B") setFont("B"); else $("font").value = "M";

  const base = parseFloat(getComputedStyle(root).getPropertyValue("--size"));
  let step = Number(keep.get("step")) || 0;
  const setSize = () => { step = Math.max(-3, Math.min(6, step)); root.style.setProperty("--size", base * 1.1 ** step + "px"); keep.set("step", step); };
  $("smaller").onclick = () => { step--; setSize(); };
  $("larger").onclick = () => { step++; setSize(); };
  if (step) setSize();

  // 원래 글을 보이는 것은 글꼴을 되돌리는 일이다 (낱자모가 섞인 문단은 read.css가 모아 쓴 글로 바꿔 보인다)
  document.querySelector("article").onclick = (e) => {
    const p = e.target.closest(".t");
    if (p && getSelection().isCollapsed) p.classList.toggle("flip");         // 글을 끌어 고르는 중이면 바꾸지 않는다
  };
  $("orig").onclick = () => {
    document.querySelectorAll(".flip").forEach((p) => p.classList.remove("flip"));
    $("orig").classList.toggle("on", document.body.classList.toggle("orig"));
  };

  const NOTE = { "ㅇ": "y", "ㆁ": "받침ㅇ" };
  for (const c of "ㅏㅓㅗㅜㅡㅣㅐㅔㄱㄴㄷㄹㅁㅂㅅㅈㅊㅋㅌㅍㅎㆁㅇ") {
    const d = document.createElement("div"), big = document.createElement("span"), small = document.createElement("small");
    big.dataset.j = c; small.textContent = NOTE[c] || c; d.append(big, small); $("letters").append(d);
  }

  const setCase = (upper) => {
    for (const b of $("letters").querySelectorAll("span")) b.textContent = upper ? PURASUGI.upper[b.dataset.j] : b.dataset.j;
    $("tablecase").classList.toggle("on", upper); $("tablecase").setAttribute("aria-pressed", upper);
  };
  $("tablecase").onclick = () => { const upper = !$("tablecase").classList.contains("on"); setCase(upper); keep.set("case", upper ? "upper" : "lower"); };
  setCase(keep.get("case") === "upper");

  // 글자표: 넓은 화면이면 펴 두고, 숨기거나 편 것과 크기는 기억한다
  const table = $("table");
  const show = (on) => { document.body.classList.toggle("tableopen", on); if (on) fit(); };
  $("tableshow").onclick = () => { show(true); keep.set("table", "open"); };
  $("tablehide").onclick = () => { show(false); keep.set("table", "hidden"); };

  // 오른쪽 아래에 붙어 있으므로 왼쪽 위 모서리를 끈다. 화면 밖으로 나가지 않는 크기까지만
  let unit = Number(keep.get("unit")) || 10;
  function fit(want = unit) {
    const max = Math.min((innerWidth - 32) / 29.8, (innerHeight - 96) / 15);
    unit = Math.max(7, Math.min(want, max, 40));
    table.style.setProperty("--table", unit + "px");
  }
  const grip = $("tablesize");
  grip.onpointerdown = (e) => {
    const box = table.getBoundingClientRect(), from = unit, dx = e.clientX, dy = e.clientY;
    grip.setPointerCapture(e.pointerId);
    grip.onpointermove = (m) => fit(from * Math.max((box.width + dx - m.clientX) / box.width, (box.height + dy - m.clientY) / box.height));
    grip.onpointerup = grip.onpointercancel = () => { grip.onpointermove = null; keep.set("unit", unit); };
  };
  grip.onkeydown = (e) => {
    const step = { ArrowUp: 1, ArrowRight: 1, ArrowDown: -1, ArrowLeft: -1 }[e.key];
    if (step) { e.preventDefault(); fit(unit + step); keep.set("unit", unit); }
  };
  addEventListener("resize", () => fit());
  show(keep.get("table") ? keep.get("table") === "open" : innerWidth >= 1500);        // 본문을 가리지 않을 만큼 넓을 때만
}
