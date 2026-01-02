import streamlit as st
import sys
import os
import pandas as pd

# Ensure the root directory is in python path to import core modules
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))

from bms_calculator.core.battery import BatteryCell, BatteryPack
from bms_calculator.core.safety import check_safety
from bms_calculator.core.calculations import estimate_runtime_hours
from bms_calculator.core.chemistry import CHEMISTRY_DB, get_chemistry_profile
from bms_calculator.core.thermal import calculate_pack_resistance, calculate_resistive_heating, estimate_temp_rise

st.set_page_config(
    page_title="BMS Calculator",
    page_icon="🔋",
    layout="wide"
)

st.title("🔋 BMS Calculator")
st.markdown("Design, analyze, and simulate advanced battery packs.")

# --- Session State for Presets ---
if 'preset_loaded' not in st.session_state:
    st.session_state['preset_loaded'] = False

# Define Presets
PRESETS = {
    "Custom": {},
    "eBike 36V (10S4P)": {"chem": "Li-ion (NMC)", "s": 10, "p": 4, "cap": 2.5, "c": 3.0, "r_cell": 20},
    "Solar Wall 48V (16S16P LFP)": {"chem": "LiFePO4", "s": 16, "p": 16, "cap": 3.2, "c": 2.0, "r_cell": 6},
    "High Power Drone (6S2P)": {"chem": "Li-ion (NMC)", "s": 6, "p": 2, "cap": 4.0, "c": 10.0, "r_cell": 5},
}

# --- Sidebar: Configuration ---
st.sidebar.header("1. Quick Load")
selected_preset = st.sidebar.selectbox("Load Example Project", list(PRESETS.keys()))

# Default values
defaults = {"chem": "Li-ion (NMC)", "s": 10, "p": 4, "cap": 2.5, "c": 3.0, "r_cell": 20}

if selected_preset != "Custom":
    p_data = PRESETS[selected_preset]
    # Update defaults dynamically
    defaults.update(p_data)

st.sidebar.markdown("---")
st.sidebar.header("2. Cell Specifications")

# Chemistry Selector
chem_names = list(CHEMISTRY_DB.keys())
# Find index for default
try:
    chem_idx = chem_names.index(defaults["chem"])
except ValueError:
    chem_idx = 0

selected_chem_name = st.sidebar.selectbox("Chemistry", chem_names, index=chem_idx)
chem_profile = get_chemistry_profile(selected_chem_name)
custom_voltages = st.sidebar.checkbox("Customize Voltage Limits", value=False)

# Cell inputs
v_nom = st.sidebar.number_input("Nominal Voltage (V)", value=chem_profile.nominal_voltage, format="%.2f", disabled=not custom_voltages)
v_max = st.sidebar.number_input("Max Voltage (V)", value=chem_profile.max_voltage, format="%.2f", disabled=not custom_voltages)
v_min = st.sidebar.number_input("Min Discharge Voltage (V)", value=chem_profile.min_voltage, format="%.2f", disabled=not custom_voltages)
cycle_life = st.sidebar.number_input("Est. Cycle Life (80% DOD)", value=chem_profile.cycle_life_80dod, disabled=not custom_voltages)

capacity = st.sidebar.number_input("Cell Capacity (Ah)", value=float(defaults["cap"]), format="%.2f", step=0.1)
c_rating = st.sidebar.number_input("Max Continuous C-Rating", value=float(defaults["c"]), format="%.1f", step=0.5)
r_cell_mohm = st.sidebar.number_input("Internal Resistance (mΩ)", value=float(defaults["r_cell"]), step=1.0, help="Per cell internal resistance")

st.sidebar.header("3. Pack Configuration")
s_count = st.sidebar.number_input("Series (S) Count", min_value=1, value=int(defaults["s"]), step=1)
p_count = st.sidebar.number_input("Parallel (P) Count", min_value=1, value=int(defaults["p"]), step=1)

# --- Logic ---
cell = BatteryCell(v_nom, v_max, v_min, capacity, c_rating)
pack = BatteryPack(cell, s_count, p_count)

# --- Thermal Calculations ---
pack_r_ohms = calculate_pack_resistance(r_cell_mohm / 1000.0, s_count, p_count)

# --- Main Display ---
col1, col2, col3 = st.columns(3)

with col1:
    st.subheader("Pack Specs")
    st.metric("Nominal Voltage", f"{pack.voltage_nominal:.2f} V")
    st.metric("Total Capacity", f"{pack.capacity_ah:.2f} Ah")
    st.metric("Total Energy", f"{pack.energy_wh:.2f} Wh")
    st.metric("Est. Cycle Life", f"{cycle_life} cycles")

with col2:
    st.subheader("Performance")
    st.metric("Voltage Range", f"{pack.voltage_min:.1f}V - {pack.voltage_max:.1f}V")
    st.metric("Max Cont. Current", f"{pack.max_discharge_current:.1f} A")
    st.metric("Pack Resistance", f"{pack_r_ohms*1000:.1f} mΩ")

