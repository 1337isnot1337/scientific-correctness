import math

import torch
from torch.distributions import HalfNormal


print(f"PyTorch runtime {torch.__version__} ({torch.version.git_version})")
for dtype in (torch.float32, torch.float64):
    x = torch.tensor(1e-20, dtype=dtype)
    scale = torch.tensor(2.0, dtype=dtype)
    expected = math.erf(x.item() / (2 * math.sqrt(2)))
    actual = HalfNormal(scale).cdf(x).item()
    print(f"{dtype}: actual={actual} expected={expected}")
