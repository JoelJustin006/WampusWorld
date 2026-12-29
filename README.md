# WUMPUS WORLD AI LAB – Intelligent Agent Simulation and Decision System

**Course:** BCS515B Artificial Intelligence  
**Stack:** React 18, Vite, Tailwind CSS, Framer Motion, Recharts, Lucide React | Python 3.12, Flask, Flask-CORS, Flask-SocketIO, NumPy, SQLite | Pytest & Vitest

---

## Overview

Wumpus World AI Lab is an interactive dark-fantasy dungeon exploration game and AI experimentation platform. It maintains a strict architectural boundary between the **Game Engine** (ground-truth cave layout) and the **AI Engine** (partial-observability percepts and propositional belief state).

### Key Modules
1. **Main Menu & Settings (`/`, `/settings`):** Animated dungeon portal, New Expedition, Continue Game, How to Play guide, and SQLite-persisted preferences.
2. **Manual Exploration (`/play`):** Responsive `4×4`, `6×6`, and `8×8` dungeon grid with keyboard controls (`WASD`/Arrows, `G` Grab, `F`/`Space` Shoot, `C` Climb), Fog of War, Torchlight, Web Audio SFX, live timer, score, and Victory/Defeat modal.
3. **Autonomous AI & Knowledge Explorer (`/ai`):** Propositional Knowledge Base, unit-propagation & stench-intersection Inference Engine, human-readable reasoning explanations, clickable Decision Timeline, speed slider, and locked-until-completion Post-Game Privileged Map view.
4. **Algorithm Laboratory (`/lab`):** Independent implementations of **BFS**, **DFS**, **A\***, **Greedy Best-First Search**, **Knowledge-Based Agent**, and optional **Q-Learning (RL)** compared on identical seeds with node counts, memory usage (`tracemalloc`), execution time, visual playback, and RL learning curves.
5. **AI Analytics Dashboard (`/analytics`):** Real SQLite-computed KPIs, Recharts Bar/Line/Pie charts, Exploration Heatmap, multi-dimensional filters, and reproducible Experiment Manager.
6. **Game History & Replay (`/history`):** Browse saved sessions and replay any expedition step by step alongside its Decision Timeline.

---

## Windows PowerShell Setup & Run Instructions

### Terminal 1 — Backend (Flask + SQLite)
```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\pip.exe install -r requirements.txt
.\.venv\Scripts\python.exe run.py
```
Backend runs at `http://127.0.0.1:5000` (health check: `GET /api/health`).

### Terminal 2 — Frontend (React + Vite)
```powershell
cd frontend
npm install
npm run dev
```
Frontend runs at `http://localhost:5173`.

---

## Running Automated Tests

```powershell
# Backend (Pytest)
cd backend
.\.venv\Scripts\pytest.exe

# Frontend (Vitest + Production Build)
cd frontend
npm test
npm run build
```
