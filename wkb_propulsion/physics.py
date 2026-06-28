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

e_charge = 1.6022e-19  # C
eps0 = 8.8542e-12      # F/m

def compute_wkb_tunneling(elem, E_fac=0.80, d_bar=0.5e-10, barrier_type="rectangular", F_ext=0.0):
    """
    Computes WKB tunneling probability through different barrier profiles.
    
    Parameters:
    - elem: element name (e.g. "Xenon (Xe)")
    - E_fac: electron energy as fraction of ionization energy V0
    - d_bar: barrier width in meters
    - barrier_type: "rectangular", "triangular", "parabolic", or "schottky"
    - F_ext: external electric field in V/m (used for triangular and schottky)
    """
    if elem not in ionization_eV:
        raise ValueError(f"Unknown element {elem}")
    
    d = ionization_eV[elem]
    V0 = d["I1"] * eV_J
    E = E_fac * V0
    
    # Calculate Schottky barrier lowering (image charge effect) if F_ext is present
    delta_V = 0.0
    if F_ext > 0 and barrier_type == "schottky":
        delta_V = math.sqrt((e_charge**3) * F_ext / (4 * math.pi * eps0))
    
    V0_eff = max(1e-25, V0 - delta_V)
    
    if E >= V0_eff:
        return {
            "T_WKB": 1.0,
            "kappa_m_inv": 0.0,
            "efficiency_boost_pct": 100.0
        }
        
    # Define potential profile V(x) cut off at d_bar
    if barrier_type == "rectangular":
        def V_func(x): return V0_eff
        x_min, x_max = 0.0, d_bar
    elif barrier_type == "triangular":
        # V(x) = V0_eff - e * F_ext * x
        def V_func(x): return max(0.0, V0_eff - e_charge * F_ext * x)
        x_min, x_max = 0.0, d_bar
    elif barrier_type == "parabolic":
        # V(x) = V0_eff * (1 - (2x/d - 1)^2)
        def V_func(x): return V0_eff * (1.0 - (2.0 * x / d_bar - 1.0)**2)
        x_min, x_max = 0.0, d_bar
    elif barrier_type == "schottky":
        x_cutoff = 1e-11
        def V_func(x):
            image_term = (e_charge**2) / (16 * math.pi * eps0 * max(x_cutoff, x))
            return max(0.0, V0 - e_charge * F_ext * x - image_term)
        x_min, x_max = x_cutoff, d_bar
    else:
        raise ValueError(f"Unknown barrier type {barrier_type}")
        
    # Integrate kappa(x) over the region where V(x) > E
    steps = 1000
    xs = [x_min + (x_max - x_min) * i / steps for i in range(steps + 1)]
    dx = xs[1] - xs[0]
    
    integral = 0.0
    for x in xs:
        Vx = V_func(x)
        if Vx > E:
            k = math.sqrt(2 * m_e * (Vx - E)) / hbar
            integral += k * dx
            
    T_wkb = math.exp(-2 * integral)
    kappa = math.sqrt(2 * m_e * (V0_eff - E)) / hbar
    return {
        "T_WKB": float(T_wkb),
        "kappa_m_inv": float(kappa),
        "efficiency_boost_pct": T_wkb * 1e10 * 100
    }

def compute_transmission_at_energy(E_x_J, V0_J, F_ext, d_bar):
    """
    Computes WKB transmission probability for an electron with energy E_x_J.
    V0_J is the work function (barrier height at x=0) in Joules.
    """
    x_cutoff = 1e-11
    def V_func(x):
        image_term = (e_charge**2) / (16 * math.pi * eps0 * max(x_cutoff, x))
        return max(0.0, V0_J - e_charge * F_ext * x - image_term)
    
    if F_ext > 0:
        x_max_barrier = math.sqrt(e_charge / (16 * math.pi * eps0 * F_ext))
        V_max = V_func(x_max_barrier)
    else:
        V_max = V0_J
        
    if E_x_J >= V_max:
        return 1.0
        
    steps = 200
    xs = [x_cutoff + (d_bar - x_cutoff) * i / steps for i in range(steps + 1)]
    dx = xs[1] - xs[0]
    
    integral = 0.0
    for x in xs:
        Vx = V_func(x)
        if Vx > E_x_J:
            k = math.sqrt(2 * m_e * (Vx - E_x_J)) / hbar
            integral += k * dx
            
    return math.exp(-2 * integral)

def compute_thermal_field_emission(elem, F_ext, T, work_function_eV=4.5, d_bar=5e-10):
    """
    Computes emission current density J (A/m^2) using Murphy-Good thermal-field emission.
    """
    if T <= 0:
        T = 1.0
        
    k_B = 1.3806e-23
    h_planck = 6.6261e-34
    
    V0_J = work_function_eV * eV_J
    
    E_min = -2.0 * eV_J
    E_max = 3.0 * eV_J
    steps = 100
    dE = (E_max - E_min) / steps
    
    J_total = 0.0
    for i in range(steps + 1):
        E_x = E_min + i * dE
        D = compute_transmission_at_energy(E_x, V0_J, F_ext, d_bar)
        
        exponent = -E_x / (k_B * T)
        if exponent > 700:
            ln_term = exponent
        else:
            ln_term = math.log(1.0 + math.exp(exponent))
            
        N = (4 * math.pi * m_e * k_B * T / (h_planck**3)) * ln_term
        J_term = e_charge * N * D
        if i == 0 or i == steps:
            J_total += 0.5 * J_term * dE
        else:
            J_total += J_term * dE
            
    return J_total

def compute_isp_gain(eta_base=0.61, delta_eta=0.10, Isp_base=3100):
    eta_new = min(0.95, eta_base + delta_eta)
    Isp_new = int(Isp_base * math.sqrt(eta_new / eta_base))
    return {
        "baseline_Isp_s": Isp_base,
        "enhanced_Isp_s": Isp_new,
        "gain_pct": round((Isp_new / Isp_base - 1) * 100, 2)
    }

