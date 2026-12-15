"""Load a built pyarchinit_core binary and call every function the plugin uses.

    python smoke_test.py path/to/pyarchinit_core.<platform>.so|.pyd

Run by .github/workflows/build-rust.yml on each platform after the build
(Linux x86_64/aarch64, Windows, macOS arm64) and by hand for the others, so a
binary that does not load or answers wrong never reaches _rust_binaries.
Only the standard library: no numpy needed. Exit code 0 = all good.
"""
import importlib.util
import math
import platform
import sys


def load(path):
    spec = importlib.util.spec_from_file_location('pyarchinit_core', path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def check(m):
    g, geo, mx = m.graph, m.geostat, m.matrix

    # graph: 1 above 2 above 3, plus a shortcut 1 -> 3 and a cycle 4 <-> 5
    assert g.topological_sort_with_levels([('1', '2'), ('2', '3')], True) == [['3'], ['2'], ['1']]
    assert sorted(g.transitive_reduction([('1', '2'), ('2', '3'), ('1', '3')])) == [('1', '2'), ('2', '3')]
    clean, cycles = g.detect_and_remove_cycles([('4', '5'), ('5', '4'), ('1', '2')])
    assert cycles and ('1', '2') in clean and len(clean) == 2

    # geostat on a 3 x 3 grid of points, value = x + y
    xs = [0.0, 50.0, 100.0] * 3
    ys = [0.0] * 3 + [50.0] * 3 + [100.0] * 3
    vs = [x + y for x, y in zip(xs, ys)]
    flat, ny, nx = geo.idw_interpolation(xs, ys, vs, [0.0, 50.0, 100.0], [0.0, 100.0], power=2.0)
    assert (ny, nx) == (2, 3) and len(flat) == 6
    assert abs(flat[0] - 0.0) < 1e-6 and abs(flat[-1] - 200.0) < 1e-6      # on a data point
    lags, gammas = geo.calculate_variogram(xs, ys, vs, n_lags=5, max_lag=150.0)
    assert len(lags) == len(gammas) and all(g_ >= 0 for g_ in gammas)
    pred, var, kny, knx = geo.ordinary_kriging(xs, ys, vs, [25.0, 75.0], [25.0], sill=5000.0, range_param=200.0)
    assert (kny, knx) == (1, 2) and all(math.isfinite(p) for p in pred)
    new = geo.maximin_design([0.0, 100.0], [0.0, 100.0], 3, n_candidates=200)
    assert len(new[0]) == 3 if isinstance(new, tuple) else len(new) == 3
    rmse, mae = geo.cross_validate_kriging(xs, ys, vs, sill=5000.0, range_param=200.0)
    assert math.isfinite(rmse) and math.isfinite(mae)

    # matrix layout: three nodes in a column
    layout = mx.harris_matrix_layout([('1', '2'), ('2', '3')], ['1', '2', '3'])
    positions = layout['node_positions']
    assert len(positions) == 3
    return m


def main(argv):
    if len(argv) != 2:
        print(__doc__)
        return 2
    m = check(load(argv[1]))
    print('pyarchinit_core %s OK on %s %s, Python %s' % (
        getattr(m, '__version__', '?'), platform.system(), platform.machine(), platform.python_version()))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
