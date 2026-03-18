# -*- coding: utf-8 -*-
"""
test_setup.py — Verify Water Accounting installation.

Run from the project root:
    python test_setup.py

Checks:
  - Core Python packages (numpy, pandas, scipy, xarray)
  - Geospatial packages (GDAL, rasterio, fiona, shapely)
  - NetCDF / climate (netCDF4, cftime)
  - NASA data download (earthaccess)
  - PDF export (svglib / reportlab / cairosvg)
  - IHEWA packages (IHEWAcollect, IHEWAengine)
  - Critical patches applied (NumPy compat, pkg_resources fix)
  - GDAL GTiff driver functional
  - accounts.yml present (credentials configured)
  - WA_Hyperloop path resolvable
"""

import sys
from pathlib import Path

OK = "\033[32mOK\033[0m"
FAIL = "\033[31mFAIL\033[0m"
WARN = "\033[33mWARN\033[0m"
SKIP = "\033[36mSKIP\033[0m"

n_pass = 0
n_fail = 0
n_warn = 0


def check(label, fn, warn_only=False):
    global n_pass, n_fail, n_warn
    try:
        result = fn()
        msg = result if isinstance(result, str) else ""
        print(f"  [{OK}] {label}" + (f" — {msg}" if msg else ""))
        n_pass += 1
    except Exception as e:
        if warn_only:
            print(f"  [{WARN}] {label} — {e}")
            n_warn += 1
        else:
            print(f"  [{FAIL}] {label} — {e}")
            n_fail += 1


def import_version(pkg, attr='__version__'):
    mod = __import__(pkg)
    return getattr(mod, attr, 'installed')


print(f"Python {sys.version}")
print("=" * 60)

# ------------------------------------------------------------------
print("\n[1] Core scientific packages")
check("numpy",  lambda: import_version('numpy'))
check("pandas", lambda: import_version('pandas'))
check("scipy",  lambda: import_version('scipy'))
check("xarray", lambda: import_version('xarray'))

# ------------------------------------------------------------------
print("\n[2] Geospatial packages")
def _gdal_ver():
    from osgeo import gdal
    return gdal.__version__
check("GDAL",    _gdal_ver)
check("rasterio", lambda: import_version('rasterio'))
check("fiona",   lambda: import_version('fiona'))
check("shapely", lambda: import_version('shapely'))
check("pyproj",  lambda: import_version('pyproj'))
check("rasterstats", lambda: "installed" if __import__('rasterstats') else "")

# ------------------------------------------------------------------
print("\n[3] NetCDF / climate")
check("netCDF4", lambda: import_version('netCDF4'))
check("cftime",  lambda: import_version('cftime'))

# ------------------------------------------------------------------
print("\n[4] NASA data download")
check("earthaccess", lambda: import_version('earthaccess'))
check("earthaccess version == 0.16.x", lambda: (
    "OK" if __import__('earthaccess').__version__.startswith('0.16')
    else f"WARNING: got {__import__('earthaccess').__version__}, expected 0.16.x"
), warn_only=True)

# ------------------------------------------------------------------
print("\n[5] PDF export")
check("svglib",    lambda: "installed" if __import__('svglib') else "")
check("reportlab", lambda: import_version('reportlab'))
check("cairosvg",  lambda: import_version('cairosvg'), warn_only=True)

# ------------------------------------------------------------------
print("\n[6] IHEWA packages")

def check_ihewacollect():
    import IHEWAcollect
    return IHEWAcollect.__version__

def check_ihewacollect_numpy_patch():
    import IHEWAcollect
    from pathlib import Path
    init = Path(IHEWAcollect.__file__)
    text = init.read_text(encoding='utf-8', errors='replace')
    if 'NumPy 2.x compatibility' not in text:
        raise RuntimeError("NumPy compat patch missing — run setup_package/apply_patches.py")
    return "patch present"

def check_ihewacollect_pkg_resources():
    import IHEWAcollect
    from pathlib import Path
    init = Path(IHEWAcollect.__file__)
    text = init.read_text(encoding='utf-8', errors='replace')
    if 'pkg_resources' in text:
        raise RuntimeError("pkg_resources still present — run setup_package/apply_patches.py")
    return "importlib.metadata used"

