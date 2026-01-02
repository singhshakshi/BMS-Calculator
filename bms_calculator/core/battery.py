from dataclasses import dataclass

@dataclass
class BatteryCell:
    """Class representing a single battery cell."""
    voltage_nominal: float  # Nominal voltage (e.g., 3.6V or 3.7V)
    voltage_max: float      # Max voltage (fully charged, e.g., 4.2V)
    voltage_min: float      # Min voltage (cutoff, e.g., 2.5V or 3.0V)
    capacity_ah: float      # Capacity in Amp-hours
    c_rating_max: float     # Max discharge C-rating

class BatteryPack:
    """Class representing a battery pack configuration."""
    def __init__(self, cell: BatteryCell, series_count: int, parallel_count: int):
        self.cell = cell
        self.series_count = series_count
        self.parallel_count = parallel_count

    @property
    def voltage_nominal(self) -> float:
        return self.cell.voltage_nominal * self.series_count

    @property
    def voltage_max(self) -> float:
        return self.cell.voltage_max * self.series_count

    @property
    def voltage_min(self) -> float:
        return self.cell.voltage_min * self.series_count

    @property
    def capacity_ah(self) -> float:
        return self.cell.capacity_ah * self.parallel_count

    @property
    def max_discharge_current(self) -> float:
        """Calculates max continuous discharge current in Amps."""
        return self.capacity_ah * self.cell.c_rating_max

    @property
    def energy_wh(self) -> float:
        """Calculates total energy in Watt-hours."""
        return self.voltage_nominal * self.capacity_ah
