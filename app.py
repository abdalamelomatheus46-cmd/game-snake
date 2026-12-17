import streamlit as st

st.set_page_config(
    page_title="Pac-Man",
    page_icon="🟡",
    layout="wide",
)

st.title("🟡 Pac-Man")
st.markdown(
    """
    **Controles:**
    * **Setas direcionais (↑ ↓ ← →) ou `W A S D`:** Movem o Pac-Man.
    * **Tecla `R` ou botão na tela:** Reinicia o jogo.
    * **Pastilha grande:** Deixa os fantasmas azuis para você comê-los (+200 pontos).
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
    background: #0e1117;
    color: #fafafa;
    display: flex;
    flex-direction: column;
    align-items: center;
    padding: 8px;
  }
  .hud {
    width: 532px;
    max-width: 100%;
    display: flex;
    justify-content: space-between;
    align-items: center;
    background: #1a1f2c;
    border: 1px solid #2e3648;
    border-radius: 10px;
    padding: 10px 16px;
    margin-bottom: 10px;
    font-size: 16px;
    font-weight: 700;
  }
  .game-wrapper {
    position: relative;
    width: 532px;
    height: 588px;
    max-width: 100%;
  }
  canvas {
    background: #020617;
    border: 3px solid #1d4ed8;
    border-radius: 8px;
    display: block;
    width: 100%;
    height: 100%;
    outline: none;
  }
  .overlay {
    position: absolute;
    inset: 0;
    background: rgba(2, 6, 23, 0.86);
    border-radius: 8px;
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
    font-size: 36px;
    letter-spacing: 1px;
  }
  .overlay p {
    margin: 0;
    font-size: 20px;
    color: #e2e8f0;
  }
  .btn {
    background: #facc15;
    color: #0b1016;
    border: none;
    border-radius: 8px;
    padding: 10px 24px;
    font-size: 16px;
    font-weight: 700;
    cursor: pointer;
  }
  .btn:hover { background: #fde047; }
  .controls-bar {
    margin-top: 8px;
    display: flex;
    gap: 10px;
    align-items: center;
  }
  .btn-secondary {
    background: #2b3446;
    color: #f8fafc;
    border: 1px solid #475569;
    border-radius: 6px;
    padding: 6px 14px;
    font-size: 14px;
    cursor: pointer;
  }
  .btn-secondary:hover { background: #3b4760; }
</style>
</head>
<body>
  <div class="hud">
    <div>🏆 Placar: <span id="score">0</span></div>
    <div>❤️ Vidas: <span id="lives">3</span></div>
    <div>🟡 Restantes: <span id="dotsLeft">0</span></div>
  </div>

  <div class="game-wrapper">
    <canvas id="gameCanvas" width="532" height="588" tabindex="0"></canvas>
    <div class="overlay" id="overlay">
      <h2 id="overlayTitle" style="color:#ff4b4b;">Fim de Jogo</h2>
      <p>Placar final: <strong id="finalScore">0</strong></p>
      <button class="btn" id="restartOverlayBtn">🔄 Jogar Novamente</button>
    </div>
  </div>

  <div class="controls-bar">
    <button class="btn-secondary" id="restartBtn">Reiniciar (R)</button>
  </div>

<script>
  const canvas = document.getElementById("gameCanvas");
  const ctx = canvas.getContext("2d");

  const TILE = 28;
  const STEP_MS = 145;

  const BASE_MAP = [
    [1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1],
    [1,0,0,0,0,0,0,0,0,1,0,0,0,0,0,0,0,0,1],
    [1,3,1,1,0,1,1,1,0,1,0,1,1,1,0,1,1,3,1],
    [1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1],
    [1,0,1,1,0,1,0,1,1,1,1,1,0,1,0,1,1,0,1],
    [1,0,0,0,0,1,0,0,0,1,0,0,0,1,0,0,0,0,1],
    [1,1,1,1,0,1,1,1,2,1,2,1,1,1,0,1,1,1,1],
    [2,2,2,1,0,1,2,2,2,2,2,2,2,1,0,1,2,2,2],
    [1,1,1,1,0,1,2,1,1,2,1,1,2,1,0,1,1,1,1],
    [2,2,2,2,0,2,2,1,2,2,2,1,2,2,0,2,2,2,2],
    [1,1,1,1,0,1,2,1,1,1,1,1,2,1,0,1,1,1,1],
    [2,2,2,1,0,1,2,2,2,2,2,2,2,1,0,1,2,2,2],
    [1,1,1,1,0,1,2,1,1,1,1,1,2,1,0,1,1,1,1],
    [1,0,0,0,0,0,0,0,0,1,0,0,0,0,0,0,0,0,1],
    [1,0,1,1,0,1,1,1,0,1,0,1,1,1,0,1,1,0,1],
    [1,3,0,1,0,0,0,0,0,2,0,0,0,0,0,1,0,3,1],
    [1,1,0,1,0,1,0,1,1,1,1,1,0,1,0,1,0,1,1],
    [1,0,0,0,0,1,0,0,0,1,0,0,0,1,0,0,0,0,1],
    [1,0,1,1,1,1,1,1,0,1,0,1,1,1,1,1,1,0,1],
    [1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1],
    [1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1]
  ];

  const ROWS = BASE_MAP.length;
  const COLS = BASE_MAP[0].length;

  let map = [];
  let score = 0;
  let lives = 3;
  let gameOver = false;
  let frightenedTimer = 0;
  let stepCounter = 0;
  let lastStepTime = 0;
  let animId = null;

  let pacman = {};
  let ghosts = [];

  const scoreEl = document.getElementById("score");
  const livesEl = document.getElementById("lives");
  const dotsLeftEl = document.getElementById("dotsLeft");
  const overlayEl = document.getElementById("overlay");
  const overlayTitleEl = document.getElementById("overlayTitle");
  const finalScoreEl = document.getElementById("finalScore");

  const DIRS = [
    { x: 1, y: 0 },
    { x: -1, y: 0 },
    { x: 0, y: 1 },
    { x: 0, y: -1 }
  ];

  function cloneMap() {
    return BASE_MAP.map(row => [...row]);
  }

  function countDots() {
    let total = 0;
    for (let r = 0; r < ROWS; r++) {
      for (let c = 0; c < COLS; c++) {
        if (map[r][c] === 0 || map[r][c] === 3) total++;
      }
    }
    return total;
  }

  function resetPositions() {
    pacman = {
      x: 9,
      y: 15,
      prevX: 9,
      prevY: 15,
      dir: { x: 0, y: 0 },
      nextDir: { x: 0, y: 0 }
    };
    ghosts = [
      { x: 9, y: 7, prevX: 9, prevY: 7, color: "#ef4444", dir: { x: 1, y: 0 } },
      { x: 8, y: 9, prevX: 8, prevY: 9, color: "#f472b6", dir: { x: 0, y: -1 } },
      { x: 9, y: 9, prevX: 9, prevY: 9, color: "#22d3ee", dir: { x: 0, y: -1 } },
      { x: 10, y: 9, prevX: 10, prevY: 9, color: "#fb923c", dir: { x: 0, y: -1 } }
    ];
    frightenedTimer = 0;
  }

  function resetGame() {
    map = cloneMap();
    score = 0;
    lives = 3;
    gameOver = false;
    stepCounter = 0;
    resetPositions();
    updateUI();
    overlayEl.classList.remove("show");
    lastStepTime = performance.now();
    if (animId) cancelAnimationFrame(animId);
    canvas.focus();
    animId = requestAnimationFrame(loop);
  }

  function updateUI() {
    scoreEl.textContent = score;
    livesEl.textContent = lives;
    dotsLeftEl.textContent = countDots();
  }

  function canMove(x, y) {
    if (y < 0 || y >= ROWS) return false;
    if (x < 0 || x >= COLS) return true;
    return map[y][x] !== 1;
  }

  function wrapX(x) {
    if (x < 0) return COLS - 1;
    if (x >= COLS) return 0;
    return x;
  }

  function endGame(isWin) {
    gameOver = true;
    overlayTitleEl.textContent = isWin ? "Você Venceu!" : "Fim de Jogo";
    overlayTitleEl.style.color = isWin ? "#22c55e" : "#ff4b4b";
    finalScoreEl.textContent = score;
    overlayEl.classList.add("show");
  }

  function checkCollisions() {
    for (const g of ghosts) {
      if (g.x === pacman.x && g.y === pacman.y) {
        if (frightenedTimer > 0) {
          score += 200;
          g.x = 9;
          g.y = 9;
          g.prevX = 9;
          g.prevY = 9;
          updateUI();
        } else {
          lives -= 1;
          updateUI();
          if (lives <= 0) {
            endGame(false);
          } else {
            resetPositions();
          }
          return true;
        }
      }
    }
    return false;
  }

  function moveGhosts() {
    for (const g of ghosts) {
      g.prevX = g.x;
      g.prevY = g.y;

      const options = DIRS.filter(d => {
        const nx = wrapX(g.x + d.x);
        const ny = g.y + d.y;
        return canMove(nx, ny);
      });

      const nonReverse = options.filter(d => !(d.x === -g.dir.x && d.y === -g.dir.y));
      const choices = nonReverse.length > 0 ? nonReverse : options;
      if (choices.length === 0) continue;

      let chosen;
      if (frightenedTimer > 0) {
        chosen = choices[Math.floor(Math.random() * choices.length)];
      } else if (Math.random() < 0.65) {
        choices.sort((a, b) => {
          const da = Math.hypot(wrapX(g.x + a.x) - pacman.x, g.y + a.y - pacman.y);
          const db = Math.hypot(wrapX(g.x + b.x) - pacman.x, g.y + b.y - pacman.y);
          return da - db;
        });
        chosen = choices[0];
      } else {
        chosen = choices[Math.floor(Math.random() * choices.length)];
      }

      g.dir = chosen;
      g.x = wrapX(g.x + chosen.x);
      g.y = g.y + chosen.y;
    }
  }

  function stepSimulation() {
    if (gameOver) return;
    stepCounter++;

    if (frightenedTimer > 0) frightenedTimer--;

    pacman.prevX = pacman.x;
    pacman.prevY = pacman.y;

    const nx = wrapX(pacman.x + pacman.nextDir.x);
    const ny = pacman.y + pacman.nextDir.y;
    if ((pacman.nextDir.x !== 0 || pacman.nextDir.y !== 0) && canMove(nx, ny)) {
      pacman.dir = { ...pacman.nextDir };
    }

    const px = wrapX(pacman.x + pacman.dir.x);
    const py = pacman.y + pacman.dir.y;
    if ((pacman.dir.x !== 0 || pacman.dir.y !== 0) && canMove(px, py)) {
      pacman.x = px;
      pacman.y = py;
    }

    const cell = map[pacman.y][pacman.x];
    if (cell === 0) {
      map[pacman.y][pacman.x] = 2;
      score += 10;
      updateUI();
    } else if (cell === 3) {
      map[pacman.y][pacman.x] = 2;
      score += 50;
      frightenedTimer = 42;
      updateUI();
    }

    if (checkCollisions()) return;

    if (frightenedTimer === 0 || stepCounter % 2 === 0) {
      moveGhosts();
      checkCollisions();
    }

    if (countDots() === 0) {
      endGame(true);
    }
  }

  function lerpTile(prev, curr, t) {
    if (Math.abs(curr - prev) > 2) return curr;
    return prev + (curr - prev) * t;
  }

  function draw(t, now) {
    ctx.clearRect(0, 0, canvas.width, canvas.height);

    for (let r = 0; r < ROWS; r++) {
      for (let c = 0; c < COLS; c++) {
        const val = map[r][c];
        const x = c * TILE;
        const y = r * TILE;

        if (val === 1) {
          ctx.fillStyle = "#1e3a8a";
          ctx.fillRect(x + 2, y + 2, TILE - 4, TILE - 4);
          ctx.strokeStyle = "#3b82f6";
          ctx.lineWidth = 1.5;
          ctx.strokeRect(x + 2.5, y + 2.5, TILE - 5, TILE - 5);
        } else if (val === 0) {
          ctx.fillStyle = "#fde68a";
          ctx.beginPath();
          ctx.arc(x + TILE / 2, y + TILE / 2, 3, 0, Math.PI * 2);
          ctx.fill();
        } else if (val === 3) {
          const pulse = 5.5 + Math.sin(now * 0.008) * 1.4;
          ctx.fillStyle = "#fef08a";
          ctx.beginPath();
          ctx.arc(x + TILE / 2, y + TILE / 2, pulse, 0, Math.PI * 2);
          ctx.fill();
        }
      }
    }

    const pmIx = lerpTile(pacman.prevX, pacman.x, t);
    const pmIy = lerpTile(pacman.prevY, pacman.y, t);
    const pmx = pmIx * TILE + TILE / 2;
    const pmy = pmIy * TILE + TILE / 2;

    let angle = 0;
    if (pacman.dir.x === -1) angle = Math.PI;
    else if (pacman.dir.y === -1) angle = -Math.PI / 2;
    else if (pacman.dir.y === 1) angle = Math.PI / 2;

    const mouthPhase = Math.abs(Math.sin(now * 0.014));
    const mouth = (0.04 + mouthPhase * 0.22) * Math.PI;

    ctx.save();
    ctx.translate(pmx, pmy);
    ctx.rotate(angle);
    ctx.fillStyle = "#facc15";
    ctx.beginPath();
    ctx.moveTo(0, 0);
    ctx.arc(0, 0, TILE * 0.42, mouth, Math.PI * 2 - mouth);
    ctx.closePath();
    ctx.fill();
    ctx.restore();

    for (const g of ghosts) {
      const gIx = lerpTile(g.prevX, g.x, t);
      const gIy = lerpTile(g.prevY, g.y, t);
      const gx = gIx * TILE + TILE / 2;
      const gy = gIy * TILE + TILE / 2;
      const r = TILE * 0.4;
      const isScared = frightenedTimer > 0;
      const blinkWhite = isScared && frightenedTimer < 10 && Math.floor(now / 120) % 2 === 0;

      ctx.fillStyle = isScared ? (blinkWhite ? "#f8fafc" : "#2563eb") : g.color;
      ctx.beginPath();
      ctx.arc(gx, gy - 2, r, Math.PI, 0);
      ctx.lineTo(gx + r, gy + r);
      ctx.lineTo(gx + r * 0.33, gy + r * 0.65);
      ctx.lineTo(gx, gy + r);
      ctx.lineTo(gx - r * 0.33, gy + r * 0.65);
      ctx.lineTo(gx - r, gy + r);
      ctx.closePath();
      ctx.fill();

      ctx.fillStyle = "#ffffff";
      ctx.beginPath();
      ctx.arc(gx - 4, gy - 3, 3, 0, Math.PI * 2);
      ctx.arc(gx + 4, gy - 3, 3, 0, Math.PI * 2);
      ctx.fill();

      ctx.fillStyle = "#0f172a";
      ctx.beginPath();
      ctx.arc(gx - 4 + g.dir.x * 1.2, gy - 3 + g.dir.y * 1.2, 1.5, 0, Math.PI * 2);
      ctx.arc(gx + 4 + g.dir.x * 1.2, gy - 3 + g.dir.y * 1.2, 1.5, 0, Math.PI * 2);
      ctx.fill();
    }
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

  window.addEventListener("keydown", (e) => {
    const k = e.key.toLowerCase();
    if (["arrowup", "arrowdown", "arrowleft", "arrowright", " "].includes(k)) {
      e.preventDefault();
    }
    if (k === "arrowup" || k === "w") pacman.nextDir = { x: 0, y: -1 };
    else if (k === "arrowdown" || k === "s") pacman.nextDir = { x: 0, y: 1 };
    else if (k === "arrowleft" || k === "a") pacman.nextDir = { x: -1, y: 0 };
    else if (k === "arrowright" || k === "d") pacman.nextDir = { x: 1, y: 0 };
    else if (k === "r") resetGame();
  });

  document.getElementById("restartBtn").addEventListener("click", resetGame);
  document.getElementById("restartOverlayBtn").addEventListener("click", resetGame);

  resetGame();
</script>
</body>
</html>
"""

st.iframe(GAME_HTML, height=700)
