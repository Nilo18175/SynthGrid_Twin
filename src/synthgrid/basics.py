import numpy as np
from typing import NamedTuple

# --- Chapter 2: power triangle ---------------------------------------------

class PowerTriangle(NamedTuple):
    P: float
    Q: float
    S: float
    cos_phi: float
    phi_deg: float

def calculate_power_triangle(S_complex):
    """
    Calculate the active power (P), reactive power (Q), apparent power (S), power factor (cos_phi) and phase angle (phi) in float values from the three-phase apparent power vector.
    """
    P, Q = S_complex.real, S_complex.imag
    S = abs(S_complex)
    cos_phi = P / S if S != 0 else 0.0
    phi_deg = np.degrees(np.arctan2(Q, P))      # keeps the sign of Q
    return PowerTriangle(P, Q, S, cos_phi, phi_deg)

# --- Chapter 3: compensation ------------------------------------------------

def calculate_new_power_parameters(U_LL, S, P, Q, cos_phi_new):
    """
    Calculate the new power parameters after compensation.
    """

    # Calculate the new power parameters required to achieve the target power factor and the new current
    Q_new = P * np.tan(np.arccos(cos_phi_new))
    S_new = np.sqrt(P**2 + Q_new**2)
    phi_new = np.degrees(np.arccos(cos_phi_new))
    I_L_new = S_new / (np.sqrt(3) * U_LL)
    
    return S_new, P, Q_new, cos_phi_new, phi_new, I_L_new

def required_reactive_power(P, cos_phi_old, cos_phi_new):
    """
    Reactive power the capacitor must supply, in var.
    """

    return P * (np.tan(np.arccos(cos_phi_old)) - np.tan(np.arccos(cos_phi_new)))


# Calculate the required capacitance C in farads assuming a delta connection
def calculate_required_capacitance(Q_c, U_LL, f=50):
    if Q_c > 0:
        C = Q_c / (3 * 2 * np.pi * f * (U_LL**2))  # Assuming a frequency of 50 Hz(standard in many countries)
        return C
    else:
        return 0  # No capacitance needed

# --- Chapter 4: per-unit ----------------------------------------------------

# Functions to calculate the other base values for per-unit calculations
def base_current(S_B, U_B):
    """
    Calculate the base current values for high voltage and low voltage sides of the transformer.
    """
    I_B = (S_B) / (np.sqrt(3) * U_B)  # Base current in A
    return I_B

def base_impedance(U_B, S_B):
    """
    Calculate the base impedance values for high voltage and low voltage sides of the transformer.
    """
    Z_B = (U_B)**2 / (S_B)  # Base impedance in ohms
    return Z_B

# Defining a function to calculate the per-unit value of a real value based on the base value
def to_per_unit(real_value, base_value):
    """
    Calculate the per-unit value of a real value based on the base value.
    """
    return real_value / base_value

def convert_transformer_impedance(u_complex_pu, S_B, S_Tr):
    """
        Convert the transformer impedance from the transformer power base to the system power base.
        """
    return u_complex_pu * (S_B / S_Tr)
# The transformer base voltage and the system base voltage cancel out in the per-unit conversion, so we don't need to consider them in this calculation.