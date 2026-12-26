import numpy as np
import pytest
from synthgrid.ybus import (
    cable_Z,
    Branch,
    build_ybus,
    voltage_drop
)
from synthgrid.basics import (
    to_per_unit,
    base_impedance,
    convert_transformer_impedance
)

# --- Test grid: transformer (bus 1-2) and cable (bus 2-3) --------------------

@pytest.fixture
def z_T_pu():
    """
    Transformer impedance in pu on the system base.
    """
    u_r_pu = 2e3 / 160e3
    u_x_pu = np.sqrt(0.06**2 - u_r_pu**2)
    return convert_transformer_impedance(u_complex_pu = u_r_pu + 1j * u_x_pu, S_B = 100e3, S_Tr = 160e3)

@pytest.fixture
def Z_C():
    """Cable impedance in ohm."""
    return cable_Z(R_PER_KM=0.206, X_PER_KM=0.080, line_length=0.3)

@pytest.fixture
def z_C_pu(Z_C):
    """
    Cable impedance in pu.
    """
    return to_per_unit(Z_C, base_impedance(U_B = 400, S_B = 100e3))


@pytest.fixture
def y_bus(z_T_pu, z_C_pu):
    """
    Ybus of the 3-bus grid. Bus 1-3 = index 0-2.
    """
    return build_ybus(3, [Branch(0, 1, z_T_pu), Branch(1, 2, z_C_pu)])

# --- Chapter 2: branch admittances -------------------------------------------

def test_cable_Z (Z_C, z_C_pu):
    assert np.isclose(Z_C, 0.0618 + 0.0240j)
    assert np.isclose(z_C_pu, 0.038625 + 0.015000j)

def test_branch_admittances(z_T_pu, z_C_pu):
    assert np.isclose(1 / z_T_pu, 5.5556 - 26.0815j, rtol=0, atol=1e-3)
    assert np.isclose(1 / z_C_pu, 22.4971 - 8.7367j, rtol=0, atol=1e-3)

# --- Chapter 5: Ybus against the hand calculation ----------------------------

def test_ybus_matches_hand_calculation(y_bus):
    # Values from the photo in docs/images, where load currents are positive
    y_bus_hand = np.array([
        [-5.5553 + 26.0810j,   5.5553 - 26.0810j,   0],
        [ 5.5553 - 26.0810j, -28.0524 + 34.8177j,  22.4971 - 8.7367j],
        [ 0,                  22.4971 - 8.7367j,  -22.4971 + 8.7367j],
    ])
    assert np.allclose(y_bus, -y_bus_hand, rtol=0, atol=1e-3)

# --- Chapter 5: structure ----------------------------------------------------

def test_ybus_is_symmetric(y_bus):
    assert np.allclose(y_bus, y_bus.T)

def test_ybus_rows_sum_to_zero_without_shunts(y_bus):
    assert np.allclose(y_bus.sum(axis=1), 0)

def test_ybus_has_rank_2_without_shunts(y_bus):
    assert np.linalg.matrix_rank(y_bus) == 2

# --- Chapter 5: test minimal grid ----------------------------------------------------

def test_ybus_minimal_grid():
    # Two buses, one branch with y = 1 / 0.5 = 2
    branch = [Branch(0, 1, z_pu=0.5, name="Minimal grid")]

    y_bus = build_ybus(2, branch)

    expected = np.array([[2, -2], [-2, 2]])
    assert np.allclose(y_bus, expected)

# --- Chapter 6: answer to the voltage question ----------------------------------------------------

@pytest.mark.parametrize("p_pu, q_pu, expected", [
    (0.6651, 0.4988, 0.0567),
    (0.4651, 0.4988, 0.0474),
    (0.6651, 0.2186, 0.0422),
], ids=["load alone", "with 20 kW PV", "compensated"]) # Tool to test the function with different inputs

def test_voltage_drop(z_T_pu, z_C_pu, p_pu, q_pu, expected):
    du_T_pu = voltage_drop(z_pu=z_T_pu, p_pu=p_pu, q_pu=q_pu)
    du_C_pu = voltage_drop(z_pu=z_C_pu, p_pu=p_pu, q_pu=q_pu)
    du_total_pu = du_T_pu + du_C_pu
    assert np.isclose(du_total_pu, expected, rtol = 0, atol = 1e-4)

# --- Test invalid inputs ----------------------------------------------------

@pytest.mark.parametrize("line_length", [0, -0.3])
def test_cable_Z_rejects_invalid_length(line_length):
    with pytest.raises(ValueError, match="length"):
        cable_Z(R_PER_KM = 0.206, X_PER_KM = 0.080, line_length=line_length)

@pytest.mark.parametrize("branch, message", [
    (Branch(0, 3, z_pu = 0.01 + 0.04j), "out of range"),
    (Branch(1, 1, z_pu = 0.01 + 0.04j), "must differ"),
    (Branch(0, 1, z_pu = 0), "zero impedance"),
    (Branch(0, 1, z_pu = 0.01 + 0.04j, tap = 0), "tap ratio must be positive")
], ids=["Bus out of range", "Same start_bus and end_bus", "Invalid impedance", "Invalid tap ratio"])
def test_build_ybus_rejects_invalid_branch(branch, message):
    with pytest.raises(ValueError, match=message):
        build_ybus(3, [branch])