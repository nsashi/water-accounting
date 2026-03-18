# -*- coding: utf-8 -*-
"""
IHEengine: IHE Water Accounting Engine Tools
"""

try:
    from importlib.metadata import version, PackageNotFoundError
    __version__ = version('IHEWAengine')
except (ImportError, PackageNotFoundError):
    __version__ = 'unknown'

try:
    from .engine import Engine
except ImportError:
    from IHEWAengine.engine import Engine
__all__ = ['Engine']

# TODO, 20190931, QPan,
