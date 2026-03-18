#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
apply_patches.py -- Compatibility patches for IHEWAcollect (PyPI install).

Deployment architecture
-----------------------
This script is part of the nsashi/water-accounting repository. The repository
contains pre-patched versions of IHEWAEngine and WA_Hyperloop -- those packages
do NOT need post-install patching.

Only IHEWAcollect (installed from PyPI) needs patching, because PyPI distributes
the unpatched upstream version. This script patches the site-packages copy in-place.

Run this ONCE after installing IHEWAcollect on a new machine:

    pip install IHEWAcollect
    pip install -e IHEWAEngine      (already patched in the repo)
    python setup_package/apply_patches.py

What this script patches
------------------------
IHEWAcollect (PyPI install in site-packages):
  1. __init__.py            -- pkg_resources -> importlib.metadata; NumPy 2.x compat aliases
  2. download.py            -- wrap os.rmdir() in try/except OSError
  3. MODIS_products.py      -- cores=0 (serial mode); log_file.Log.write -> log_file.write
  4. download_tiles_test.py -- inject _EarthdataSession class for NASA auth redirects

IHEWAEngine (local editable install -- patches are already in the repo, verified only):
  5. src/IHEWAengine/__init__.py   -- verify importlib.metadata fix is present
  6. engine1/WaterPix/main.py      -- verify numpy import and range() fixes
  7. engine1/WaterPix/functions.py -- verify numpy, set_value, apply fixes
  8. engine2/Hyperloop/sheet*.py   -- verify _svg_to_pdf wrapper and plt.grid fix
  9. engine2/Hyperloop/hyperloop.py -- verify numpy, np.float, np.str fixes
 10. engine2/Hyperloop/temporal/basic.py + find_possible_dates.py -- verify year/month range
 11. engine2/Hyperloop/spatial/basic.py -- verify GDAL dtype fallback

All patches are idempotent -- safe to run multiple times.
"""

import re
import sys
import textwrap
from pathlib import Path

PASS = "\033[32mOK\033[0m"
PATCHED = "\033[33mPATCHED\033[0m"
WARN = "\033[31mWARN\033[0m"
INFO = "\033[36mINFO\033[0m"


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _read(path):
    return path.read_text(encoding='utf-8', errors='replace')


def _write(path, text):
    path.write_text(text, encoding='utf-8')


def patch_file(path, replacements, label=""):
    """Apply list of (old_str, new_str) pairs. Returns True if any change was made."""
    if not path.exists():
        print(f"  [{WARN}] Not found: {path}")
        return False
    text = _read(path)
    changed = False
    for old, new in replacements:
        if old in text:
            text = text.replace(old, new)
            changed = True
    if changed:
        _write(path, text)
        tag = f" ({label})" if label else ""
        print(f"  [{PATCHED}] {path.name}{tag}")
    else:
        print(f"  [{PASS}] {path.name} — already patched or not applicable")
    return changed


def patch_file_regex(path, pattern, replacement, label=""):
    """Apply a single regex substitution. Returns True if changed."""
    if not path.exists():
        print(f"  [{WARN}] Not found: {path}")
        return False
    text = _read(path)
    new_text, n = re.subn(pattern, replacement, text)
    if n > 0:
        _write(path, new_text)
        tag = f" ({label})" if label else ""
        print(f"  [{PATCHED}] {path.name}{tag} — {n} substitution(s)")
        return True
    print(f"  [{PASS}] {path.name} — already patched or not applicable")
    return False


def check_contains(path, marker, description):
    """Print pass/warn based on whether path contains marker string."""
    if not path.exists():
        print(f"  [{WARN}] Not found: {path}")
        return False
    ok = marker in _read(path)
    status = PASS if ok else WARN
    print(f"  [{status}] {path.name} — {description}")
    return ok


# ---------------------------------------------------------------------------
# IHEWAcollect patches (applied to PyPI site-packages install)
# ---------------------------------------------------------------------------

EARTHDATA_SESSION_CLASS = textwrap.dedent("""\
    import requests as _requests


    class _EarthdataSession(_requests.Session):
        \"\"\"requests.Session that preserves auth through NASA Earthdata Login redirects.\"\"\"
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

