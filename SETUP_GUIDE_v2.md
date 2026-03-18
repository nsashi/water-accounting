# Setup Guide for Water_Accounting_Interface_v2.ipynb

Complete guide to configure the Python environment, install and patch the IHEWA packages,
and register data provider accounts -- before running the notebook.

IHEWAEngine and WA_Hyperloop are originally from https://github.com/wateraccounting --
this repository contains versions patched for Python 3.10+ and current library compatibility.

---

## 1. Overview

This repository contains a Jupyter notebook for basin-scale water accounting using the
WA+ Hyperloop framework. It uses three IHEWA packages:

- **IHEWAcollect** -- installed from PyPI; the site-packages copy is patched by `apply_patches.py`
- **IHEWAEngine** -- originally from https://github.com/wateraccounting/IHEWAEngine;
  this repository contains a pre-patched version (no post-install patching needed)
- **WA_Hyperloop** -- originally from https://github.com/wateraccounting/WA_Hyperloop;
  included inside `IHEWAEngine/engine2/Hyperloop/` in this repository (pre-patched)

All patches are documented in sections 5 and 6 below.

---

## 2. System Requirements

| Item | Requirement |
|------|-------------|
| OS | Windows 10/11 64-bit (tested), Linux/macOS (see section 13) |
| Python | 3.10, 3.11, or 3.13 (3.13 tested) |
| RAM | 8 GB minimum; 16 GB recommended |
| Disk | 20 GB free (packages + downloaded data) |
| Internet | Required for data downloads |

---

## 3. Quick Start

```bash
# Step 1: Clone the repository
git clone https://github.com/nsashi/water-accounting.git
cd water-accounting

# Step 2: Install wheels (Windows only -- skip on Linux/macOS, use conda instead; see section 13)
pip install wheels/GDAL-3.12.2-cp313-cp313-win_amd64.whl
pip install wheels/fiona-1.10.1-cp313-cp313-win_amd64.whl
pip install wheels/netcdf4-1.7.4-cp313-cp313-win_amd64.whl

# Step 3: Install Python dependencies and IHEWAcollect
pip install -r setup_package/requirements.txt
pip install IHEWAcollect
pip install -e IHEWAEngine

# Step 4: Apply IHEWAcollect patches (IHEWAEngine is already patched in the repo)
python setup_package/apply_patches.py

# Step 5: Configure credentials
cp config/accounts.yml.template config/accounts.yml
# Edit config/accounts.yml with your NASA Earthdata and GLEAM credentials

# Step 6: Verify and launch
python test_setup.py
jupyter lab Water_Accounting_Interface_v2.ipynb
```

---

## 4. Detailed Installation

### 4.1 Python

Download Python 3.13 (64-bit) from https://www.python.org/downloads/
During install: check "Add Python to PATH".

Verify:
```bash
python --version
# Python 3.13.x
```

### 4.2 Virtual Environment (recommended)

Using a virtual environment keeps this project isolated from your system Python:

```bash
# Create virtual environment in the project directory
python -m venv water_accounting_env

# Activate it
# Windows:
water_accounting_env\Scripts\activate
# Linux/macOS:
source water_accounting_env/bin/activate

# Your prompt will change to: (water_accounting_env) ...
```

All subsequent `pip install` commands should be run inside the activated environment.
To deactivate later: `deactivate`

### 4.3 Wheels (Windows only)

GDAL, Fiona, and NetCDF4 cannot be installed via `pip install` on Windows without a C++
build environment. Use the pre-built wheels provided in `wheels/`:

```bash
pip install wheels/GDAL-3.12.2-cp313-cp313-win_amd64.whl
pip install wheels/fiona-1.10.1-cp313-cp313-win_amd64.whl
pip install wheels/netcdf4-1.7.4-cp313-cp313-win_amd64.whl
```

For Python 3.11 use the `cp311` variants in `wheels/`.
For other Python versions, download matching wheels from:
https://github.com/cgohlke/geospatial-wheels/releases

