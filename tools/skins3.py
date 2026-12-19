"""Version 3 of the page heroes: each first screen is a small interactive tool
built on the page's own data (DATA / D, declared by the page's main script).
Reuses the themes, nav and helpers from skins.py and swaps the hero and its
script. Usage: python tools/skins3.py <folder holding the four repos>
"""
import pathlib, sys
import skins as K

# --------------------------------------------------------------------------------------
# 1. Bangalore: open-your-kitchen game
# --------------------------------------------------------------------------------------
K.BLR["css"] += """
  .bg-in { max-width: 1240px; margin: 0 auto; display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 1.08fr); gap: 34px; align-items: start; }
  .game { background: #fbf4e6; border: 2.5px solid #2b1d14; border-radius: 22px 6px 22px 6px; padding: 24px; box-shadow: 7px 8px 0 #2b1d14; position: relative; }
  .game h1 { font: 400 clamp(34px, 4vw, 52px)/1.02 "Rozha One", Georgia, serif; margin: 12px 0 4px; }
  .game .hi { font: 700 20px Kalam, cursive; color: #b4472a; margin: 0 0 16px; }
  .step { font: 700 13px Mukta, sans-serif; letter-spacing: .12em; text-transform: uppercase; color: #1f6f78; margin: 14px 0 8px; }
  .areas { display: flex; gap: 8px; align-items: center; }
  .areas select, .brands select { flex: 1; font: 600 16px Mukta, sans-serif; padding: 11px 12px; border: 2px solid #2b1d14; border-radius: 10px; background: #fff;
    color: #2b1d14; cursor: pointer; }
  .areas button { font: 700 18px Mukta; width: 44px; height: 44px; border: 2px solid #2b1d14; border-radius: 10px; background: #f0dcb8; cursor: pointer; color: #2b1d14; }
  .brands { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; }
  .quick { display: flex; gap: 6px; flex-wrap: wrap; margin-top: 8px; }
  .quick button { font: 600 13.5px Mukta, sans-serif; padding: 6px 11px; border-radius: 999px; border: 1.5px solid #2b1d14; background: #fff; cursor: pointer; color: #2b1d14; }
  .quick button:hover { background: #e9a93a; }
  .res { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; margin-top: 16px; }
  .res div { background: #f3e7d1; border-radius: 12px; padding: 12px 14px; border: 1.5px dashed #a68b6a; }
  .res b { display: block; font: 400 30px/1 "Rozha One", serif; color: #2b1d14; }
  .res span { font-size: 13.5px; color: #6b5646; }
  .verdict { margin-top: 16px; display: flex; gap: 14px; align-items: center; flex-wrap: wrap; }
  .stamp2 { font: 700 22px/1.1 Kalam, cursive; padding: 8px 16px; border: 3px solid currentColor; border-radius: 10px; transform: rotate(-4deg); }
  .stamp2.hot { color: #1f7a3a; } .stamp2.mid { color: #b07a10; } .stamp2.no { color: #b4472a; }
  .stamp2.pop { animation: stamp .45s cubic-bezier(.3,1.8,.5,1); } @keyframes stamp { from { transform: rotate(-4deg) scale(1.8); opacity: 0; } }
  .verdict p { margin: 0; font-size: 14.5px; color: #4a382b; flex: 1; min-width: 200px; }
  .reveal { margin-top: 16px; width: 100%; font: 700 17px Mukta, sans-serif; padding: 13px; border-radius: 12px; border: 2.5px solid #2b1d14;
    background: #c2502a; color: #fff8ec; cursor: pointer; box-shadow: 4px 4px 0 #2b1d14; }
  .reveal:active { transform: translate(2px, 2px); box-shadow: 2px 2px 0 #2b1d14; }
  .board5 { margin-top: 14px; font-size: 14px; } .board5 ol { margin: 6px 0 0; padding-left: 22px; } .board5 li.me { font-weight: 700; color: #b4472a; }
  .shelfwrap { position: relative; }
  .shelfwrap .lbl { position: absolute; font: 700 16px/1.15 Kalam, cursive; background: #fff4cf; padding: 8px 10px; border: 1.5px solid #3b2a1e;
    box-shadow: 3px 3px 0 rgba(0,0,0,.15); max-width: 220px; }
  .shelfwrap .l1 { left: 4%; top: 3%; transform: rotate(-3deg); } .shelfwrap .l2 { right: 3%; top: 47%; transform: rotate(3deg); background: #e3f3f1; }
  .hint { font: 400 15px Kalam, cursive; color: #6b5646; text-align: center; margin-top: 8px; }
  @media (max-width: 900px) { .bg-in { grid-template-columns: minmax(0, 1fr); gap: 22px; } .game { padding: 18px; min-width: 0; } .areas select, .brands select { min-width: 0; width: 100%; } .brands, .res { grid-template-columns: 1fr 1fr; } }
"""
K.BLR["hero"] = lambda name: f"""<header class="xhero bh" id="top">
  <div class="bg-in">
    <div class="game xpop">
      <div class="bh-k"><b>Aap decide karo</b>Founder's office case · 9,355 Zomato delivery outlets</div>
      <h1>You can open one delivery kitchen in Bangalore. Where, and what?</h1>
      <p class="hi">Pick an area and up to two brands. The shelf shows who you'd be up against.</p>
      <div class="step">1 · Area</div>
      <div class="areas"><button id="g-prev" aria-label="Previous area">‹</button><select id="g-area" aria-label="Area"></select><button id="g-next" aria-label="Next area">›</button></div>
      <div class="step">2 · Brands (one kitchen can run two)</div>
      <div class="brands"><select id="g-b1" aria-label="First brand"></select><select id="g-b2" aria-label="Second brand"></select></div>
      <div class="quick" id="g-quick"></div>
      <div class="res" id="g-res"></div>
      <div class="verdict"><div class="stamp2" id="g-stamp">…</div><p id="g-why"></p></div>
      <div class="board5" id="g-board"></div>
      <button class="reveal" id="g-reveal">Show me where the data says to open →</button>
      {K.ctas(name)}
    </div>
    <div class="shelfwrap xpop" style="animation-delay:.12s">
      <svg id="shelf" viewBox="0 0 600 540" role="img" aria-label="Kitchen shelves showing the outlets for the selected brands in the selected area; gold containers are outlets rated 4.0 or higher."></svg>
      <div class="lbl l1" id="g-l1"></div><div class="lbl l2" id="g-l2"></div>
      <div class="hint">Each container is one outlet delivering there (scaled down past 45). Gold means rated 4.0+.</div>
    </div>
  </div>
  <div class="bh-band"><div><b>Demand hai. Quality nahi.</b><span>The data's pick: Kalyan Nagar + Kammanahalli, Kerala meals and rolls. 62 outlets, 6,144 ratings between them, and only one rated 4.0+.</span></div></div>
</header>
"""
K.BLR["js"] = """
<script>
(function () { var X = window.__x, S = document.getElementById("shelf"); if (!S || typeof DATA === "undefined") return;
  var cells = DATA.cells, gap = DATA.summary.gap_cuisines;
  var areas = Array.from(new Set(cells.map(function (c) { return c.catchment; }))).sort();
  var cuis = Array.from(new Set(cells.map(function (c) { return c.cuisine; }))).sort();
  var idx = {}; cells.forEach(function (c) { idx[c.catchment + "|" + c.cuisine] = c; });
  var A = document.getElementById("g-area"), B1 = document.getElementById("g-b1"), B2 = document.getElementById("g-b2");
  areas.forEach(function (a) { var o = X.el("option", null, a, A); o.value = a; });
  [B1, B2].forEach(function (sel, k) { if (k) { var n = X.el("option", null, "No second brand", sel); n.value = ""; }
    cuis.forEach(function (c) { var o = X.el("option", null, c + (gap.indexOf(c) > -1 ? "  ★" : ""), sel); o.value = c; }); });
  A.value = "Koramangala"; B1.value = "Biryani"; B2.value = "North Indian";
  var Q = document.getElementById("g-quick");
  X.el("span", null, "Try: ", Q).style.fontSize = "13.5px";
  [["Koramangala", "Biryani", "North Indian"], ["Indiranagar + Old Airport Road", "Pizza", "Burger"], ["Whitefield", "Momos", "Street Food"], ["Bellandur + Sarjapur Road", "Kerala", ""]].forEach(function (q) {
    var b = X.el("button", null, q[1] + (q[2] ? " + " + q[2] : "") + " in " + q[0].split(" ")[0], Q);
    b.addEventListener("click", function () { A.value = q[0]; B1.value = q[1]; B2.value = q[2]; render(true); }); });
  function score(a, list) { var s = 0; list.forEach(function (c) { var x = idx[a + "|" + c]; if (x) s += x.votes / (x.good + 1); }); return s; }
  // shelf drawing
  var defs = X.svg("defs", {}, S); var f = X.svg("filter", { id: "wc" }, defs);
  X.svg("feTurbulence", { type: "fractalNoise", baseFrequency: ".035", numOctaves: "3", result: "t" }, f); X.svg("feDisplacementMap", { in: "SourceGraphic", in2: "t", scale: "6" }, f);
  var g1 = X.svg("linearGradient", { id: "steel", x1: 0, x2: 1 }, defs);
  [["0", "#7d8288"], [".45", "#e4e7ea"], ["1", "#8a8f95"]].forEach(function (s) { X.svg("stop", { offset: s[0], "stop-color": s[1] }, g1); });
  X.svg("rect", { x: 0, y: 0, width: 600, height: 540, rx: 22, fill: "#7a4a2c", filter: "url(#wc)" }, S);
  X.svg("rect", { x: 14, y: 14, width: 572, height: 512, rx: 16, fill: "#8d5a36", filter: "url(#wc)" }, S);
  function plank(y) { X.svg("rect", { x: 20, y: y, width: 560, height: 18, fill: "#4a2a17", filter: "url(#wc)" }, S);
    var d = "M20 " + (y + 18); for (var x = 20; x < 580; x += 20) d += " q10 14 20 0"; X.svg("path", { d: d, fill: "#e9d3ad", stroke: "#4a2a17", "stroke-width": 2 }, S); }
  plank(262); plank(498);
  var layer1 = X.svg("g", {}, S), layer2 = X.svg("g", {}, S);
  var more1 = X.svg("text", { x: 568, y: 254, "text-anchor": "end", fill: "#fbf4e6", "font-family": "Kalam, cursive", "font-size": 16 }, S);
  var more2 = X.svg("text", { x: 568, y: 490, "text-anchor": "end", fill: "#fbf4e6", "font-family": "Kalam, cursive", "font-size": 16 }, S);
  var CAP = 45;
  function fill(layer, more, cell, baseY, jar) {
    while (layer.firstChild) layer.removeChild(layer.firstChild); more.textContent = "";
    if (!cell) { var t = X.svg("text", { x: 300, y: baseY - 60, "text-anchor": "middle", fill: "#fbf4e6", "font-family": "Kalam, cursive", "font-size": 22 }, layer);
      t.textContent = "Nobody sells this here"; return; }
    var n = Math.min(cell.outlets, CAP), good = cell.good ? Math.max(1, Math.round(n * cell.good / cell.outlets)) : 0;
    var order = []; for (var i = 0; i < n; i++) order.push(i < good);
    order.sort(function () { return 0.5 - Math.random(); });
    order.forEach(function (isGood, i) { var r = Math.floor(i / 15), c = i % 15, x = 32 + c * 36.5, y = baseY - 48 - r * 52;
      var g = X.svg("g", { class: "dabba" }, layer);
      if (jar) { X.svg("path", { d: "M" + (x + 4) + " " + (y + 12) + " q-6 16 0 34 h24 q6 -18 0 -34 z", fill: isGood ? "#f2c230" : "#f4ead3", stroke: "#3b2a1e", "stroke-width": 1.4 }, g);
        X.svg("rect", { x: x + 6, y: y + 4, width: 20, height: 9, rx: 2, fill: isGood ? "#b4472a" : ["#d9a441", "#2f6f9f", "#b4472a"][i % 3], stroke: "#3b2a1e", "stroke-width": 1.2 }, g); }
      else { X.svg("rect", { x: x, y: y + 8, width: 30, height: 38, rx: 4, fill: isGood ? "#f2c230" : "url(#steel)", stroke: "#4b5056", "stroke-width": 1.4 }, g);
        X.svg("ellipse", { cx: x + 15, cy: y + 8, rx: 16, ry: 5, fill: isGood ? "#ffe07a" : "#c9cdd2", stroke: "#4b5056", "stroke-width": 1.4 }, g); }
      var tt = X.svg("title", {}, g); tt.textContent = isGood ? "Rated 4.0+" : "Rated below 4.0 or not rated";
      X.later(function () { g.classList.add("on"); }, 40 + i * 18); });
    if (cell.outlets > CAP) more.textContent = "+" + (cell.outlets - CAP) + " more";
  }
  function lbl(el, c, cell) { el.textContent = ""; if (!c) { el.style.display = "none"; return; } el.style.display = "";
    X.el("div", null, c, el); X.el("small", null, cell ? cell.outlets + " outlets · " + cell.good + " rated 4.0+" : "none here", el); }
  var lastKey = "";
  function render(pop) {
    var a = A.value, list = [B1.value, B2.value].filter(Boolean);
    if (list.length === 2 && list[0] === list[1]) { B2.value = ""; list = [list[0]]; }
    var c1 = idx[a + "|" + list[0]], c2 = list[1] ? idx[a + "|" + list[1]] : null;
    fill(layer1, more1, c1, 262, false); if (list[1]) fill(layer2, more2, c2, 498, true); else { while (layer2.firstChild) layer2.removeChild(layer2.firstChild); more2.textContent = ""; }
    lbl(document.getElementById("g-l1"), list[0], c1); lbl(document.getElementById("g-l2"), list[1], c2);
    var R = document.getElementById("g-res"); R.textContent = "";
    var tot = 0, good = 0, votes = 0; [c1, c2].forEach(function (c) { if (c) { tot += c.outlets; good += c.good; votes += c.votes; } });
    [[tot, "outlets you'd compete with"], [good, "of them rated 4.0+"], [votes, "ratings collected (a proxy for orders)"], [tot ? Math.round(100 * good / tot) + "%" : "–", "rated 4.0+ (city average " + Math.round(DATA.summary.city_good_share_pct) + "%)"]].forEach(function (r) {
      var d = X.el("div", null, null, R); var b = X.el("b", null, typeof r[0] === "number" ? r[0].toLocaleString("en-US") : r[0], d); X.el("span", null, r[1], d); });
    var ranks = areas.map(function (x) { return [x, score(x, list)]; }).sort(function (p, q) { return q[1] - p[1]; });
    var rank = ranks.findIndex(function (r) { return r[0] === a; }) + 1;
    var st = document.getElementById("g-stamp"), why = document.getElementById("g-why");
    var share = tot ? good / tot : 0;
    if (!tot) { st.textContent = "No data"; st.className = "stamp2 no"; why.textContent = "None of these brands has outlets delivering here in the data."; }
    else if (rank <= 3 && share < 0.2) { st.textContent = "Gap mil gaya! #" + rank + " of 20"; st.className = "stamp2 hot"; why.textContent = "People here order these a lot, and few outlets selling them are rated 4.0+. That's the opening."; }
    else if (rank <= 8) { st.textContent = "Theek-thaak · #" + rank + " of 20"; st.className = "stamp2 mid"; why.textContent = "Some unmet demand, but other areas leave more room for a new, well-rated kitchen."; }
    else { st.textContent = "Bheed hai · #" + rank + " of 20"; st.className = "stamp2 no"; why.textContent = share >= 0.2 ? "Plenty of well-rated outlets already sell this here. Hard to stand out." : "Not much demand here for these brands compared with other areas."; }
    var key = a + list.join(); if (pop && key !== lastKey) { st.classList.remove("pop"); void st.offsetWidth; st.classList.add("pop"); } lastKey = key;
    var Bd = document.getElementById("g-board"); Bd.textContent = "";
    X.el("div", null, "Top areas for " + list.join(" + ") + " (ratings per well-rated outlet):", Bd);
    var ol = X.el("ol", null, null, Bd);
    ranks.slice(0, 3).forEach(function (r) { var li = X.el("li", r[0] === a ? "me" : null, r[0] + " · " + Math.round(r[1]).toLocaleString("en-US"), ol); });
  }
  [A, B1, B2].forEach(function (s) { s.addEventListener("change", function () { render(true); }); });
  document.getElementById("g-prev").addEventListener("click", function () { A.selectedIndex = (A.selectedIndex + areas.length - 1) % areas.length; render(true); });
  document.getElementById("g-next").addEventListener("click", function () { A.selectedIndex = (A.selectedIndex + 1) % areas.length; render(true); });
  document.getElementById("g-reveal").addEventListener("click", function () { A.value = "Kalyan Nagar + Kammanahalli"; B1.value = "Kerala"; B2.value = "Rolls"; render(true); });
  render(false);
})();
</script>
"""

