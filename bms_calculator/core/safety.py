from typing import List, Dict
from bms_calculator.core.battery import BatteryPack

def check_safety(pack: BatteryPack, load_current_a: float) -> List[str]:
    """
    Checks if the load current is safe for the given pack.
    Returns a list of warning messages. If empty, it's safe.
    """
    warnings = []
    
    # Check 1: Overcurrent
    if load_current_a > pack.max_discharge_current:
        warnings.append(f"CRITICAL: Load current ({load_current_a}A) exceeds pack max discharge ({pack.max_discharge_current}A)!")
    
    # Check 2: Low warning (80% of max)
    elif load_current_a > (pack.max_discharge_current * 0.8):
        warnings.append(f"WARNING: Load current ({load_current_a}A) is near safe limit (>80%).")
        
    return warnings
