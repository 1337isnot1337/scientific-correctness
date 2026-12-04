"""Pass paths to original and patched Lib/statistics.py, in that order."""
from importlib.util import module_from_spec, spec_from_file_location
from math import sin
from statistics import median
import sys
from timeit import timeit


def load(name, path):
    spec = spec_from_file_location(name, path)
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


base, patch = [load(name, path) for name, path in zip(('original', 'draft'), sys.argv[1:])]
epoch = 1_700_000_000_000_000_000
for label, data, h, x in [
    ('continuous, wide', [sin(i) for i in range(512)], .25, .23),
    ('continuous, narrow', [sin(i) for i in range(512)], .01, .23),
    ('integer grid', list(range(512)), 2, 270),
    ('nanosecond grid', [epoch + i for i in range(512)], 2, epoch + 270),
]:
    functions = [module.kde(data, h, 'triangular') for module in (base, patch)]
    elapsed = [[], []]
    calls = 10_000
    for k in range(8):
        for i in ((0, 1) if k % 2 == 0 else (1, 0)):
            elapsed[i].append(1e6 * timeit(lambda: functions[i](x), number=calls) / calls)
    old, new = map(median, elapsed)
    print(f'{label:20s} baseline {old:.3f} us   draft {new:.3f} us   ratio {new / old:.2f}')
