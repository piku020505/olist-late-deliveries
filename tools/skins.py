"""Gives each case page its own full visual identity: fonts, page skin, an
illustrated animated hero, the shared case-switcher nav, reading progress and
scroll reveals. Every number shown comes from that case's outputs/memo.

Usage: python tools/skins.py <folder holding the four repos>
"""
import pathlib, re, sys

CASES = [
    ("bangalore-kitchen-gap", "Delivery kitchen", "Founder's office"),
    ("olist-late-deliveries", "Late deliveries", "Strategy & ops"),
    ("instacart-habits", "Weekly habit", "Growth & CRM"),
    ("noisefit-review-roadmap", "Reviews to roadmap", "Product"),
]
GH = "https://github.com/piku020505/"
PG = "https://piku020505.github.io/"

NOISE = ("url(\"data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='240' height='240'>"
         "<filter id='n'><feTurbulence type='fractalNoise' baseFrequency='.8' numOctaves='3' stitchTiles='stitch'/>"
         "<feColorMatrix values='0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 OPA 0'/></filter>"
         "<rect width='100%25' height='100%25' filter='url(%23n)'/></svg>\")")


def noise(opacity):
    return NOISE.replace("OPA", str(opacity))


# --------------------------------------------------------------------------------------
# Shared pieces
# --------------------------------------------------------------------------------------
BASE_CSS = """
  /* ==== skin (tools/skins.py) ==== */
  html { scroll-behavior: smooth; } #evidence { scroll-margin-top: 64px; }
  .xnav { position: sticky; top: 0; z-index: 60; display: flex; align-items: center; gap: 14px; padding: 10px 18px; }
  .xnav .brand { font-weight: 800; white-space: nowrap; text-decoration: none; color: inherit; }
  .xnav .cases { display: flex; gap: 6px; overflow-x: auto; scrollbar-width: none; margin-left: auto; }
  .xnav .cases::-webkit-scrollbar { display: none; }
  .xnav .cases a { white-space: nowrap; text-decoration: none; color: inherit; padding: 7px 12px; border-radius: 999px; opacity: .78; }
  .xnav .cases a:hover { opacity: 1; }
  .xnav .cases a[aria-current] { opacity: 1; }
  .xnav .cases a small { opacity: .7; margin-left: 5px; font-weight: 400; }
  .xbar { position: absolute; left: 0; bottom: -2px; height: 3px; width: 100%; transform-origin: 0 50%; transform: scaleX(0); }
  .xhero { position: relative; overflow: hidden; }
  .xcta { display: flex; gap: 10px; flex-wrap: wrap; margin-top: 26px; }
  .xcta a { text-decoration: none; display: inline-block; transition: transform .15s; }
  .xcta a:hover { transform: translateY(-3px) rotate(-1deg); }
  .x-rv { opacity: 0; transform: translateY(28px); transition: opacity .7s ease, transform .8s cubic-bezier(.2,.8,.2,1); }
  .x-rv.x-on { opacity: 1; transform: none; }
  .xpop { opacity: 0; transform: translateY(16px) scale(.96); animation: xpop .7s cubic-bezier(.2,1.3,.4,1) forwards; }
  @keyframes xpop { to { opacity: 1; transform: none; } }
  @media (max-width: 860px) { .xnav .brand { display: none; } }
  @media (prefers-reduced-motion: reduce) { *, *::before, *::after { animation-duration: .001s !important; animation-iteration-count: 1 !important; transition: none !important; }
    .x-rv, .xpop { opacity: 1 !important; transform: none !important; } }
  @media print { .xnav { display: none; } .x-rv { opacity: 1; transform: none; } }
"""

BASE_JS = """
<script>
/* skin: nav progress, reveals and hero (tools/skins.py) */
(function () {
  var reduce = window.matchMedia && matchMedia("(prefers-reduced-motion: reduce)").matches;
  window.__x = { reduce: reduce,
    later: function (fn, ms) { if (reduce) fn(); else setTimeout(fn, ms); },
    count: function (el, to, dec, ms, suf) {
      var f = function (v) { return v.toLocaleString("en-US", { minimumFractionDigits: dec, maximumFractionDigits: dec }) + (suf || ""); };
      if (reduce) { el.textContent = f(to); return; }
      var t0 = null; requestAnimationFrame(function st(t) { if (!t0) t0 = t; var p = Math.min(1, (t - t0) / ms);
        el.textContent = f(to * (1 - Math.pow(1 - p, 3))); if (p < 1) requestAnimationFrame(st); }); },
    svg: function (tag, attrs, parent) { var e = document.createElementNS("http://www.w3.org/2000/svg", tag);
      for (var k in attrs) e.setAttribute(k, attrs[k]); if (parent) parent.appendChild(e); return e; },
    el: function (tag, cls, txt, parent) { var e = document.createElement(tag); if (cls) e.className = cls;
      if (txt != null) e.textContent = txt; if (parent) parent.appendChild(e); return e; } };
  var bar = document.querySelector(".xbar");
  function onScroll() { var h = document.documentElement, m = h.scrollHeight - h.clientHeight;
    if (bar) bar.style.transform = "scaleX(" + (m > 0 ? Math.min(1, h.scrollTop / m) : 0) + ")"; }
  addEventListener("scroll", onScroll, { passive: true }); onScroll();
  document.addEventListener("DOMContentLoaded", function () {
    var items = document.querySelectorAll(".wrap > *:not(script):not(style)");
    if (!reduce && "IntersectionObserver" in window) {
      var io = new IntersectionObserver(function (es) { es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add("x-on"); io.unobserve(e.target); } }); },
        { rootMargin: "0px 0px -6% 0px", threshold: 0.03 });
      items.forEach(function (it) { it.classList.add("x-rv"); io.observe(it); });
    }
  });
})();
</script>
"""


def nav_html(name):
    pills = "".join(
        f'<a href="{PG}{n}/"' + (' aria-current="page"' if n == name else "") + f'>{t}<small>{r}</small></a>'
        for n, t, r in CASES)
    return (f'<nav class="xnav" aria-label="Case studies"><a class="brand" href="https://case-files-pravin.vercel.app/">CASE FILES · Pravin Kumar Mahato</a>'
            f'<div class="cases">{pills}</div><div class="xbar"></div></nav>')


def ctas(name, cls=""):
    return (f'<div class="xcta {cls}"><a class="c1" href="#evidence">See the evidence ↓</a>'
            f'<a class="c2" href="{GH}{name}/blob/main/memo.md">Read the memo</a>'
            f'<a class="c3" href="{GH}{name}">Code &amp; data</a></div>')


