import streamlit as st

st.set_page_config(page_title="Pac-Man Arcade", page_icon="🟡", layout="wide")
st.title("🟡 Pac-Man Arcade")
st.markdown("**Controles:** Setas (`↑ ↓ ← →`) ou `WASD` para mover | `R` para reiniciar.")

GAME_HTML = """<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8" />
<style>
  * { box-sizing: border-box; font-family: sans-serif; }
  body { margin: 0; background: #090d16; color: #f8fafc; display: flex; flex-direction: column; align-items: center; padding: 8px; }
  .hud { width: 560px; max-width: 100%; display: flex; justify-content: space-between; background: #111827; border: 1px solid #1e3a8a; border-radius: 8px; padding: 8px 14px; margin-bottom: 8px; font-weight: 700; }
  .wrap { position: relative; width: 560px; height: 620px; max-width: 100%; }
  canvas { width: 100%; height: 100%; background: #000; border: 3px solid #2563eb; border-radius: 6px; display: block; }
  .overlay { position: absolute; inset: 0; background: rgba(0,0,0,0.85); display: none; flex-direction: column; align-items: center; justify-content: center; gap: 12px; }
  .overlay.show { display: flex; }
  button { background: #facc15; color: #090d16; border: none; border-radius: 6px; padding: 8px 18px; font-weight: 700; cursor: pointer; margin-top: 8px; }
</style>
</head>
<body>
  <div class="hud">
    <div>PONTOS: <span id="score">0</span></div>
    <div>VIDAS: <span id="lives">3</span></div>
    <div>PASTILHAS: <span id="left">0</span></div>
  </div>
  <div class="wrap">
    <canvas id="c" width="560" height="620" tabindex="0"></canvas>
    <div class="overlay" id="ov">
      <h2 id="ovTitle">GAME OVER</h2>
      <p>Pontos: <strong id="finalScore">0</strong></p>
      <button id="ovBtn">Jogar Novamente</button>
    </div>
  </div>
  <button id="rstBtn">Reiniciar (R)</button>
<script>
const canvas = document.getElementById("c"), ctx = canvas.getContext("2d");
const TILE = 20, STEP_MS = 125;
const MAP_SRC = [
  "############################",
  "#............##............#",
  "#.####.#####.##.#####.####.#",
  "#o####.#####.##.#####.####o#",
  "#.####.#####.##.#####.####.#",
  "#..........................#",
  "#.####.##.########.##.####.#",
  "#.####.##.########.##.####.#",
  "#......##....##....##......#",
  "#####.###### ## ######.#####",
  "#####.###### ## ######.#####",
  "#####.##            ##.#####",
  "#####.## ###GGGG### ##.#####",
  "#####.## #HHHHHHHH# ##.#####",
  "     .   #HHHHHHHH#   .     ",
  "#####.## #HHHHHHHH# ##.#####",
  "#####.## ########## ##.#####",
  "#####.##            ##.#####",
  "#####.##.########.##.#####",
  "#####.##.########.##.#####",
  "#............##............#",
  "#.####.#####.##.#####.####.#",
  "#.####.#####.##.#####.####.#",
  "#o..##.......  .......##..o#",
  "###.##.##.########.##.##.###",
  "###.##.##.########.##.##.###",
  "#......##....##....##......#",
  "#.##########.##.##########.#",
  "#.##########.##.##########.#",
  "#..........................#",
  "############################"
];
const ROWS = MAP_SRC.length, COLS = MAP_SRC[0].length;
const DIRS = [{x:0,y:-1},{x:-1,y:0},{x:0,y:1},{x:1,y:0}];
let map, score, lives, over, scared, stepN, lastT, raf, pac, ghosts;

const wrap = x => (x < 0 ? COLS - 1 : x >= COLS ? 0 : x);
const countDots = () => {
  let n = 0;
  for (let r = 0; r < ROWS; r++) for (let c = 0; c < COLS; c++) if (map[r][c] === "." || map[r][c] === "o") n++;
  return n;
};
const syncHud = () => {
  document.getElementById("score").textContent = score;
  document.getElementById("lives").textContent = lives;
  document.getElementById("left").textContent = countDots();
};
const canPac = (x, y) => y >= 0 && y < ROWS && !"#G".includes(map[y][wrap(x)]);
const canGhost = (x, y, g) => {
  if (y < 0 || y >= ROWS) return false;
  const ch = map[y][wrap(x)];
  return ch !== "#" && (ch !== "G" || g.eaten || stepN >= g.rel);
};

function resetPos() {
  pac = { x: 14, y: 23, px: 14, py: 23, dir: {x:-1,y:0}, next: {x:-1,y:0} };
  ghosts = [
    { x: 14, y: 11, px: 14, py: 11, color: "#ff0000", dir: {x:-1,y:0}, home: {x:25,y:0}, eaten: false, rel: 0 },
    { x: 13, y: 14, px: 13, py: 14, color: "#ffb8ff", dir: {x:0,y:-1}, home: {x:2,y:0}, eaten: false, rel: 6 },
    { x: 12, y: 14, px: 12, py: 14, color: "#00ffff", dir: {x:0,y:1}, home: {x:27,y:30}, eaten: false, rel: 16 },
    { x: 15, y: 14, px: 15, py: 14, color: "#ffb852", dir: {x:0,y:1}, home: {x:0,y:30}, eaten: false, rel: 26 }
  ];
  scared = 0;
}

function resetGame() {
  map = MAP_SRC.map(s => s.split(""));
  score = 0; lives = 3; over = false; stepN = 0;
  resetPos(); syncHud();
  document.getElementById("ov").classList.remove("show");
  lastT = performance.now();
  if (raf) cancelAnimationFrame(raf);
  canvas.focus();
  raf = requestAnimationFrame(loop);
}

function endGame(win) {
  over = true;
  const t = document.getElementById("ovTitle");
  t.textContent = win ? "VOCÊ VENCEU!" : "GAME OVER";
  t.style.color = win ? "#22c55e" : "#ef4444";
  document.getElementById("finalScore").textContent = score;
  document.getElementById("ov").classList.add("show");
}

function hitCheck() {
  for (const g of ghosts) {
    if (!g.eaten && g.x === pac.x && g.y === pac.y) {
      if (scared > 0) { score += 200; g.eaten = true; syncHud(); }
      else {
        lives--; syncHud();
        if (lives <= 0) { endGame(false); return true; }
        resetPos(); return true;
      }
    }
  }
  return false;
}

function moveGhosts() {
  for (const g of ghosts) {
    g.px = g.x; g.py = g.y;
    if (g.eaten && Math.abs(g.x - 13) <= 1 && g.y >= 11 && g.y <= 14) {
      if (g.y < 14) { g.x = 13; g.y++; continue; }
      g.eaten = false;
    }
    const opts = DIRS.filter(d => canGhost(g.x + d.x, g.y + d.y, g));
    const noRev = opts.filter(d => !(d.x === -g.dir.x && d.y === -g.dir.y));
    const list = noRev.length ? noRev : opts;
    if (!list.length) continue;
    let pick;
    if (scared > 0 && !g.eaten) pick = list[Math.floor(Math.random() * list.length)];
    else {
      const target = g.eaten ? {x:13.5,y:11} : (stepN % 220 < 55 ? g.home : {x:pac.x,y:pac.y});
      list.sort((a,b) => Math.hypot(wrap(g.x+a.x)-target.x, g.y+a.y-target.y) - Math.hypot(wrap(g.x+b.x)-target.x, g.y+b.y-target.y));
      pick = list[0];
    }
window.addEventListener("keydown", e => {
  const k = e.key.toLowerCase();
  if (["arrowup","arrowdown","arrowleft","arrowright"," "].includes(k)) e.preventDefault();
  if (k === "arrowup" || k === "w") pac.next = {x:0,y:-1};
  else if (k === "arrowdown" || k === "s") pac.next = {x:0,y:1};
  else if (k === "arrowleft" || k === "a") pac.next = {x:-1,y:0};
  else if (k === "arrowright" || k === "d") pac.next = {x:1,y:0};
  else if (k === "r") resetGame();
});
document.getElementById("rstBtn").onclick = resetGame;
document.getElementById("ovBtn").onclick = resetGame;
resetGame();
</script>
</body>
</html>"""

st.iframe(GAME_HTML, height=700)
