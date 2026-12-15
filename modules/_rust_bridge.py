"""
Bridge module for optional Rust acceleration.

Usage:
    from modules._rust_bridge import rust_bridge

    if rust_bridge.is_available():
        result = rust_bridge.topological_sort_with_levels(edges, reverse_order=True)
    else:
        # fallback to Python implementation

Geostat usage:
    if rust_bridge.is_available():
        distances, semivariances = rust_bridge.calculate_variogram(
            points_x, points_y, values, n_lags=20, max_lag=500.0
        )
"""


import importlib.util
import os
import platform
import sys

#: Where the plugin ships the pre-built binaries (one per platform, built by
#: .github/workflows/build-rust.yml).
BINARIES_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                            '_rust_binaries')

#: Functions every binary must have: a binary built from older sources
#: (or a stale pip install) is not used, the Python code runs instead.
REQUIRED = {
    'graph': ('topological_sort_with_levels', 'detect_and_remove_cycles', 'transitive_reduction'),
    'geostat': ('calculate_variogram', 'ordinary_kriging', 'idw_interpolation',
                'maximin_design', 'cross_validate_kriging'),
    'matrix': ('harris_matrix_layout',),
}

#: Why the module is not in use, for the log and the settings tab.
last_error = None
#: Where it was loaded from ('pip' or a path in _rust_binaries).
loaded_from = None


def platform_tag(system=None, machine=None):
    """``'macos-x86_64'``, ``'macos-arm64'``, ``'linux-x86_64'``,
    ``'linux-aarch64'``, ``'windows-x86_64'``, ``'windows-arm64'`` …

    The machine is the one the Python interpreter runs on: QGIS for Intel on
    an Apple Silicon Mac runs under Rosetta and reports x86_64, and needs the
    x86_64 binary (15 Dec 2026: the plugin shipped only arm64 for macOS, so
    Rust never loaded there)."""
    system = (system or platform.system()).lower()
    machine = (machine or platform.machine()).lower()
    os_name = {'darwin': 'macos', 'windows': 'windows', 'linux': 'linux'}.get(system, system)
    if machine in ('x86_64', 'amd64', 'x64'):
        arch = 'x86_64'
    elif machine in ('arm64', 'aarch64', 'armv8', 'armv8l'):
        arch = 'arm64' if os_name in ('macos', 'windows') else 'aarch64'
    else:
        arch = machine
    return '%s-%s' % (os_name, arch)


def bundled_binary(tag=None):
    """Path of the shipped binary for this platform, or None."""
    tag = tag or platform_tag()
    ext = '.pyd' if tag.startswith('windows') else '.so'
    path = os.path.join(BINARIES_DIR, 'pyarchinit_core.%s%s' % (tag, ext))
    return path if os.path.isfile(path) else None


def _missing(module):
    missing = []
    for sub, names in REQUIRED.items():
        part = getattr(module, sub, None)
        missing += ['%s.%s' % (sub, n) for n in names if not hasattr(part, n)]
    return missing


def _enabled():
    """The user's switch in Settings > Rust Acceleration (read only)."""
    if os.environ.get('PYARCHINIT_NO_RUST'):
        return False
    try:
        from qgis.core import QgsSettings
        return bool(QgsSettings().value('pyArchInit/rust_acceleration_enabled', True, type=bool))
    except Exception:                               # noqa: BLE001 — outside QGIS
        return True


