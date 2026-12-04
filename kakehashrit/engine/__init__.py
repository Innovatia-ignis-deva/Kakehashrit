"""Kakehashira engine: convert between Python, C++ and JavaScript, and auto-fix syntax slips."""
from .api import convert, detect_language, LANGUAGES  # noqa: F401
from .fixer import autofix  # noqa: F401

__version__ = "1.0.0"
__author__ = "Devashrit Panda"