""")

NUMPY_COMPAT_BLOCK = textwrap.dedent("""\

    # NumPy 2.x compatibility: restore deprecated type aliases used throughout
    # IHEWAcollect templates (np.int, np.float, np.bool, np.str, np.complex)
    import numpy as _np
    for _alias, _builtin in [('int', int), ('float', float), ('bool', bool), ('complex', complex)]:
        if not hasattr(_np, _alias):
            setattr(_np, _alias, _builtin)
    del _np, _alias, _builtin
""")


def patch_collect_init(collect_dir):
    """__init__.py: pkg_resources fix + NumPy 2.x compat."""
    print("\n[1] IHEWAcollect/__init__.py")
    f = collect_dir / '__init__.py'
    if not f.exists():
        print(f"  [{WARN}] Not found: {f}")
        return

    text = _read(f)
    changed = False

    # --- pkg_resources -> importlib.metadata ---
    if 'pkg_resources' in text:
        old = (
            'from pkg_resources import get_distribution, DistributionNotFound\n'
            '    # Change here if project is renamed and does not equal the package name\n'
            '    dist_name = \'IHEWAcollect\'\n'
            '    __version__ = get_distribution(dist_name).version\n'
            'except DistributionNotFound:\n'
            '    __version__ = \'unknown\'\n'
            'finally:\n'
            '    del get_distribution, DistributionNotFound'
        )
        new = (
            'from importlib.metadata import version, PackageNotFoundError\n'
            '    # Change here if project is renamed and does not equal the package name\n'
            '    dist_name = \'IHEWAcollect\'\n'
            '    __version__ = version(dist_name)\n'
            'except PackageNotFoundError:\n'
            '    __version__ = \'unknown\''
        )
        if old in text:
            text = text.replace(old, new)
            changed = True
        else:
            # Try simpler replacement
            text, n = re.subn(
                r'from pkg_resources import get_distribution.*?del get_distribution.*?\n',
                'from importlib.metadata import version, PackageNotFoundError\n',
                text, flags=re.DOTALL
            )
            if n:
                changed = True

    # --- NumPy 2.x compat block ---
    if 'NumPy 2.x compatibility' not in text:
        # Inject after the version try/except block, before __all__ or first from-import
        inject_after = "__version__ = 'unknown'"
        if inject_after in text:
            text = text.replace(inject_after, inject_after + NUMPY_COMPAT_BLOCK, 1)
            changed = True
        else:
            # Fallback: inject after the first try: block
            text = NUMPY_COMPAT_BLOCK + text
            changed = True

    if changed:
        _write(f, text)
        print(f"  [{PATCHED}] __init__.py")
    else:
        print(f"  [{PASS}] __init__.py — already patched")


def patch_collect_download(collect_dir):
    """download.py: wrap bare os.rmdir() calls in try/except OSError.

    Handles two variants of the unpatched file:
    - Variant A (original PyPI): bare os.rmdir() with no guard at all
    - Already patched: guarded by outer try/except OSError — skip
    """
    print("\n[2] IHEWAcollect/download.py")
    f = collect_dir / 'download.py'
    if not f.exists():
        print(f"  [{WARN}] Not found: {f}")
        return

    text = _read(f)

    # Check if the rmdir calls are already guarded (any try/except OSError near them)
    if 'except OSError' in text and 'os.rmdir' in text:
        print(f"  [{PASS}] download.py — rmdir already guarded by try/except")
        return

    # Variant A: completely bare rmdir (original PyPI install, no try/except at all)
    patches = [
        (
            '            os.rmdir(folder[\'r\'])\n',
            '            try:\n'
            '                os.rmdir(folder[\'r\'])\n'
            '            except OSError:\n'
            '                pass\n'
        ),
        (
            '            os.rmdir(folder[\'t\'])\n',
            '            try:\n'
            '                os.rmdir(folder[\'t\'])\n'
            '            except OSError:\n'
            '                pass\n'
        ),
    ]
    patch_file(f, patches, 'rmdir try/except')


def patch_modis_products(collect_dir):
    """MODIS_products.py: cores=0, log_file.Log.write -> log_file.write."""
    print("\n[3] IHEWAcollect/templates/USGS/MODIS_products.py")
    f = collect_dir / 'templates' / 'USGS' / 'MODIS_products.py'
    if not f.exists():
        print(f"  [{WARN}] Not found: {f}")
        return

    # cores: use regex to handle any numeric or cpu_count() value
    patch_file_regex(
        f,
        r'cores\s*=\s*(?!0\b)(?:mp\.cpu_count\(\)|multiprocessing\.cpu_count\(\)|\d+)',
        'cores = 0  # 0 = serial mode (avoids joblib workers losing numpy patches)',
        'cores=0'
    )
    # log_file.Log.write -> log_file.write
    patch_file(f, [('log_file.Log.write', 'log_file.write')], 'log_file fix')


def patch_download_tiles_test(collect_dir):
    """download_tiles_test.py: inject _EarthdataSession class if missing."""
    print("\n[4] IHEWAcollect/templates/download_tiles_test.py")
    f = collect_dir / 'templates' / 'download_tiles_test.py'
    if not f.exists():
        print(f"  [{WARN}] Not found: {f}")
        return

    text = _read(f)
    if 'class _EarthdataSession' in text:
        print(f"  [{PASS}] download_tiles_test.py — _EarthdataSession already present")
        return

    # Inject the class after the imports block (after the last import line before first def/class)
    # Find position of first function/class definition
    match = re.search(r'^(def |class )', text, re.MULTILINE)
    if match:
        insert_pos = match.start()
        text = text[:insert_pos] + EARTHDATA_SESSION_CLASS + text[insert_pos:]
    else:
        text = EARTHDATA_SESSION_CLASS + text

    _write(f, text)
    print(f"  [{PATCHED}] download_tiles_test.py — _EarthdataSession injected")


# ---------------------------------------------------------------------------
# IHEWAEngine verification (patches should already be in repo)
# ---------------------------------------------------------------------------

def verify_ihewa_engine(base_dir):
    """Verify that IHEWAEngine patches are present in the local editable install."""
    engine_dir = base_dir / 'IHEWAEngine' / 'src' / 'IHEWAengine'
    print("\n[5] IHEWAEngine/__init__.py (verify)")
    check_contains(
        engine_dir / '__init__.py',
        'importlib.metadata',
        'pkg_resources fix present'
    )

    print("\n[6] WaterPix/main.py (verify)")
    wp_main = engine_dir / 'engine1' / 'WaterPix' / 'main.py'
    check_contains(wp_main, 'import numpy as np', 'numpy import (not pd.np)')
    check_contains(wp_main, 'list(range(', 'list(range()) fix')

    print("\n[7] WaterPix/functions.py (verify)")
    wp_func = engine_dir / 'engine1' / 'WaterPix' / 'functions.py'
    check_contains(wp_func, 'import numpy as np', 'numpy import (not pd.np)')
    check_contains(wp_func, '.at[', 'set_value -> .at[] fix')

    hl_dir = engine_dir / 'engine2' / 'Hyperloop'

    print("\n[8] Hyperloop sheet files (verify)")
    for sheet in ['sheet1.py', 'sheet2.py', 'sheet3.py', 'sheet4.py', 'sheet5.py', 'sheet7.py']:
        f = hl_dir / sheet
        check_contains(f, '_svg_to_pdf', f'{sheet}: _svg_to_pdf wrapper')
    # plt.grid fix only applies to sheets that use plt.grid
    for sheet in ['sheet1.py', 'sheet2.py', 'sheet3.py', 'sheet4.py']:
        f = hl_dir / sheet
        check_contains(f, 'plt.grid(visible=', f'{sheet}: plt.grid fix')

    print("\n[9] Hyperloop/hyperloop.py (verify)")
    check_contains(hl_dir / 'hyperloop.py', 'import numpy as np', 'pd.np fix')

    print("\n[10] temporal/basic.py + find_possible_dates.py (verify)")
    check_contains(
        hl_dir / 'temporal' / 'basic.py',
        'range(1900, 2100)',
        'year range fix (1900-2100)'
    )
    check_contains(
        hl_dir / 'temporal' / 'basic.py',
        'range(1, 13)',
        'month range fix (includes December)'
    )
    fpdates = base_dir / 'WA_Hyperloop' / 'find_possible_dates.py'
    if not fpdates.exists():
        fpdates = hl_dir / 'WA_Hyperloop' / 'find_possible_dates.py'
    check_contains(fpdates, 'range(1900, 2100)', 'year range fix in find_possible_dates')

    print("\n[11] Hyperloop/spatial/basic.py (verify)")
    check_contains(
        hl_dir / 'spatial' / 'basic.py',
        'float64',
        'GDAL dtype fallback (int64->float64)'
    )


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    print("=" * 65)
    print("Water Accounting — Compatibility Patch Script")
    print(f"Python {sys.version}")
    print("=" * 65)

    # Locate base directory (parent of this script's directory)
    script_dir = Path(__file__).resolve().parent
    base_dir = script_dir.parent
    print(f"\nBase directory: {base_dir}")

    # Locate IHEWAcollect site-packages
    try:
        import IHEWAcollect
        collect_dir = Path(IHEWAcollect.__file__).parent
        print(f"IHEWAcollect  : {collect_dir}")
    except ImportError:
        print(f"\n[{WARN}] IHEWAcollect not installed.")
        print("  Run: pip install IHEWAcollect")
        collect_dir = None

    print()

    # --- Apply IHEWAcollect patches ---
    if collect_dir:
        patch_collect_init(collect_dir)
        patch_collect_download(collect_dir)
        patch_modis_products(collect_dir)
        patch_download_tiles_test(collect_dir)

    # --- Verify IHEWAEngine (local repo) ---
    verify_ihewa_engine(base_dir)

    print("\n" + "=" * 65)
    print("Patching complete.")
    print("=" * 65)
    print("""
