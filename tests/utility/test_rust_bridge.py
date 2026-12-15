"""Rust acceleration: the loader finds the binary shipped for the platform
QGIS runs on, and every Rust path the plugin uses answers like the Python
code it replaces (15 Dec 2026, 5.26.2-alpha).

Until then the plugin shipped binaries but nothing loaded them (only a pip
install worked), there was none for QGIS on Intel Macs (Rosetta on Apple
Silicon), the Linux one needed glibc 2.34, and the Rust transitive reduction
was O(V^3): 3 s for 2000 units against 0.1 s of Graphviz `tred`.
"""
from __future__ import annotations

import os
import random
import sys
import types

import pytest

from modules import _rust_bridge as rb

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

SHIPPED = ('linux-x86_64', 'linux-aarch64', 'windows-x86_64', 'macos-x86_64', 'macos-arm64')


@pytest.mark.parametrize('system, machine, tag', [
    ('Darwin', 'x86_64', 'macos-x86_64'),        # QGIS for Intel, also under Rosetta
    ('Darwin', 'arm64', 'macos-arm64'),
    ('Linux', 'x86_64', 'linux-x86_64'),
    ('Linux', 'aarch64', 'linux-aarch64'),
    ('Windows', 'AMD64', 'windows-x86_64'),
    ('Windows', 'ARM64', 'windows-arm64'),
])
def test_platform_tag(system, machine, tag):
    assert rb.platform_tag(system, machine) == tag


@pytest.mark.parametrize('tag', SHIPPED)
def test_a_binary_is_shipped_for_every_platform(tag):
    path = rb.bundled_binary(tag)
    assert path, 'missing _rust_binaries/pyarchinit_core.%s' % tag
    head = open(path, 'rb').read(4)
    if tag.startswith('windows'):
        assert head[:2] == b'MZ'
    elif tag.startswith('linux'):
        assert head == b'\x7fELF'
    else:
        assert head in (b'\xcf\xfa\xed\xfe', b'\xca\xfe\xba\xbe')     # Mach-O 64 / universal


def test_linux_binaries_run_on_old_distributions():
    """manylinux2014: nothing newer than glibc 2.17 (Ubuntu 20.04 has 2.31,
    RHEL 8 2.28; the binary of March 2026 needed 2.34)."""
    import re
    for tag in ('linux-x86_64', 'linux-aarch64'):
        data = open(rb.bundled_binary(tag), 'rb').read()
        versions = {tuple(int(x) for x in v.split(b'.'))
                    for v in re.findall(rb'GLIBC_(\d+\.\d+(?:\.\d+)?)', data)}
        assert versions and max(versions) <= (2, 17), (tag, max(versions))


def test_unknown_platform_has_no_binary():
    assert rb.bundled_binary('plan9-mips') is None


@pytest.fixture
def core():
    module = rb.load_core()
    if module is None:
        pytest.skip('no Rust binary for %s: %s' % (rb.platform_tag(), rb.last_error))
    return module


def test_loads_the_shipped_binary_on_this_machine(core):
    assert sys.modules['pyarchinit_core'] is core
    for sub, names in rb.REQUIRED.items():
        for name in names:
            assert hasattr(getattr(core, sub), name)


def test_switch_off_is_read_at_every_call(core, monkeypatch):
    bridge = rb._RustBridge()
    assert bridge.is_available()
    monkeypatch.setenv('PYARCHINIT_NO_RUST', '1')
    assert not bridge.is_available()
    monkeypatch.delenv('PYARCHINIT_NO_RUST')
    assert bridge.is_available()


def test_a_stale_module_is_not_used(monkeypatch):
    """A pip install of the February wheels, or any module without the
    functions the plugin calls, gives way to the shipped binary."""
    stale = types.ModuleType('pyarchinit_core')
    stale.graph = types.SimpleNamespace(transitive_reduction=lambda e: e)
    monkeypatch.setitem(sys.modules, 'pyarchinit_core', stale)
    monkeypatch.setattr(rb, 'bundled_binary', lambda tag=None: None)
    module = rb.load_core()
    assert module is not stale and sys.modules.get('pyarchinit_core') is not stale
    if module is None:                             # no pip install either
        assert 'no binary for' in rb.last_error


