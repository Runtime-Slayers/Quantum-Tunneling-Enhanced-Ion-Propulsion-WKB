import pytest
import math
from wkb_propulsion.physics import compute_wkb_tunneling, compute_isp_gain, ionization_eV

def test_parabolic_barrier():
    res = compute_wkb_tunneling("Xenon (Xe)", E_fac=0.85, d_bar=0.5e-10, barrier_type="parabolic")
    assert "T_WKB" in res
    assert res["T_WKB"] > 0.0
    assert res["T_WKB"] <= 1.0

def test_triangular_barrier_fowler_nordheim():
    # Without field (should fallback to rectangular)
    res_no_field = compute_wkb_tunneling("Xenon (Xe)", E_fac=0.75, d_bar=0.5e-10, barrier_type="triangular", F_ext=0.0)
    # With field
    res_with_field = compute_wkb_tunneling("Xenon (Xe)", E_fac=0.75, d_bar=0.5e-10, barrier_type="triangular", F_ext=1e9)
    assert res_with_field["T_WKB"] > res_no_field["T_WKB"]

def test_schottky_numerical_integration():
    res = compute_wkb_tunneling("Xenon (Xe)", E_fac=0.80, d_bar=0.5e-10, barrier_type="schottky", F_ext=5e8)
    assert "T_WKB" in res
    assert res["T_WKB"] > 0.0
    assert res["T_WKB"] <= 1.0

def test_invalid_barrier_type():
    with pytest.raises(ValueError):
        compute_wkb_tunneling("Xenon (Xe)", E_fac=0.80, barrier_type="invalid_type")

def test_exact_energy_limit():
    # If E_fac >= 1.0 (energy above barrier), tunneling prob should be 1.0
    res = compute_wkb_tunneling("Xenon (Xe)", E_fac=1.20, barrier_type="rectangular")
    assert res["T_WKB"] == 1.0
    assert res["kappa_m_inv"] == 0.0

def test_thermal_field_emission():
    from wkb_propulsion.physics import compute_thermal_field_emission
    J_300 = compute_thermal_field_emission("Xenon (Xe)", F_ext=5e8, T=300)
    J_1200 = compute_thermal_field_emission("Xenon (Xe)", F_ext=5e8, T=1200)
    assert J_1200 > J_300
    assert J_300 >= 0.0