# --- Simulation Section ---
with col3:
    # Improved interactivity with slider
    load_current = st.slider("Load Current (Amps)", min_value=0.0, max_value=float(pack.max_discharge_current * 1.5), value=10.0, step=0.5)
    
    # Ambient Temp Presets
    if 'ambient_temp' not in st.session_state:
        st.session_state['ambient_temp'] = 25.0
        
    st.write("Ambient Temperature Presets:")
    t_col1, t_col2, t_col3 = st.columns(3)
    if t_col1.button("🏠 Indoor (25°C)"):
        st.session_state['ambient_temp'] = 25.0
    if t_col2.button("☀️ Outdoor (40°C)"):
        st.session_state['ambient_temp'] = 40.0
    if t_col3.button("🚗 Engine (60°C)"):
        st.session_state['ambient_temp'] = 60.0

    ambient_temp = st.number_input("Ambient Temp (°C)", value=st.session_state['ambient_temp'], step=1.0, help="Engine bay: 60°C, Outdoor: 40°C, Indoor: 25°C")
    
    # Run Checks
    warnings = check_safety(pack, load_current)
    runtime = estimate_runtime_hours(pack.capacity_ah, load_current)
    power_loss = calculate_resistive_heating(load_current, pack_r_ohms)
    temp_rise_1h = estimate_temp_rise(power_loss, mass_kg=s_count*p_count*0.045, specific_heat_j_kg_k=900, time_seconds=3600) # Approx 18650 mass/heat
    final_temp = ambient_temp + temp_rise_1h

    st.metric("Est. Runtime", f"{runtime:.2f} h" if load_current > 0 else "Inf")
    st.metric("Power Loss (Heat)", f"{power_loss:.1f} W")
    st.metric("Max Temp (1h)", f"{final_temp:.1f} °C", delta=f"+{temp_rise_1h:.1f}°C")

# --- Visualizations ---
st.markdown("---")
st.subheader("Visual Analysis")

# Generate simulated discharge curve
import numpy as np
soc = np.linspace(100, 0, 100)
# Simple sigmoid approximation for voltage curve
# High voltage plateau -> Nominal drop -> Rapid drop at end
v_range = pack.voltage_max - pack.voltage_min
# Normalized sigmoid curve
sigmoid = 1 / (1 + np.exp(-10 * (soc/100 - 0.5))) 
# Map to voltage (simplified model)
# Better simple model: Linear with 'knees' or just interpolation
# Using a 3-point interpolation: Max -> Nominal -> Min
conditions = [soc >= 90, (soc < 90) & (soc > 20), soc <= 20]
funcs = [
    lambda s: pack.voltage_max - (pack.voltage_max - pack.voltage_nominal) * (100 - s) / 10,
    lambda s: pack.voltage_nominal, # Flat nominal plateau (simplified)
    lambda s: pack.voltage_nominal - (pack.voltage_nominal - pack.voltage_min) * (20 - s) / 20
]
# Let's do a smoother interpolation
# Soc 100 = Max, Soc 50 = Nom, Soc 0 = Min
# Polynomial fit for 3 points? Or just linear segments.
# Linear segments are robust.
xp = [0, 20, 90, 100]
fp = [pack.voltage_min, pack.voltage_nominal - 0.1, pack.voltage_max - 0.2, pack.voltage_max]
simulated_voltage = np.interp(soc, xp, fp)

chart_data = pd.DataFrame({
    "SOC (%)": soc,
    "Voltage (V)": simulated_voltage
}).set_index("SOC (%)")

st.line_chart(chart_data)
st.caption("Simulated discharge curve (Approximation)")

st.markdown("---")

# --- Warnings & Export ---
st.subheader("System Status")

# Temperature Traffic Light System
if final_temp < 45:
    st.success(f"🟢 **Optimal Temperature ({final_temp:.1f}°C)**\n\nOperating within ideal range. No active cooling needed.")
elif 45 <= final_temp <= 60:
    st.warning(f"🟡 **Caution ({final_temp:.1f}°C)**\n\nTemperature is high. Reduced cycle life expected. Consider passive cooling or airflow.")
else:
    st.error(f"🔴 **CRITICAL OVERHEAT ({final_temp:.1f}°C)**\n\nUNSAFE operating temperature! Active cooling or current derating REQUIRED immediately.")

# General Warnings
if warnings:
    for w in warnings:
        if "CRITICAL" in w:
            st.error(w)
        else:
            st.warning(w)

# CSV Export
st.subheader("Export Design")
data = {
    "Parameter": ["Chemistry", "Series", "Parallel", "Cell Cap (Ah)", "Cell R (mOhm)", 
                  "Pack Voltage (V)", "Pack Capacity (Ah)", "Energy (Wh)", "Runtime (h) @ Load", "Power Loss (W)"],
    "Value": [selected_chem_name, s_count, p_count, capacity, r_cell_mohm, 
              pack.voltage_nominal, pack.capacity_ah, pack.energy_wh, runtime, power_loss]
}
df = pd.DataFrame(data)
csv = df.to_csv(index=False).encode('utf-8')

st.download_button(
    "Download Configuration (CSV)",
    csv,
    "bms_design.csv",
    "text/csv",
    key='download-csv'
)

st.markdown("---")
st.caption("BMS Calculator | Advanced Physics & Chemistry | Generated by Gemini")
