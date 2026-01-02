#!/bin/bash
set -e

# Define python command - try to find a valid one
PYTHON_CMD="python3"
if ! command -v $PYTHON_CMD &> /dev/null; then
    echo "python3 could not be found, trying python"
    PYTHON_CMD="python"
fi

if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    $PYTHON_CMD -m venv venv
fi

echo "Installing requirements..."
./venv/bin/pip install -r requirements.txt

echo "Starting BMS Calculator..."
./venv/bin/streamlit run bms_calculator/ui/app.py
