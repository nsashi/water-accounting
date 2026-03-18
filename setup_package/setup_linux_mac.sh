#!/bin/bash
# Water Accounting Tools - Linux/macOS Setup Script
# Run with: chmod +x setup_linux_mac.sh && ./setup_linux_mac.sh

echo "============================================================"
echo "Water Accounting Tools - Linux/macOS Setup"
echo "============================================================"

# Check Python
if ! command -v python3 &> /dev/null; then
    echo "ERROR: Python 3 not found. Please install Python 3.9+ first."
    echo "Ubuntu/Debian: sudo apt install python3 python3-pip python3-venv"
    echo "macOS: brew install python3"
    exit 1
fi

echo ""
echo "Python found: $(python3 --version)"
echo ""

# Create virtual environment
echo "Creating virtual environment..."
python3 -m venv water_accounting_env

# Activate virtual environment
echo "Activating virtual environment..."
source water_accounting_env/bin/activate

# Upgrade pip
pip install --upgrade pip

# Run the setup script
python setup_water_accounting.py

echo ""
echo "============================================================"
echo "Setup complete!"
echo ""
echo "To activate the environment in the future, run:"
echo "  source water_accounting_env/bin/activate"
echo ""
echo "Next steps:"
echo "1. Activate: source water_accounting_env/bin/activate"
echo "2. Edit config/accounts.yml with your credentials"
echo "3. Run: jupyter lab Water_Accounting_Interface.ipynb"
echo "============================================================"
