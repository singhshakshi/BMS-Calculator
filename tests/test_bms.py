import sys
import os
import unittest

# Add root directory to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from bms_calculator.core.battery import BatteryCell, BatteryPack
from bms_calculator.core.safety import check_safety
from bms_calculator.core.calculations import estimate_runtime_hours

class TestBMS(unittest.TestCase):
    def test_battery_pack_calculation(self):
        # 10S 2P of 3.7V 2.5Ah cells
        cell = BatteryCell(3.7, 4.2, 2.5, 2.5, 3.0)
        pack = BatteryPack(cell, 10, 2)
        
        self.assertEqual(pack.voltage_nominal, 37.0)
        self.assertEqual(pack.voltage_max, 42.0)
        self.assertEqual(pack.capacity_ah, 5.0)
        self.assertEqual(pack.max_discharge_current, 15.0) # 5Ah * 3C
        self.assertEqual(pack.energy_wh, 37.0 * 5.0)

    def test_safety_check(self):
        cell = BatteryCell(3.7, 4.2, 2.5, 2.5, 3.0) 
        pack = BatteryPack(cell, 1, 1) # 2.5Ah, 7.5A max
        
        # Safe load
        self.assertEqual(len(check_safety(pack, 5.0)), 0)
        
        # Critical load
        warnings = check_safety(pack, 8.0)
        self.assertEqual(len(warnings), 1)
        self.assertIn("CRITICAL", warnings[0])
        
        # Warning load (near limit)
        warnings = check_safety(pack, 7.0)
        self.assertEqual(len(warnings), 1)
        self.assertIn("WARNING", warnings[0])

    def test_runtime_estimation(self):
        # 10Ah capacity, 5A load -> 2 hours
        self.assertEqual(estimate_runtime_hours(10.0, 5.0), 2.0)
        self.assertEqual(estimate_runtime_hours(10.0, 0.0), float('inf'))

    def test_thermal_calculations(self):
        # I=10A, R=0.1 Ohm -> P = 100 * 0.1 = 10W
        from bms_calculator.core.thermal import calculate_resistive_heating, estimate_temp_rise, calculate_pack_resistance
        
        self.assertEqual(calculate_resistive_heating(10.0, 0.1), 10.0)
        
        # 10W for 3600s, 1kg mass, 900 J/kgK
        # Delta T = (10 * 3600) / (1 * 900) = 36000 / 900 = 40.0
        self.assertAlmostEqual(estimate_temp_rise(10.0, 1.0, 900, 3600), 40.0)
        
        # Pack R: 10mOhm cell, 10S, 2P -> (10 * 10) / 2 = 50mOhm
        self.assertAlmostEqual(calculate_pack_resistance(0.01, 10, 2), 0.05)

    def test_chemistry_profile(self):
        from bms_calculator.core.chemistry import get_chemistry_profile
        
        lfp = get_chemistry_profile("LiFePO4")
        self.assertIsNotNone(lfp)
        self.assertEqual(lfp.nominal_voltage, 3.2)
        
        unknown = get_chemistry_profile("Unobtainium")
        self.assertIsNone(unknown)

if __name__ == '__main__':
    unittest.main()
