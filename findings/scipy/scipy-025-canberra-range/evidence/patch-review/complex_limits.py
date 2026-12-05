"""Two independent probes outside the real-valued scope of case 94."""

from decimal import Decimal, localcontext
import numpy as np
from scipy.spatial.distance import canberra

s = np.nextafter(0.0, 1.0)
h = np.finfo(float).max
with np.errstate(all="ignore"):
    print(
        "minsub collinear opposite:",
        canberra([complex(s, s)], [complex(-s, -s)]),
        "exact:",
        1,
    )
    observed = canberra([complex(h, 0)], [complex(h, 1)], w=[h])
    with localcontext() as ctx:
        ctx.prec = 800
        maximum = Decimal.from_float(float(h))
        answer = maximum / (maximum + (maximum**2 + 1).sqrt())
        print(
            "large orthogonal difference, max weight:",
            observed,
            "correct binary64:",
            float(answer),
        )