# --------------------------------------------------------------------------------------
# 2. Olist: guess, then fund a fix
# --------------------------------------------------------------------------------------
K.OLI["css"] += """
  .og { max-width: 1240px; margin: 0 auto; display: grid; grid-template-columns: minmax(0, 1.35fr) minmax(0, 1fr); gap: 18px; }
  .win { background: #efe6cf; border: 3px solid #f4d03f; border-radius: 10px; overflow: hidden; box-shadow: 8px 8px 0 #e76624; }
  .win .bar { background: #f4d03f; color: #1d1d1b; font: 20px/1 VT323, monospace; padding: 7px 10px; display: flex; justify-content: space-between; letter-spacing: .06em; }
  .win .body { padding: 22px 24px 24px; }
  .win h1 { font: 400 clamp(28px, 3.3vw, 44px)/1.02 "Archivo Black", Impact, sans-serif; margin: 0 0 6px; letter-spacing: -.02em; }
  .win .lead { margin: 0 0 16px; font-size: 15.5px; color: #3b382f; }
  .tabs3 { display: flex; gap: 6px; margin-bottom: 14px; } .tabs3 button { font: 19px VT323, monospace; padding: 6px 12px; border: 2px solid #1d1d1b; background: #fbf6e8; cursor: pointer; color: #1d1d1b; }
  .tabs3 button[aria-pressed="true"] { background: #1d1d1b; color: #f4d03f; }
  .q { font: 400 22px/1.2 "Archivo Black", Impact, sans-serif; margin: 4px 0 12px; }
  .q small { display: block; font: 15px "Space Grotesk", sans-serif; color: #5d584c; margin-top: 6px; }
  .guess { display: flex; align-items: center; gap: 16px; }
  .guess input { flex: 1; accent-color: #e76624; height: 28px; }
  .guess output { font: 52px/1 VT323, monospace; min-width: 96px; text-align: right; }
  .btn8 { font: 24px VT323, monospace; padding: 10px 18px; border: 2.5px solid #1d1d1b; background: #e76624; color: #fff; cursor: pointer; box-shadow: 4px 4px 0 #1d1d1b; margin-top: 12px; }
  .btn8:active { transform: translate(2px, 2px); box-shadow: 2px 2px 0 #1d1d1b; }
  .scr { margin-top: 16px; background: #14301c; border: 6px solid #1d1d1b; border-radius: 8px; padding: 14px; color: #7CFC8A; font: 22px/1.25 VT323, monospace; display: grid;
    grid-template-columns: 1fr 180px; gap: 14px; min-height: 196px; }
  .scr .big { font-size: 56px; color: #f4d03f; line-height: 1; }
  .waf { display: grid; grid-template-columns: repeat(10, 1fr); gap: 3px; align-content: start; } .waf i { aspect-ratio: 1; background: #2c5236; } .waf i.on { background: #e76624; } .waf i.me { outline: 2px solid #f4d03f; outline-offset: -2px; }
  .disks { display: grid; grid-template-columns: repeat(4, 1fr); gap: 10px; }
  .disk { position: relative; border: 2.5px solid #1d1d1b; background: #2f7de1; color: #fff; padding: 34px 10px 10px; cursor: pointer; text-align: left; font: 15px/1.2 "Space Grotesk", sans-serif;
    min-height: 128px; box-shadow: 4px 4px 0 #1d1d1b; transition: transform .15s; }
  .disk::before { content: ""; position: absolute; top: 0; left: 22%; right: 22%; height: 24px; background: #d8d8d8; border: 2px solid #1d1d1b; border-top: 0; }
  .disk:hover { transform: translateY(-3px) rotate(-1deg); } .disk[aria-pressed="true"] { background: #e76624; transform: translateY(-6px); }
  .disk.bad { background: #8b4fd8; } .disk b { display: block; font: 22px VT323, monospace; }
  .side { display: grid; gap: 18px; align-content: start; }
  @media (max-width: 900px) { .og { grid-template-columns: minmax(0, 1fr); } .disks { grid-template-columns: 1fr 1fr; } .scr { grid-template-columns: 1fr; } }
"""
K.OLI["hero"] = lambda name: f"""<header class="xhero oh" id="top">
  <div class="og">
    <div class="win xpop">
      <div class="bar"><span>■ LATE.EXE  ·  you are the ops lead</span><span>_ □ ×</span></div>
      <div class="body">
        <h1>What do late deliveries really cost a marketplace?</h1>
        <p class="lead">96,470 real Olist orders (Brazil, 2016-2018). First guess the damage, then spend your budget on one fix.</p>
        <div class="tabs3"><button id="t1" aria-pressed="true">1. GUESS</button><button id="t2" aria-pressed="false">2. FUND A FIX</button></div>
        <div id="p1">
          <div class="q">Only 6.8% of orders arrive late. What share of all 1-2★ reviews do you think they cause?<small>Drag, then lock it in.</small></div>
          <div class="guess"><input type="range" id="gs" min="0" max="100" value="10" aria-label="Your guess in percent"><output id="go">10%</output></div>
          <button class="btn8" id="lock">LOCK IN ▸</button>
        </div>
        <div id="p2" hidden>
          <div class="q">You can fund one fix this quarter. Which one?<small>Each disk is sized on the real orders. Click one to run it.</small></div>
          <div class="disks" id="disks"></div>
        </div>
        <div class="scr" aria-live="polite"><div><div id="s-t">&gt; waiting for input_</div><div class="big" id="s-b"></div><div id="s-c"></div></div><div class="waf" id="waf"></div></div>
        {K.ctas(name)}
      </div>
    </div>
    <div class="side">
      <div class="oh-p oh-rb xpop" style="animation-delay:.1s;min-height:180px"><b>Hello, 96,470 orders.</b><small>C:\\OLIST&gt; run diagnosis.exe</small></div>
      <div class="oh-p oh-o xpop" style="animation-delay:.2s"><h3>Review score</h3><div class="oh-big">2.27★ <small>late</small></div><div class="oh-big">4.29★ <small>on time</small></div></div>
      <div class="oh-p oh-g xpop" style="animation-delay:.3s"><h3>With the carrier</h3><div class="oh-big">26.2 <small>days, late orders</small></div><div class="oh-big">7.0 <small>days, on time</small></div>
        <p>Median days in transit. That's where the delay builds up.</p></div>
    </div>
  </div>
</header>
"""
K.OLI["js"] = """
<script>
(function () { var X = window.__x; if (typeof D === "undefined") return;
  var W = document.getElementById("waf"), cells = [];
  for (var i = 0; i < 100; i++) cells.push(X.el("i", null, null, W));
  function paint(n, mark) { cells.forEach(function (c, k) { c.className = ""; });
    for (var k = 0; k < n; k++) (function (k) { X.later(function () { cells[k].className = "on"; }, k * 18); })(k);
    if (mark != null && cells[mark]) X.later(function () { cells[mark].classList.add("me"); }, n * 18 + 50); }
  var st = document.getElementById("s-t"), sb = document.getElementById("s-b"), sc = document.getElementById("s-c");
  var gs = document.getElementById("gs"), go = document.getElementById("go");
  gs.addEventListener("input", function () { go.textContent = gs.value + "%"; paint(+gs.value); st.textContent = "> your guess"; sb.textContent = gs.value + "%"; sc.textContent = ""; });
  var t1 = document.getElementById("t1"), t2 = document.getElementById("t2"), p1 = document.getElementById("p1"), p2 = document.getElementById("p2");
  function tab(n) { t1.setAttribute("aria-pressed", n === 1); t2.setAttribute("aria-pressed", n === 2); p1.hidden = n !== 1; p2.hidden = n !== 2; }
  t1.addEventListener("click", function () { tab(1); }); t2.addEventListener("click", function () { tab(2); });
  var actual = D.summary.bad_reviews_from_late_pct;
  document.getElementById("lock").addEventListener("click", function () {
    var g = +gs.value, off = Math.abs(g - actual);
    st.textContent = "> actual: late orders cause"; X.count(sb, actual, 1, 1000, "%");
    sc.textContent = "of all " + D.summary.bad_reviews.toLocaleString("en-US") + " 1-2★ reviews. You said " + g + "% (" + (off < 5 ? "spot on!" : "off by " + off.toFixed(1) + " pts") + "). Next: fund a fix ▸";
    paint(Math.round(actual), Math.max(0, Math.min(99, g - 1)));
    X.later(function () { tab(2); }, 2600);
  });
  var base = D.summary.late_orders, Dk = document.getElementById("disks");
  var order = D.fixes.slice().sort(function (a, b) { return /not recommended/.test(a.fix) - /not recommended/.test(b.fix) || b.late_orders_avoided - a.late_orders_avoided; });
  order.forEach(function (f) { var bad = /not recommended/.test(f.fix);
    var b = X.el("button", "disk" + (bad ? " bad" : ""), null, Dk); b.setAttribute("aria-pressed", "false");
    X.el("b", null, f.fix.replace(" (not recommended)", ""), b);
    b.addEventListener("click", function () { Dk.querySelectorAll(".disk").forEach(function (d) { d.setAttribute("aria-pressed", "false"); }); b.setAttribute("aria-pressed", "true");
      var after = Math.round(base - f.late_orders_avoided);
      st.textContent = "> late orders: " + base.toLocaleString("en-US") + " → " + after.toLocaleString("en-US");
      X.count(sb, f.share_of_late_pct, 1, 900, "% fewer");
      sc.textContent = (bad ? "⚠ Works on paper but customers see longer delivery promises at checkout. " : "") + f.what_changes + ". Up to " + Math.round(f.bad_reviews_avoided_up_to).toLocaleString("en-US") + " fewer 1-2★ reviews.";
      paint(Math.round(100 * after / base)); }); });
})();
</script>
"""

