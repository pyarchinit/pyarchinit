"""Optional Rust acceleration helpers.
Falls back to pure Python if Rust module not available.

The Rust module (pyarchinit_core) is pre-compiled for:
  - Linux x86_64:       pyarchinit_core.abi3.so
  - macOS Intel:        pyarchinit_core.abi3.so
  - macOS Apple Silicon: pyarchinit_core.abi3.so
  - Windows x86_64:     pyarchinit_core.pyd

The module is loaded automatically from the plugin directory.
If not found, all functions fall back to pure Python transparently.
"""

import ast
import os
import sys
import platform

def _load_rust_module():
    """The shared loader of modules/_rust_bridge.py (15 Dec 2026: this file
    had its own copy, which nothing imported)."""
    try:
        from .._rust_bridge import load_core
    except Exception:                               # noqa: BLE001
        from modules._rust_bridge import load_core
    return load_core()


_rust = _load_rust_module()
HAS_RUST = _rust is not None


def parse_rapporti(rapporti_str):
    """Parse rapporti field - uses Rust if available, else ast.literal_eval."""
    if not rapporti_str or rapporti_str in ('[]', '[[]]', ''):
        return []
    if HAS_RUST:
        try:
            return _rust.parse_rapporti_fast(rapporti_str)
        except Exception:
            pass
    # Fallback to Python
    try:
        return ast.literal_eval(rapporti_str)
    except Exception:
        return []


def compute_style_categories(d_stratigrafica_list):
    """Compute style categories - uses Rust if available."""
    if HAS_RUST:
        try:
            return _rust.compute_style_categories(d_stratigrafica_list)
        except Exception:
            pass
    # Fallback: Python implementation
    result = {}
    for cat in set(d_stratigrafica_list):
        if cat:
            h = hash(str(cat))
            result[cat] = (abs(h) % 200 + 40, abs(h >> 8) % 200 + 40, abs(h >> 16) % 200 + 40)
    return result


def is_rust_available():
    """Check if the Rust acceleration module is available."""
    return HAS_RUST
