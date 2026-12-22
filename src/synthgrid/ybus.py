import numpy as np

# --- Chapter 1: cable impedance -------------------------------------------------

def cable_Z(R_PER_KM, X_PER_KM, line_length):
    """
    Calculate the cable impendance from the distributed values
    """
    return (R_PER_KM + 1j * X_PER_KM) * line_length
    