# --------------------------------------------------------------------------------------
# 1. Bangalore: Indian watercolour kitchen
# --------------------------------------------------------------------------------------
BLR = dict(
fonts="Rozha+One&family=Kalam:wght@400;700&family=Mukta:wght@400;600;700",
hide=".wrap > .kicker, .wrap > h1, .wrap > .lede",
css="""
  :root, :root:root { color-scheme: light; --paper: #f3e7d1; --card: #fbf4e6; --ink: #2b1d14; --ink2: #6b5646; --rule: #dcc9a8;
    --grid: #e8dac0; --muted: #bba78a; --hi: #1f6f78; --hi-soft: #dcefee; --track: #eadcc2;
    --seq-0: #e2f0ef; --seq-1: #9fd0cf; --seq-2: #3f9a9e; --seq-3: #1f6f78; --seq-4: #124a50; }
  @media (prefers-color-scheme: dark) { :root, :root:root { color-scheme: light; --paper: #f3e7d1; --card: #fbf4e6; --ink: #2b1d14; --ink2: #6b5646;
    --rule: #dcc9a8; --grid: #e8dac0; --muted: #bba78a; --hi: #1f6f78; --hi-soft: #dcefee; --track: #eadcc2;
    --seq-0: #e2f0ef; --seq-1: #9fd0cf; --seq-2: #3f9a9e; --seq-3: #1f6f78; --seq-4: #124a50; } }
  body { background: var(--paper) NOISE; font-family: Mukta, "Segoe UI", sans-serif; }
  h2 { font-family: "Rozha One", Georgia, serif !important; font-weight: 400 !important; font-size: 32px !important; position: relative; display: inline-block; }
  h2::after { content: ""; position: absolute; left: -4px; right: -8px; bottom: 2px; height: 10px; z-index: -1; border-radius: 40% 60% 50% 50%;
    background: #e9a93a; opacity: .45; transform: rotate(-.6deg); }
  .card, .tile { border-radius: 255px 14px 225px 14px / 14px 225px 14px 255px !important; border: 2px solid #3b2a1e !important; background: var(--card) !important;
    box-shadow: 5px 6px 0 rgba(59,42,30,.18); }
  .tiles { gap: 14px !important; background: none !important; border: 0 !important; }
  .tile .n { font-family: "Rozha One", Georgia, serif !important; color: #b4472a; }
  .xnav { background: #2b1d14; color: #f3e7d1; font: 600 13.5px Mukta, sans-serif; border-bottom: 3px solid #e9a93a; }
  .xnav .cases a[aria-current] { background: #e9a93a; color: #2b1d14; }
  .xbar { background: #c2502a; }
  .bh { background: #f0dcb8 NOISE2; padding: 54px 24px 0; }
  .bh-in { max-width: 1180px; margin: 0 auto; display: grid; grid-template-columns: minmax(0, .95fr) minmax(0, 1.05fr); gap: 40px; align-items: end; }
  .bh-k { font: 700 15px Kalam, cursive; color: #1f6f78; letter-spacing: .02em; }
  .bh-k b { background: #1f6f78; color: #fbf4e6; padding: 3px 10px; border-radius: 4px 12px 4px 12px; margin-right: 8px; font-weight: 700; }
  .bh h1 { font-family: "Rozha One", Georgia, serif; font-weight: 400; font-size: clamp(40px, 5.4vw, 70px); line-height: 1.02; margin: 18px 0 10px; color: #2b1d14; }
  .bh h1 span { color: #b4472a; display: block; }
  .bh .tr { font: 400 20px/1.35 Kalam, cursive; color: #6b5646; margin: 0 0 18px; }
  .bh .sub { font-size: 17.5px; line-height: 1.6; color: #4a382b; max-width: 540px; margin: 0; }
  .bh .xcta a { font: 700 15px Mukta, sans-serif; padding: 12px 18px; border: 2px solid #2b1d14; color: #2b1d14; background: #fbf4e6;
    border-radius: 14px 4px 14px 4px; box-shadow: 4px 4px 0 #2b1d14; }
  .bh .xcta a.c1 { background: #c2502a; color: #fff8ec; }
  .bh-art { position: relative; }
  .bh-art svg { width: 100%; height: auto; display: block; filter: drop-shadow(0 18px 24px rgba(59,42,30,.25)); }
  .bh-note { position: absolute; font: 700 17px/1.15 Kalam, cursive; color: #2b1d14; background: #fff4cf; padding: 10px 12px 12px;
    box-shadow: 3px 4px 0 rgba(0,0,0,.15); transform: rotate(-4deg); border: 1.5px solid #3b2a1e; }
  .bh-note small { display: block; font-weight: 400; font-size: 14px; }
  .bh-note.n1 { left: 3%; top: 4%; } .bh-note.n2 { right: 2%; top: 49%; transform: rotate(3deg); background: #e3f3f1; }
  .bh-band { margin: 34px -24px 0; background: #6f9fb0 NOISE2; border-top: 3px solid #2b1d14; padding: 26px 24px 30px; }
  .bh-band div { max-width: 1180px; margin: 0 auto; display: flex; align-items: baseline; gap: 26px; flex-wrap: wrap; }
  .bh-band b { font: 700 clamp(30px, 4vw, 50px)/1.05 Mukta, sans-serif; color: #1e1a17; letter-spacing: -.01em; }
  .bh-band span { font-size: 17px; color: #10262d; max-width: 520px; }
  .dabba { opacity: 0; transform: translateY(-60px); transition: opacity .3s, transform .6s cubic-bezier(.3,1.5,.5,1); transform-box: fill-box; }
  .dabba.on { opacity: 1; transform: none; }
  .star { opacity: 0; transition: opacity .5s; } .star.on { opacity: 1; animation: twinkle 1.6s ease-in-out infinite; transform-box: fill-box; transform-origin: center; }
  @keyframes twinkle { 50% { transform: scale(1.25) rotate(12deg); } }
  @media (max-width: 860px) { .bh-in { grid-template-columns: 1fr; } .bh-note { font-size: 14px; } }
""".replace("NOISE2", noise(.10)).replace("NOISE", noise(.07)),
hero=lambda name: f"""<header class="xhero bh" id="top">
  <div class="bh-in">
    <div class="xpop">
      <div class="bh-k"><b>Ghar ka hisaab</b>Founder's office case · 9,355 Zomato delivery outlets</div>
      <h1>Kalyan Nagar mein achha Kerala khana?<span>30 options. Ek bhi 4.0+ nahi.</span></h1>
      <p class="tr">“Good Kerala food in Kalyan Nagar? 30 places deliver there. Not one is rated 4.0 or higher.”</p>
      <p class="sub">If we open one delivery-only kitchen in Bangalore, where should it be and what should it sell? The data points to a two-brand kitchen in Kalyan Nagar + Kammanahalli, selling Kerala meals and rolls.</p>
      {ctas(name)}
    </div>
    <div class="bh-art xpop" style="animation-delay:.15s">
      <svg id="shelf" viewBox="0 0 600 520" role="img" aria-label="Kitchen shelves: 30 steel dabbas for the Kerala outlets delivering to Kalyan Nagar, none rated 4.0 or higher; 32 jars for the roll outlets, one rated 4.0 or higher."></svg>
      <div class="bh-note n1">Kerala khana<small>30 dabbe · 0 rated 4.0+</small></div>
      <div class="bh-note n2">Rolls<small>32 jars · sirf 1 rated 4.0+</small></div>
    </div>
  </div>
  <div class="bh-band"><div><b>Demand hai. Quality nahi.</b><span>Those 62 outlets have collected <strong id="blr-r">6,144</strong> ratings between them, so people are ordering. Only one of them is rated 4.0+.</span></div></div>
</header>
""",
js="""
<script>
(function () { var X = window.__x, S = document.getElementById("shelf"); if (!S) return;
  var defs = X.svg("defs", {}, S);
  var f = X.svg("filter", { id: "wc", x: "-5%", y: "-5%", width: "110%", height: "110%" }, defs);
  X.svg("feTurbulence", { type: "fractalNoise", baseFrequency: ".035", numOctaves: "3", result: "t" }, f);
  X.svg("feDisplacementMap", { in: "SourceGraphic", in2: "t", scale: "6" }, f);
  var g1 = X.svg("linearGradient", { id: "steel", x1: 0, x2: 1 }, defs);
  [["0", "#7d8288"], [".45", "#e4e7ea"], ["1", "#8a8f95"]].forEach(function (s) { X.svg("stop", { offset: s[0], "stop-color": s[1] }, g1); });
  // wall + window + towel
  X.svg("rect", { x: 0, y: 0, width: 600, height: 520, rx: 22, fill: "#7a4a2c", filter: "url(#wc)" }, S);
  X.svg("rect", { x: 14, y: 14, width: 572, height: 492, rx: 16, fill: "#8d5a36", filter: "url(#wc)" }, S);
  X.svg("rect", { x: 30, y: 26, width: 120, height: 92, rx: 6, fill: "#9fd3c7", stroke: "#1f6f78", "stroke-width": 6, filter: "url(#wc)" }, S);
  X.svg("path", { d: "M90 26 V118 M30 72 H150", stroke: "#1f6f78", "stroke-width": 5 }, S);
  X.svg("path", { d: "M44 112 q12 -40 34 -60 q6 26 -8 60 z M100 114 q10 -46 36 -62 q2 30 -14 62z", fill: "#3f8a3a", opacity: .85 }, S);
  X.svg("rect", { x: 520, y: 20, width: 46, height: 110, fill: "#f6ecd6", filter: "url(#wc)" }, S);
  [40, 52, 98, 110].forEach(function (y) { X.svg("rect", { x: 520, y: y, width: 46, height: 5, fill: "#c2502a" }, S); });
  function plank(y) {
    X.svg("rect", { x: 20, y: y, width: 560, height: 18, fill: "#4a2a17", filter: "url(#wc)" }, S);
    var d = "M20 " + (y + 18); for (var x = 20; x < 580; x += 20) d += " q10 14 20 0"; X.svg("path", { d: d, fill: "#e9d3ad", stroke: "#4a2a17", "stroke-width": 2 }, S);
  }
  plank(250); plank(478);
  var dabbas = [], jars = [];
  // 30 steel dabbas (Kerala outlets): 2 rows of 15 on the top shelf
  for (var i = 0; i < 30; i++) { var r = Math.floor(i / 15), c = i % 15, x = 34 + c * 36.5, y = 250 - (r ? 46 : 92);
    var g = X.svg("g", { class: "dabba" }, S);
    X.svg("rect", { x: x, y: y + 8, width: 30, height: 38, rx: 4, fill: "url(#steel)", stroke: "#4b5056", "stroke-width": 1.4 }, g);
    X.svg("ellipse", { cx: x + 15, cy: y + 8, rx: 16, ry: 5, fill: "#c9cdd2", stroke: "#4b5056", "stroke-width": 1.4 }, g);
    X.svg("rect", { x: x + 11, y: y + 1, width: 8, height: 5, rx: 2, fill: "#6f747a" }, g);
    var t = X.svg("title", {}, g); t.textContent = "Kerala outlet delivering to Kalyan Nagar: rated below 4.0 or not rated";
    dabbas.push(g); }
  // 32 achaar jars (roll outlets): 2 rows of 16 on the bottom shelf
  var glazes = ["#d9a441", "#b4472a", "#2f6f9f", "#e7c76b"];
  for (var j = 0; j < 32; j++) { var rr = Math.floor(j / 16), cc = j % 16, xx = 30 + cc * 34.5, yy = 478 - (rr ? 50 : 100);
    var gg = X.svg("g", { class: "dabba" }, S), hit = (j === 23);
    X.svg("path", { d: "M" + (xx + 4) + " " + (yy + 14) + " q-6 16 0 34 h22 q6 -18 0 -34 z", fill: hit ? "#f2c230" : "#f4ead3", stroke: "#3b2a1e", "stroke-width": 1.4 }, gg);
    X.svg("rect", { x: xx + 6, y: yy + 6, width: 18, height: 9, rx: 2, fill: hit ? "#b4472a" : glazes[j % 4], stroke: "#3b2a1e", "stroke-width": 1.2 }, gg);
    X.svg("circle", { cx: xx + 15, cy: yy + 32, r: 5, fill: "none", stroke: hit ? "#b4472a" : glazes[(j + 1) % 4], "stroke-width": 2 }, gg);
    var tt = X.svg("title", {}, gg); tt.textContent = hit ? "Roll outlet rated 4.0+ (the only one)" : "Roll outlet: rated below 4.0 or not rated";
    if (hit) { var st = X.svg("path", { class: "star", d: "M" + (xx + 15) + " " + (yy - 22) + " l4 9 10 1 -8 6 3 10 -9 -6 -9 6 3 -10 -8 -6 10 -1z", fill: "#f2c230", stroke: "#3b2a1e", "stroke-width": 1.2 }, S); jars.star = st; }
    jars.push(gg); }
  dabbas.concat(jars).forEach(function (d, k) { X.later(function () { d.classList.add("on"); }, 300 + k * 32); });
  X.later(function () { if (jars.star) jars.star.classList.add("on"); }, 300 + 62 * 32 + 200);
  var r = document.getElementById("blr-r"); if (r) X.later(function () { X.count(r, 6144, 0, 1600); }, 700);
})();
</script>
""")

