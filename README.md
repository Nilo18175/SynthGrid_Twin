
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

## Voltage drop in a 3-bus low-voltage grid

**Does a customer at the end of a 300 m cable stay within the ±10 % voltage band? Yes: at about 0.943 pu (377 V), with a margin of 0.043 pu.** This is an estimate for one load case. A pandapower load flow will check it next.

```text
Bus 1 (slack) ---- transformer ---- Bus 2 ---- cable, 300 m ---- Bus 3 (customer)
20 kV              160 kVA          0.4 kV     NAYY 4x150 SE     66.5 kW, 49.9 kvar
```

| Case | Total drop (pu) | Customer voltage |
|---|---|---|
| Load alone | 0.0567 | 0.943 pu (377 V) |
| With 20 kW PV | 0.0474 | 0.953 pu (381 V) |
| Compensated to cos φ = 0.95 | 0.0422 | 0.958 pu (383 V) |

The cable causes 59 % of the drop. Compensation helps more than PV, mainly because the transformer is mostly reactive. No measure is needed as long as the medium-voltage side stays above roughly 0.96 pu.

**Method:** the bus admittance matrix is built by hand and in Python, and both agree within 0.001 pu. The voltage drop per branch is estimated in per unit with ΔU ≈ r · P + x · Q.

**Assumptions:** slack voltage 1.0 pu, no cable capacitance or magnetising current, typical catalogue values for the cable.

**About the matrix:**
- Why it is symmetric: the matrix is symmetric since the value of the admittance doesn't depend on the current's direction.
- Why it is singular without shunt elements: the matrix is singular because there is no path to ground without shunt elements, thus equal voltages at all buses drive no current and the matrix's rows and columns sum to 0. The currents therefore fix only the voltage differences, and a load flow needs a slack bus as reference.
- What y22 means physically: y22 represents the required current to hold bus 2 at 1 pu while both the other voltages are at 0 pu. It equals the sum of the transformer and cable admittances, because the current leaves through both branches. 

Details: [Ybus.ipynb](Ybus.ipynb), tests: [test_ybus.py](tests/test_ybus.py)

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
- [ ] Validation against pandapower
- [ ] Newton-Raphson solver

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
│       └── ybus.py              # Cable impedance, branch class and Ybus
├── tests/
│   ├── test_basics.py           # pytest suite for basics.py
│   └── test_ybus.py             # pytest suite for ybus.py
├── Power_System_Tools.ipynb     # Three-phase power and per-unit basics
├── Ybus.ipynb                   # 3-bus grid and ybus
├── pyproject.toml               # Package configuration
├── requirements.txt
├── .gitignore
└── README.md
```

The structure will grow with each phase.

## Literature

- A. J. Schwab, *Elektroenergiesysteme: Smarte Stromversorgung im Zeitalter der Energiewende*, 7th ed., Springer Vieweg, 2022.
- D. Oeding, B. R. Oswald, *Elektrische Kraftwerke und Netze*, 8th ed., Springer Vieweg, 2016.
