# 🔋 BMS Calculator

A professional-grade Battery Management System (BMS) Calculator and Simulator built with Python and Streamlit. This tool helps engineers, hobbyists, and researchers design battery packs, simulate performance, and analyze safety risks.

## 🚀 Key Features

### ⚡ Core Design & Analysis
- **Advanced Chemistry Support**: Native profiles for **Li-ion (NMC)**, **LiFePO4 (LFP)**, **LTO**, and **NiMH**.
- **Flexible Configuration**: Design packs with any Series (S) and Parallel (P) combination.
- **Customizable Parameters**: Fine-tune Cell Voltages, Capacity, C-Rating, and Internal Resistance.
- **Physics-Based Engine**: Calculates Nominal Voltage, Total Capacity (Ah), Energy (Wh), and Max Discharge Current.

### 🔥 Thermal Management Module
- **Real-time Heat Estimation**: Calculates Resistive Heating ($I^2R$ Losses) based on load.
- **Adiabatic Temperature Rise**: Predicts maximum temperature increase over 1 hour of operation.
- **Ambient Context Presets**:
    - 🏠 **Indoor** (25°C)
    - ☀️ **Outdoor** (40°C)
    - 🚗 **Engine Bay** (60°C)
- **Traffic Light Safety System**:
    - 🟢 **Optimal (< 45°C)**: Safe operation.
    - 🟡 **Caution (45-60°C)**: Passive cooling recommended.
    - 🔴 **CRITICAL (> 60°C)**: Active cooling or derating required.

### 📊 Simulation & Visualization
- **Dynamic Discharge Curve**: Visualizes voltage drop over State of Charge (SOC) based on chemistry.
- **Interactive Load Slider**: Real-time "What-If" analysis for load currents.
- **Runtime Estimator**: Predicts operation time based on capacity and load.

### 💾 Data Persistence
- **Example Projects**: One-click load for scenarios like "eBike 36V", "Solar Wall 48V", or "High Power Drone".
- **CSV Export**: Download comprehensive design reports for documentation or further analysis.

---

## 🛠️ Installation & Usage

### Option 1: Quick Start (Shell Script)
The easiest way to run the app on macOS/Linux:
```bash
./run_app.sh
```
*This script automatically sets up a virtual environment, installs dependencies, and launches the app.*

### Option 2: Manual Installation
1.  **Clone the repository**:
    ```bash
    git clone https://github.com/yourusername/bms-calculator.git
    cd bms-calculator
    ```
2.  **Install dependencies**:
    ```bash
    pip install -r requirements.txt
    ```
3.  **Run the application**:
    ```bash
    streamlit run bms_calculator/ui/app.py
    ```

### Option 3: Docker (Containerized)
Run the calculator in an isolated container:
1.  **Build the image**:
    ```bash
    docker build -t bms-calculator .
    ```
2.  **Run the container**:
    ```bash
    docker run -p 8501:8501 bms-calculator
    ```
    Access at `http://localhost:8501`.

---

## 🧪 Testing
The project includes a suite of unit tests for the calculation engine.
```bash
python3 tests/test_bms.py
```
*Verified 5/5 passed.*

---

## 📂 Project Structure
```
bms_calculator/
├── core/               # Physics & logic modules
│   ├── battery.py      # Cell & Pack objects
│   ├── safety.py       # Limits & Warnings
│   ├── chemistry.py    # Chemistry profiles DB
│   ├── thermal.py      # Heat & Temp calculations
│   └── calculations.py # Runtime math
├── ui/                 # Streamlit Frontend
│   └── app.py          # Main Application Entry
tests/                  # Unit Tests
run_app.sh              # Startup helper
requirements.txt        # Dependencies
Dockerfile              # Deployment config
```

---

## 📜 License
MIT License. Free for personal and commercial use.