# --------------------------------------------------------------------------------------
# 2. Olist: retro pixel / Y2K desktop collage
# --------------------------------------------------------------------------------------
OLI = dict(
fonts="Archivo+Black&family=VT323&family=Space+Grotesk:wght@400;500;700",
hide=".wrap > .tag, .wrap > h1, .wrap > .lede, .wrap > .kpis, .wrap > .rec",
css="""
  :root, :root:root { color-scheme: light; --bg: #efe6cf; --panel: #fbf6e8; --line: #1d1d1b; --ink: #1d1d1b; --ink2: #5d584c; --grid: #e3dac2;
    --blue: #257de0; --orange: #e76624; --muted: #c3bba5; }
  @media (prefers-color-scheme: dark), (prefers-color-scheme: light) { :root, :root:root { color-scheme: light; --bg: #efe6cf; --panel: #fbf6e8; --line: #1d1d1b;
    --ink: #1d1d1b; --ink2: #5d584c; --grid: #e3dac2; --blue: #257de0; --orange: #e76624; --muted: #c3bba5; } }
  body { background: #efe6cf NOISE; font-family: "Space Grotesk", system-ui, sans-serif; }
  h2 { font-family: "Archivo Black", Impact, sans-serif !important; font-weight: 400 !important; font-size: 30px !important; letter-spacing: -.01em; text-transform: uppercase; }
  .panel, .kpi, .lever, .sim { border: 2.5px solid #1d1d1b !important; border-radius: 6px !important; box-shadow: 7px 7px 0 #1d1d1b !important; background: #fbf6e8 !important; position: relative; }
  .panel { padding-top: 40px !important; }
  .panel::before { content: "■ ■ ■   DATA.EXE"; position: absolute; left: 0; right: 0; top: 0; height: 26px; padding: 5px 10px; box-sizing: border-box;
    background: #1d1d1b; color: #f4d03f; font: 16px/16px VT323, monospace; letter-spacing: .12em; }
  .kpi .n { font-family: VT323, monospace !important; font-size: 52px !important; color: #e76624; }
  .rec { border-left: 0 !important; background: #f4d03f !important; border: 2.5px solid #1d1d1b !important; box-shadow: 7px 7px 0 #1d1d1b; padding: 16px 18px !important; border-radius: 6px; }
  .xnav { background: #1d1d1b; color: #f4d03f; font: 20px VT323, monospace; letter-spacing: .04em; border-bottom: 3px solid #e76624; }
  .xnav .cases a { border-radius: 0; } .xnav .cases a[aria-current] { background: #f4d03f; color: #1d1d1b; }
  .xbar { background: linear-gradient(90deg, #e94b3c, #f4a52b, #f4d03f, #3fae58, #2f7de1, #8b4fd8); height: 4px; }
  .oh { background: #1d1d1b NOISE2; padding: 40px 22px 54px; color: #1d1d1b; }
  .oh-grid { max-width: 1180px; margin: 0 auto; display: grid; grid-template-columns: 1.55fr 1fr; grid-auto-rows: auto; gap: 18px; }
  .oh-p { border-radius: 14px; position: relative; overflow: hidden; background-image: NOISE3; }
  .oh-id { background-color: #efe6cf; padding: 22px; display: grid; grid-template-columns: 150px 1fr; gap: 20px; }
  .oh-ph { background: linear-gradient(160deg, #f4a52b, #e94b3c 60%, #8b4fd8); border-radius: 8px; display: grid; place-items: center; min-height: 170px; position: relative; }
  .oh-ph span { position: absolute; bottom: 8px; left: 8px; right: 8px; background: #fbf6e8; font: 15px VT323, monospace; text-align: center; border: 2px solid #1d1d1b; transform: rotate(-3deg); }
  .oh-id h1 { font: 400 clamp(30px, 3.6vw, 46px)/.98 "Archivo Black", Impact, sans-serif; margin: 0 0 10px; letter-spacing: -.02em; }
  .oh-id p { margin: 0 0 12px; font-size: 14.5px; line-height: 1.45; color: #3b382f; }
  .oh-tb { border: 2px solid #1d1d1b; border-collapse: collapse; width: 100%; font: 18px/1.1 VT323, monospace; }
  .oh-tb td { border: 2px solid #1d1d1b; padding: 4px 8px; } .oh-tb td:first-child { color: #6b6457; width: 38%; }
  .oh-rb { background: conic-gradient(from 200deg at 30% 120%, #e94b3c, #f4a52b, #f4d03f, #3fae58, #2f7de1, #8b4fd8, #e94b3c); padding: 22px;
    display: flex; flex-direction: column; justify-content: flex-end; min-height: 240px; }
  .oh-rb b { font: 400 clamp(38px, 4.6vw, 64px)/.92 "Archivo Black", Impact, sans-serif; color: #1d1d1b; mix-blend-mode: multiply; letter-spacing: -.02em; }
  .oh-rb small { font: 20px VT323, monospace; margin-top: 8px; }
  .oh-y { grid-column: 1 / -1; background-color: #f4d03f; padding: 26px 28px; display: grid; grid-template-columns: 1fr 380px; gap: 22px; align-items: center; }
  .oh-y h2 { font: 400 clamp(36px, 5vw, 70px)/.95 "Archivo Black", Impact, sans-serif !important; margin: 0; text-transform: none; }
  .oh-y h2 em { font-style: normal; color: #e76624; -webkit-text-stroke: 2px #1d1d1b; }
  .oh-y p { font-size: 17px; line-height: 1.5; margin: 14px 0 0; max-width: 560px; }
  .oh-y svg { width: 100%; height: auto; display: block; }
  .oh-o { background-color: #f4a52b; padding: 22px; } .oh-g { background-color: #7cc576; padding: 22px; }
  .oh-o h3, .oh-g h3 { font: 400 34px/1 "Archivo Black", Impact, sans-serif; margin: 0 0 10px; }
  .oh-big { font: 64px/1 VT323, monospace; } .oh-big small { font-size: 28px; }
  .oh-o p, .oh-g p { margin: 8px 0 0; font-size: 15px; line-height: 1.45; }
  .oh .xcta a { font: 22px VT323, monospace; padding: 8px 16px; background: #fbf6e8; border: 2.5px solid #1d1d1b; box-shadow: 4px 4px 0 #1d1d1b; color: #1d1d1b; border-radius: 0; }
  .oh .xcta a.c1 { background: #e76624; color: #fff; }
  .blink { animation: blink 1s steps(1) infinite; } @keyframes blink { 50% { opacity: 0; } }
  @media (max-width: 860px) { .oh-grid, .oh-y { grid-template-columns: 1fr; } .oh-id { grid-template-columns: 1fr; } .oh-ph { min-height: 120px; } }
""".replace("NOISE3", noise(.16)).replace("NOISE2", noise(.20)).replace("NOISE", noise(.10)),
hero=lambda name: f"""<header class="xhero oh" id="top">
  <div class="oh-grid">
    <div class="oh-p oh-id xpop">
      <div class="oh-ph" aria-hidden="true"><svg viewBox="0 0 64 40" width="120" shape-rendering="crispEdges">
        <rect x="4" y="10" width="34" height="18" fill="#fbf6e8"/><rect x="38" y="16" width="16" height="12" fill="#fbf6e8"/><rect x="42" y="18" width="8" height="5" fill="#2f7de1"/>
        <rect x="8" y="28" width="8" height="8" fill="#1d1d1b"/><rect x="42" y="28" width="8" height="8" fill="#1d1d1b"/><rect x="8" y="14" width="26" height="3" fill="#e76624"/></svg>
        <span>LATE TRUCK, DAY 26</span></div>
      <div><h1>What late deliveries really cost a marketplace</h1>
        <p>A strategy &amp; ops case: how much late deliveries hurt, where they come from, and which fix to fund first.</p>
        <table class="oh-tb"><tr><td>DATASET</td><td>Olist, Brazil</td></tr><tr><td>ORDERS</td><td>96,470 delivered</td></tr>
        <tr><td>PERIOD</td><td>2016 → 2018</td></tr><tr><td>VERDICT</td><td>Fix the carrier, not the promise<span class="blink">_</span></td></tr></table></div>
    </div>
    <div class="oh-p oh-rb xpop" style="animation-delay:.1s"><b>Hello, 96,470 orders.</b><small>C:\\OLIST&gt; run diagnosis.exe</small></div>
    <div class="oh-p oh-y xpop" style="animation-delay:.2s">
      <div><h2>Late orders are <em>6.8%</em> of deliveries and <em>32.5%</em> of all 1&#8209;2★ reviews.</h2>
        <p>The delay sits with the carrier. It came in two peak waves, and Rio de Janeiro took the worst of both. Fund a peak-season carrier plan first, enforce seller handovers alongside it, and don't pad delivery promises.</p>
        {ctas(name)}</div>
      <svg id="crt" viewBox="0 0 380 330" role="img" aria-label="Retro computer screen: 6.8% of delivered orders were late, but late orders account for 32.5% of all 1 to 2 star reviews."></svg>
    </div>
    <div class="oh-p oh-o xpop" style="animation-delay:.3s"><h3>Review score</h3><div class="oh-big"><span id="o-l">2.27</span>★ <small>late</small></div>
      <div class="oh-big"><span id="o-o">4.29</span>★ <small>on time</small></div><p>Average review for late orders against on-time ones.</p></div>
    <div class="oh-p oh-g xpop" style="animation-delay:.4s"><h3>With the carrier</h3><div class="oh-big"><span id="o-c">26.2</span> <small>days, late orders</small></div>
      <div class="oh-big">7.0 <small>days, on time</small></div><p>Median time in transit. Seller handling is 3.05 against 1.76 days, so the carrier is where the delay builds up.</p></div>
  </div>
</header>
""",
js="""
<script>
(function () { var X = window.__x, S = document.getElementById("crt"); if (!S) return;
  var px = function (x, y, w, h, c, p) { return X.svg("rect", { x: x, y: y, width: w, height: h, fill: c }, p || S); };
  S.setAttribute("shape-rendering", "crispEdges");
  px(20, 10, 340, 250, "#1d1d1b"); px(26, 16, 328, 238, "#d8cfb6"); px(40, 28, 300, 200, "#1d1d1b");
  px(46, 34, 288, 188, "#14301c"); px(150, 260, 80, 18, "#1d1d1b"); px(156, 260, 68, 12, "#c9bfa4"); px(90, 278, 200, 34, "#1d1d1b"); px(96, 284, 188, 22, "#d8cfb6");
  for (var k = 0; k < 9; k++) px(104 + k * 20, 290, 14, 10, "#b8ad90");
  px(300, 236, 14, 8, "#3fae58");
  var title = X.svg("text", { x: 56, y: 56, fill: "#7CFC8A", "font-family": "VT323, monospace", "font-size": 20 }, S);
  var big = X.svg("text", { x: 56, y: 206, fill: "#f4d03f", "font-family": "VT323, monospace", "font-size": 40 }, S);
  var cells = [];
  for (var i = 0; i < 100; i++) { var c = px(186 + (i % 10) * 14, 66 + Math.floor(i / 10) * 14, 11, 11, "#2c5236"); cells.push(c); }
  var frames = [["ALL ORDERS: LATE", 7, 6.8], ["1-2★ REVIEWS: FROM LATE", 33, 32.5]], fi = 0;
  function show() { var fr = frames[fi]; title.textContent = "> " + fr[0];
    cells.forEach(function (c, i) { c.setAttribute("fill", "#2c5236"); });
    for (var i = 0; i < fr[1]; i++) (function (n) { X.later(function () { cells[n].setAttribute("fill", "#e76624"); }, n * 30); })(i);
    var o = { v: 0 }; X.count(big, fr[2], 1, 900, "%");
    fi = (fi + 1) % frames.length; }
  show(); if (!X.reduce) setInterval(show, 4200);
  X.later(function () { X.count(document.getElementById("o-c"), 26.2, 1, 1400); X.count(document.getElementById("o-l"), 2.27, 2, 1400); X.count(document.getElementById("o-o"), 4.29, 2, 1400); }, 500);
})();
</script>
""")

