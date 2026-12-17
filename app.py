import streamlit as st

st.set_page_config(
    page_title="Pac-Man Arcade",
    page_icon="🟡",
    layout="wide",
)

st.title("🟡 Pac-Man Arcade")
st.markdown(
    """
    **Controles:**
    * **Setas direcionais (↑ ↓ ← →) ou `W A S D`:** Movem o Pac-Man (aceita comando antecipado antes da esquina).
    * **Tecla `M` ou botão na tela:** Liga/desliga o som retrô.
    * **Tecla `R` ou botão na tela:** Reinicia a partida.
    """
)

GAME_HTML = """
<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8" />
<style>
  * { box-sizing: border-box; font-family: 'Segoe UI', Tahoma, sans-serif; }
  body {
    margin: 0;
    background: #090d16;
    color: #f8fafc;
    display: flex;
    flex-direction: column;
    align-items: center;
    padding: 8px;
  }
  .hud {
    width: 560px;
    max-width: 100%;
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 10px;
    flex-wrap: wrap;
    background: #111827;
    border: 1px solid #1e3a8a;
    border-radius: 10px;
    padding: 8px 14px;
    margin-bottom: 8px;
    font-size: 14px;
    font-weight: 700;
    letter-spacing: 0.4px;
  }
  .game-wrapper {
    position: relative;
    width: 560px;
    height: 620px;
    max-width: 100%;
  }
  canvas {
    background: #000000;
    border: 3px solid #2563eb;
    border-radius: 6px;
    display: block;
    width: 100%;
    height: 100%;
    outline: none;
  }
  .overlay {
    position: absolute;
    inset: 0;
    background: rgba(0, 0, 0, 0.84);
    border-radius: 6px;
    display: none;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    text-align: center;
    gap: 14px;
  }
  .overlay.show { display: flex; }
  .overlay h2 {
    margin: 0;
    font-size: 34px;
    color: #facc15;
    letter-spacing: 1px;
  }
  .overlay p {
    margin: 0;
    font-size: 18px;
    color: #e2e8f0;
  }
  .btn {
    background: #facc15;
    color: #090d16;
    border: none;
    border-radius: 8px;
    padding: 10px 22px;
    font-size: 15px;
    font-weight: 800;
    cursor: pointer;
  }
  .btn:hover { background: #fde047; }
  .controls-bar {
    margin-top: 8px;
    display: flex;
    gap: 10px;
    align-items: center;
    flex-wrap: wrap;
    justify-content: center;
  }
  .btn-secondary {
    background: #1e293b;
    color: #f8fafc;
    border: 1px solid #334155;
    border-radius: 6px;
    padding: 6px 14px;
    font-size: 13px;
    font-weight: 600;
    cursor: pointer;
  }
  .btn-secondary:hover { background: #334155; }
</style>
</head>
<body>
  <div class="hud">
    <div>1UP: <span id="score">00</span></div>
    <div>HIGH: <span id="highScore">00</span></div>
    <div>FASE: <span id="level">1</span></div>
    <div>VIDAS: <span id="lives">3</span></div>
  </div>

  <div class="game-wrapper">
    <canvas id="gameCanvas" width="560" height="620" tabindex="0"></canvas>
    <div class="overlay" id="overlay">
      <h2 id="overlayTitle">GAME OVER</h2>
      <p>Pontuação final: <strong id="finalScore">0</strong></p>
      <button class="btn" id="restartOverlayBtn">Jogar Novamente</button>
    </div>
  </div>

  <div class="controls-bar">
    <button class="btn-secondary" id="soundBtn">Som: Ligado (M)</button>
    <button class="btn-secondary" id="restartBtn">Reiniciar (R)</button>
  </div>

<script>
  const canvas = document.getElementById("gameCanvas");
  const ctx = canvas.getContext("2d");

  const TILE = 20;
  const STEP_MS = 122;

  const CLASSIC_TEMPLATE = [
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

  const ROWS = CLASSIC_TEMPLATE.length;
  const COLS = CLASSIC_TEMPLATE[0].length;

  const DIRS = [
    { x: 0, y: -1 },
    { x: -1, y: 0 },
    { x: 0, y: 1 },
    { x: 1, y: 0 }
  ];

  let audioCtx = null;
  let soundEnabled = true;

  function ensureAudio() {
    if (!soundEnabled) return null;
    if (!audioCtx) {
      const AudioContextClass = window.AudioContext || window.webkitAudioContext;
      if (AudioContextClass) audioCtx = new AudioContextClass();
    }
    if (audioCtx && audioCtx.state === "suspended") {
      audioCtx.resume().catch(() => {});
    }
    return audioCtx;
  }

  function playTone(freq, duration, type = "square", gainVal = 0.04, slideTo = null) {
    const ac = ensureAudio();
    if (!ac) return;
    const now = ac.currentTime;
    const osc = ac.createOscillator();
    const gain = ac.createGain();
    osc.type = type;
    osc.frequency.setValueAtTime(freq, now);
    if (slideTo) {
      osc.frequency.linearRampToValueAtTime(slideTo, now + duration);
    }
    gain.gain.setValueAtTime(gainVal, now);
    gain.gain.exponentialRampToValueAtTime(0.0008, now + duration);
    osc.connect(gain);
    gain.connect(ac.destination);
    osc.start(now);
    osc.stop(now + duration);
  }

  let map = [];
  let score = 0;
  let highScore = 0;
  let level = 1;
  let lives = 3;
  let gameOver = false;
  let frightenedSteps = 0;
  let eatGhostCombo = 0;
  let modeTimerSteps = 0;
  let isScatterMode = true;
  let stepCount = 0;
  let lastStepTime = 0;
  let animId = null;

  let pacman = {};
  let ghosts = [];
  let bonusFruit = null;
  let popups = [];

  const scoreEl = document.getElementById("score");
  const highScoreEl = document.getElementById("highScore");
  const levelEl = document.getElementById("level");
  const livesEl = document.getElementById("lives");
  const overlayEl = document.getElementById("overlay");
  const overlayTitleEl = document.getElementById("overlayTitle");
  const finalScoreEl = document.getElementById("finalScore");
  const soundBtn = document.getElementById("soundBtn");

  const FRUITS_BY_LEVEL = [
    { name: "Cereja", color: "#ef4444", stem: "#22c55e", pts: 100 },
    { name: "Morango", color: "#f43f5e", stem: "#4ade80", pts: 300 },
    { name: "Laranja", color: "#fb923c", stem: "#16a34a", pts: 500 },
    { name: "Maçã", color: "#dc2626", stem: "#22c55e", pts: 700 }
  ];

  function buildMap() {
    return CLASSIC_TEMPLATE.map(line => line.split(""));
  }

  function countPellets() {
    let total = 0;
    for (let r = 0; r < ROWS; r++) {
      for (let c = 0; c < COLS; c++) {
        if (map[r][c] === "." || map[r][c] === "o") total++;
      }
    }
    return total;
  }

  function wrapX(x) {
    if (x < 0) return COLS - 1;
    if (x >= COLS) return 0;
    return x;
  }

  function canPacmanMove(x, y) {
    if (y < 0 || y >= ROWS) return false;
    const wx = wrapX(x);
    const ch = map[y][wx];
    return ch !== "#" && ch !== "G";
  }

  function canGhostMove(x, y, ghost) {
    if (y < 0 || y >= ROWS) return false;
    const wx = wrapX(x);
    const ch = map[y][wx];
    if (ch === "#") return false;
    if (ch === "G") {
      return ghost.exitingHouse || ghost.eaten;
    }
    return true;
  }

  function resetActors(keepLevel = true) {
    pacman = {
      x: 14,
      y: 23,
      prevX: 14,
      prevY: 23,
      dir: { x: -1, y: 0 },
      nextDir: { x: -1, y: 0 }
    };

    ghosts = [
      {
        name: "Blinky",
        x: 14, y: 11, prevX: 14, prevY: 11,
        color: "#ff0000",
        dir: { x: -1, y: 0 },
        scatterTarget: { x: 25, y: 0 },
        exitingHouse: false,
        eaten: false,
        releaseStep: 0
      },
      {
        name: "Pinky",
        x: 13, y: 14, prevX: 13, prevY: 14,
        color: "#ffb8ff",
        dir: { x: 0, y: -1 },
        scatterTarget: { x: 2, y: 0 },
        exitingHouse: false,
        eaten: false,
        releaseStep: 6
      },
      {
        name: "Inky",
        x: 12, y: 14, prevX: 12, prevY: 14,
        color: "#00ffff",
        dir: { x: 0, y: 1 },
        scatterTarget: { x: 27, y: 30 },
        exitingHouse: false,
        eaten
ctx.font = "bold 11px 'Segoe UI', sans-serif";
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    for (const p of popups) {
      ctx.fillStyle = p.color;
      ctx.fillText(p.text, p.x, p.y);
    }
  }

  function draw(t, now) {
    ctx.clearRect(0, 0, canvas.width, canvas.height);
    drawMazeWalls();
    drawPelletsAndFruit(now);
    drawGhosts(t, now);
    if (!gameOver) {
      drawPacman(t, now);
    }
    drawPopups();
  }

  function loop(now) {
    if (!gameOver) {
      const elapsed = now - lastStepTime;
      if (elapsed >= STEP_MS) {
        stepSimulation();
        lastStepTime = now - (elapsed % STEP_MS);
      }
      const t = Math.min(1, (now - lastStepTime) / STEP_MS);
      draw(t, now);
    } else {
      draw(1, now);
    }
    animId = requestAnimationFrame(loop);
  }

  function toggleSound() {
    soundEnabled = !soundEnabled;
    soundBtn.textContent = soundEnabled ? "Som: Ligado (M)" : "Som: Mudo (M)";
  }

  window.addEventListener("keydown", (e) => {
    const k = e.key.toLowerCase();
    if (["arrowup", "arrowdown", "arrowleft", "arrowright", " "].includes(k)) {
      e.preventDefault();
    }
    if (k === "arrowup" || k === "w") pacman.nextDir = { x: 0, y: -1 };
    else if (k === "arrowdown" || k === "s") pacman.nextDir = { x: 0, y: 1 };
    else if (k === "arrowleft" || k === "a") pacman.nextDir = { x: -1, y: 0 };
    else if (k === "arrowright" || k === "d") pacman.nextDir = { x: 1, y: 0 };
    else if (k === "m") toggleSound();
    else if (k === "r") startNewGame();
  });

  soundBtn.addEventListener("click", toggleSound);
  document.getElementById("restartBtn").addEventListener("click", startNewGame);
  document.getElementById("restartOverlayBtn").addEventListener("click", startNewGame);

  startNewGame();
</script>
</body>
</html>
"""

st.iframe(GAME_HTML, height=715)