# --------------------------------------------------------------------------------------
# 3. Instacart: habit slider + staple timer
# --------------------------------------------------------------------------------------
K.INS["css"] += """
  .ig { position: relative; max-width: 1160px; margin: 28px auto 0; display: grid; grid-template-columns: minmax(0, 1.25fr) minmax(0, 1fr); gap: 22px; text-align: left; }
  .tick { background: #fffaf0; color: #221d2b; border: 3px solid #221d2b; border-radius: 26px; padding: 22px 24px; box-shadow: 0 8px 0 #f05d8c; position: relative; }
  .tick h3 { font: 400 26px/1.05 Shrikhand, serif; margin: 0 0 4px; } .tick .hint { font-size: 14.5px; color: #5e566a; margin: 0 0 14px; }
  .hab { display: grid; grid-template-columns: 1fr 170px; gap: 16px; align-items: center; }
  .dayrow { display: flex; justify-content: space-between; font: 600 12.5px Poppins, sans-serif; color: #5e566a; margin-top: 6px; }
  .tick input[type=range] { width: 100%; accent-color: #f05d8c; height: 30px; }
  .pct { font: 400 74px/1 Shrikhand, serif; color: #008a17; } .pct.lo { color: #b4472a; }
  .pctl { font-size: 14px; color: #5e566a; }
  .flower svg { width: 100%; height: auto; overflow: visible; } .petal { transition: transform .5s cubic-bezier(.3,1.6,.5,1), opacity .4s; transform-origin: 85px 85px; }
  .flower .stem { transition: transform .5s; transform-origin: 85px 250px; }
  .cmp { margin-top: 12px; display: flex; gap: 10px; flex-wrap: wrap; font-size: 14px; }
  .cmp span { background: #efe6d4; border-radius: 999px; padding: 5px 12px; }
  .tick select { width: 100%; font: 600 15px Poppins, sans-serif; padding: 10px; border: 2.5px solid #221d2b; border-radius: 12px; background: #fff; color: #221d2b; }
  .tl { position: relative; height: 70px; margin: 18px 4px 4px; }
  .tl .ax { position: absolute; left: 0; right: 0; top: 34px; height: 4px; background: #221d2b; border-radius: 2px; }
  .tl .band { position: absolute; top: 24px; height: 24px; background: #8e7cf0; border: 2.5px solid #221d2b; border-radius: 12px; transition: left .6s, width .6s; }
  .tl .pin { position: absolute; top: 0; width: 2px; height: 58px; background: #f05d8c; transition: left .6s; }
  .tl .pin b { position: absolute; top: -4px; left: 6px; white-space: nowrap; font: 700 13px Poppins; color: #221d2b; background: #f7d14c; border-radius: 6px; padding: 1px 6px; }
  .tl .tk { position: absolute; top: 46px; font-size: 11.5px; color: #5e566a; transform: translateX(-50%); }
  .rem { font-size: 15px; margin-top: 10px; } .rem b { color: #f05d8c; }
  @media (max-width: 900px) { .ig { grid-template-columns: minmax(0, 1fr); } .hab { grid-template-columns: 1fr 120px; } .pct { font-size: 56px; } }
"""
K.INS["hero"] = lambda name: f"""<header class="xhero ih" id="top">
  <div class="ih-sky" style="padding-bottom:110px">
    <svg class="rib" viewBox="0 0 1400 700" preserveAspectRatio="xMidYMid slice" aria-hidden="true">
      <path d="M-50 620 C 200 380, 380 700, 620 470 S 900 120, 1120 260 S 1350 120, 1460 40" stroke="#4f9be8" stroke-width="30"/>
      <path d="M-50 590 C 200 350, 380 670, 620 440 S 900 90, 1120 230 S 1350 90, 1460 10" stroke="#8e7cf0" stroke-width="30" style="animation-delay:.12s"/>
      <path d="M-50 560 C 200 320, 380 640, 620 410 S 900 60, 1120 200 S 1350 60, 1460 -20" stroke="#f05d8c" stroke-width="30" style="animation-delay:.24s"/>
      <path d="M-50 530 C 200 290, 380 610, 620 380 S 900 30, 1120 170 S 1350 30, 1460 -50" stroke="#f6a33b" stroke-width="30" style="animation-delay:.36s"/>
      <path d="M-50 500 C 200 260, 380 580, 620 350 S 900 0, 1120 140 S 1350 0, 1460 -80" stroke="#f7d14c" stroke-width="30" style="animation-delay:.48s"/>
    </svg>
    <span class="spark" style="left:22%;top:40px">✦</span><span class="spark" style="left:78%;top:90px;animation-delay:.6s">✦</span><span class="spark" style="left:6%;top:300px;animation-delay:1.1s">✦</span>
    <div class="ih-c xpop">
      <div class="ih-k">Growth &amp; CRM case · 3.4M Instacart orders · 206,209 shoppers</div>
      <h1 style="font-size:clamp(54px,8vw,110px)">Pure Habit.<small>play with the data: what turns a shopper into a regular?</small></h1>
    </div>
    <div class="ig">
      <div class="tick xpop" style="animation-delay:.15s">
        <h3>How fast does the 2nd order come?</h3><p class="hint">Drag the slider. The daisy grows with the share of shoppers who became weekly regulars.</p>
        <div class="hab"><div>
          <div class="pct" id="h-p">46%</div><div class="pctl" id="h-l">became weekly regulars</div>
          <input type="range" id="h-s" min="0" max="5" step="1" value="1" aria-label="Days until the second order">
          <div class="dayrow"><span>0-3d</span><span>4-7d</span><span>8-14d</span><span>15-21d</span><span>22-29d</span><span>30+d</span></div>
          <div class="cmp"><span id="h-u"></span><span>All shoppers: 26% weekly</span></div></div>
          <div class="flower"><svg viewBox="0 0 170 260" aria-hidden="true" id="h-f"></svg></div></div>
      </div>
      <div class="tick xpop" style="animation-delay:.3s;box-shadow:0 8px 0 #8e7cf0">
        <h3>When should the reminder go?</h3><p class="hint">Pick a staple. The bar shows when most people buy it again.</p>
        <select id="r-s" aria-label="Product"></select>
        <div class="tl" id="r-tl"><div class="ax"></div><div class="band" id="r-b"></div><div class="pin" id="r-p"><b id="r-pb"></b></div></div>
        <p class="rem" id="r-t"></p>
      </div>
    </div>
    <div class="ih-c" style="margin-top:6px">{K.ctas(name)}</div>
  </div>
  <div class="ih-land">
    <h2>The habit machine</h2>
    <p>Four plays, each backed by the data and each with a test to prove it.</p>
    <div class="mach">
      <svg viewBox="0 0 1100 200" preserveAspectRatio="none" aria-hidden="true"><path class="pipe" d="M60 100 H1040"/><path class="pipe2" d="M60 100 H1040"/><path class="flow" d="M60 100 H1040"/></svg>
      <div class="st">
        <div><i>1</i><b>Win the second order fast</b><span>46.4% become weekly regulars when order 2 comes within 7 days, against 10.4% after 30+ days.</span></div>
        <div><i>2</i><b>Personal reminder timers</b><span>37.5% land within 3 days of the real repurchase, against 23.4% for one timer for all.</span></div>
        <div><i>3</i><b>Respect each rhythm</b><span>26% weekly, 29% every 1-2 weeks, 29% every 2-4 weeks, 16% monthly or less.</span></div>
        <div><i>4</i><b>Send before the peak</b><span>57% of orders land between 10am and 4pm.</span></div>
      </div>
    </div>
  </div>
</header>
"""
K.INS["js"] = """
<script>
(function () { var X = window.__x; if (typeof D === "undefined") return;
  var sig = D.signals.filter(function (s) { return s.signal === "gap_1_to_2"; });
  var F = document.getElementById("h-f");
  var stem = X.svg("g", { class: "stem" }, F);
  X.svg("path", { d: "M85 110 V258", stroke: "#3fae58", "stroke-width": 8 }, stem);
  X.svg("path", { d: "M85 210 q-44 -8 -56 -40 q40 0 56 30z", fill: "#3fae58", stroke: "#221d2b", "stroke-width": 3 }, stem);
  var petals = [], N = 12;
  for (var i = 0; i < N; i++) { var p = X.svg("ellipse", { class: "petal", cx: 85, cy: 45, rx: 13, ry: 30, fill: "#fffaf0", stroke: "#221d2b", "stroke-width": 3 }, F);
    p.style.transform = "rotate(" + (i * 360 / N) + "deg) scale(0)"; petals.push(p); }
  X.svg("circle", { cx: 85, cy: 85, r: 24, fill: "#f7d14c", stroke: "#221d2b", "stroke-width": 3 }, F);
  X.svg("circle", { cx: 77, cy: 81, r: 3.5, fill: "#221d2b" }, F); X.svg("circle", { cx: 93, cy: 81, r: 3.5, fill: "#221d2b" }, F);
  var mouth = X.svg("path", { d: "", fill: "none", stroke: "#221d2b", "stroke-width": 3, "stroke-linecap": "round" }, F);
  var s = document.getElementById("h-s"), P = document.getElementById("h-p"), L = document.getElementById("h-l"), U = document.getElementById("h-u");
  function upd() { var b = sig[+s.value], v = b.weekly_pct;
    P.textContent = Math.round(v) + "%"; P.className = "pct" + (v < 20 ? " lo" : "");
    L.textContent = "of shoppers whose 2nd order came after " + b.bucket + " became weekly regulars";
    U.textContent = b.users.toLocaleString("en-US") + " shoppers in this group";
    var k = v / 54; var shown = Math.max(2, Math.round(N * k));
    petals.forEach(function (p, i) { p.style.transform = "rotate(" + (i * 360 / N) + "deg) scale(" + (i < shown ? (0.55 + 0.5 * k) : 0) + ")"; });
    mouth.setAttribute("d", v > 30 ? "M75 93 q10 10 20 0" : v > 15 ? "M76 95 h18" : "M75 98 q10 -8 20 0"); }
  s.addEventListener("input", upd); upd();
  // replenishment timer
  var R = D.replenish, sel = document.getElementById("r-s");
  R.forEach(function (r, i) { var o = X.el("option", null, r.product_name + " (" + r.repurchases.toLocaleString("en-US") + " repurchases)", sel); o.value = i; });
  var tl = document.getElementById("r-tl"), MAX = 30;
  [0, 7, 14, 21, 30].forEach(function (d) { var t = X.el("span", "tk", d === 30 ? "30 days" : String(d), tl); t.style.left = (100 * d / MAX) + "%"; });
  function rupd() { var r = R[+sel.value];
    var bd = document.getElementById("r-b"); bd.style.left = (100 * r.p25_days / MAX) + "%"; bd.style.width = (100 * (r.p75_days - r.p25_days) / MAX) + "%";
    document.getElementById("r-p").style.left = (100 * r.median_days / MAX) + "%"; document.getElementById("r-pb").textContent = "day " + r.median_days;
    var t = document.getElementById("r-t"); t.textContent = "";
    t.appendChild(document.createTextNode("Half of repeat buyers come back within "));
    X.el("b", null, r.median_days + " days", t);
    t.appendChild(document.createTextNode("; the middle half between day " + r.p25_days + " and " + r.p75_days + ". Time each shopper's reminder to their own last 3 gaps: that hits within 3 days 37.5% of the time, against 23.4% for one timer for everyone.")); }
  sel.addEventListener("change", rupd); rupd();
})();
</script>
"""