# --------------------------------------------------------------------------------------
# 3. Instacart: psychedelic groovy rainbow + habit machine
# --------------------------------------------------------------------------------------
INS = dict(
fonts="Shrikhand&family=Poppins:wght@400;500;600;700",
hide=".wrap > .pill, .wrap > h1, .wrap > .lede, .wrap > .journey",
css="""
  :root, :root:root { color-scheme: light; --bg: #f4ecdc; --card: #fffaf0; --ink: #221d2b; --ink2: #5e566a; --line: #2a2433; --grid: #ece3d2;
    --g: #008a17; --t: #00b894; --t-soft: #c9efe5; --muted: #cfc6b4; --chip: #efe6d4; }
  @media (prefers-color-scheme: dark) { :root, :root:root { color-scheme: light; --bg: #f4ecdc; --card: #fffaf0; --ink: #221d2b; --ink2: #5e566a; --line: #2a2433;
    --grid: #ece3d2; --g: #008a17; --t: #00b894; --t-soft: #c9efe5; --muted: #cfc6b4; --chip: #efe6d4; } }
  body { background: #f4ecdc NOISE; font-family: Poppins, system-ui, sans-serif; }
  h2 { font-family: Shrikhand, Georgia, serif !important; font-weight: 400 !important; font-size: 28px !important; color: #2a2433; }
  section { border: 2.5px solid #2a2433 !important; border-radius: 28px !important; box-shadow: 0 8px 0 #2a2433 !important; background: #fffaf0 !important; }
  .xnav { background: #221d2b; color: #f4ecdc; font: 600 13.5px Poppins, sans-serif; }
  .xnav .cases a[aria-current] { background: #f4ecdc; color: #221d2b; }
  .xbar { background: linear-gradient(90deg, #f05d8c, #f6a33b, #f7d14c, #8e7cf0, #4f9be8); }
  .ih { background: #221d2b; color: #f4ecdc; padding: 0; }
  .ih-sky { position: relative; min-height: 640px; padding: 60px 24px 120px; overflow: hidden; }
  .ih-sky svg.rib { position: absolute; inset: 0; width: 100%; height: 100%; }
  .rib path { fill: none; stroke-linecap: round; stroke-dasharray: 3200; stroke-dashoffset: 3200; animation: draw 3.2s cubic-bezier(.4,0,.2,1) forwards; }
  @keyframes draw { to { stroke-dashoffset: 0; } }
  .ih-c { position: relative; max-width: 980px; margin: 0 auto; text-align: center; }
  .ih-k { display: inline-block; background: rgba(34,29,43,.86); padding: 6px 14px; border-radius: 999px; font: 600 14px Poppins, sans-serif; letter-spacing: .14em; text-transform: uppercase; color: #f7d14c; }
  .ih h1 { font: 400 clamp(64px, 11vw, 150px)/.9 Shrikhand, Georgia, serif; margin: 14px 0 6px; color: #fbf1dd;
    text-shadow: 4px 4px 0 #f05d8c, 8px 8px 0 #f6a33b, 12px 12px 0 #8e7cf0; }
  .ih h1 small { display: block; font-size: .36em; text-shadow: 3px 3px 0 #f05d8c; margin-top: 10px; }
  .ih .sub { font-size: 18px; line-height: 1.6; max-width: 660px; margin: 26px auto 0; color: #f4ecdc; background: rgba(34,29,43,.86); padding: 14px 20px; border-radius: 18px; }
  .ih .xcta { justify-content: center; }
  .ih .xcta a { font: 600 15px Poppins, sans-serif; padding: 12px 22px; border-radius: 999px; background: #fbf1dd; color: #221d2b; border: 2.5px solid #221d2b; box-shadow: 0 5px 0 #f05d8c; }
  .ih .xcta a.c1 { background: #f7d14c; }
  .moon { position: absolute; left: 7%; top: 70px; } .daisy { position: absolute; right: 6%; top: 260px; animation: sway 4s ease-in-out infinite; transform-origin: 50% 100%; }
  @keyframes sway { 50% { transform: rotate(6deg); } }
  .spark { position: absolute; color: #f7d14c; font-size: 22px; animation: tw 2.4s ease-in-out infinite; }
  @keyframes tw { 50% { opacity: .2; transform: scale(.6) rotate(45deg); } }
  .ih-land { background: #f4ecdc NOISE; color: #221d2b; border-radius: 50% 50% 0 0 / 80px 80px 0 0; margin-top: -90px; position: relative; padding: 70px 24px 60px; }
  .ih-land h2 { text-align: center; font-size: clamp(34px, 5vw, 56px) !important; margin: 0 0 6px; }
  .ih-land > p { text-align: center; color: #5e566a; margin: 0 auto 28px; max-width: 620px; }
  .tix { display: flex; gap: 18px; justify-content: center; flex-wrap: wrap; margin-bottom: 34px; }
  .tix div { background: #fffaf0; border: 2.5px solid #221d2b; border-radius: 18px; padding: 16px 26px 14px; text-align: center; min-width: 240px; position: relative; box-shadow: 0 6px 0 #221d2b; }
  .tix div::before, .tix div::after { content: ""; position: absolute; top: 50%; width: 20px; height: 20px; margin-top: -10px; background: #f4ecdc; border: 2.5px solid #221d2b; border-radius: 50%; }
  .tix div::before { left: -12px; clip-path: inset(0 0 0 50%); } .tix div::after { right: -12px; clip-path: inset(0 50% 0 0); }
  .tix b { display: block; font: 400 56px/1 Shrikhand, serif; } .tix .a b { color: #008a17; } .tix .b b { color: #9a8f80; }
  .tix span { font-size: 14px; color: #5e566a; }
  .mach { max-width: 1100px; margin: 0 auto; position: relative; }
  .mach svg { position: absolute; inset: 0; width: 100%; height: 100%; z-index: 0; }
  .pipe { fill: none; stroke: #221d2b; stroke-width: 18; stroke-linecap: round; } .pipe2 { fill: none; stroke: #fffaf0; stroke-width: 11; stroke-linecap: round; }
  .flow { fill: none; stroke: #f6a33b; stroke-width: 5; stroke-dasharray: 2 22; stroke-linecap: round; animation: flow 1.2s linear infinite; }
  @keyframes flow { to { stroke-dashoffset: -24; } }
  .st { position: relative; z-index: 1; display: grid; grid-template-columns: repeat(4, 1fr); gap: 22px; }
  .st div { background: #fffaf0; border: 2.5px solid #221d2b; border-radius: 22px; padding: 18px; box-shadow: 0 6px 0 #221d2b; }
  .st i { font: 400 34px/1 Shrikhand, serif; font-style: normal; display: inline-grid; place-items: center; width: 52px; height: 52px; border-radius: 50%;
    border: 2.5px solid #221d2b; margin-bottom: 10px; }
  .st div:nth-child(1) i { background: #f05d8c; } .st div:nth-child(2) i { background: #f6a33b; } .st div:nth-child(3) i { background: #8e7cf0; } .st div:nth-child(4) i { background: #4f9be8; }
  .st b { display: block; font-size: 16px; margin-bottom: 4px; } .st span { font-size: 14px; color: #5e566a; line-height: 1.45; display: block; }
  @media (max-width: 860px) { .st { grid-template-columns: 1fr 1fr; } .daisy, .moon { transform: scale(.6); } .ih-sky { min-height: 560px; } }
""".replace("NOISE", noise(.08)),
hero=lambda name: f"""<header class="xhero ih" id="top">
  <div class="ih-sky">
    <svg class="rib" viewBox="0 0 1400 700" preserveAspectRatio="xMidYMid slice" aria-hidden="true">
      <path d="M-50 620 C 200 380, 380 700, 620 470 S 900 120, 1120 260 S 1350 120, 1460 40" stroke="#4f9be8" stroke-width="30"/>
      <path d="M-50 590 C 200 350, 380 670, 620 440 S 900 90, 1120 230 S 1350 90, 1460 10" stroke="#8e7cf0" stroke-width="30" style="animation-delay:.12s"/>
      <path d="M-50 560 C 200 320, 380 640, 620 410 S 900 60, 1120 200 S 1350 60, 1460 -20" stroke="#f05d8c" stroke-width="30" style="animation-delay:.24s"/>
      <path d="M-50 530 C 200 290, 380 610, 620 380 S 900 30, 1120 170 S 1350 30, 1460 -50" stroke="#f6a33b" stroke-width="30" style="animation-delay:.36s"/>
      <path d="M-50 500 C 200 260, 380 580, 620 350 S 900 0, 1120 140 S 1350 0, 1460 -80" stroke="#f7d14c" stroke-width="30" style="animation-delay:.48s"/>
    </svg>
    <svg class="moon" width="110" height="110" viewBox="0 0 110 110" aria-hidden="true"><circle cx="55" cy="55" r="46" fill="#f7d14c" stroke="#221d2b" stroke-width="4"/>
      <circle cx="40" cy="50" r="5" fill="#221d2b"/><circle cx="66" cy="50" r="5" fill="#221d2b"/><path d="M40 68 q14 12 28 0" fill="none" stroke="#221d2b" stroke-width="4" stroke-linecap="round"/>
      <circle cx="72" cy="28" r="6" fill="#e9bb35"/><circle cx="30" cy="78" r="4" fill="#e9bb35"/></svg>
    <svg class="daisy" width="150" height="230" viewBox="0 0 150 230" aria-hidden="true"><path d="M75 120 V225" stroke="#3fae58" stroke-width="8"/>
      <path d="M75 190 q-40 -10 -50 -40 q36 0 50 30z" fill="#3fae58" stroke="#221d2b" stroke-width="3"/>
      <g stroke="#221d2b" stroke-width="3" fill="#fffaf0">{''.join(f'<ellipse cx="75" cy="40" rx="15" ry="32" transform="rotate({a} 75 72)"/>' for a in range(0, 360, 36))}</g>
      <circle cx="75" cy="72" r="24" fill="#f7d14c" stroke="#221d2b" stroke-width="3"/><circle cx="67" cy="68" r="3.5" fill="#221d2b"/><circle cx="83" cy="68" r="3.5" fill="#221d2b"/>
      <path d="M66 79 q9 8 18 0" fill="none" stroke="#221d2b" stroke-width="3" stroke-linecap="round"/></svg>
    <span class="spark" style="left:22%;top:40px">✦</span><span class="spark" style="left:78%;top:90px;animation-delay:.6s">✦</span>
    <span class="spark" style="left:12%;top:300px;animation-delay:1.1s">✦</span><span class="spark" style="left:88%;top:470px;animation-delay:1.6s">✦</span>
    <span class="spark" style="left:60%;top:30px;animation-delay:.3s;font-size:14px">✦</span>
    <div class="ih-c xpop">
      <div class="ih-k">Growth &amp; CRM case · 3.4M Instacart orders · 206,209 shoppers</div>
      <h1>Pure Habit.<small>the second order decides it</small></h1>
      <p class="sub">How do early grocery orders turn into a weekly habit, and when should a lifecycle program step in? The answer is a habit machine of four plays, each backed by the data and each with a test.</p>
      {ctas(name)}
    </div>
  </div>
  <div class="ih-land">
    <h2>The habit machine</h2>
    <p>Users whose second order came within 7 days became weekly regulars far more often. What was in the first basket moved the odds by 5 points at most.</p>
    <div class="tix"><div class="a"><b id="i-a">46.4%</b><span>became weekly regulars<br>when order 2 came within 7 days</span></div>
      <div class="b"><b id="i-b">10.4%</b><span>became weekly regulars<br>when order 2 took 30+ days</span></div></div>
    <div class="mach">
      <svg viewBox="0 0 1100 200" preserveAspectRatio="none" aria-hidden="true"><path class="pipe" d="M60 100 H1040"/><path class="pipe2" d="M60 100 H1040"/><path class="flow" d="M60 100 H1040"/></svg>
      <div class="st">
        <div class="xpop" style="animation-delay:.2s"><i>1</i><b>Win the second order fast</b><span>A 2nd order within 7 days: 46.4% weekly regulars, against 10.4% after 30+ days. 32.6% get there today.</span></div>
        <div class="xpop" style="animation-delay:.35s"><i>2</i><b>Personal reminder timers</b><span>Timed to each shopper's own history, 37.5% land within 3 days of the real repurchase, against 23.4% for one timer for all.</span></div>
        <div class="xpop" style="animation-delay:.5s"><i>3</i><b>Respect each rhythm</b><span>26% shop weekly, 29% every 1-2 weeks, 29% every 2-4 weeks and 16% monthly or less. Cap messages to match.</span></div>
        <div class="xpop" style="animation-delay:.65s"><i>4</i><b>Send before the peak</b><span>57% of orders land between 10am and 4pm, with 10am the busiest hour. Send shortly before.</span></div>
      </div>
    </div>
  </div>
</header>
""",
js="""
<script>
(function () { var X = window.__x;
  X.later(function () { var a = document.getElementById("i-a"), b = document.getElementById("i-b");
    if (a) X.count(a, 46.4, 1, 1500, "%"); if (b) X.count(b, 10.4, 1, 1500, "%"); }, 400);
})();
</script>
""")

