from decimal import Decimal, localcontext

import torch
from torch.distributions import LogNormal


print(f"PyTorch runtime {torch.__version__} ({torch.version.git_version})")
for dtype, loc, scale in (
    (torch.float32, -124.0, 12.0),
    (torch.float32, 60.0, 1e-24),
    (torch.float64, -1000.0, 32.0),
    (torch.float64, 400.0, 1e-180),
):
    loc = torch.tensor(loc, dtype=dtype)
    scale = torch.tensor(scale, dtype=dtype)
    with localcontext() as context:
        context.prec = 450
        mu = Decimal.from_float(loc.item())
        sigma = Decimal.from_float(scale.item())
        squared = sigma * sigma
        expected = (2 * mu + squared).exp() * (squared.exp() - 1)
    actual = LogNormal(loc, scale).variance.item()
    print(f"{dtype}, loc={loc.item():g}, scale={scale.item():g}: {actual=}, expected={expected:.12g}")