### 4.4 Python Packages

```bash
pip install numpy pandas scipy xarray
pip install rasterio shapely pyproj geopandas rasterstats affine
pip install cftime requests beautifulsoup4 paramiko PyYAML
pip install matplotlib pillow scikit-image
pip install joblib psutil cryptography geopy
pip install python-dateutil future click
pip install svglib reportlab
pip install cairosvg        # optional but preferred; see note below
pip install earthaccess==0.16.0
pip install jupyterlab
```

cairosvg note: On Windows, cairosvg requires GTK3 runtime.
If installation fails, skip it -- the notebook falls back to `svglib+reportlab` automatically.

Do NOT use earthaccess newer than 0.16.0 without testing -- the API changed in 1.x.

### Verified Package Versions

| Package | Version |
|---------|---------|
| numpy | 2.3.0 |
| pandas | 2.3.0 |
| scipy | 1.16.0 |
| xarray | 2026.2.0 |
| GDAL | 3.12.2 |
| rasterio | 1.5.0 |
| fiona | 1.10.1 |
| shapely | 2.1.1 |
| pyproj | 3.7.1 |
| netCDF4 | 1.7.4 |
| earthaccess | 0.16.0 |
| matplotlib | (latest) |
| svglib | 1.6.0 |
| reportlab | 4.4.10 |
| cairosvg | 2.8.2 (optional) |
| jupyterlab | 4.5.5 |

### 4.5 IHEWA Packages

```bash
pip install IHEWAcollect          # install from PyPI (gets dependencies)
pip install -e IHEWAEngine        # editable install from local directory
```

`WA_Hyperloop` is used directly via `sys.path` -- no pip install needed.
`IHEWAcollect` is installed from PyPI; the site-packages copy is then patched (see section 5).
`IHEWAEngine` is installed from the local directory -- all patches are already committed
in the repository, so the editable install picks them up automatically.

Verify:
```python
import IHEWAcollect; print(IHEWAcollect.__version__)   # 0.0.31
import IHEWAengine;  print(IHEWAengine.__version__)    # 0.0.1
```

---

## 5. IHEWAcollect Patches (automated via apply_patches.py)

The IHEWA packages were written for Python 2/3 and older library versions.
IHEWAcollect (installed from PyPI) requires patching after every fresh install.

Run the patch script once after installing IHEWAcollect:

```bash
python setup_package/apply_patches.py
```

The script is **idempotent** -- safe to run multiple times. After running, verify:

```bash
python test_setup.py
```

The sections below document each IHEWAcollect patch for reference or manual application.

### 5.1 IHEWAcollect/__init__.py

Two changes:

**a) pkg_resources -> importlib.metadata** (pkg_resources removed in Python 3.12+)

Replace:
```python
from pkg_resources import get_distribution, DistributionNotFound
```
With:
```python
from importlib.metadata import version, PackageNotFoundError
```

**b) NumPy 2.x compatibility** (np.int, np.float, etc. removed in NumPy 2.0)

Add after the version block:
```python
import numpy as _np
for _alias, _builtin in [('int', int), ('float', float), ('bool', bool), ('complex', complex)]:
    if not hasattr(_np, _alias):
        setattr(_np, _alias, _builtin)
del _np, _alias, _builtin
```

### 5.2 IHEWAcollect/download.py

Wrap `os.rmdir()` calls in `try/except OSError` to handle cloud sync tools (OneDrive,
Google Drive) that briefly lock directories after file operations:

```python
# Before:
os.rmdir(folder['r'])
# After:
try:
    os.rmdir(folder['r'])
except OSError:
    pass
```

### 5.3 IHEWAcollect/templates/USGS/MODIS_products.py

Two changes:

**a) Serial mode** -- set `cores = 0` (avoids joblib subprocess workers losing NumPy patches)

**b) Log file API fix** -- change `log_file.Log.write(...)` to `log_file.write(...)`

