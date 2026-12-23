<p align="center">
  <img src="images/screenshots/endless.png" alt="The Endless level in INFERNO, with AI requests waiting on the left and four GPU servers on an isometric floor" width="100%">
</p>

<h1 align="center">INFERNO</h1>

<p align="center">
  <img src="https://img.shields.io/badge/python-3.11%2B-ffc857?style=flat-square&logo=python&logoColor=white" alt="Python 3.11 or newer">
  <img src="https://img.shields.io/badge/graphics-cmu__graphics-1c1d25?style=flat-square" alt="Built with cmu_graphics">
  <img src="https://img.shields.io/badge/schedulers-FCFS%20%7C%20SJF%20%7C%20EDF%20%7C%20Mem--Fit-1c1d25?style=flat-square" alt="Schedulers: FCFS, SJF, EDF and Mem-Fit">
  <img src="https://img.shields.io/badge/solver-backtracking-f0604d?style=flat-square" alt="Backtracking solver">
</p>

<p align="center">
  <a href="https://youtu.be/SMSt_S81ad0">Demo video</a> |
  <a href="#how-it-works">How it works</a> |
  <a href="#features">Features</a> |
  <a href="#setup">Setup</a> |
  <a href="#controls">Controls</a> |
  <a href="#project-layout">Layout</a>
</p>

INFERNO is a data center simulation game about AI inference scheduling. When people use a chatbot or an image generator, each request needs GPU memory and has to finish before the user gives up, so a scheduler must decide where and when every request runs. In INFERNO, the player takes on the role of that scheduler by dragging incoming requests onto GPU servers with limited memory.

After each level, four scheduling algorithms replay the same requests under the same rules, along with a backtracking solver on the first three levels, and the results screen shows how the player compares and which algorithm did better. INFERNO was built in Python as a term project for 15-112 at Carnegie Mellon University.

## How it works

The game is built around a simulation of the data center that runs separately from the graphics. Because the simulation does not depend on the screen, the same code runs the live game, previews a move before it is made, and lets each algorithm play the level on its own.

```mermaid
flowchart LR
    A["Level data<br/>servers and requests"] --> B["Simulation"]
    C["Player<br/>drag and drop"] --> B
    D["Schedulers<br/>FCFS, SJF, EDF, Mem-Fit"] --> B
    E["Solver<br/>backtracking"] --> B
    B --> F["Leaderboard"]
```

- **Simulation:** The game advances in small time steps, 30 times per second. In each step, new requests arrive, requests that waited past their deadline leave, and every server makes progress on the requests it is running. A server can run several requests at once as long as they fit in its memory, and the rest wait in a queue.
- **Overheating:** Filling a server completely is not always the best choice. Once a server uses 90% of its memory or more, it overheats and runs at half speed, which slows down every request on it.
- **Placement preview:** While a request is being dragged, the game shows what would happen on each server. It makes a deep copy of the server, adds the request to the copy, and runs the copy forward until the request finishes, so the payout can be shown without changing the real game.
- **Schedulers:** Each algorithm picks the next request and the server to place it on by its own rule. They all play a fresh copy of the level, so every score on the leaderboard comes from the same requests.
- **Solver:** The solver looks for the plan with the fewest late requests by using backtracking. It assigns requests one at a time, simulates each partial plan, and goes back as soon as the plan has as many late requests as the best one found. The search stops after about 3,000 attempts so that levels load quickly.
- **Isometric graphics:** The board is a flat 8 by 8 grid drawn at an angle to look 3D. One function converts grid positions to screen positions for drawing, and another reverses it to find the tile under the mouse.

### Scheduling algorithms

| Algorithm | Next request | Server |
|---|---|---|
| **FCFS** (first come, first served) | Earliest arrival | First one with room |
| **SJF** (shortest job first) | Least work | Fastest one with room |
| **EDF** (earliest deadline first) | Closest deadline | One with the most free memory |
| **Mem-Fit** (memory fit) | Largest memory | One with the least free memory that still fits |

No single algorithm wins every level. For example, Mem-Fit ties for the best score on the deadlines level but is the first to lose in endless mode, so players have to adapt their strategy instead of copying one rule.

## Features

<p align="center">
  <img src="images/screenshots/preview.png" alt="Dragging a request shows the expected payout above each server" width="49%">
  <img src="images/screenshots/results.png" alt="The results screen compares the player with each algorithm" width="49%">
</p>

| Feature | What it does |
|---|---|
| **Four levels** | Starts with a guided level, then focuses on memory, deadlines, and an endless mode that keeps speeding up |
| **Payouts** | Pays $5 plus a quarter of the request's memory size, with half pay for late requests and a $5 penalty for each one that leaves |
| **Combos** | Doubles the payout from the third on-time request in a row and triples it from the sixth |
| **Power-ups** | Lets players spend cash on a hint from the solver, slower time, longer deadlines, faster GPUs, or an extra life |
| **Leaderboard** | Ranks the player against every algorithm and explains why the top one scored higher |
| **Stars** | Awards up to 3 stars for beating the algorithms and matching the solver |

## Setup

INFERNO needs Python 3.11 or newer and the `cmu-graphics` package.

```bash
git clone https://github.com/ipyoon/inferno.git
cd inferno
python3 -m venv venv
source venv/bin/activate
pip install cmu-graphics
python main.py
```

The game uses three free pixel fonts, [Pixelify Sans](https://fonts.google.com/specimen/Pixelify+Sans), [Silkscreen](https://fonts.google.com/specimen/Silkscreen), and [VT323](https://fonts.google.com/specimen/VT323). It still runs without them, but installing them makes it look like the screenshots.

## Controls

Requests are placed by dragging a card from the left onto a server.

| Key | Action |
|---|---|
| <kbd>1</kbd> to <kbd>4</kbd> | Jump to a level |
| <kbd>Space</kbd> | Pause or resume |
| <kbd>H</kbd> | Buy a hint (levels 1 to 3) |
| <kbd>R</kbd> | Restart the level |
| <kbd>M</kbd> | Return to the home screen |

## Project layout

```
inferno/
├── main.py         starts the game and handles the mouse, keyboard and timer
├── game.py         levels, power-ups, scoring and results
├── simulation.py   requests, servers, time steps and scheduling algorithms
├── solver.py       backtracking search for the plan with the fewest late requests
├── graphics.py     isometric drawing and visual effects
├── screens.py      home, tutorial, gameplay and results screens
├── settings.py     level data, prices, colors and constants
└── images/         sprites and screenshots
```
