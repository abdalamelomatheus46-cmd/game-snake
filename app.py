import streamlit as st

st.set_page_config(
    page_title="Pac-Man Arcade",
    page_icon="🟡",
    layout="wide",
)

st.title("🟡 Pac-Man Arcade")
st.markdown(
    """
    **Controlos:**
    * **Setas direcionais (↑ ↓ ← →) ou `W A S D`:** Movem o Pac-Man (aceita comando antecipado antes da esquina).
    * **Tecla `M` ou botão no ecrã:** Liga/desliga o som retrô.
    * **Tecla `R` ou botão no ecrã:** Reinicia a partida.
    """
)

GAME_HTML = """
<!DOCTYPE html>
<html lang="pt-PT">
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
  .err-box {
    margin-top: 6px;
    max-width: 560px;
    background: #450a0a;
    border: 1px solid #ef4444;
    color: #fecaca;
    padding: 6px 10px;
    border-radius: 6px;
    font-size: 12px;
    display: none;
  }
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
  <div class="err-box" id="errBox"></div>

<script>
  const errBox = document.getElementById("errBox");
  window.addEventListener("error", (ev) => {
    errBox.style.display = "block";
    errBox.textContent = "Erro: " + ev.message + " (linha " + ev.lineno + ")";
  });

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
        eaten: false,
        releaseStep: 18
      },
      {
        name: "Clyde",
        x: 15, y: 14, prevX: 15, prevY: 14,
        color: "#ffb852",
        dir: { x: 0, y: 1 },
        scatterTarget: { x: 0, y: 30 },
        exitingHouse: false,
        eaten: false,
        releaseStep: 30
      }
    ];

    frightenedSteps = 0;
    eatGhostCombo = 0;
    modeTimerSteps = 0;
    isScatterMode = true;
    popups = [];
    if (!keepLevel) {
      bonusFruit = null;
    }
  }

  function startNewGame() {
    map = buildMap();
    score = 0;
    level = 1;
    lives = 3;
    gameOver = false;
    stepCount = 0;
    bonusFruit = null;
    resetActors(false);
    updateHUD();
    overlayEl.classList.remove("show");
    lastStepTime = performance.now();
    if (animId) cancelAnimationFrame(animId);
    canvas.focus();
    animId = requestAnimationFrame(loop);
  }

  function advanceLevel() {
    level += 1;
    map = buildMap();
    bonusFruit = null;
    resetActors(false);
    updateHUD();
    playTone(520, 0.14, "square", 0.04, 780);
  }

  function updateHUD() {
    if (score > highScore) highScore = score;
    scoreEl.textContent = String(score).padStart(2, "0");
    highScoreEl.textContent = String(highScore).padStart(2, "0");
    levelEl.textContent = level;
    livesEl.textContent = lives;
  }

  function addScore(pts) {
    score += pts;
    updateHUD();
  }

  function addPopup(text, tileX, tileY, color = "#fde047") {
    popups.push({
      text,
      x: tileX * TILE + TILE / 2,
      y: tileY * TILE + TILE / 2,
      color,
      ttl: 12
    });
  }

  function finishGame() {
    gameOver = true;
    overlayTitleEl.textContent = "GAME OVER";
    finalScoreEl.textContent = score;
    overlayEl.classList.add("show");
    playTone(300, 0.25, "sawtooth", 0.04, 110);
  }

  function getGhostTarget(g) {
    if (g.eaten) {
      return { x: 13.5, y: 11 };
    }
    if (isScatterMode) {
      return g.scatterTarget;
    }
    const blinky = ghosts[0];
    if (g.name === "Blinky") {
      return { x: pacman.x, y: pacman.y };
    }
    if (g.name === "Pinky") {
      return {
        x: pacman.x + pacman.dir.x * 4,
        y: pacman.y + pacman.dir.y * 4
      };
    }
    if (g.name === "Inky") {
      const aheadX = pacman.x + pacman.dir.x * 2;
      const aheadY = pacman.y + pacman.dir.y * 2;
      return {
        x: aheadX + (aheadX - blinky.x),
        y: aheadY + (aheadY - blinky.y)
      };
    }
    const dist = Math.hypot(g.x - pacman.x, g.y - pacman.y);
    return dist > 8 ? { x: pacman.x, y: pacman.y } : g.scatterTarget;
  }

  function moveGhosts() {
    for (const g of ghosts) {
      g.prevX = g.x;
      g.prevY = g.y;

      if (g.eaten && Math.abs(g.x - 13) <= 1 && g.y >= 11 && g.y <= 14) {
        if (g.y < 14) {
          g.x = 13;
          g.y += 1;
          continue;
        } else {
          g.eaten = false;
          g.exitingHouse = true;
        }
      }

      const insideHouse = map[g.y][wrapX(g.x)] === "H" || map[g.y][wrapX(g.x)] === "G";
      if (insideHouse && !g.eaten) {
        if (stepCount >= g.releaseStep) {
          g.exitingHouse = true;
          if (g.x < 13) {
            g.x += 1;
            g.dir = { x: 1, y: 0 };
            continue;
          } else if (g.x > 14) {
            g.x -= 1;
            g.dir = { x: -1, y: 0 };
            continue;
          } else if (g.y > 11) {
            g.y -= 1;
            g.dir = { x: 0, y: -1 };
            continue;
          } else {
            g.exitingHouse = false;
          }
        } else {
          const nextY = g.y + g.dir.y;
          if (nextY >= 13 && nextY <= 15) {
            g.y = nextY;
          } else {
            g.dir = { x: 0, y: -g.dir.y };
            g.y += g.dir.y;
          }
          continue;
        }
      }

      const validDirs = DIRS.filter(d => {
        const nx = wrapX(g.x + d.x);
        const ny = g.y + d.y;
        return canGhostMove(nx, ny, g);
      });

      const noReverse = validDirs.filter(d => !(d.x === -g.dir.x && d.y === -g.dir.y));
      const candidates = noReverse.length > 0 ? noReverse : validDirs;
      if (candidates.length === 0) continue;

      let chosen;
      if (frightenedSteps > 0 && !g.eaten) {
        chosen = candidates[Math.floor(Math.random() * candidates.length)];
      } else {
        const target = getGhostTarget(g);
        candidates.sort((a, b) => {
          const ax = wrapX(g.x + a.x);
          const ay = g.y + a.y;
          const bx = wrapX(g.x + b.x);
          const by = g.y + b.y;
          return Math.hypot(ax - target.x, ay - target.y) - Math.hypot(bx - target.x, by - target.y);
        });
        chosen = candidates[0];
      }

      g.dir = chosen;
      g.x = wrapX(g.x + chosen.x);
      g.y = g.y + chosen.y;
    }
  }

  function handleGhostCollisions() {
    for (const g of ghosts) {
      if (g.x === pacman.x && g.y === pacman.y && !g.eaten) {
        if (frightenedSteps > 0) {
          eatGhostCombo = Math.min(4, eatGhostCombo + 1);
          const pts = 200 * Math.pow(2, eatGhostCombo - 1);
          addScore(pts);
          addPopup(String(pts), g.x, g.y, "#67e8f9");
          g.eaten = true;
          g.exitingHouse = false;
          playTone(660, 0.12, "square", 0.04, 990);
        } else {
          lives -= 1;
          updateHUD();
          playTone(220, 0.35, "sawtooth", 0.05, 75);
          if (lives <= 0) {
            finishGame();
          } else {
            resetActors(true);
          }
          return true;
        }
      }
    }
    return false;
  }

  function stepSimulation() {
    if (gameOver) return;
    stepCount++;

    for (let i = popups.length - 1; i >= 0; i--) {
      popups[i].y -= 1.2;
      popups[i].ttl -= 1;
      if (popups[i].ttl <= 0) popups.splice(i, 1);
    }

    if (bonusFruit) {
      bonusFruit.ttl -= 1;
      if (bonusFruit.ttl <= 0) bonusFruit = null;
    }

    if (frightenedSteps > 0) {
      frightenedSteps--;
      if (frightenedSteps === 0) eatGhostCombo = 0;
    } else {
      modeTimerSteps++;
      if (isScatterMode && modeTimerSteps >= 55) {
        isScatterMode = false;
        modeTimerSteps = 0;
      } else if (!isScatterMode && modeTimerSteps >= 150) {
        isScatterMode = true;
        modeTimerSteps = 0;
      }
    }

    pacman.prevX = pacman.x;
    pacman.prevY = pacman.y;

    if (pacman.nextDir.x !== 0 || pacman.nextDir.y !== 0) {
      const tx = wrapX(pacman.x + pacman.nextDir.x);
      const ty = pacman.y + pacman.nextDir.y;
      if (canPacmanMove(tx, ty)) {
        pacman.dir = { ...pacman.nextDir };
      }
    }

    if (pacman.dir.x !== 0 || pacman.dir.y !== 0) {
      const mx = wrapX(pacman.x + pacman.dir.x);
      const my = pacman.y + pacman.dir.y;
      if (canPacmanMove(mx, my)) {
        pacman.x = mx;
        pacman.y = my;
      }
    }

    const cell = map[pacman.y][pacman.x];
    if (cell === ".") {
      map[pacman.y][pacman.x] = " ";
      addScore(10);
      playTone(stepCount % 2 === 0 ? 440 : 490, 0.04, "triangle", 0.025);
    } else if (cell === "o") {
      map[pacman.y][pacman.x] = " ";
      addScore(50);
      frightenedSteps = Math.max(24, 52 - (level - 1) * 4);
      eatGhostCombo = 0;
      playTone(260, 0.18, "square", 0.04, 520);
    }

    const eatenCount = 244 - countPellets();
    if (!bonusFruit && (eatenCount === 70 || eatenCount === 170)) {
      const fData = FRUITS_BY_LEVEL[(level - 1) % FRUITS_BY_LEVEL.length];
      bonusFruit = { x: 13, y: 17, data: fData, ttl: 75 };
    }

    if (bonusFruit && pacman.x === bonusFruit.x && pacman.y === bonusFruit.y) {
      addScore(bonusFruit.data.pts);
      addPopup(String(bonusFruit.data.pts), bonusFruit.x, bonusFruit.y, "#4ade80");
      playTone(587, 0.12, "square", 0.04, 880);
      bonusFruit = null;
    }

    if (handleGhostCollisions()) return;

    if (frightenedSteps === 0 || stepCount % 2 === 0) {
      moveGhosts();
      handleGhostCollisions();
    }

    if (countPellets() === 0) {
      advanceLevel();
    }
  }

  function lerpTile(prev, curr, t) {
    if (Math.abs(curr - prev) > 2) return curr;
    return prev + (curr - prev) * t;
  }

  function drawMazeWalls() {
    ctx.strokeStyle = "#2563eb";
    ctx.lineWidth = 2;

    for (let r = 0; r < ROWS; r++) {
      for (let c = 0; c < COLS; c++) {
        const ch = map[r][c];
        const x = c * TILE;
        const y = r * TILE;

        if (ch === "#") {
          const topOpen = r > 0 && map[r - 1][c] !== "#";
          const bottomOpen = r < ROWS - 1 && map[r + 1][c] !== "#";
          const leftOpen = c > 0 && map[r][c - 1] !== "#";
          const rightOpen = c < COLS - 1 && map[r][c + 1] !== "#";

          ctx.beginPath();
          if (topOpen) {
            ctx.moveTo(x, y + 2);
            ctx.lineTo(x + TILE, y + 2);
          }
          if (bottomOpen) {
            ctx.moveTo(x, y + TILE - 2);
            ctx.lineTo(x + TILE, y + TILE - 2);
          }
          if (leftOpen) {
            ctx.moveTo(x + 2, y);
            ctx.lineTo(x + 2, y + TILE);
          }
          if (rightOpen) {
            ctx.moveTo(x + TILE - 2, y);
            ctx.lineTo(x + TILE - 2, y + TILE);
          }
          ctx.stroke();
        } else if (ch === "G") {
          ctx.strokeStyle = "#f472b6";
          ctx.lineWidth = 3;
          ctx.beginPath();
          ctx.moveTo(x, y + TILE / 2);
          ctx.lineTo(x + TILE, y + TILE / 2);
          ctx.stroke();
          ctx.strokeStyle = "#2563eb";
          ctx.lineWidth = 2;
        }
      }
    }
  }

  function drawPelletsAndFruit(now) {
    for (let r = 0; r < ROWS; r++) {
      for (let c = 0; c < COLS; c++) {
        const ch = map[r][c];
        const cx = c * TILE + TILE / 2;
        const cy = r * TILE + TILE / 2;

        if (ch === ".") {
          ctx.fillStyle = "#fde68a";
          ctx.beginPath();
          ctx.arc(cx, cy, 2.5, 0, Math.PI * 2);
          ctx.fill();
        } else if (ch === "o") {
          const pulse = 5.2 + Math.sin(now * 0.009) * 1.5;
          ctx.fillStyle = "#fef08a";
          ctx.beginPath();
          ctx.arc(cx, cy, pulse, 0, Math.PI * 2);
          ctx.fill();
        }
      }
    }

    if (bonusFruit) {
      const fx = bonusFruit.x * TILE + TILE / 2;
      const fy = bonusFruit.y * TILE + TILE / 2;
      ctx.fillStyle = bonusFruit.data.color;
      ctx.beginPath();
      ctx.arc(fx, fy + 1, 6.5, 0, Math.PI * 2);
      ctx.fill();

      ctx.strokeStyle = bonusFruit.data.stem;
      ctx.lineWidth = 2;
      ctx.beginPath();
      ctx.moveTo(fx, fy - 5);
      ctx.lineTo(fx + 3, fy - 9);
      ctx.stroke();
    }
  }

  function drawPacman(t, now) {
    const ix = lerpTile(pacman.prevX, pacman.x, t);
    const iy = lerpTile(pacman.prevY, pacman.y, t);
    const px = ix * TILE + TILE / 2;
    const py = iy * TILE + TILE / 2;

    let angle = 0;
    if (pacman.dir.x === -1) angle = Math.PI;
    else if (pacman.dir.y === -1) angle = -Math.PI / 2;
    else if (pacman.dir.y === 1) angle = Math.PI / 2;

    const phase = Math.abs(Math.sin(now * 0.015));
    const mouth = (0.04 + phase * 0.24) * Math.PI;

    ctx.save();
    ctx.translate(px, py);
    ctx.rotate(angle);
    ctx.fillStyle = "#facc15";
    ctx.beginPath();
    ctx.moveTo(0, 0);
    ctx.arc(0, 0, TILE * 0.45, mouth, Math.PI * 2 - mouth);
    ctx.closePath();
    ctx.fill();
    ctx.restore();
  }

  function drawGhosts(t, now) {
    for (const g of ghosts) {
      const ix = lerpTile(g.prevX, g.x, t);
      const iy = lerpTile(g.prevY, g.y, t);
      const gx = ix * TILE + TILE / 2;
      const gy = iy * TILE + TILE / 2;
      const r = TILE * 0.44;

      const isScared = frightenedSteps > 0 && !g.eaten;
      const blink = isScared && frightenedSteps < 10 && Math.floor(now / 110)
"""
st.iframe(GAME_HTML, height=715)
