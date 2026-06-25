import math

# NIST ionization energies
ionization_eV = {
    "Xenon (Xe)":  {"I1": 12.1298, "I2": 21.2098, "mass_amu": 131.29},
    "Krypton (Kr)": {"I1": 13.9996, "I2": 24.3599, "mass_amu": 83.80},
    "Argon (Ar)":  {"I1": 15.7596, "I2": 27.6297, "mass_amu": 39.95},
    "Cesium (Cs)": {"I1": 3.8939,  "I2": 23.1574, "mass_amu": 132.91},
    "Bismuth (Bi)": {"I1": 7.2855, "I2": 16.7030, "mass_amu": 208.98},
}

hbar  = 1.0546e-34  # J·s
m_e   = 9.109e-31   # kg
eV_J  = 1.602e-19   # J/eV

def compute_wkb_tunneling(elem, E_fac=0.80, d_bar=0.5e-10):
    if elem not in ionization_eV:
        raise ValueError(f"Unknown element {elem}")
    d = ionization_eV[elem]
    V0 = d["I1"] * eV_J
    E = E_fac * V0
    kappa = math.sqrt(2 * m_e * (V0 - E)) / hbar
    T_wkb = math.exp(-2 * kappa * d_bar)
    return {
        "T_WKB": float(T_wkb),
        "kappa_m_inv": float(kappa),
        "efficiency_boost_pct": T_wkb * 1e10 * 100
    }

def compute_isp_gain(eta_base=0.61, delta_eta=0.10, Isp_base=3100):
    eta_new = min(0.95, eta_base + delta_eta)
    Isp_new = int(Isp_base * math.sqrt(eta_new / eta_base))
    return {
        "baseline_Isp_s": Isp_base,
        "enhanced_Isp_s": Isp_new,
        "gain_pct": round((Isp_new / Isp_base - 1) * 100, 2)
    }