Note: The LP DAAC server `e4ftl01.cr.usgs.gov` was retired end-2023. The notebook downloads
MODIS directly via `earthaccess` (bypassing IHEWAcollect for MODIS). The patches above
fix the remaining IHEWAcollect MODIS code paths for any non-MODIS usage.

### 5.4 IHEWAcollect/templates/download_tiles_test.py

Inject the `_EarthdataSession` class to handle NASA Earthdata Login auth redirects:

```python
import requests as _requests

class _EarthdataSession(_requests.Session):
    """requests.Session that preserves auth through NASA Earthdata Login redirects."""
    AUTH_HOST = 'urs.earthdata.nasa.gov'

    def rebuild_auth(self, prepared_request, response):
        headers = prepared_request.headers
        url = prepared_request.url
        if 'Authorization' in headers:
            original = _requests.utils.urlparse(response.request.url)
            redirect = _requests.utils.urlparse(url)
            if (original.hostname != redirect.hostname and
                    redirect.hostname != self.AUTH_HOST and
                    original.hostname != self.AUTH_HOST):
                del headers['Authorization']
```

---

## 6. IHEWAEngine and WA_Hyperloop Patches (pre-applied in repository)

These patches are already committed in this repository. They are listed here as reference
only -- no action required after cloning.

### 6.1 IHEWAEngine/src/IHEWAengine/__init__.py

- `pkg_resources` -> `importlib.metadata` for Python 3.12+

### 6.2 IHEWAEngine/engine1/WaterPix/main.py

- `np=pd.np` removed; added `import numpy as np`
- 14x `pd.np.array` -> `np.array`
- `range(...)` -> `list(range(...))` where list is expected
- Added filter: `temp_ls` filtered to only months present in the NetCDF before indexing
  (fixes `ValueError: 201001 is not in list` when analysis period spans water years
  and a calendar year has only partial months in the dataset)

### 6.3 IHEWAEngine/engine1/WaterPix/functions.py

- `np=pd.np` removed; added `import numpy as np`
- rpy2 made optional with `scipy.interpolate.griddata` as fallback
- 16x `df.set_value(i, col, val)` -> `df.at[i, col] = val` (deprecated pandas API)
- 13x `.apply(func, 'columns')` -> `.apply(func, axis=1)` (deprecated pandas API)

### 6.4 IHEWAEngine/engine2/Hyperloop/sheet1.py through sheet7.py

All sheet files (`sheet1.py`, `sheet2.py`, `sheet3.py`, `sheet4.py`, `sheet5.py`, `sheet7.py`):

- Added `_svg_to_pdf()` wrapper: uses cairosvg if available, else svglib+reportlab
- All `cairosvg.svg2pdf(...)` calls replaced with `_svg_to_pdf(...)`
- `plt.grid(b=...)` -> `plt.grid(visible=...)` (matplotlib 3.5+ deprecation)

### 6.5 IHEWAEngine/engine2/Hyperloop/sheet4.py (additional)

- 2x `np.string_` -> `np.bytes_` (NumPy 2.x)
- 125x `pd.np.` -> `np.` (deprecated pandas attribute)
- 9x `xml_txt_box.getchildren()[0]` -> `list(xml_txt_box)[0]` (Python 3.9+ lxml API)
- `margin=0.01` -> `margin=100.0` in `create_sheet4()` (avoids AssertionError with proxy data)
- 9x `shutil.rmtree()` wrapped in `try/except OSError` (cloud sync permission handling)
- Hardcoded `[-10, -6]` slice positions replaced with dynamic `_sort_dir()` lookup

### 6.6 IHEWAEngine/engine2/Hyperloop/sheet5.py (additional)

- Added `datestr2_dot = "%04d.%02d" % (year, month)` for WaterPix filename format
- All filename checks use both `datestr2` and `datestr2_dot`
  (WaterPix output files use `2020.01` format, not `202001`)
- `shutil.rmtree()` and `os.remove()` wrapped in `try/except OSError`

### 6.7 IHEWAEngine/engine2/Hyperloop/hyperloop.py