def _load_file(path):
    spec = importlib.util.spec_from_file_location('pyarchinit_core', path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def load_core():
    """The ``pyarchinit_core`` module, or None (then the Python code runs).

    Order: the one already loaded; the binary shipped for this platform in
    ``_rust_binaries`` (it matches this plugin's code); a pip-installed one
    (the old Settings > Rust Acceleration installer, February 2026 wheels).
    A module lacking any of :data:`REQUIRED` is refused. The loaded module is
    registered in ``sys.modules`` so that a plain ``import pyarchinit_core``
    elsewhere gets the same one. The user's on/off switch is read by
    :meth:`_RustBridge.is_available`, not here."""
    global last_error, loaded_from
    module = sys.modules.get('pyarchinit_core')
    if module is not None and not _missing(module):
        last_error = None
        loaded_from = loaded_from or getattr(module, '__file__', None) or 'pip'
        return module
    errors = []
    path = bundled_binary()
    if path is None:
        errors.append('no binary for %s' % platform_tag())
    else:
        try:
            module = _load_file(path)
        except Exception as e:                      # noqa: BLE001 — wrong arch, old glibc…
            errors.append('%s: %s' % (os.path.basename(path), e))
            module = None
        if module is not None and _missing(module):
            errors.append('%s lacks %s' % (os.path.basename(path), ', '.join(_missing(module))))
            module = None
        if module is not None:
            sys.modules['pyarchinit_core'] = module
            last_error, loaded_from = None, path
            return module
    sys.modules.pop('pyarchinit_core', None)
    try:
        import pyarchinit_core as module                # pip
    except ImportError:
        module = None
    if module is not None and not _missing(module):
        last_error, loaded_from = None, 'pip'
        return module
    if module is not None:
        errors.append('pip module lacks %s' % ', '.join(_missing(module)))
        sys.modules.pop('pyarchinit_core', None)
    last_error, loaded_from = '; '.join(errors), None
    return None


class _RustBridge:
    """Lazy-loading bridge to pyarchinit_core Rust module."""

    def __init__(self):
        self._module = None
        self._checked = False
        self._available = False

    def _load(self):
        if self._checked:
            return
        self._checked = True
        self._module = load_core()
        self._available = self._module is not None

    def reset(self):
        """Forget the last answer (after the user switches Rust on or off)."""
        self._checked = False
        self._module = None
        self._available = False

    def is_available(self):
        """True when the module loaded and the user has not switched it off
        (the switch is read at every call, so it takes effect at once)."""
        self._load()
        return self._available and _enabled()

    @property
    def version(self):
        self._load()
        if self._available:
            return getattr(self._module, '__version__', 'unknown')
        return None

    # ---------------------------------------------------------------
    # Graph functions
    # ---------------------------------------------------------------
    def topological_sort_with_levels(self, edges, reverse_order=True):
        self._load()
        if not self._available:
            raise RuntimeError("Rust module not available")
        return self._module.graph.topological_sort_with_levels(edges, reverse_order)

    def detect_and_remove_cycles(self, edges):
        self._load()
        if not self._available:
            raise RuntimeError("Rust module not available")
        return self._module.graph.detect_and_remove_cycles(edges)

    def transitive_reduction(self, edges):
        self._load()
        if not self._available:
            raise RuntimeError("Rust module not available")
        return self._module.graph.transitive_reduction(edges)

    # ---------------------------------------------------------------
    # Geostatistics functions
    # ---------------------------------------------------------------
    def calculate_variogram(self, points_x, points_y, values,
                            n_lags=20, max_lag=None):
        """Compute empirical variogram.

        Returns (lag_centers, semivariances) as two lists of equal length.
        """
        self._load()
        if not self._available:
            raise RuntimeError("Rust module not available")
        return self._module.geostat.calculate_variogram(
            list(points_x), list(points_y), list(values),
            n_lags, max_lag
        )

    def ordinary_kriging(self, points_x, points_y, values,
                         grid_x, grid_y,
                         variogram_model='spherical',
                         nugget=0.0, sill=1.0, range_param=100.0,
                         max_nearby=20):
        """Ordinary kriging on a regular grid.

        Returns (predictions_flat, variances_flat, ny, nx).
        """
        self._load()
        if not self._available:
            raise RuntimeError("Rust module not available")
        return self._module.geostat.ordinary_kriging(
            list(points_x), list(points_y), list(values),
            list(grid_x), list(grid_y),
            variogram_model,
            float(nugget), float(sill), float(range_param),
            int(max_nearby)
        )

    def idw_interpolation(self, points_x, points_y, values,
                          grid_x, grid_y,
                          power=2.0, search_radius=None):
        """Inverse Distance Weighting on a regular grid.

        Returns (predictions_flat, ny, nx).
        """
        self._load()
        if not self._available:
            raise RuntimeError("Rust module not available")
        return self._module.geostat.idw_interpolation(
            list(points_x), list(points_y), list(values),
            list(grid_x), list(grid_y),
            float(power), search_radius
        )

    def maximin_design(self, existing_x, existing_y,
                       n_new, n_candidates=1000):
        """Maximin sampling design.

        Returns (new_x, new_y).
        """
        self._load()
        if not self._available:
            raise RuntimeError("Rust module not available")
        return self._module.geostat.maximin_design(
            list(existing_x), list(existing_y),
            int(n_new), int(n_candidates)
        )

    def cross_validate_kriging(self, points_x, points_y, values,
                               variogram_model='spherical',
                               nugget=0.0, sill=1.0, range_param=100.0,
                               max_cv_points=50, max_nearby=30):
        """Leave-one-out cross-validation for kriging.

        Returns (rmse, mae).
        """
        self._load()
        if not self._available:
            raise RuntimeError("Rust module not available")
        return self._module.geostat.cross_validate_kriging(
            list(points_x), list(points_y), list(values),
            variogram_model,
            float(nugget), float(sill), float(range_param),
            int(max_cv_points), int(max_nearby)
        )

    # ---------------------------------------------------------------
    # Matrix layout functions
    # ---------------------------------------------------------------
    def harris_matrix_layout(self, edges, node_labels,
                             phase_groups=None,
                             layer_spacing=80.0,
                             node_spacing=60.0,
                             crossing_iterations=6):
        """Sugiyama-style layered layout for Harris Matrix visualization.

        Args:
            edges: list of (from_id, to_id) directed edges
            node_labels: list of all node identifiers
            phase_groups: optional list of (phase_name, [node_ids...]) for clustering
            layer_spacing: vertical distance between layers in px (default 80)
            node_spacing: horizontal distance between nodes in px (default 60)
            crossing_iterations: number of barycenter sweeps (default 6)

        Returns:
            dict with:
                'node_positions': list of (node_id, x, y)
                'edge_paths': list of (from_id, to_id, [(x, y), ...])
        """
        self._load()
        if not self._available:
            raise RuntimeError("Rust module not available")
        return self._module.matrix.harris_matrix_layout(
            edges, node_labels,
            phase_groups,
            float(layer_spacing),
            float(node_spacing),
            int(crossing_iterations)
        )


# Singleton instance
rust_bridge = _RustBridge()
