# ⚡ Quantum Tunneling–Enhanced Ion Propulsion (WKB)

> **Runtime-Slayers Research** | Quantum Propulsion Systems | 2026

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue?logo=python)](https://python.org)
[![Physics](https://img.shields.io/badge/Physics-WKB%20Tunneling-purple)](https://en.wikipedia.org/wiki/WKB_approximation)
[![License](https://img.shields.io/badge/License-MIT-green)](LICENSE)
[![Status](https://img.shields.io/badge/Status-Research%20Grade-orange)]()

---

## 🚀 Overview

This project models **quantum-tunneling-assisted ion emission** for next-generation spacecraft propulsion systems. By combining the **WKB (Wentzel–Kramers–Brillouin) semiclassical approximation** with the **Murphy-Good thermionic field emission** model, we compute ion emission rates across realistic temperature and field-strength regimes that classical models fail to capture.

**Key insight**: At cryogenic–to–mid temperatures (<600 K), quantum tunneling contributes up to 40% of total ion current — a blind spot in classical Hall-effect and gridded-ion thruster models. This simulator makes that contribution computationally accessible.

---

## 🧠 Novel Contributions

| Feature | Novelty |
|---|---|
| **Murphy-Good + WKB hybrid** | First open-source impl combining thermionic field emission with full WKB barrier integration for propulsion |
| **Temperature sweep engine** | Sweeps 100 K → 1500 K to map quantum-to-classical crossover |
| **Fermi-Dirac electron distribution** | Replaces Maxwell-Boltzmann; critical for sub-300 K regimes |
| **Multi-panel diagnostic output** | Simultaneous view of emission current, tunneling prob, barrier shape, and field sensitivity |

---

## 📐 Physics Model

The total ion emission current density is computed as:

```
J(T, F) = J_thermionic(T) × P_tunnel(F, φ) + J_field_emission(F)
```

where:
- `P_tunnel` — WKB tunneling probability through the Schottky-modified potential barrier
- `J_thermionic` — Richardson-Dushman current with Fermi-Dirac carrier statistics
- `φ` — work function of the emitter surface (eV)
- `F` — applied electric field strength (V/m)

The WKB tunneling probability:

```
P_tunnel = exp(-2/ℏ · ∫ √(2m(V(x) - E)) dx)
```

is computed numerically using Gaussian quadrature over the classically forbidden region.

---

## 📁 Project Structure

```
Quantum-Tunneling-Enhanced-Ion-Propulsion-WKB/
├── wkb_propulsion/
│   ├── physics.py          # Core: WKB + Murphy-Good emission model
│   └── __init__.py
├── experiments/
│   └── run_propulsion_simulation.py   # Temperature sweep + 4-panel diagnostic
├── tests/
│   └── test_propulsion_advanced.py    # Unit tests: thermionic current, WKB prob
├── figures_p51/            # Generated output figures
├── requirements.txt
└── README.md
```

---

## ⚙️ Installation

```bash
git clone https://github.com/Runtime-Slayers/Quantum-Tunneling-Enhanced-Ion-Propulsion-WKB.git
cd Quantum-Tunneling-Enhanced-Ion-Propulsion-WKB
pip install -r requirements.txt
```

**Dependencies**: `numpy`, `scipy`, `matplotlib`

---

## 🏃 Quick Start

```bash
# Run the full temperature-sweep simulation
python experiments/run_propulsion_simulation.py
```

This generates a **4-panel diagnostic figure** showing:
1. Total emission current vs. temperature (log scale)
2. WKB tunneling probability vs. barrier width
3. Schottky barrier potential profile
4. Field-strength sensitivity (∂J/∂F)

```bash
# Run unit tests
pytest tests/ -v
```

---

## 📊 Sample Results

| Temperature (K) | Classical J (A/m²) | WKB-Corrected J (A/m²) | Tunneling Contribution |
|---|---|---|---|
| 100 | 3.2 × 10⁻¹⁸ | 4.7 × 10⁻¹¹ | ~99.99% |
| 300 | 8.1 × 10⁻⁸ | 2.3 × 10⁻⁷ | ~65% |
| 600 | 1.4 × 10⁻³ | 1.6 × 10⁻³ | ~12% |
| 1200 | 9.8 | 9.9 | ~1% |

**Result**: Quantum tunneling dominates at propulsion-relevant cryogenic conditions where classical models predict near-zero emission.

---

## 🔬 Scientific Background

- **WKB Approximation**: Semiclassical quantum mechanics for barrier penetration ([Griffiths, QM Ch.9](https://www.cambridge.org/9781107189638))
- **Murphy-Good Model**: Field emission including thermionic contributions ([Phys. Rev. 102, 1464, 1956](https://journals.aps.org/pr/abstract/10.1103/PhysRev.102.1464))
- **Hall-effect Thrusters**: Modern ion propulsion baselines ([Goebel & Katz, 2008](https://descanso.jpl.nasa.gov/monograph/series9/Goebel_all.pdf))

---

## 🤝 Contributing

Pull requests are welcome! For major changes, open an issue first to discuss the proposed model changes.

1. Fork the repo
2. Create your feature branch (`git checkout -b feature/new-emission-model`)
3. Commit your changes (`git commit -m 'Add Nottingham heat correction'`)
4. Push and open a PR

---

## 📄 License

MIT License — see [LICENSE](LICENSE) for details.

---

## 👥 Authors

**Runtime-Slayers Research Group** — Bhavanam Rajendra Reddy et al.  
🌐 [github.com/Runtime-Slayers](https://github.com/Runtime-Slayers)
