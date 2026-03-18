#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Water Accounting Tools - Automated Setup Script

This script automatically sets up IHEWACollect, IHEWAEngine, and WA_Hyperloop.
Run with: python setup_water_accounting.py

Options:
    --no-venv       Skip virtual environment creation
    --use-conda     Use conda instead of pip for geospatial packages
    --skip-gdal     Skip GDAL installation (if already installed)
"""

import os
import sys
import subprocess
import platform
import shutil
from pathlib import Path

# Configuration
PYTHON_MIN_VERSION = (3, 9)
REPOS = {
    'IHEWACollect': 'https://github.com/wateraccounting/IHEWACollect.git',
    'IHEWAEngine': 'https://github.com/wateraccounting/IHEWAEngine.git',
    'WA_Hyperloop': 'https://github.com/wateraccounting/WA_Hyperloop.git',
}

def print_header(text):
    print("\n" + "=" * 60)
    print(text)
    print("=" * 60)

def print_step(step_num, text):
    print(f"\n[Step {step_num}] {text}")
    print("-" * 40)

def check_python_version():
    """Check if Python version is compatible."""
    version = sys.version_info[:2]
    if version < PYTHON_MIN_VERSION:
        print(f"ERROR: Python {PYTHON_MIN_VERSION[0]}.{PYTHON_MIN_VERSION[1]}+ required.")
        print(f"       Current version: {version[0]}.{version[1]}")
        sys.exit(1)
    print(f"Python version: {sys.version}")
    return version

def run_command(cmd, description="", check=True, shell=False):
    """Run a command and handle errors."""
    if description:
        print(f"  {description}...")
    try:
        if isinstance(cmd, str) and not shell:
            cmd = cmd.split()
        result = subprocess.run(
            cmd,
            check=check,
            capture_output=True,
            text=True,
            shell=shell
        )
        return result.returncode == 0
    except subprocess.CalledProcessError as e:
        print(f"  ERROR: {e.stderr[:500] if e.stderr else str(e)}")
        return False
    except FileNotFoundError:
        print(f"  ERROR: Command not found: {cmd[0] if isinstance(cmd, list) else cmd.split()[0]}")
        return False

def check_git():
    """Check if git is installed."""
    return run_command("git --version", "Checking git", check=False)

def clone_repos(base_dir):
    """Clone the water accounting repositories."""
    for name, url in REPOS.items():
        repo_path = base_dir / name
        if repo_path.exists():
            print(f"  {name} already exists, skipping...")
            continue
        print(f"  Cloning {name}...")
        if not run_command(f"git clone {url} {repo_path}", check=False):
            print(f"  WARNING: Failed to clone {name}")

def install_gdal_windows(python_version):
    """Install GDAL on Windows using pre-built wheels."""
    print("  Attempting to install GDAL from pre-built wheels...")

    # Try installing from the geospatial-wheels repository
    wheel_base = "https://github.com/cgohlke/geospatial-wheels/releases/download/v2026.2.26"
    py_tag = f"cp{python_version[0]}{python_version[1]}"

    gdal_wheel = f"GDAL-3.12.2-{py_tag}-{py_tag}-win_amd64.whl"
    wheel_url = f"{wheel_base}/{gdal_wheel}"

    # Try pip install with find-links
    print(f"  Trying to install GDAL for Python {python_version[0]}.{python_version[1]}...")

    # First try direct pip install
    if run_command(f"{sys.executable} -m pip install gdal", check=False):
        return True

    # If that fails, try downloading wheel
    print("  Direct install failed, trying pre-built wheel...")

    # Create wheels directory
    wheels_dir = Path("wheels")
    wheels_dir.mkdir(exist_ok=True)

    # Try to download with curl
    wheel_path = wheels_dir / gdal_wheel
    curl_cmd = f'curl -k -L -o "{wheel_path}" "{wheel_url}"'

    if run_command(curl_cmd, "Downloading GDAL wheel", check=False, shell=True):
        if wheel_path.exists() and wheel_path.stat().st_size > 1000000:  # > 1MB
            return run_command(f"{sys.executable} -m pip install {wheel_path}", check=False)

    print("  WARNING: GDAL installation may have failed.")
    print("  Please install GDAL manually. See SETUP_INSTRUCTIONS.md")
    return False

def install_gdal_linux():
    """Install GDAL on Linux."""
    print("  Installing GDAL system packages...")

    # Try apt (Debian/Ubuntu)
    if run_command("sudo apt-get update", check=False):
        run_command("sudo apt-get install -y gdal-bin libgdal-dev", check=False)

        # Get GDAL version
        result = subprocess.run(
            ["gdal-config", "--version"],
            capture_output=True,
            text=True
        )
        if result.returncode == 0:
            gdal_version = result.stdout.strip()
            return run_command(
                f"{sys.executable} -m pip install GDAL=={gdal_version}",
                check=False
            )

    print("  WARNING: Could not install GDAL via apt.")
    print("  Try: conda install -c conda-forge gdal")
    return False

def install_gdal_macos():
    """Install GDAL on macOS."""
    print("  Installing GDAL via Homebrew...")

    if run_command("brew install gdal", check=False):
        result = subprocess.run(
            ["gdal-config", "--version"],
            capture_output=True,
            text=True
        )
        if result.returncode == 0:
            gdal_version = result.stdout.strip()
            return run_command(
                f"{sys.executable} -m pip install GDAL=={gdal_version}",
                check=False
            )

    print("  WARNING: Could not install GDAL via Homebrew.")
    print("  Try: conda install -c conda-forge gdal")
    return False

def install_gdal(python_version):
    """Install GDAL based on platform."""
    system = platform.system()

    if system == "Windows":
        return install_gdal_windows(python_version)
    elif system == "Linux":
        return install_gdal_linux()
    elif system == "Darwin":
        return install_gdal_macos()
    else:
        print(f"  WARNING: Unknown platform {system}")
        return False

def install_requirements():
    """Install Python requirements."""
    req_file = Path(__file__).parent / "requirements.txt"
    if req_file.exists():
        return run_command(
            f"{sys.executable} -m pip install -r {req_file}",
            "Installing requirements",
            check=False
        )
    return False

def patch_for_python312plus(base_dir):
    """Apply patches for Python 3.12+ compatibility."""
    python_version = sys.version_info[:2]
    if python_version < (3, 12):
        return

    print("  Applying Python 3.12+ compatibility patches...")

    # Patch IHEWAEngine setup.py
    engine_setup = base_dir / "IHEWAEngine" / "setup.py"
    if engine_setup.exists():
        content = engine_setup.read_text()
        if "pkg_resources" in content:
            new_content = """# -*- coding: utf-8 -*-
