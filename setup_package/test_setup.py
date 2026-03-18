# -*- coding: utf-8 -*-
"""
Test script to verify the water accounting setup.
Run this to check if all packages are working correctly.
"""

import sys
print(f"Python version: {sys.version}")
print("="*60)

# Test imports
print("\n1. Testing package imports...")

try:
    import numpy as np
    print(f"   numpy: {np.__version__}")
except ImportError as e:
    print(f"   numpy: FAILED - {e}")

try:
    import pandas as pd
    print(f"   pandas: {pd.__version__}")
except ImportError as e:
    print(f"   pandas: FAILED - {e}")

try:
    from osgeo import gdal
    print(f"   GDAL: {gdal.__version__}")
except ImportError as e:
    print(f"   GDAL: FAILED - {e}")

try:
    import rasterio
    print(f"   rasterio: {rasterio.__version__}")
except ImportError as e:
    print(f"   rasterio: FAILED - {e}")

try:
    import netCDF4
    print(f"   netCDF4: {netCDF4.__version__}")
except ImportError as e:
    print(f"   netCDF4: FAILED - {e}")

try:
    import IHEWAcollect
    print(f"   IHEWAcollect: {IHEWAcollect.__version__}")
except ImportError as e:
    print(f"   IHEWAcollect: FAILED - {e}")

try:
    import IHEWAengine
    print(f"   IHEWAengine: {IHEWAengine.__version__}")
except ImportError as e:
    print(f"   IHEWAengine: FAILED - {e}")

try:
    import WA_Hyperloop
    print("   WA_Hyperloop: OK")
except ImportError as e:
    print(f"   WA_Hyperloop: FAILED - {e}")

# Test WA_Hyperloop submodules
print("\n2. Testing WA_Hyperloop submodules...")

try:
    from WA_Hyperloop import hyperloop as hl
    print("   hyperloop: OK")
except ImportError as e:
    print(f"   hyperloop: FAILED - {e}")

try:
    from WA_Hyperloop import becgis
    print("   becgis: OK")
except ImportError as e:
    print(f"   becgis: FAILED - {e}")

# Test GDAL functionality
print("\n3. Testing GDAL functionality...")

try:
    driver = gdal.GetDriverByName('GTiff')
    if driver:
        print("   GTiff driver: OK")
    else:
        print("   GTiff driver: NOT FOUND")
except Exception as e:
    print(f"   GTiff driver: FAILED - {e}")

# Summary
print("\n" + "="*60)
print("SETUP TEST COMPLETE")
print("="*60)
print("""
Next steps:
1. Configure accounts in config/accounts.yml
2. Open Water_Accounting_Interface.ipynb in Jupyter
3. Define your study area and run the analysis

To start Jupyter:
    jupyter lab Water_Accounting_Interface.ipynb
""")