- `pd.np.` -> `np.` (deprecated pandas attribute)
- `np.float` -> `float` (NumPy 2.x)
- `np.str` -> `str` (NumPy 2.x)

### 6.8 IHEWAEngine/engine2/Hyperloop/temporal/basic.py

- `range(1900, 2020)` -> `range(1900, 2100)` (year range was capped at 2019)
- `range(1, 12)` -> `range(1, 13)` (December was excluded)

### 6.9 IHEWAEngine/engine2/Hyperloop/WA_Hyperloop/find_possible_dates.py

- `range(1900, 2020)` -> `range(1900, 2100)` (year range was capped at 2019)

### 6.10 IHEWAEngine/engine2/Hyperloop/spatial/basic.py

- `create_geotiff()`: dtype fallback for numpy types not in GDAL type map:
  `int64` -> `float64`, `int8` -> `int16`, `bool` -> `byte`
- `open_as_array()`: cast to float32 before assigning NaN values

---

## 7. Data Provider Accounts

Register at these services (all free) before running the notebook:

| Service | URL | Used For |
|---------|-----|----------|
| NASA Earthdata | https://urs.earthdata.nasa.gov/ | MODIS, GLDAS, GRACE |
| GLEAM | https://www.gleam.eu/ | Evapotranspiration |
| Copernicus CDS | https://cds.climate.copernicus.eu/ | ERA5 (optional) |

CHIRPS precipitation does not require an account.

### 7.1 accounts.yml

Edit `config/accounts.yml` with your credentials:

```yaml
NASA:
  username: your_earthdata_username
  password: your_earthdata_password
GLEAM:
  username: your_gleam_email
  password: your_gleam_password
```

A template file (`config/accounts.yml.template`) with placeholder values is included
in the repository. Copy it to `config/accounts.yml` and fill in your credentials.
The actual `accounts.yml` is listed in `.gitignore` and will never be committed.

### 7.2 .netrc for earthaccess (MODIS downloads)

The notebook writes `~/.netrc` automatically when earthaccess login is called.
Alternatively, create it manually:

**Windows** (`C:/Users/<YourName>/.netrc`):
```
machine urs.earthdata.nasa.gov login YOUR_USERNAME password YOUR_PASSWORD
```

Set file permissions so only your user can read it (required by netrc):
```bash
icacls %USERPROFILE%\.netrc /inheritance:r /grant:r "%USERNAME%:R"
```

**Linux/macOS** (`~/.netrc`):
```
machine urs.earthdata.nasa.gov login YOUR_USERNAME password YOUR_PASSWORD
```
```bash
chmod 600 ~/.netrc
```

---

## 8. Global Static Data (data_global)

These files are NOT included in the repository (too large for GitHub).
They must be downloaded once and placed in `data/global_static/` before running Phase 4.

### 8.1 Population density

| File | `ind_ppp_2020_UNadj.tif` |
|------|--------------------------|
| Description | UN-adjusted population density, persons/km2, 2020 |
| Source | WorldPop Hub |
| Download | https://hub.worldpop.org/geodata/listing?id=75 |
| Notes | Select your country and year 2020, download the UN-adjusted GeoTIFF |

### 8.2 Cattle density

| File | `5_Ct_2010_Da.tif` |
|------|---------------------|
| Description | Cattle density, head/km2, 2010 |
| Source | FAO Global Livestock of the World v3 (GLW3) |
| Download | https://www.fao.org/livestock-systems/global-distributions/en/ |
| Notes | Download "Cattle -- Dasymetric" raster for 2010 |

### 8.3 HydroSHEDS (DEM and flow direction)

| Files | `hydrosheds/dem/hyd_as_dem_15s.tif` and `hydrosheds/dir/hyd_as_dir_15s.tif` |
|-------|-------------------------------------------------------------------------------|
| Description | Hydrologically conditioned DEM and flow direction, 15 arc-second resolution |
| Source | HydroSHEDS |
| Download | https://www.hydrosheds.org/products/hydrosheds |
| Notes | Select your continent, download DEM (15s) and Flow Direction (15s) |
| Place files in | `data/global_static/hydrosheds/dem/` and `data/global_static/hydrosheds/dir/` |

