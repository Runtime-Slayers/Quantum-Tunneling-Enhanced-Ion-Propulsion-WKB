import pytest
import math
from wkb_propulsion import compute_wkb_tunneling, compute_isp_gain, ionization_eV

def test_wkb_tunneling():
    # Xenon
    res = compute_wkb_tunneling("Xenon (Xe)", E_fac=0.80, d_bar=0.5e-10)
    assert "T_WKB" in res
    assert "kappa_m_inv" in res
    assert res["T_WKB"] > 0
    assert res["T_WKB"] < 1.0

def test_wkb_invalid_element():
    with pytest.raises(ValueError):
        compute_wkb_tunneling("NonExistent", E_fac=0.80)

def test_isp_gain():
    res = compute_isp_gain(eta_base=0.61, delta_eta=0.10, Isp_base=3100)
    assert res["baseline_Isp_s"] == 3100
    assert res["enhanced_Isp_s"] > 3100
    assert res["gain_pct"] > 0
    # Expected enhanced Isp: 3100 * sqrt(0.71 / 0.61) = 3344.45
    assert res["enhanced_Isp_s"] == 3344
