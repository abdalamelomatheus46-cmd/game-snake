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
const T = 20, COLS = 38, ROWS = 16, OX = 0, OY = 42, TICK = 125;

// Legenda:
// # = parede azul externa/interna
// G,R,Y,g,L,E = contornos coloridos das letras GOOGLE (G azul, o verm, o amar, g azul/casa, l verde, e verm)
// H = porta da casa dos fantasmas | ' ' = vazio | . = pastilha | o = power pellet
const MAP = [
  "######################################",
  "#o..................................o#",
  "#.###.GGGG.RRR.YYY.ggHHgg.L.EEE.###.#",
  "#.#...G....R.R.Y.Y.g....g.L.E.....#.#",
  "#.#...G.GG.R.R.Y.Y.g    g.L.EEE...#.#",
  "#.#...G..G.R.R.Y.Y.g    g.L.E.....#.#",
  "#.#...GGGG.RRR.YYY.gggggg.L.EEE...#.#",
  "  #..............................#   ",
  "#.#.####.####.####.####.####.####.#.#",
  "#.#.#..#.#..#.#..#.#..#.#..#.#..#.#.#",
  "#...####.####.####.####.####.####...#",
  "#o..................................o#",
  "#.#####.#####.##########.#####.#####.#",
  "#.#...#.#...#.#........#.#...#.#...#.#",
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

let grid, pts, lives, over, scared, muted = false, pac, ghosts, dir, ndir, lastT = 0, raf, ac = null;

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
  pts = 0; lives = 3; over = false;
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
  else if (cell === "o") { grid[pac.y][pac.x] = " "; pts += 50; scared = 45; beep(260, 0.12); }

  for (const gh of ghosts) {
    gh.px = gh.x; gh.py = gh.y;
    const all = [{x:1,y:0},{x:-1,y:0},{x:0,y:1},{x:0,y:-1}];
    let opts = all.filter(d => canMove(gh.x + d.x, gh.y + d.y, true) && !(d.x === -gh.dx && d.y === -gh.dy));
    if (!opts.length) opts = all.filter(d => canMove(gh.x + d.x, gh.y + d.y, true));
    if (opts.length) {
      opts.sort((a, b) =>
        Math.hypot(wrap(gh.x + a.x) - pac.x, gh.y + a.y - pac.y) -
        Math.hypot(wrap(gh.x + b.x) - pac.x, gh.y + b.y - pac.y)
      );
      const m = scared > 0
        ? opts[Math.floor(Math.random() * opts.length)]
        : (Math.random() < 0.72 ? opts[0] : opts[Math.floor(Math.random() * opts.length)]);
      gh.dx = m.x; gh.dy = m.y;
      gh.x = wrap(gh.x + m.x); gh.y += m.y;
    }
    if (gh.x === pac.x && gh.y === pac.y) {
      if (scared > 0) {
        pts += 200; gh.x = 21; gh.y = 4; gh.px = 21; gh.py = 4; beep(700, 0.09);
      } else {
        lives--; beep(180, 0.25);
        if (lives <= 0) over = true;
        else resetPos();
        return;
      }
    }
  }
}

const lerp = (a, b, t) => Math.abs(b - a) > 2 ? b : a + (b - a) * t;

function drawWalls() {
  x.lineWidth = 2.5;
  for (let r = 0; r < ROWS; r++) {
    for (let col = 0; col < COLS; col++) {
      const ch = grid[r][col];
      const X = OX + col * T, Y = OY + r * T;
      if (ch === "H") {
        x.strokeStyle = "#f472b6";
        x.beginPath(); x.moveTo(X, Y + T / 2); x.lineTo(X + T, Y + T / 2); x.stroke();
        continue;
      }
      if (!isWallCh(ch)) continue;
      x.strokeStyle = WALL_COLORS[ch];
      const top = r > 0 && isWallCh(grid[r - 1][col]);
      const bot = r < ROWS - 1 && isWallCh(grid[r + 1][col]);
      const lft = col > 0 && isWallCh(grid[r][col - 1]);
      const rgt = col < COLS - 1 && isWallCh(grid[r][col + 1]);
      x.beginPath();
      if (!top) { x.moveTo(X, Y + 2); x.lineTo(X + T, Y + 2); }
      if (!bot) { x.moveTo(X, Y + T - 2); x.lineTo(X + T, Y + T - 2); }
      if (!lft) { x.moveTo(X + 2, Y); x.lineTo(X + 2, Y + T); }
      if (!rgt) { x.moveTo(X + T - 2, Y); x.lineTo(X + T - 2, Y + T); }
      x.stroke();
    }
  }
}

