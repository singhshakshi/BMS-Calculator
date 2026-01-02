from dataclasses import dataclass
from typing import Dict, Optional

@dataclass
class ChemistryProfile:
    name: str
    nominal_voltage: float
    max_voltage: float
    min_voltage: float
    max_continuous_c_rate: float
    cycle_life_80dod: int

# Database of Chemistry Profiles
CHEMISTRY_DB: Dict[str, ChemistryProfile] = {
    'Li-ion (NMC)': ChemistryProfile(
        name='Li-ion (NMC)',
        nominal_voltage=3.7,
        max_voltage=4.2,
        min_voltage=3.0,
        max_continuous_c_rate=3.0,  # General avg
        cycle_life_80dod=1000
    ),
    'LiFePO4': ChemistryProfile(
        name='LiFePO4',
        nominal_voltage=3.2,
        max_voltage=3.65,
        min_voltage=2.5,
        max_continuous_c_rate=3.0,  # Often higher, but conservative default
        cycle_life_80dod=3000
    ),
    'LTO': ChemistryProfile(
        name='LTO',
        nominal_voltage=2.3,
        max_voltage=2.8,
        min_voltage=1.5,
        max_continuous_c_rate=10.0, # High power
        cycle_life_80dod=20000
    ),
     'NiMH': ChemistryProfile(
        name='NiMH',
        nominal_voltage=1.2,
        max_voltage=1.5,
        min_voltage=1.0,
        max_continuous_c_rate=1.0, # Lower typically
        cycle_life_80dod=500
    )
}

def get_chemistry_profile(name: str) -> Optional[ChemistryProfile]:
    return CHEMISTRY_DB.get(name)
