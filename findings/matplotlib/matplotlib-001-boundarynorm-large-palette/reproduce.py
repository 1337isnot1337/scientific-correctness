import matplotlib
import numpy as np
from matplotlib.colors import BoundaryNorm, LinearSegmentedColormap


print(f"Matplotlib {matplotlib.__version__}, NumPy {np.__version__}")
cmap = LinearSegmentedColormap.from_list("gray16", ["black", "white"], N=2**16)
cmap = cmap.with_extremes(under="red", over="blue")
values = [-0.5, 0.5, 1.5, 2.5]
for ncolors in [cmap.N, np.int64(cmap.N)]:
    for clip in [False, True]:
        expected = [0 if clip else -1, 0, 65535, 65535 if clip else 65536]
        print(f"{type(ncolors).__name__}, clip={clip}, expected {expected}")
        try:
            result = BoundaryNorm([0, 1, 2], ncolors, clip=clip)(values)
        except OverflowError as error:
            print(f"  OverflowError: {error}")
        else:
            print(f"  actual {result.tolist()} ({result.dtype})")
            print(f"  colors {cmap(result).tolist()}")