function draw(t, now) {
  x.fillStyle = "#000"; x.fillRect(0, 0, c.width, c.height);
  drawWalls();

  for (let r = 0; r < ROWS; r++) {
    for (let col = 0; col < COLS; col++) {
      const v = grid[r][col];
      const cx = OX + col * T + T / 2, cy = OY + r * T + T / 2;
      if (v === ".") {
        x.fillStyle = "#f5cfa0";
        x.beginPath(); x.arc(cx, cy, 2.2, 0, 7); x.fill();
      } else if (v === "o") {
        x.fillStyle = "#f5cfa0";
        x.beginPath(); x.arc(cx, cy, 5.2 + Math.sin(now * 0.008) * 1.1, 0, 7); x.fill();
      }
    }
  }

  const px = OX + (lerp(pac.px, pac.x, t) + 0.5) * T;
  const py = OY + (lerp(pac.py, pac.y, t) + 0.5) * T;
  const ang = dir.x === -1 ? Math.PI : dir.y === -1 ? -Math.PI / 2 : dir.y === 1 ? Math.PI / 2 : 0;
  const m = (0.05 + Math.abs(Math.sin(now * 0.015)) * 0.22) * Math.PI;
  x.save(); x.translate(px, py); x.rotate(ang); x.fillStyle = "#facc15";
  x.beginPath(); x.moveTo(0, 0); x.arc(0, 0, 8, m, Math.PI * 2 - m); x.closePath(); x.fill(); x.restore();

  for (const gh of ghosts) {
    const gx = OX + (lerp(gh.px, gh.x, t) + 0.5) * T;
    const gy = OY + (lerp(gh.py, gh.y, t) + 0.5) * T;
    x.fillStyle = scared > 0 ? (scared < 10 && Math.floor(now / 120) % 2 ? "#fff" : "#2563eb") : gh.col;
    x.beginPath(); x.arc(gx, gy - 1, 7.5, Math.PI, 0); x.lineTo(gx + 7.5, gy + 7.5); x.lineTo(gx - 7.5, gy + 7.5); x.closePath(); x.fill();
    x.fillStyle = "#fff";
    x.beginPath(); x.arc(gx - 2.5, gy - 2, 2, 0, 7); x.arc(gx + 2.5, gy - 2, 2, 0, 7); x.fill();
    x.fillStyle = "#0f172a";
    x.beginPath(); x.arc(gx - 2.5 + gh.dx * 0.8, gy - 2 + gh.dy * 0.8, 1, 0, 7);
    x.arc(gx + 2.5 + gh.dx * 0.8, gy - 2 + gh.dy * 0.8, 1, 0, 7); x.fill();
  }

  x.fillStyle = "#cbd5e1"; x.font = "bold 18px monospace"; x.textAlign = "left";
  x.fillText(String(pts), 14, 26);
  x.textAlign = "right";
  x.fillText(muted ? "🔇" : "🔊", c.width - 14, 26);

  for (let i = 0; i < lives; i++) {
    x.fillStyle = "#facc15";
    x.beginPath(); x.arc(24 + i * 26, c.height - 18, 7.5, 0.25, 6.03);
    x.lineTo(24 + i * 26, c.height - 18); x.fill();
  }
  x.fillStyle = "#ef4444";
  x.beginPath(); x.arc(c.width - 26, c.height - 16, 5.5, 0, 7); x.arc(c.width - 17, c.height - 14, 5.5, 0, 7); x.fill();
  x.strokeStyle = "#22c55e"; x.lineWidth = 1.8;
  x.beginPath(); x.moveTo(c.width - 26, c.height - 21); x.lineTo(c.width - 20, c.height - 28); x.lineTo(c.width - 17, c.height - 19); x.stroke();

  if (over) {
    x.fillStyle = "rgba(0,0,0,0.7)"; x.fillRect(0, 0, c.width, c.height);
    x.fillStyle = "#ef4444"; x.font = "bold 28px monospace"; x.textAlign = "center";
    x.fillText("GAME OVER - PRESSIONE R", c.width / 2, c.height / 2);
  }
}

function loop(now) {
  const el = now - lastT;
  if (el >= TICK) { step(); lastT = now - (el % TICK); }
  draw(Math.min(1, (now - lastT) / TICK), now);
  raf = requestAnimationFrame(loop);
}

c.addEventListener("click", e => {
  if (e.offsetX > c.width - 50 && e.offsetY < 40) muted = !muted;
  c.focus();
});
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
