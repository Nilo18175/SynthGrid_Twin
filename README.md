
# SynthGrid_Twin

Generates synthetic low voltage distribution grids in Python, checks them with load flow calculations against SimBench benchmark networks, and shows the results in a Grafana dashboard.

Status: Phase 1 (load flow foundations) is in progress. Details under [Status](#status).

## What it does

The workflow the project is building toward:

1. Generate a synthetic low voltage network.
2. Run a load flow calculation on it.
3. Compare the results with SimBench reference networks using engineering metrics.
4. Store the results in PostgreSQL and query them.
5. Browse them in Grafana, including scenarios with PV and battery storage.

## Why this project

Distribution grids are changing as PV systems, batteries and electric vehicles connect to them. Studying that takes power system theory and working simulation code. I study mechanical engineering with a focus on power engineering, and this project is where I combine the two: grid modelling on one side, Python, data handling and visualization on the other. I enjoy the work, and it prepares a possible Bachelor's thesis on grid model generation.

## Status

### Phase 1: Foundations and load flow (in progress)

- [x] Three phase power calculations
- [x] Power triangle visualization
- [x] Reactive power compensation
- [x] Transformer per unit modelling
- [x] Basic load flow workflow
- [x] Ybus matrix
- [ ] Newton-Raphson solver
- [ ] Validation against pandapower

### Phase 2: Synthetic grid generation (planned)

- [ ] SimBench network analysis and metric extraction
- [ ] Literature review on synthetic distribution grids
- [ ] Synthetic grid generator
- [ ] Evaluation against SimBench networks

### Phase 3: Dashboard and storage (planned)

- [ ] PV integration studies
- [ ] PostgreSQL integration
- [ ] Grafana dashboard
- [ ] Battery storage model
- [ ] PV and battery scenarios
- [ ] Automated result visualization

### Phase 4: Optional extensions

Load and PV forecasting, TabPFN experiments, GIS visualization in QGIS, further dashboard features.

## Tech stack

| Area | Tools |
|---|---|
| Power system methods | Per unit system, three phase calculations, transformer models, Ybus, Newton-Raphson load flow |
| Python | Python, NumPy, Pandas, Matplotlib, NetworkX |
| Grid modelling | pandapower, SimBench |
| Data | PostgreSQL, Docker, Docker Compose |
| Visualization | Grafana |
| Optional | TabPFN, scikit-learn, QGIS |

## Getting started

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
pip install -e .
pytest
```

On Linux or macOS, activate with `source .venv/bin/activate` instead.

## Repository structure
```text
SynthGrid_Twin/
├── docs/
│   └── images/                  # Photos of the hand calculation
├── src/
│   └── synthgrid/
│       ├── __init__.py
│       ├── basics.py            # Power, compensation and per-unit functions
│       └── Ybus.py              # Cable impedance, branch class and Ybus
├── tests/
│   └── test_basics.py           # pytest suite for basics.py
├── Power_System_Tools.ipynb     # Three-phase power and per-unit basics
├── ybus.ipynb                   # 3-bus grid and ybus (in progress)
├── pyproject.toml               # Package configuration
├── requirements.txt
├── .gitignore
└── README.md
```

The structure will grow with each phase.

## Literature

- A. J. Schwab, *Elektroenergiesysteme: Smarte Stromversorgung im Zeitalter der Energiewende*, 7th ed., Springer Vieweg, 2022.
- D. Oeding, B. R. Oswald, *Elektrische Kraftwerke und Netze*, 8th ed., Springer Vieweg, 2016.