# --------------------------------------------------------------------------------------
# 4. NoiseFit: playful brand bento, mascot and curved ribbon
# --------------------------------------------------------------------------------------
NOI = dict(
fonts="Bricolage+Grotesque:opsz,wght@12..96,400;12..96,600;12..96,800",
hide=".wrap > .eyebrow, .wrap > h1, .wrap > .lede",
css="""
  :root, :root:root { color-scheme: light; --bg: #f2ede4; --card: #fffdf8; --ink: #3b1013; --ink2: #6e5558; --line: #e2d8cc; --grid: #ece5da;
    --v: #6a4ce2; --v-soft: #ece8fc; --r: #ec4647; --r-soft: #fdeeee; --muted: #cbbfb3; --note: #eef3c4; }
  @media (prefers-color-scheme: dark) { :root, :root:root { color-scheme: light; --bg: #f2ede4; --card: #fffdf8; --ink: #3b1013; --ink2: #6e5558;
    --line: #e2d8cc; --grid: #ece5da; --v: #6a4ce2; --v-soft: #ece8fc; --r: #ec4647; --r-soft: #fdeeee; --muted: #cbbfb3; --note: #eef3c4; } }
  body { background: #f2ede4; font-family: "Bricolage Grotesque", system-ui, sans-serif; }
  h2 { font-weight: 800 !important; font-size: 34px !important; letter-spacing: -.03em; }
  .card, .finding, .ticket { border-radius: 26px !important; border: 0 !important; box-shadow: 0 1px 0 rgba(59,16,19,.08); }
  .xnav { background: #f2ede4; color: #3b1013; font: 600 14px "Bricolage Grotesque", sans-serif; border-bottom: 2px solid #3b1013; }
  .xnav .cases a[aria-current] { background: #b9a8ff; }
  .xbar { background: #3b1013; }
  .nh { background: #f2ede4; color: #3b1013; padding: 44px 22px 60px; }
  .nh-top { max-width: 1180px; margin: 0 auto; display: grid; grid-template-columns: 1fr 300px; align-items: center; gap: 24px; position: relative; }
  .nh h1 { font: 800 clamp(46px, 7.4vw, 104px)/.9 "Bricolage Grotesque", sans-serif; letter-spacing: -.05em; margin: 0; }
  .nh h1 span { color: #6a4ce2; }
  .nh .k { font-weight: 600; font-size: 15px; margin-bottom: 14px; display: inline-block; background: #d8e34a; padding: 6px 14px; border-radius: 999px; }
  .nh .sub { font-size: 18px; line-height: 1.55; max-width: 640px; color: #5a3d40; margin: 18px 0 0; }
  .nh .xcta a { font: 600 15px "Bricolage Grotesque", sans-serif; padding: 12px 20px; border-radius: 999px; background: #fffdf8; color: #3b1013; border: 2px solid #3b1013; }
  .nh .xcta a.c1 { background: #3b1013; color: #f2ede4; }
  .mascot { width: 100%; height: auto; animation: bob 3s ease-in-out infinite; } @keyframes bob { 50% { transform: translateY(-10px) rotate(-3deg); } }
  .ribbon { display: block; width: 100%; height: auto; margin: 14px 0 6px; }
  .ribbon text { font: 700 26px "Bricolage Grotesque", sans-serif; fill: #3b1013; letter-spacing: .02em; }
  .pills { max-width: 1180px; margin: 0 auto 22px; display: flex; gap: 10px; flex-wrap: wrap; }
  .pills span { font: 600 clamp(18px, 2.4vw, 30px)/1 "Bricolage Grotesque", sans-serif; padding: 16px 30px; border-radius: 999px; letter-spacing: -.02em; }
  .bento { max-width: 1180px; margin: 0 auto; display: grid; grid-template-columns: repeat(3, 1fr); gap: 16px; }
  .bento > div { border-radius: 26px; padding: 24px; min-height: 210px; display: flex; flex-direction: column; justify-content: space-between; transition: transform .25s; }
  .bento > div:hover { transform: rotate(-1.2deg) scale(1.02); }
  .bento b { font: 800 clamp(44px, 5.6vw, 76px)/.95 "Bricolage Grotesque", sans-serif; letter-spacing: -.04em; display: block; }
  .bento p { margin: 10px 0 0; font-size: 16px; line-height: 1.4; }
  .bento h3 { font: 800 30px/1.02 "Bricolage Grotesque", sans-serif; letter-spacing: -.03em; margin: 0; }
  .t-lime { background: #d8e34a; } .t-lil { background: #b9a8ff; } .t-cr { background: #fffdf8; } .t-mar { background: #3b1013; color: #f2ede4; }
  .mini { height: 12px; border-radius: 6px; background: #ece5da; overflow: hidden; margin-top: 6px; }
  .mini i { display: block; height: 100%; border-radius: 6px; background: #6a4ce2; width: 0; transition: width 1.4s cubic-bezier(.2,.8,.2,1); }
  .mini.old i { background: #cbbfb3; }
  .bento .lab { font-size: 13px; display: flex; justify-content: space-between; margin-top: 10px; }
  @media (max-width: 860px) { .nh-top { grid-template-columns: 1fr; } .mascot { max-width: 200px; } .bento { grid-template-columns: 1fr; } }
""",
hero=lambda name: f"""<header class="xhero nh" id="top">
  <div class="nh-top">
    <div class="xpop"><span class="k">Product case · 7,581 NoiseFit Play Store reviews · 2021-2025</span>
      <h1>The app got better. <span>The reviews got angrier.</span></h1>
      <p class="sub">NoiseFit is the companion app for Noise smartwatches. I tagged every review with 11 complaint themes, compared periods, benchmarked against Samsung Health, Google Fit and Fitbit, and turned it into a ranked roadmap and a PRD.</p>
      {ctas(name)}</div>
    <div class="xpop" style="animation-delay:.15s"><svg class="mascot" viewBox="0 0 300 320" role="img" aria-label="A cheerful smartwatch mascot hugging a padlock, standing for the Gold paywall.">
      <rect x="112" y="10" width="76" height="70" rx="18" fill="#3b1013"/><rect x="112" y="240" width="76" height="70" rx="18" fill="#3b1013"/>
      <rect x="62" y="60" width="176" height="196" rx="54" fill="#b9a8ff" stroke="#3b1013" stroke-width="6"/>
      <rect x="84" y="84" width="132" height="148" rx="38" fill="#fffdf8" stroke="#3b1013" stroke-width="5"/>
      <path d="M118 140 q12 -14 24 0 M158 140 q12 -14 24 0" fill="none" stroke="#3b1013" stroke-width="6" stroke-linecap="round"/>
      <path d="M130 170 q20 18 40 0" fill="none" stroke="#3b1013" stroke-width="6" stroke-linecap="round"/>
      <circle cx="112" cy="166" r="8" fill="#ffb5b5"/><circle cx="188" cy="166" r="8" fill="#ffb5b5"/>
      <g transform="translate(196 186) rotate(12)"><path d="M10 0 v-16 a18 18 0 0 1 36 0 v16" fill="none" stroke="#3b1013" stroke-width="7"/>
        <rect x="0" y="0" width="56" height="48" rx="10" fill="#d8e34a" stroke="#3b1013" stroke-width="5"/><text x="28" y="31" text-anchor="middle" font-size="15" font-weight="800" fill="#3b1013" font-family="Bricolage Grotesque, sans-serif">GOLD</text></g>
      <path d="M244 64 l6 -14 6 14 14 6 -14 6 -6 14 -6 -14 -14 -6z" fill="#d8e34a" stroke="#3b1013" stroke-width="3"/></svg></div>
  </div>
  <svg class="ribbon" viewBox="0 0 1400 170" aria-hidden="true">
    <path id="rb" d="M-40 110 C 180 10, 360 160, 600 80 S 1000 10, 1180 100 S 1380 150, 1460 60" fill="none" stroke="#b9a8ff" stroke-width="54" stroke-linecap="round"/>
    <text><textPath href="#rb" startOffset="0%" dominant-baseline="middle" id="rbt">pairing got better ✦ sync got better ✦ the paywall got worse ✦ pairing got better ✦ sync got better ✦ the paywall got worse ✦ pairing got better ✦ sync got better ✦</textPath></text>
  </svg>
  <div class="pills xpop"><span class="t-lil">Reviews</span><span style="background:#3b1013;color:#f2ede4">→ Themes</span><span class="t-lime">→ Roadmap</span><span class="t-cr" style="border:2px solid #3b1013">→ PRD</span></div>
  <div class="bento">
    <div class="t-lime xpop"><h3>What's the deal with the Gold paywall?</h3><p>Reviews mentioning Gold or subscriptions went from 2 in the first half of 2024 to 155 in the second.</p></div>
    <div class="t-lil xpop" style="animation-delay:.08s"><b>17% → 57%</b><p>of 1-2 star reviews mention watch faces or the paywall (2021-22 against Jul 2024 to Dec 2025).</p></div>
    <div class="t-cr xpop" style="animation-delay:.16s"><h3>Reliability got fixed</h3>
      <div><div class="lab"><span>Pairing 2021-22</span><span>47%</span></div><div class="mini old"><i data-w="47"></i></div>
      <div class="lab"><span>Pairing now</span><span>27%</span></div><div class="mini"><i data-w="27"></i></div>
      <div class="lab"><span>Sync 2021-22</span><span>29%</span></div><div class="mini old"><i data-w="29"></i></div>
      <div class="lab"><span>Sync now</span><span>10%</span></div><div class="mini"><i data-w="10"></i></div></div></div>
    <div class="t-mar xpop" style="animation-delay:.24s"><b id="n-426">426</b><p>one-star reviews since July 2024 that the top roadmap bet would address.</p></div>
    <div class="t-cr xpop" style="animation-delay:.32s"><b style="color:#6a4ce2">78%</b><p>of the 400 paywall reviews are about watch faces or setting your own photo. 18% say they already paid for the watch.</p></div>
    <div class="t-lime xpop" style="animation-delay:.4s"><h3>The fix: free basic watch faces.</h3><p>Keep Gold for premium faces and extras. The PRD and test design are in the memo.</p></div>
  </div>
</header>
""",
js="""
<script>
(function () { var X = window.__x;
  X.later(function () { document.querySelectorAll(".mini i").forEach(function (i) { i.style.width = i.getAttribute("data-w") + "%"; }); }, 600);
  var n = document.getElementById("n-426"); if (n) X.later(function () { X.count(n, 426, 0, 1500); }, 500);
  var t = document.getElementById("rbt"); if (t && !X.reduce) { var o = 0; (function mv() { o = (o - 0.04) % 33.3; t.setAttribute("startOffset", o + "%"); requestAnimationFrame(mv); })(); }
})();
</script>
""")