# --------------------------------------------------------------------------------------
# 4. NoiseFit: review time machine
# --------------------------------------------------------------------------------------
K.NOI["css"] += """
  .nh-top { grid-template-columns: 1fr !important; } .nh h1 { font-size: clamp(36px, 5vw, 68px) !important; } .nh .sub { margin-top: 10px !important; }
  .nh { padding-top: 28px !important; }
  .tm { max-width: 1180px; margin: 22px auto 10px; background: #3b1013; color: #f2ede4; border-radius: 30px; padding: 24px; display: grid;
    grid-template-columns: 230px minmax(0, 1fr); gap: 26px; align-items: center; }
  .tm .face svg { width: 100%; height: auto; }
  .tm h3 { font: 800 26px/1 "Bricolage Grotesque", sans-serif; margin: 0 0 4px; letter-spacing: -.02em; }
  .tm .ctl { display: flex; gap: 12px; align-items: center; margin: 12px 0 6px; }
  .tm .ctl button { font: 800 16px "Bricolage Grotesque", sans-serif; width: 50px; height: 50px; border-radius: 50%; border: 0; background: #d8e34a; color: #3b1013; cursor: pointer; }
  .tm .ctl input { flex: 1; accent-color: #b9a8ff; height: 28px; }
  .tm .when { font: 800 clamp(44px, 6vw, 76px)/.9 "Bricolage Grotesque", sans-serif; letter-spacing: -.04em; color: #b9a8ff; }
  .tm .meta { display: flex; gap: 10px; flex-wrap: wrap; margin: 8px 0 12px; } .tm .meta span { background: #5a2226; border-radius: 999px; padding: 6px 12px; font-size: 14px; }
  .thm { display: grid; grid-template-columns: 210px 1fr 50px; gap: 7px 12px; align-items: center; font-size: 15px; }
  .thm .tr { height: 22px; border-radius: 11px; background: #5a2226; overflow: hidden; }
  .thm .tr b { display: block; height: 100%; border-radius: 11px; background: #cbbfb3; transition: width .5s cubic-bezier(.2,.8,.2,1); }
  .thm .tr b.hot { background: #d8e34a; } .thm .v { text-align: right; font-weight: 800; }
  .tm .note { font-size: 13.5px; opacity: .8; margin-top: 10px; }
  @media (max-width: 900px) { .tm { grid-template-columns: minmax(0, 1fr); } .tm .face { max-width: 170px; } .thm { grid-template-columns: 130px 1fr 44px; font-size: 13.5px; } }
"""
_old_noi_hero = K.NOI["hero"]