def check_ihewacollect_earthdata_session():
    import IHEWAcollect
    from pathlib import Path
    tiles = Path(IHEWAcollect.__file__).parent / 'templates' / 'download_tiles_test.py'
    if not tiles.exists():
        raise RuntimeError(f"Not found: {tiles}")
    if '_EarthdataSession' not in tiles.read_text():
        raise RuntimeError("_EarthdataSession missing — run setup_package/apply_patches.py")
    return "patch present"

check("IHEWAcollect installed",         check_ihewacollect)
check("IHEWAcollect NumPy 2.x patch",   check_ihewacollect_numpy_patch)
check("IHEWAcollect pkg_resources fix", check_ihewacollect_pkg_resources)
check("IHEWAcollect EarthdataSession",  check_ihewacollect_earthdata_session)

def check_ihewa_engine():
    import IHEWAengine
    return getattr(IHEWAengine, '__version__', 'installed')

def check_engine_pkg_resources():
    import IHEWAengine
    from pathlib import Path
    init = Path(IHEWAengine.__file__)
    text = init.read_text(encoding='utf-8', errors='replace')
    if 'pkg_resources' in text:
        raise RuntimeError("pkg_resources still in IHEWAengine __init__ — check IHEWAEngine/src/IHEWAengine/__init__.py")
    return "importlib.metadata used"

check("IHEWAengine installed",         check_ihewa_engine)
check("IHEWAengine pkg_resources fix", check_engine_pkg_resources)

# ------------------------------------------------------------------
print("\n[7] WA_Hyperloop path")

def check_wa_hyperloop_path():
    import sys, os
    from pathlib import Path
    project_root = Path(__file__).parent
    candidates = [
        project_root / 'IHEWAEngine' / 'src' / 'IHEWAengine' / 'engine2' / 'Hyperloop' / 'WA_Hyperloop',
        project_root / 'WA_Hyperloop',
    ]
    for c in candidates:
        if c.exists():
            return str(c)
    raise RuntimeError(f"WA_Hyperloop not found in expected locations: {candidates}")

check("WA_Hyperloop directory exists", check_wa_hyperloop_path)

# ------------------------------------------------------------------
print("\n[8] GDAL functionality")

def check_gdal_gtiff():
    from osgeo import gdal
    drv = gdal.GetDriverByName('GTiff')
    if not drv:
        raise RuntimeError("GTiff driver not found")
    return "GTiff driver OK"

check("GDAL GTiff driver", check_gdal_gtiff)

# ------------------------------------------------------------------
print("\n[9] Configuration")

def check_accounts_yml():
    from pathlib import Path
    root = Path(__file__).parent
    f = root / 'config' / 'accounts.yml'
    if not f.exists():
        raise RuntimeError("config/accounts.yml not found — copy template and add credentials")
    import yaml
    cfg = yaml.safe_load(f.read_text())
    if not cfg:
        raise RuntimeError("accounts.yml is empty")
    return "found"

def check_shapefile():
    from pathlib import Path
    sf_dir = Path(__file__).parent / 'shapefiles'
    shps = list(sf_dir.glob('*.shp')) if sf_dir.exists() else []
    if not shps:
        raise RuntimeError(f"No .shp files in shapefiles/ — add your basin boundary shapefile")
    return f"{len(shps)} shapefile(s) found"

check("config/accounts.yml", check_accounts_yml)
check("shapefiles/ directory", check_shapefile, warn_only=True)

# ------------------------------------------------------------------
print("\n" + "=" * 60)
total = n_pass + n_fail + n_warn
print(f"Results: {n_pass} passed, {n_warn} warnings, {n_fail} failed  (of {total} checks)")
print("=" * 60)

if n_fail > 0:
    print("""
ACTION REQUIRED — fix failures above, then re-run this script.
Common fixes:
  • Missing patches    -> run:  python setup_package/apply_patches.py
  • IHEWAcollect       -> run:  pip install IHEWAcollect
  • IHEWAengine        -> run:  pip install -e IHEWAEngine
  • earthaccess wrong  -> run:  pip install earthaccess==0.16.0
  • GDAL missing       -> run:  pip install wheels/GDAL-3.12.2-cp313-cp313-win_amd64.whl
  • Full guide         -> see:  SETUP_GUIDE_v2.md
""")
elif n_warn > 0:
    print("""
Warnings are non-critical. Setup is ready to use.
Start the notebook:
  jupyter lab Water_Accounting_Interface_v2.ipynb
""")
else:
    print("""
All checks passed. Setup is complete.
Start the notebook:
  jupyter lab Water_Accounting_Interface_v2.ipynb
""")
