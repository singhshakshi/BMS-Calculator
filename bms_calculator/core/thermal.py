def calculate_resistive_heating(current_a: float, total_resistance_ohms: float) -> float:
    """
    Calculates power loss due to resistive heating (I^2 * R).
    Returns Power in Watts.
    """
    return (current_a ** 2) * total_resistance_ohms

def estimate_temp_rise(power_loss_w: float, mass_kg: float, specific_heat_j_kg_k: float, time_seconds: float) -> float:
    """
    Estimates temperature rise assuming adiabatic conditions (no cooling).
    Delta T = (Power * time) / (mass * specific_heat)
    """
    if mass_kg <= 0 or specific_heat_j_kg_k <= 0:
        return 0.0
        
    energy_joules = power_loss_w * time_seconds
    delta_temp_c = energy_joules / (mass_kg * specific_heat_j_kg_k)
    return delta_temp_c

def calculate_pack_resistance(cell_resistance_ohms: float, series_count: int, parallel_count: int) -> float:
    """
    Approximates total pack internal resistance.
    R_pack = (R_cell * Series) / Parallel
    """
    if parallel_count <= 0:
        return float('inf')
    return (cell_resistance_ohms * series_count) / parallel_count
