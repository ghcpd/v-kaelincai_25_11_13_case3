#!/bin/bash
# Setup script for Project B (Post-Enhancement)
# Creates virtual environment and installs dependencies

echo "Setting up Project B: Post-Enhancement Real-Time Collaboration UI"
echo "======================================================================="

# Check if Python is available
if ! command -v python &> /dev/null; then
    echo "ERROR: Python is not installed or not in PATH"
    exit 1
fi

echo "Creating virtual environment..."
python -m venv venv

echo "Activating virtual environment..."
source venv/bin/activate

echo "Installing dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

echo ""
echo "Setup complete!"
echo "To activate the environment, run: source venv/bin/activate"
echo "To run tests, use: bash run_tests.sh"
