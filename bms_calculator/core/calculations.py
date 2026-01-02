def estimate_runtime_hours(capacity_ah: float, load_current_a: float) -> float:
    """
    Estimates runtime in hours based on capacity and load.
    Naive calculation: Capacity / Current.
    Returns 0.0 if load is 0 to avoid division by zero.
    """
    if load_current_a <= 0:
        return float('inf') # Infinite runtime with no load, practically
    
    return capacity_ah / load_current_a