from setuptools import setup, find_packages

if __name__ == "__main__":
    setup(
        name="IHEWAengine",
        version="0.0.1",
        packages=find_packages(where="src"),
        package_dir={"": "src"},
        install_requires=[
            "numpy>=1.18",
            "pandas>=0.20",
            "netCDF4>=1.5",
            "PyYAML>=5.1",
            "scipy>=1.0",
            "scikit-image>=0.15",
        ],
    )
"""
            engine_setup.write_text(new_content)
            print("    Patched IHEWAEngine/setup.py")

    # Patch IHEWAEngine setup.cfg
    engine_cfg = base_dir / "IHEWAEngine" / "setup.cfg"
    if engine_cfg.exists():
        content = engine_cfg.read_text()
        content = content.replace(
            "setup_requires = pyscaffold>=3.2a0,<3.3a0",
            "setup_requires = setuptools>=38.3"
        )
        content = content.replace("author-email", "author_email")
        content = content.replace("long-description", "long_description")
        content = content.replace("long-description-content-type", "long_description_content_type")
        content = content.replace("project-urls", "project_urls")

        # Remove pyscaffold section
        if "[pyscaffold]" in content:
            idx = content.find("[pyscaffold]")
            content = content[:idx] + "# pyscaffold section removed for Python 3.12+ compatibility"

        engine_cfg.write_text(content)
        print("    Patched IHEWAEngine/setup.cfg")

    # Patch __init__.py files for pkg_resources
    init_files = [
        base_dir / "IHEWAEngine" / "src" / "IHEWAengine" / "__init__.py",
    ]

    for init_file in init_files:
        if init_file.exists():
            content = init_file.read_text()
            if "pkg_resources" in content:
                content = content.replace(
                    "from pkg_resources import get_distribution, DistributionNotFound",
                    "from importlib.metadata import version, PackageNotFoundError"
                )
                content = content.replace(
                    "__version__ = get_distribution(dist_name).version",
                    "__version__ = version(dist_name)"
                )
                content = content.replace("DistributionNotFound", "PackageNotFoundError")
                content = content.replace(
                    "del get_distribution, DistributionNotFound",
                    ""
                )
                init_file.write_text(content)
                print(f"    Patched {init_file.name}")

def patch_gdal_imports(base_dir):
    """Fix GDAL imports in WA_Hyperloop."""
    print("  Fixing GDAL imports in WA_Hyperloop...")

    hyperloop_dir = base_dir / "WA_Hyperloop"
    if not hyperloop_dir.exists():
        return

    # Files to patch
    files_to_patch = [
        hyperloop_dir / "hyperloop.py",
        hyperloop_dir / "pairwise_validation.py",
        hyperloop_dir / "sheet4_functions" / "sheet4_functions.py",
        hyperloop_dir / "sheet5_functions" / "sheet5_functions.py",
    ]

    for filepath in files_to_patch:
        if not filepath.exists():
            continue

        content = filepath.read_text()
        modified = False

        # Replace old-style imports
        replacements = [
            ("import gdal\n", "from osgeo import gdal\n"),
            ("import osr\n", "from osgeo import osr\n"),
            ("import ogr\n", "from osgeo import ogr\n"),
        ]

        for old, new in replacements:
            if old in content and new not in content:
                content = content.replace(old, new)
                modified = True

        if modified:
            filepath.write_text(content)
            print(f"    Patched {filepath.name}")

def create_wa_hyperloop_setup(base_dir):
    """Create setup.py for WA_Hyperloop if missing."""
    hyperloop_dir = base_dir / "WA_Hyperloop"
    setup_py = hyperloop_dir / "setup.py"

    if hyperloop_dir.exists() and not setup_py.exists():
        print("  Creating WA_Hyperloop setup.py...")
        setup_content = '''# -*- coding: utf-8 -*-
from setuptools import setup, find_packages

setup(
    name="WA_Hyperloop",
    version="0.0.1",
    description="Water Accounting Hyperloop",
    packages=find_packages(),
    py_modules=[
        "becgis", "hyperloop", "indicators", "get_dictionaries",
        "grace_tr_correction", "pairwise_validation", "paths",
        "find_possible_dates", "run_indicators",
    ],
    install_requires=[
        "numpy>=1.18", "pandas>=0.20", "scipy>=1.0",
        "matplotlib>=3.0", "netCDF4>=1.5", "gdal>=3.0", "rasterio>=1.0",
    ],
    python_requires=">=3.8",
)
'''
        setup_py.write_text(setup_content)

def install_packages(base_dir):
    """Install the water accounting packages."""

    # Install IHEWAcollect from PyPI
    print("  Installing IHEWAcollect from PyPI...")
    run_command(f"{sys.executable} -m pip install IHEWAcollect", check=False)

    # Install IHEWAEngine
    engine_dir = base_dir / "IHEWAEngine"
    if engine_dir.exists():
        print("  Installing IHEWAEngine...")
        run_command(
            f"{sys.executable} -m pip install -e {engine_dir}",
            check=False
        )

    # Install WA_Hyperloop
    hyperloop_dir = base_dir / "WA_Hyperloop"
    if hyperloop_dir.exists():
        print("  Installing WA_Hyperloop...")
        run_command(
            f"{sys.executable} -m pip install -e {hyperloop_dir}",
            check=False
        )

def patch_ihewacollect_init():
    """Patch IHEWAcollect __init__.py for Python 3.12+."""
    if sys.version_info < (3, 12):
        return

    try:
        import IHEWAcollect
        init_path = Path(IHEWAcollect.__file__)
        content = init_path.read_text()

        if "pkg_resources" in content:
            content = content.replace(
                "from pkg_resources import get_distribution, DistributionNotFound",
                "try:\n    from importlib.metadata import version, PackageNotFoundError"
            )
            content = content.replace(
                "__version__ = get_distribution(dist_name).version\nexcept DistributionNotFound:",
                "__version__ = version(dist_name)\nexcept PackageNotFoundError:"
            )
            content = content.replace(
                "del get_distribution, DistributionNotFound",
                ""
            )
            init_path.write_text(content)
            print("    Patched IHEWAcollect __init__.py")
    except Exception as e:
        print(f"    Note: Could not patch IHEWAcollect: {e}")

def create_directories(base_dir):
    """Create project directories."""
    dirs = ['config', 'data', 'output']
    for d in dirs:
        (base_dir / d).mkdir(exist_ok=True)

def copy_accounts_template(base_dir):
    """Copy accounts template to config directory."""
    template = base_dir / "IHEWACollect" / "src" / "IHEWAcollect" / "accounts-template.yml"
    dest = base_dir / "config" / "accounts.yml"

    if template.exists() and not dest.exists():
        shutil.copy(template, dest)
        print(f"  Copied accounts template to {dest}")

def verify_installation():
    """Verify the installation."""
    print("\nVerifying installation...")

    checks = [
        ("numpy", "import numpy; print(numpy.__version__)"),
        ("pandas", "import pandas; print(pandas.__version__)"),
        ("GDAL", "from osgeo import gdal; print(gdal.__version__)"),
        ("rasterio", "import rasterio; print(rasterio.__version__)"),
        ("netCDF4", "import netCDF4; print(netCDF4.__version__)"),
        ("IHEWAcollect", "import IHEWAcollect; print(IHEWAcollect.__version__)"),
        ("IHEWAengine", "import IHEWAengine; print(IHEWAengine.__version__)"),
        ("WA_Hyperloop", "import WA_Hyperloop; print('OK')"),
    ]

    results = []
    for name, cmd in checks:
        try:
            result = subprocess.run(
                [sys.executable, "-c", cmd],
                capture_output=True,
                text=True
            )
            if result.returncode == 0:
                version = result.stdout.strip()
                print(f"  {name}: {version}")
                results.append((name, True))
            else:
                print(f"  {name}: FAILED")
                results.append((name, False))
        except Exception as e:
            print(f"  {name}: ERROR - {e}")
            results.append((name, False))

    return all(r[1] for r in results)

def main():
    """Main setup function."""
    print_header("Water Accounting Tools - Setup")

    # Check Python version
    print_step(1, "Checking Python version")
    python_version = check_python_version()

    # Check git
    print_step(2, "Checking prerequisites")
    if not check_git():
        print("WARNING: git not found. Will skip repository cloning.")

    # Set base directory
    base_dir = Path.cwd()
    print(f"Base directory: {base_dir}")

    # Create directories
    print_step(3, "Creating directories")
    create_directories(base_dir)

    # Clone repositories
    print_step(4, "Cloning repositories")
    clone_repos(base_dir)

    # Install GDAL
    print_step(5, "Installing GDAL")
    install_gdal(python_version)

    # Install other requirements
    print_step(6, "Installing Python packages")
    install_requirements()

    # Apply patches
    print_step(7, "Applying compatibility patches")
    patch_for_python312plus(base_dir)
    patch_gdal_imports(base_dir)
    create_wa_hyperloop_setup(base_dir)

    # Install water accounting packages
    print_step(8, "Installing water accounting packages")
    install_packages(base_dir)
    patch_ihewacollect_init()

    # Copy configuration
    print_step(9, "Setting up configuration")
    copy_accounts_template(base_dir)

    # Verify installation
    print_step(10, "Verifying installation")
    success = verify_installation()

    # Summary
    print_header("Setup Complete")

    if success:
        print("""
All packages installed successfully!

Next steps:
1. Edit config/accounts.yml with your data provider credentials
2. Run: jupyter lab Water_Accounting_Interface.ipynb
3. Or test with: python test_setup.py

Data provider registration:
- NASA Earthdata: https://urs.earthdata.nasa.gov/
- Copernicus CDS: https://cds.climate.copernicus.eu/
- GLEAM: https://www.gleam.eu/
""")
    else:
        print("""
Setup completed with some issues.
Please check the error messages above and see SETUP_INSTRUCTIONS.md
for troubleshooting guidance.
""")

if __name__ == "__main__":
    main()
