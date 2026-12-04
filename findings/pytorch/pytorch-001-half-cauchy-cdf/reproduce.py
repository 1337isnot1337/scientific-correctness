import math

import torch
from scipy.stats import halfcauchy
from torch.distributions import HalfCauchy


print(f"PyTorch {torch.__version__} ({torch.version.git_version}), CPU")
for dtype in (torch.float32, torch.float64):
    scale = torch.tensor(4.0, dtype=dtype)
    distribution = HalfCauchy(scale)
    for value in (0.0, 1e-20, 4.0):
        x = torch.tensor(value, dtype=dtype)
        actual = distribution.cdf(x).item()
        expected = (2 / math.pi) * math.atan(x.item() / scale.item())
        scipy_result = halfcauchy.cdf(x.item(), scale=scale.item())
        print(f"{dtype} x={x.item():.17g}: PyTorch={actual:.17g}, "
              f"formula={expected:.17g}, SciPy={scipy_result:.17g}")