def _noi_hero(name):
    import re
    h = _old_noi_hero(name)
    h = re.sub(r'\n    <div class="xpop" style="animation-delay:.15s"><svg class="mascot".*?</svg></div>', "", h, count=1, flags=re.S)
    h = re.sub(r'<p class="sub">.*?</p>', '<p class="sub">7,581 Play Store reviews, tagged with 11 complaint themes. Press play and watch what people complained about change, half-year by half-year.</p>', h, count=1, flags=re.S)
    tm = """  <section class="tm xpop" aria-label="Review time machine">
    <div class="face"><svg viewBox="0 0 300 320" id="tm-face" role="img" aria-label="Watch mascot whose mood follows the share of paywall complaints">
      <rect x="112" y="10" width="76" height="70" rx="18" fill="#f2ede4"/><rect x="112" y="240" width="76" height="70" rx="18" fill="#f2ede4"/>
      <rect x="62" y="60" width="176" height="196" rx="54" fill="#b9a8ff" stroke="#f2ede4" stroke-width="6" id="tm-body"/>
      <rect x="84" y="84" width="132" height="148" rx="38" fill="#fffdf8" stroke="#3b1013" stroke-width="5"/>
      <path id="tm-eyes" d="M118 140 q12 -14 24 0 M158 140 q12 -14 24 0" fill="none" stroke="#3b1013" stroke-width="6" stroke-linecap="round"/>
      <path id="tm-mouth" d="M130 170 q20 18 40 0" fill="none" stroke="#3b1013" stroke-width="6" stroke-linecap="round"/>
      <circle cx="112" cy="166" r="8" fill="#ffb5b5" id="tm-c1"/><circle cx="188" cy="166" r="8" fill="#ffb5b5" id="tm-c2"/></svg></div>
    <div>
      <h3>Review time machine · press play or drag</h3>
      <div class="ctl"><button id="tm-play" aria-label="Play">▶</button><input type="range" id="tm-s" min="0" max="9" value="0" aria-label="Half-year"><div class="when" id="tm-w">2021 H1</div></div>
      <div class="meta" id="tm-m"></div>
      <div class="thm" id="tm-t"></div>
      <div class="note">Share of that half-year's 1-2 star reviews mentioning each theme. A review can mention several.</div>
    </div>
  </section>
"""
    return h.replace('  <svg class="ribbon"', tm + '  <svg class="ribbon"', 1)