SKINS = {"bangalore-kitchen-gap": BLR, "olist-late-deliveries": OLI, "instacart-habits": INS, "noisefit-review-roadmap": NOI}


def strip_old(s):
    # earlier hero.py injection
    s = re.sub(r"\n  /\* ---- case hero \+ nav \(tools/hero.py\) ---- \*/.*?(?=</style>)", "\n", s, flags=re.S)
    s = re.sub(r'<nav class="xnav x".*?</nav>\n<header class="xhero x".*?</header>\n', "", s, flags=re.S)
    s = re.sub(r"\n<script>\n/\* case hero, nav, progress and reveals \(tools/hero.py\) \*/.*?</script>\n", "\n", s, flags=re.S)
    # this file's injection
    s = re.sub(r'<link rel="preconnect" href="https://fonts.googleapis.com">.*?<!--/skin-fonts-->\n', "", s, flags=re.S)
    s = re.sub(r"\n  /\* ==== skin \(tools/skins.py\) ==== \*/.*?(?=</style>)", "\n", s, flags=re.S)
    s = re.sub(r'<!--skin-->.*?<!--/skin-->\n', "", s, flags=re.S)
    s = re.sub(r"<!--skin-js-->.*?<!--/skin-js-->\n", "", s, flags=re.S)
    s = s.replace('<div class="wrap" id="evidence">', '<div class="wrap">')
    return s


def apply(name, root):
    k = SKINS[name]
    t = root / "src" / "page_template.html"
    s = strip_old(t.read_text())
    fonts = ('<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
             f'<link href="https://fonts.googleapis.com/css2?family={k["fonts"]}&display=swap" rel="stylesheet"><!--/skin-fonts-->\n')
    s = s.replace("</title>", "</title>\n" + fonts, 1)
    css = BASE_CSS + k["css"] + f"\n  {k['hide']} {{ display: none !important; }}\n"
    s = s.replace("</style>", css + "</style>", 1)
    s = s.replace('<div class="wrap">', "<!--skin-->" + nav_html(name) + "\n" + k["hero"](name) + "<!--/skin-->\n" + '<div class="wrap" id="evidence">', 1)
    s = s.replace("</body>", "<!--skin-js-->" + BASE_JS + k["js"] + "<!--/skin-js-->\n</body>", 1)
    t.write_text(s)


if __name__ == "__main__":
    base = pathlib.Path(sys.argv[1])
    for n, _, _ in CASES:
        apply(n, base / n)
        print("skinned", n)
