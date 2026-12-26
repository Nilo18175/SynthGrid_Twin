import numpy as np
from dataclasses import dataclass

# --- Chapter 1: cable impedance -------------------------------------------------

def cable_Z(R_PER_KM, X_PER_KM, line_length):
    """
    Calculate the cable impendance from the distributed values
    """
    Z_C = (R_PER_KM + 1j * X_PER_KM) * line_length

    if line_length <= 0:
         raise.ValueError(f"The cable length must be positive")
    
    return Z_C

# --- Chapter 4: branch class and Ybus function -------------------------------------------------

# Define branch class
@dataclass(frozen=True)

class Branch:
    start_bus: int
    end_bus: int
    z_pu: complex
    tap: float = 1.0
    name: str = ""

# Define function
def build_ybus(n_bus: int, branches: list[Branch]) -> np.ndarray:
        """
        Build the bus admittance matrix (n_bus x n_bus, complex, per unit).
        """
        y_bus = np.zeros((n_bus, n_bus), dtype=complex)
        
        for br in branches:
             i, j = br.start_bus, br.end_bus
             
             # Bus numbers are 0-based. Raises ValueError for invalid bus numbers, zero impedance, self-loops or non-positive tap  ratios.
             if not (0 <= i < n_bus and 0 <= j < n_bus):
                  raise ValueError(f"Branch '{br.name}': bus number out of range")
             if i == j:
                  raise ValueError(f"Branch '{br.name}': start_bus and end_bus must differ")
             if br.z_pu == 0:
                  raise ValueError(f"Branch '{br.name}': zero impedance")
             if br.tap <= 0:
                  raise ValueError(f"Branch '{br.name}': tap ratio must be positive")

             # Filling the ybus matrix
             y = 1 / br.z_pu 
             y_bus[i, i] += y / (br.tap ** 2)
             y_bus[j, j] += y
             y_bus[i, j] -= y / br.tap
             y_bus[j, i] -= y / br.tap
             
        return y_bus

# --- Chapter 6: answer to the voltage question -------------------------------------------------

def voltage_drop(z_pu, p_pu, q_pu):
     """
     Calculate the voltage drop across the branches from the total impedance, the resistive, and reactive power loads drawn by the customer
     """
     delta_v_pu = z_pu.real * p_pu + z_pu.imag * q_pu

     return delta_v_pu