K.NOI["hero"] = _noi_hero
K.NOI["js"] += """
<script>
(function () { var X = window.__x; if (typeof D === "undefined") return;
  var keys = ["Watch faces & paywall", "Pairing & connection", "Data not syncing", "Customer support", "Notifications", "Slow, crashes, blank screens"];
  var T = document.getElementById("tm-t"), rows = {};
  keys.forEach(function (k) { X.el("div", null, k, T); var tr = X.el("div", "tr", null, T); var b = X.el("b", k === keys[0] ? "hot" : null, null, tr); var v = X.el("div", "v", "", T); rows[k] = [b, v]; });
  var s = document.getElementById("tm-s"), W = document.getElementById("tm-w"), M = document.getElementById("tm-m");
  var mouth = document.getElementById("tm-mouth"), eyes = document.getElementById("tm-eyes"), body = document.getElementById("tm-body");
  function upd() { var i = +s.value, h = D.halves[i]; W.textContent = h.half; M.textContent = "";
    X.el("span", null, "★ " + h.avg_rating.toFixed(2) + " average in the sample", M); X.el("span", null, h.reviews.toLocaleString("en-US") + " reviews", M);
    X.el("span", null, h.paywall_mentions + " mention Gold or subscriptions", M);
    keys.forEach(function (k) { var v = D.shareByHalf[k][i]; rows[k][0].style.width = Math.min(100, v * 1.4) + "%"; rows[k][1].textContent = Math.round(v) + "%"; });
    var pw = D.shareByHalf[keys[0]][i];
    if (pw > 40) { mouth.setAttribute("d", "M128 182 q22 -18 44 0"); eyes.setAttribute("d", "M116 128 l26 10 M184 128 l-26 10"); body.setAttribute("fill", "#ec4647"); }
    else if (pw > 18) { mouth.setAttribute("d", "M132 176 h36"); eyes.setAttribute("d", "M122 136 h18 M160 136 h18"); body.setAttribute("fill", "#d8e34a"); }
    else { mouth.setAttribute("d", "M130 170 q20 18 40 0"); eyes.setAttribute("d", "M118 140 q12 -14 24 0 M158 140 q12 -14 24 0"); body.setAttribute("fill", "#b9a8ff"); } }
  var timer = null, btn = document.getElementById("tm-play");
  function stop() { clearInterval(timer); timer = null; btn.textContent = "▶"; btn.setAttribute("aria-label", "Play"); }
  function play() { if (+s.value >= 9) s.value = 0; upd(); btn.textContent = "❚❚"; btn.setAttribute("aria-label", "Pause");
    timer = setInterval(function () { if (+s.value >= 9) { stop(); return; } s.value = +s.value + 1; upd(); }, 900); }
  btn.addEventListener("click", function () { timer ? stop() : play(); });
  s.addEventListener("input", function () { stop(); upd(); });
  upd();
  if (!X.reduce && "IntersectionObserver" in window) { var io = new IntersectionObserver(function (es) { if (es[0].isIntersecting) { io.disconnect(); setTimeout(play, 500); } }, { threshold: .5 });
    io.observe(document.querySelector(".tm")); } else { s.value = 9; upd(); }
})();
</script>
"""

if __name__ == "__main__":
    base = pathlib.Path(sys.argv[1])
    for n, _, _ in K.CASES:
        K.apply(n, base / n)
        print("v3", n)
