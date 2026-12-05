from statistics import median
from timeit import repeat

import numpy as np
import pandas as pd
from pandas.core import nanops

print(pd.__version__, "Bottleneck installed:", nanops._BOTTLENECK_INSTALLED)
rng = np.random.default_rng(178)
for use_bottleneck in (False, True):
    with pd.option_context("compute.use_bottleneck", use_bottleneck):
        for size in (1_000, 1_000_000):
            values = rng.integers(-1_000_000, 1_000_000, size=size)
            for offset in (0, 2**62):
                data = pd.Series(values + offset)
                runs = 50 if size == 1_000 else 5
                timings = repeat(lambda: data.var(ddof=0), number=runs, repeat=7)
                seconds = median(timings) / runs
                print(use_bottleneck, size, offset, f"{seconds * 1e6:.1f} us", data.var(ddof=0))