### 8.4 Optional / proxy datasets

The notebook's `data_global` dict also references `wpl_tif` (water productivity limits),
`environ_water_req` (environmental flow), and `root_depth`. If you do not have these,
create zero-filled proxy TIFs at the same resolution and extent as your study area
(the same approach used for `dro` and `dperc` proxy TIFs in Step 4.2 of the notebook).

---

## 9. Verify Installation

Run the verification script:
```bash
python test_setup.py
```

Or run this quick check in Python:
```python
from osgeo import gdal; print("GDAL", gdal.__version__)
import numpy as np; print("NumPy", np.__version__)
import IHEWAcollect; print("IHEWAcollect OK")
import IHEWAengine; print("IHEWAengine OK")
import earthaccess; print("earthaccess", earthaccess.__version__)
```

---

## 10. Directory Structure

```
<project_dir>/
|-- IHEWAEngine/               # editable install -- patches pre-applied in repo
|   |-- src/IHEWAengine/       # package source
|   |-- engine1/WaterPix/      # WaterPix model
|   `-- engine2/Hyperloop/     # WA+ sheet generation (includes WA_Hyperloop/)
|-- config/
|   |-- accounts.yml           # <-- edit with your credentials (gitignored)
|   `-- accounts.yml.template  # safe template with placeholders
|-- data/
|   `-- global_static/         # population, cattle, HydroSHEDS (sourced manually)
|-- shapefiles/                # basin shapefile(s)
|-- setup_package/
|   |-- apply_patches.py       # IHEWAcollect patch script
|   `-- requirements.txt       # pip install -r target
|-- wheels/                    # pre-built Windows wheels for GDAL/Fiona/NetCDF4
|-- test_data/                 # downloaded RS data (auto-created, gitignored)
|-- output/                    # analysis outputs (auto-created, gitignored)
|   |-- Hyperloop/
|   |   |-- <BASIN_NAME>/      # WA+ sheet PDFs and pickles
|   |   |-- proxy/             # zero-filled proxy TIFs
|   |   `-- grace/             # GRACE TWS CSV
|   `-- WaterPix/              # WaterPix outputs
|-- Water_Accounting_Interface_v2.ipynb   # <-- main notebook
|-- test_setup.py
`-- SETUP_GUIDE_v2.md          # this file
```

---

## 11. Running the Notebook

```bash
jupyter lab Water_Accounting_Interface_v2.ipynb
```

**Before first run**, in Cell 2 (master config), set:

- `BASIN_NAME` -- short identifier used for output folder names
- `BBOX` -- bounding box dict `{w, n, e, s}` for your study area
- `START_DATE`, `END_DATE` -- analysis period (e.g. `"2020-01-01"`, `"2020-12-31"`)
- `SHAPEFILE_PATH` -- path to your basin boundary shapefile
- `DOWNLOAD_*` flags -- set `True` for first run; set `False` after data is downloaded

**Run order:**

Run cells in order. Each phase depends on the previous:

1. Phase 1 (cells 5-25): Download data (CHIRPS, MODIS, GLDAS, GLEAM) + HDF->TIF conversion
2. Phase 2 (cells 26-30): Land use classification (IGBP reclassification)
3. Phase 3 (cells 31-39): WaterPix model run
4. Phase 4 (cells 40-64): WA+ Hyperloop sheet generation

**Timing notes:**

- Phase 1 data download is the slowest step; MODIS tiles are 50-200 MB each
- Phase 3 WaterPix writes a large NetCDF file; allow 10-30 minutes
- Phase 4 `sort_data()` step saves a pickle so subsequent sheet runs skip it automatically

**Annual sheets note:**

Annual WA+ sheets require a complete water year (12 consecutive months).
With `water_year_start_month=6`: need Jun-May data spanning two calendar years.
With only calendar year data (e.g. Jan-Dec 2020), annual output will be empty -- this
is expected. To get annual output, download data covering a full water year.

---

## 12. Known Issues

| Issue | Workaround |
|-------|------------|
| `e4ftl01.cr.usgs.gov` URLs return 404 | Use earthaccess for all MODIS (already in v2 notebook) |
| `pkg_resources` ImportError on Python 3.12+ | Handled by `apply_patches.py` (section 5.1) |
| `np.int` / `np.float` AttributeError | Handled by `apply_patches.py` (section 5.1) |
| `cairosvg` DLL error on Windows | Install svglib+reportlab; notebook falls back automatically |
| OneDrive permission error on rmdir | Handled by `apply_patches.py` and pre-patched IHEWAEngine |
| December missing from annual output | Pre-patched in IHEWAEngine (section 6.8) |
| Annual sheets empty with single-year data | Expected -- need full water year (12 months) |
| `AssertionError` in sheet4 with proxy data | Pre-patched in IHEWAEngine -- `margin=100.0` (section 6.5) |
| WaterPix `ValueError: 201001 is not in list` | Pre-patched in IHEWAEngine -- temp_ls filter (section 6.2) |

---

## 13. Linux / macOS Notes

The packages are tested on Windows. On Linux/macOS the workflow is the same but use
conda for GDAL (avoids the wheel complexity):

```bash
conda create -n wateraccounting python=3.11 -y
conda activate wateraccounting
conda install -c conda-forge gdal rasterio netcdf4 fiona shapely pyproj -y
pip install -r setup_package/requirements.txt
pip install IHEWAcollect
pip install -e IHEWAEngine
python setup_package/apply_patches.py
python test_setup.py
```

cairosvg on Linux: `sudo apt install libcairo2-dev` then `pip install cairosvg`
cairosvg on macOS: `brew install cairo` then `pip install cairosvg`

---

## 14. Publishing to GitHub (for repository maintainers)

This section documents the steps to publish this project to GitHub at
https://github.com/nsashi/water-accounting.

**Step 1: Create the repository on GitHub.com**

Go to https://github.com/nsashi, click "New repository", name it `water-accounting`,
keep it public, and do NOT initialize with a README (you will push existing files).

**Step 2: Initialize git and stage files**

Run from the project root directory:

```bash
git init
git checkout -b main