Next steps:
  1. Ensure IHEWAEngine is installed in editable mode:
       pip install -e ../IHEWAEngine     (from setup_package/)
       -- or --
       pip install -e IHEWAEngine        (from project root)

  2. Verify the full installation:
       python test_setup.py

  3. Configure credentials:
       Edit config/accounts.yml with your NASA Earthdata and GLEAM credentials.

  4. Launch the notebook:
       jupyter lab Water_Accounting_Interface_v2.ipynb
""")


if __name__ == '__main__':
    main()


# ---------------------------------------------------------------------------
# FOR DEVELOPERS: Manual patch reference
#
# The patches below are PRE-APPLIED in the nsashi/water-accounting repository
# (IHEWAEngine/ and IHEWAEngine/engine2/Hyperloop/).
# This block documents WHAT was changed and WHY, so developers can re-apply
# patches if they regenerate IHEWAEngine from a clean upstream clone.
#
# Original upstream sources:
#   IHEWAEngine  : https://github.com/wateraccounting/IHEWAEngine
#   WA_Hyperloop : https://github.com/wateraccounting/WA_Hyperloop
# ---------------------------------------------------------------------------

# --- IHEWAEngine/src/IHEWAengine/__init__.py ---
# WHY: pkg_resources was removed from CPython stdlib in Python 3.12+.
# CHANGE: Replace:
#   from pkg_resources import get_distribution, DistributionNotFound
#   __version__ = get_distribution(dist_name).version
# With:
#   from importlib.metadata import version, PackageNotFoundError
#   __version__ = version(dist_name)

# --- IHEWAEngine/engine1/WaterPix/main.py ---
# WHY: pd.np was deprecated in pandas 1.0 and removed in pandas 2.0.
# CHANGE 1: Remove `np=pd.np`; add `import numpy as np` at top.
# CHANGE 2: Replace 14x `pd.np.array(...)` with `np.array(...)`.
# CHANGE 3: Replace `range(...)` with `list(range(...))` where a list is expected
#   (Python 3 range() is not a list; upstream code assumed Python 2 behavior).
# CHANGE 4: Filter temp_ls to only months present in the NetCDF before indexing.
#   WHY: When analysis period is a water year (e.g. Jun 2020 - May 2021), calendar
#   year 2020 only has Jun-Dec in the dataset. Without filtering, indexing a month
#   from Jan-May raises `ValueError: 201001 is not in list`.

# --- IHEWAEngine/engine1/WaterPix/functions.py ---
# WHY: Same pd.np removal as main.py; rpy2 is rarely available; pandas deprecated APIs.
# CHANGE 1: Remove `np=pd.np`; add `import numpy as np`.
# CHANGE 2: Make rpy2 optional -- fall back to scipy.interpolate.griddata if not installed.
# CHANGE 3: Replace 16x `df.set_value(i, col, val)` with `df.at[i, col] = val`
#   (set_value removed in pandas 1.0).
# CHANGE 4: Replace 13x `.apply(func, 'columns')` with `.apply(func, axis=1)`
#   (positional `axis` argument deprecated; string alias removed in pandas 2.0).

# --- IHEWAEngine/engine2/Hyperloop/sheet1.py through sheet7.py ---
# WHY: cairosvg requires GTK3 on Windows and fails silently on many systems.
#      matplotlib 3.5+ deprecated `plt.grid(b=...)` in favor of `plt.grid(visible=...)`.
# CHANGE 1 (all sheets): Add `_svg_to_pdf(svg_path, pdf_path)` wrapper function that
#   tries cairosvg first and falls back to svglib+reportlab. Replace all direct
#   `cairosvg.svg2pdf(...)` calls with `_svg_to_pdf(...)`.
# CHANGE 2 (sheet1, sheet2, sheet3, sheet4): Replace `plt.grid(b=...)` with
#   `plt.grid(visible=...)`.

# --- IHEWAEngine/engine2/Hyperloop/sheet4.py (additional) ---
# WHY: NumPy 2.x removed np.string_; pandas removed pd.np; lxml changed API;
#      margin=0.01 causes AssertionError; cloud sync tools lock temp dirs.
# CHANGE 1: Replace 2x `np.string_` with `np.bytes_` (NumPy 2.0 removal).
# CHANGE 2: Replace 125x `pd.np.` with `np.` (pandas 2.0 removal).
# CHANGE 3: Replace 9x `xml_txt_box.getchildren()[0]` with `list(xml_txt_box)[0]`
#   (getchildren() removed in lxml / Python 3.9+ stdlib ElementTree).
# CHANGE 4: Change `margin=0.01` to `margin=100.0` in create_sheet4().
#   WHY: With proxy data (all zeros), the default margin triggers an AssertionError
#   in the matplotlib axis scaling code.
# CHANGE 5: Wrap 9x `shutil.rmtree(...)` in `try/except OSError`.
#   WHY: OneDrive and similar cloud sync tools briefly lock directories after writes,
#   causing rmtree to raise PermissionError/OSError on Windows.
# CHANGE 6: Replace hardcoded `[-10, -6]` index slice with dynamic `_sort_dir()`
#   function that finds supply/dro/sr/dperc/tr positions by label name.
#   WHY: The hardcoded positions break when the data dictionary order changes.

# --- IHEWAEngine/engine2/Hyperloop/sheet5.py (additional) ---
# WHY: WaterPix output filenames use "2020.01" format (dot separator) but upstream
#      sheet5.py only checked for "202001" (no dot). Cloud sync locking same as sheet4.
# CHANGE 1: Add `datestr2_dot = "%04d.%02d" % (year, month)` alongside existing
#   `datestr2 = "%04d%02d" % (year, month)`.
# CHANGE 2: All filename match checks include both `datestr2` and `datestr2_dot`.
# CHANGE 3: Wrap `shutil.rmtree()` and `os.remove()` in `try/except OSError`.

# --- IHEWAEngine/engine2/Hyperloop/hyperloop.py ---
# WHY: pd.np removed in pandas 2.0; np.float and np.str removed in NumPy 2.0.
# CHANGE: Replace `pd.np.` with `np.`, `np.float` with `float`, `np.str` with `str`.

# --- IHEWAEngine/engine2/Hyperloop/temporal/basic.py ---
# WHY: Upstream code used `range(1900, 2020)` which excluded 2020+ years entirely.
#      `range(1, 12)` excluded December (correct upper bound is 13, not 12).
# CHANGE 1: Replace `range(1900, 2020)` with `range(1900, 2100)`.
# CHANGE 2: Replace `range(1, 12)` with `range(1, 13)` (include month 12 = December).

# --- IHEWAEngine/engine2/Hyperloop/WA_Hyperloop/find_possible_dates.py ---
# WHY: Same year-range bug as temporal/basic.py.
# CHANGE: Replace `range(1900, 2020)` with `range(1900, 2100)`.

# --- IHEWAEngine/engine2/Hyperloop/spatial/basic.py ---
# WHY: GDAL's Python bindings do not recognize all NumPy dtypes by name; NaN cannot
#      be assigned to integer arrays.
# CHANGE 1 (create_geotiff): Add dtype fallback mapping for numpy types not in GDAL's
#   type map: int64 -> float64, int8 -> int16, bool -> byte (GDT_Byte).
# CHANGE 2 (open_as_array): Cast array to float32 before assigning NaN to nodata cells.
#   WHY: NaN is a float concept; integer arrays raise ValueError on NaN assignment.
