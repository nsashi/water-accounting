# Water Accounting Tools - Setup Instructions

Complete guide to install IHEWACollect, IHEWAEngine, and WA_Hyperloop on any machine.

## System Requirements

- **Operating System**: Windows 10/11 (64-bit), Linux, or macOS
- **Python**: 3.9 - 3.13 (3.10 or 3.11 recommended for best compatibility)
- **RAM**: Minimum 8 GB (16 GB recommended)
- **Disk Space**: At least 10 GB for packages and data
- **Internet**: Required for downloading data

---

## Option 1: Automated Setup (Recommended)

### Windows

1. Install Python 3.10 or 3.11 from https://www.python.org/downloads/
   - Check "Add Python to PATH" during installation

2. Open Command Prompt (cmd) or PowerShell and run:
   ```cmd
   cd path\to\setup_package
   python setup_water_accounting.py
   ```

### Linux/macOS

1. Ensure Python 3.10+ is installed:
   ```bash
   python3 --version
   ```

2. Run the setup script:
   ```bash
   cd path/to/setup_package
   python3 setup_water_accounting.py
   ```

---

## Option 2: Manual Setup

### Step 1: Create Virtual Environment (Recommended)

```bash
# Create virtual environment
python -m venv water_accounting_env

# Activate it
# Windows:
water_accounting_env\Scripts\activate
# Linux/macOS:
source water_accounting_env/bin/activate
```

### Step 2: Install GDAL (Critical Step)

GDAL is the most challenging dependency. Choose your platform:

#### Windows (Python 3.10-3.13)

Download pre-built wheels from: https://github.com/cgohlke/geospatial-wheels/releases

```bash
# Download and install GDAL wheel for your Python version
# Example for Python 3.11:
pip install GDAL-3.12.2-cp311-cp311-win_amd64.whl
```

Or use the wheels provided in this package:
```bash
pip install wheels/GDAL-3.12.2-cp313-cp313-win_amd64.whl
```

#### Linux (Ubuntu/Debian)

```bash
sudo apt-get update
sudo apt-get install -y gdal-bin libgdal-dev python3-gdal
pip install GDAL==$(gdal-config --version)
```

#### macOS

```bash
brew install gdal
pip install GDAL==$(gdal-config --version)
```

#### Using Conda (All Platforms - Easiest)

```bash
conda create -n wateraccounting python=3.11 -y
conda activate wateraccounting
conda install -c conda-forge gdal rasterio netcdf4 -y
```

### Step 3: Install Core Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Clone and Install Water Accounting Packages

```bash
# Clone repositories
git clone https://github.com/wateraccounting/IHEWACollect.git
git clone https://github.com/wateraccounting/IHEWAEngine.git
git clone https://github.com/wateraccounting/WA_Hyperloop.git

# Install IHEWAcollect from PyPI (easier)
pip install IHEWAcollect

# For IHEWAEngine, apply the patch first (for Python 3.12+)
# Then install in development mode
cd IHEWAEngine
pip install -e .
cd ..

# Install WA_Hyperloop
cd WA_Hyperloop
pip install -e .
cd ..
```

### Step 5: Apply Python 3.12+ Compatibility Patches

If using Python 3.12 or newer, run:
```bash
python apply_patches.py
```

### Step 6: Configure Data Provider Accounts

Copy the accounts template:
```bash
cp IHEWACollect/src/IHEWAcollect/accounts-template.yml config/accounts.yml
```

Edit `config/accounts.yml` with your credentials.

### Step 7: Verify Installation

```bash
python test_setup.py
```

---

## Data Provider Registration

Register for free accounts at these services to download data:

| Provider | URL | Data Products |
|----------|-----|---------------|
| NASA Earthdata | https://urs.earthdata.nasa.gov/ | GPM, MODIS, GLDAS |
| Copernicus CDS | https://cds.climate.copernicus.eu/ | ERA5, Climate data |
| GLEAM | https://www.gleam.eu/ | Evapotranspiration |
| VITO | https://www.vito-eodata.be/ | Proba-V vegetation |

**Note**: CHIRPS precipitation data does NOT require authentication.

---

## Troubleshooting

### "No module named 'pkg_resources'"
This occurs on Python 3.12+. Run the patch script:
```bash
python apply_patches.py
```

### GDAL installation fails
Use Conda instead:
```bash
conda install -c conda-forge gdal
```

### "Cannot open include file: 'gdal.h'"
You need pre-built GDAL wheels. Download from:
https://github.com/cgohlke/geospatial-wheels/releases

### Import errors for WA_Hyperloop modules
Ensure GDAL imports are updated:
```python
# Old (broken):
import gdal
import osr

# New (correct):
from osgeo import gdal
from osgeo import osr
```

### cairosvg installation fails
On Windows, install GTK3 runtime first:
https://github.com/nickvidal/vc2019-gtk/releases

Or skip cairosvg (only needed for SVG export):
```bash
pip install --no-deps cairosvg
```

---

## Quick Test

After installation, run this Python code to verify:

```python
import IHEWAcollect
import numpy as np
from osgeo import gdal

print(f"IHEWAcollect: {IHEWAcollect.__version__}")
print(f"GDAL: {gdal.__version__}")
print("Setup successful!")
```

---

## Directory Structure After Setup

```
your_project/
├── IHEWACollect/
├── IHEWAEngine/
├── WA_Hyperloop/
├── config/
│   └── accounts.yml
├── data/
├── output/
├── Water_Accounting_Interface.ipynb
└── test_setup.py
```

---

## Getting Help

- IHEWACollect docs: https://ihewacollect.readthedocs.io/
- GitHub Issues: https://github.com/wateraccounting/IHEWACollect/issues
- Water Accounting: https://www.wateraccounting.org/