# Stage the notebook and top-level scripts
git add Water_Accounting_Interface_v2.ipynb
git add test_setup.py
git add SETUP_GUIDE_v2.md
git add .gitignore

# Stage IHEWAEngine (patched)
git add IHEWAEngine/

# Stage setup scripts and wheels
git add setup_package/
git add wheels/

# Stage config template (NOT accounts.yml -- that has real credentials)
git add config/accounts.yml.template

# Stage shapefiles and global static data
git add shapefiles/
git add data/global_static/
```

Do NOT stage:
- `config/accounts.yml` (contains real credentials)
- `test_data/` (downloaded RS data -- large, reproducible)
- `output/` (generated outputs)
- `IHEWACollect/` (reference copy, not needed)
- `*.docx` files
- Backup or draft notebooks

**Step 3: Verify what will be committed**

```bash
git status
```

Review the list carefully. If any sensitive files appear staged, unstage them:
```bash
git reset HEAD config/accounts.yml
```

**Step 4: Create the initial commit**

```bash
git commit -m "Initial commit: water accounting notebook with patched IHEWA packages"
```

**Step 5: Add remote and push**

```bash
git remote add origin https://github.com/nsashi/water-accounting.git
git push -u origin main
```

**Recommended .gitignore contents:**

```
# Credentials
config/accounts.yml
.netrc

# Downloaded data and outputs
test_data/
output/

# Reference copies not needed in repo
IHEWACollect/

# Python cache
__pycache__/
*.pyc
*.pyo

# Jupyter checkpoints
.ipynb_checkpoints/

# Backup and draft files
*.docx
*_backup*
*_draft*
*_old*
```
