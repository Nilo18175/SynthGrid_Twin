import numpy as np
import pytest
from synthgrid.basics import (
    calculate_power_triangle,
    calculate_new_power_parameters,
    calculate_required_capacitance,
    base_impedance,
    base_current,
    convert_transformer_impedance,
    required_reactive_power,
    to_per_unit,
)

U_LL, I_L, COS_PHI = 400.0, 120.0, 0.8
S_LOAD = np.sqrt(3) * U_LL * I_L          # 83 138 VA


# --- Chapter 2: power triangle ---------------------------------------------

def test_power_triangle():
    pt = calculate_power_triangle(S_complex=S_LOAD * (COS_PHI + 1j * 0.6))
    assert np.isclose(pt.P, 66_511, rtol=1e-3)
    assert np.isclose(pt.Q, 49_883, rtol=1e-3)
    assert np.isclose(pt.S, 83_138, rtol=1e-3)
    assert np.isclose(pt.phi_deg, 36.87, atol=0.01)


def test_power_triangle_capacitive_sign():
    pt = calculate_power_triangle(S_complex=3000 - 4000j)
    assert pt.Q < 0 and pt.phi_deg < 0


# --- Chapter 3: compensation ------------------------------------------------

def test_required_reactive_power():
    Q_c = required_reactive_power(P=66_511, cos_phi_old=0.8, cos_phi_new=0.95)
    assert np.isclose(Q_c, 28_022, rtol=1e-3)


def test_compensation_reduces_current():
    P = 66_511
    Q_new = P * np.tan(np.arccos(0.95))
    I_new = np.hypot(P, Q_new) / (np.sqrt(3) * U_LL)
    assert np.isclose(I_new, 101.05, atol=0.05)


def test_capacitance_delta_is_one_third_of_star():
    C_delta = calculate_required_capacitance(Q_c=28_022, U_LL=400, f=50)
    assert np.isclose(C_delta, 185.8e-6, rtol=1e-3)
    assert np.isclose(C_delta * 3, 557.5e-6, rtol=1e-3)   # star value


# --- Chapter 4: per-unit ----------------------------------------------------

def test_base_values():
    assert np.isclose(base_impedance(U_B=400, S_B=100e3), 1.6)
    assert np.isclose(base_impedance(U_B=20e3, S_B=100e3), 4000.0)
    assert np.isclose(base_current(U_B=400, S_B=100e3), 144.34, atol=0.01)
    assert np.isclose(base_current(U_B=20e3, S_B=100e3), 2.887, atol=0.001)


def test_transformer_z_pu_on_system_base():
    z = convert_transformer_impedance(u_complex_pu=0.0125 + 1j * 0.05868, S_B=100e3, S_Tr=160e3)
    assert np.isclose(z.real, 0.0078, atol=1e-4)
    assert np.isclose(z.imag, 0.0367, atol=1e-4)
    assert np.isclose(abs(z), 0.0375, atol=1e-4)


def test_transformer_z_pu_basis_change_scales_linearly():
    z_100k = convert_transformer_impedance(u_complex_pu=0.06, S_B=100e3, S_Tr=160e3)
    z_1M = convert_transformer_impedance(u_complex_pu=0.06, S_B=1e6, S_Tr=160e3)
    assert np.isclose(abs(z_1M), 10 * abs(z_100k))          # 0.375 pu


def test_per_unit_invariance_across_transformer():
    n = 20_000 / 400
    Z_lv = 0.06                       # ohm
    Z_hv = n**2 * Z_lv                # 150 ohm
    z_lv_pu = Z_lv / base_impedance(400, 100e3)
    z_hv_pu = Z_hv / base_impedance(20e3, 100e3)
    assert np.isclose(z_lv_pu, z_hv_pu)


# --- Chapter 4: load and PV in per-unit ------------------

def test_load_and_pv_in_per_unit():
    S_B = 100e3
    s_load = to_per_unit(66_511 + 49_883j, S_B)
    assert np.isclose(s_load, 0.6651 + 0.4988j, atol=1e-3)
    assert 0 < abs(s_load) < 1                      # catches the 831 error

    p_pv = to_per_unit(20_000, S_B)
    assert np.isclose(p_pv, 0.2)

    s_net = -s_load + p_pv                          # load negative, PV positive
    assert np.isclose(s_net, -0.4651 - 0.4988j, atol=1e-3)