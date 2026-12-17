import streamlit as st

st.set_page_config(page_title="Pac-Man Doodle", page_icon="🟡", layout="wide")
st.title("🟡 Pac-Man Doodle")
st.markdown("**Controles:** Setas (`↑ ↓ ← →`) ou `WASD` para mover | `M` para som | `R` para reiniciar.")

HTML = """<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8" />
<style>
  body { margin: 0; background: #000; color: #fff; font-family: monospace; display: flex; flex-direction: column; align-items: center; padding: 6px; }
  canvas { background: #000; max-width: 100%; height: auto; outline: none; display: block; }
  button { margin-top: 8px; background: #1e293b; color: #fff; border: 1px solid #475569; padding: 6px 14px; border-radius: 5px; cursor: pointer; font-weight: 700; }
  button:hover { background: #334155; }
</style>
</head>
<body>
<canvas id="c" width="760" height="390" tabindex="0"></canvas>
<button onclick="reset()">Reiniciar (R)</button>
<script>
const c = document.getElementById("c"), x = c.getContext("2d");
const T = 20, COLS = 38, ROWS = 16, OX = 0, OY = 42, TICK = 175;

// Espaços ' ' dentro das letras e blocos fechados evitam bolinhas presas
const MAP = [
  "######################################",
  "#o..................................o#",
  "#.###.GGGG.RRR.YYY.ggHHgg.L.EEE.###.#",
  "#.#...G....R R.Y Y.g    g.L.E.....#.#",
  "#.#...G.GG.R R.Y Y.g    g.L.EEE...#.#",
  "#.#...G..G.R R.Y Y.g    g.L.E.....#.#",
  "#.#...GGGG.RRR.YYY.gggggg.L.EEE...#.#",
  "  #..............................#   ",
  "#.#.####.####.####.####.####.####.#.#",
  "#.#.#  #.#  #.#  #.#  #.#  #.#  #.#.#",
  "#...####.####.####.####.####.####...#",
  "#o..................................o#",
  "#.#####.#####.##########.#####.#####.#",
  "#.#   #.#   #.#        #.#   #.#   #.#",
  "#....................................#",
  "######################################"
];

const WALL_COLORS = {
  "#": "#1d4ed8",
  "G": "#2563eb",
  "R": "#ef4444",
  "Y": "#facc15",
  "g": "#2563eb",
  "L": "#22c55e",
  "E": "#ef4444"
};

const isWallCh = ch => Boolean(WALL_COLORS[ch]);
const wrap = v => (v + COLS) % COLS;

let grid, pts, lives, over, win, scared, muted = false, pac, ghosts, dir, ndir, lastT = 0, raf, ac = null;

function beep(f, d) {
  if (muted) return;
  if (!ac && window.AudioContext) ac = new AudioContext();
  if (!ac) return;
  const o = ac.createOscillator(), gn = ac.createGain();
  o.frequency.value = f; gn.gain.value = 0.025;
  o.connect(gn); gn.connect(ac.destination);
  o.start(); o.stop(ac.currentTime + d);
}

function canMove(cx, cy, isGhost = false) {
  if (cy < 0 || cy >= ROWS) return false;
  const ch = grid[cy][wrap(cx)];
  if (isWallCh(ch)) return false;
  if (ch === "H" && !isGhost) return false;
  return true;
}

function countDots() {
  let n = 0;
  for (let r = 0; r < ROWS; r++)
    for (let col = 0; col < COLS; col++)
      if (grid[r][col] === "." || grid[r][col] === "o") n++;
  return n;
}

function resetPos() {
  pac = { x: 19, y: 11, px: 19, py: 11 };
  dir = { x: -1, y: 0 };
  ndir = { x: -1, y: 0 };
  ghosts = [
    { x: 20, y: 4, px: 20, py: 4, dx: 0, dy: -1, col: "#ef4444" },
    { x: 21, y: 4, px: 21, py: 4, dx: 0, dy: -1, col: "#f9a8d4" },
    { x: 22, y: 4, px: 22, py: 4, dx: 0, dy: -1, col: "#67e8f9" },
    { x: 23, y: 4, px: 23, py: 4, dx: 0, dy: -1, col: "#fbbf24" }
  ];
  scared = 0;
}

function reset() {
  grid = MAP.map(row => row.split(""));
  pts = 0; lives = 3; over = false; win = false;
  resetPos();
  if (raf) cancelAnimationFrame(raf);
  lastT = performance.now();
  c.focus();
  raf = requestAnimationFrame(loop);
}

function step() {
  if (over) return;
  if (scared > 0) scared--;
  pac.px = pac.x; pac.py = pac.y;

  if ((ndir.x || ndir.y) && canMove(pac.x + ndir.x, pac.y + ndir.y)) dir = { ...ndir };
  if ((dir.x || dir.y) && canMove(pac.x + dir.x, pac.y + dir.y)) {
    pac.x = wrap(pac.x + dir.x);
    pac.y += dir.y;
  }

  const cell = grid[pac.y][pac.x];
  if (cell === ".") { grid[pac.y][pac.x] = " "; pts += 10; beep(460, 0.03); }
  else if (cell === "o") { grid[pac.y][pac.x] = " "; pts += 50; scared = 38; beep(260, 0.12); }

  if (countDots() === 0) { over = true; win = true; beep(660, 0.25); return; }

  for (const gh of ghosts) {
    gh.px = gh.x; gh.py = gh.y;
    const all = [{x:1,y:0},{x:-1,y:0},{x:0,y:1},{x:0,y:-1}];
    let opts = all.filter(d => canMove(gh.x + d.x, gh.y + d.y, true) && !(d.x === -gh.dx && d.y === -gh.dy));
    if (!opts.length) opts = all.filter(d => canMove(gh.x + d.x, gh.y + d.y, true));
    if (opts.length) {
      opts.sort((a, b) =>
        Math.hypot(wrap(gh
       addEventListener("keydown", e => {
  const k = e.key.toLowerCase();
  if (["arrowup", "arrowdown", "arrowleft", "arrowright"].includes(k)) e.preventDefault();
  if (k === "arrowup" || k === "w") ndir = { x: 0, y: -1 };
  if (k === "arrowdown" || k === "s") ndir = { x: 0, y: 1 };
  if (k === "arrowleft" || k === "a") ndir = { x: -1, y: 0 };
  if (k === "arrowright" || k === "d") ndir = { x: 1, y: 0 };
  if (k === "m") muted = !muted;
  if (k === "r") reset();
});
reset();
</script>
</body>
</html>"""

st.components.v1.html(HTML, height=460) 