def _closure(n, edges):
    succ = {i: set() for i in range(n)}
    for a, b in edges:
        succ[a].add(b)
    reach = {}

    def r(v):
        if v not in reach:
            reach[v] = set()
            for c in succ[v]:
                reach[v] |= {c} | r(c)
        return reach[v]
    for v in range(n):
        r(v)
    return reach


def _reduction_by_definition(n, edges):
    """Edge a->b stays unless b is reachable from another child of a."""
    reach = _closure(n, edges)
    succ = {i: {b for a, b in edges if a == i} for i in range(n)}
    return {(a, b) for a, b in edges
            if not any(b in reach[c] for c in succ[a] if c != b)}


@pytest.mark.parametrize('seed', range(20))
def test_transitive_reduction_is_exact(core, seed):
    rnd = random.Random(seed)
    n = rnd.randint(2, 60)
    edges = [(a, b) for a in range(n) for b in range(a + 1, n) if rnd.random() < 0.15]
    edges += rnd.sample(edges, min(3, len(edges)))            # duplicates
    rnd.shuffle(edges)
    expected = _reduction_by_definition(n, edges)
    got = core.graph.transitive_reduction([(str(a), str(b)) for a, b in edges])
    assert {(int(a), int(b)) for a, b in got} == expected
    # same closure: nothing reachable is lost
    assert _closure(n, [(int(a), int(b)) for a, b in got]) == _closure(n, edges)


def test_transitive_reduction_is_fast_on_a_big_matrix(core):
    import time
    n, width = 10000, 30
    rnd = random.Random(1)
    edges = []
    for u in range(n - width):
        layer_below = range((u // width + 1) * width, min((u // width + 2) * width, n))
        for t in rnd.sample(list(layer_below), min(3, len(layer_below))):
            edges.append((str(u), str(t)))
        if u + 3 * width < n:
            edges.append((str(u), str(u + 3 * width)))           # redundant long link
    t = time.perf_counter()
    core.graph.transitive_reduction(edges)
    assert time.perf_counter() - t < 5            # Warshall: hours


def test_transitive_reduction_refuses_a_cycle(core):
    """…so that the matrix export falls back to Graphviz `tred`."""
    with pytest.raises(ValueError):
        core.graph.transitive_reduction([('1', '2'), ('2', '3'), ('3', '1')])


def test_idw_matches_the_python_loop(core):
    np = pytest.importorskip('numpy')
    from modules.analysis import ut_heatmap_generator as hg
    rnd = np.random.default_rng(3)
    pts = rnd.uniform(0, 100, (40, 2))
    pts[0] = (5.0, 5.0)                            # a point on a cell centre
    vals = rnd.uniform(0, 10, 40)
    gen = hg.UTHeatmapGenerator.__new__(hg.UTHeatmapGenerator)
    gen.log_message = lambda *a, **k: None
    out = {}
    for rust in (False, True):
        hg._RUST_AVAILABLE = rust
        for radius in (None, 15.0):
            grid, _ = gen._generate_idw(pts, vals, 10.0, 2.0, radius, (0.0, 0.0, 100.0, 100.0))
            out[rust, radius] = grid
    hg._RUST_AVAILABLE = True
    for radius in (None, 15.0):
        assert np.allclose(out[False, radius], out[True, radius], rtol=1e-9, equal_nan=True)


def test_stratigraphic_order_stays_in_python():
    """Rust was slower there (30000 units: 0.10 s against 0.04 s) and could
    drop a different edge of a cycle."""
    src = open(os.path.join(ROOT, 'modules', 'gis', 'pyarchinit_pyqgis.py'), encoding='utf-8').read()
    assert 'rust_bridge.detect_and_remove_cycles' not in src
    assert 'rust_bridge.topological_sort_with_levels' not in src
    assert 'import pyarchinit_core' not in src


def test_settings_status_uses_the_loader(core):
    sys.path.insert(0, os.path.join(ROOT, 'scripts'))
    try:
        from scripts import rust_installer
    finally:
        sys.path.pop(0)
    available, version = rust_installer.check_rust_available()
    assert available and version == core.__version__


def test_smoke_script_passes_on_the_shipped_binary(core):
    import subprocess
    path = rb.bundled_binary()
    res = subprocess.run([sys.executable, '-I', os.path.join(ROOT, '_rust_core', 'smoke_test.py'), path],
                         capture_output=True, text=True, timeout=120)
    assert res.returncode == 0, res.stderr[-800:]
    assert ' OK on ' in res.stdout
