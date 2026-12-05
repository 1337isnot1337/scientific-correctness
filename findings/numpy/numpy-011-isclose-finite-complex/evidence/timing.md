# Comparison timing

After the correctness checks, run this from the verification directory described in [the build commands](commands.md). Each number is the minimum of three repeat timings in microseconds per call. This was a shared host with variable load.

```bash
for runtime in baseline patched patched baseline; do
  PYTHONPATH="$PWD/$runtime" python - "$runtime" <<'PY'
import sys
import timeit

import numpy as np

for size, number in [(4, 10_000), (1_000, 4_000), (100_000, 200)]:
    for dtype in (np.float64, np.complex128):
        reference = np.linspace(1, 2, size).astype(dtype)
        actual = reference * 1.000001
        elapsed = timeit.repeat(
            lambda: np.isclose(reference, actual), number=number, repeat=3,
        )
        print(sys.argv[1], dtype.__name__, size, round(min(elapsed) / number * 1e6, 2))
PY
done
```

| Elements | Type | Baseline runs | Patched runs |
| ---: | --- | ---: | ---: |
| 4 | float64 | 11.17, 9.28 | 9.22, 8.17 |
| 4 | complex128 | 9.82, 11.24 | 12.41, 11.32 |
| 1,000 | float64 | 11.95, 12.14 | 12.54, 10.99 |
| 1,000 | complex128 | 17.82, 17.94 | 21.09, 20.06 |
| 100,000 | float64 | 735.99, 736.67 | 884.74, 772.39 |
| 100,000 | complex128 | 1,415.60, 1,463.67 | 1,392.20, 1,836.38 |
