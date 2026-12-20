# Conway's Game of Life (Python)

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![PyQt5](https://img.shields.io/badge/GUI-PyQt5-41CD52?logo=qt&logoColor=white)
![NumPy](https://img.shields.io/badge/Engine-NumPy-013243?logo=numpy&logoColor=white)
![Tests](https://img.shields.io/badge/Tests-pytest-0A9EDC?logo=pytest&logoColor=white)
![Docs](https://img.shields.io/badge/Docs-Sphinx-0A507A?logo=sphinx&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-yellow.svg)
[![CI](https://github.com/michalkudyk/game-of-life-python/actions/workflows/ci.yml/badge.svg)](https://github.com/michalkudyk/game-of-life-python/actions/workflows/ci.yml)

An interactive desktop simulator of **Conway's Game of Life** (and general Life-like cellular automata) built with **Python**, **PyQt5**, and **NumPy**, complete with a custom pattern editor, live rule editing, unit tests, and Sphinx API documentation.

## Demo

![Conway's Game of Life Demo](docs/_static/demo.gif)

## Features

- **Vectorized NumPy Simulation Engine** — computes 8-neighbor Moore counts across the entire grid using `np.roll` with toroidal (wrap-around) boundary conditions.
- **Interactive PyQt5 Board** — click or drag to paint cells, step one generation at a time (`Step`), pause/resume simulation, clear the board, or randomize it with a configurable alive probability (`0–100%`).
- **Live Stats & Rule Presets (Survive / Born)** — real-time generation and live-cell counters, built-in rule presets (*Conway's Life*, *HighLife*, *Seeds*, *Day & Night*), plus individual checkboxes for survival and birth neighbor counts (`0–8`).
- **Custom Shape Builder & Pattern Presets** — draw custom 15×15 patterns or load classics (*Glider*, *Blinker*, *LWSS*, *Pulsar*) and stamp them onto the main grid with a translucent hover preview.
- **Adjustable Grid Size & Speed** — dynamically resize the board (`20×20` to `100×100`, preserving overlapping cells) and tune generation delay (`10 ms – 1000 ms`).
- **Automated Testing & Docs** — decoupled simulation logic verified with `pytest` and GitHub Actions CI, plus Sphinx API documentation.

## Project Structure

```text
game-of-life-python/
├── src/
│   ├── logic.py          # GameOfLife simulation model (NumPy, toroidal rules)
│   ├── exceptions.py     # Custom domain exceptions
│   ├── presets.py        # Built-in rule and pattern presets
│   ├── grid.py           # PyQt5 grid widgets (main board & shape builder)
│   ├── options.py        # PyQt5 control panel (controls, presets, stats)
│   └── main.py           # Application entry point & MainWindow controller
├── tests/
│   └── test_logic.py     # Unit tests for simulation rules, patterns, and presets
├── .github/workflows/
│   └── ci.yml            # GitHub Actions CI (pytest + Sphinx build)
├── docs/                 # Sphinx documentation sources (reStructuredText)
├── LICENSE               # MIT License
├── pyproject.toml        # Project metadata, dev dependencies, pytest config
└── requirements.txt      # Runtime dependencies
```

## Getting Started

### Prerequisites

- Python **3.10+**

### Installation

```bash
git clone https://github.com/michalkudyk/game-of-life-python.git
cd game-of-life-python

python3 -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

pip install -r requirements.txt
```

For development (running tests and building documentation):

```bash
pip install -e ".[dev]"
```

### Running the Application

```bash
python src/main.py
```

## Running Tests

Unit tests cover rule parsing, exception handling, toroidal boundary wrapping, and classic Conway's Game of Life patterns (*Block*, *Blinker*, *Glider*, and custom *Seeds* rules):

```bash
pytest -v
```

## Documentation

API documentation is maintained with **Sphinx** using Google-style docstrings.

- Documentation entry point: [`docs/index.rst`](docs/index.rst)
- Build HTML documentation locally:

```bash
cd docs
make html
```

Then open `docs/_build/html/index.html` in your browser.
