from fractions import Fraction

import torch
from torch.distributions import Pareto


print(f"PyTorch {torch.__version__} ({torch.version.git_version}); CPU")
for dtype, scale, alpha in (
    (torch.float16, 1024, 64),
    (torch.float16, 512, 512),
    (torch.float32, 1e20, 1e20),
    (torch.float64, 1e200, 1e200),
    (torch.float64, 3, 3),
):
    scale, alpha = (torch.tensor(x, dtype=dtype) for x in (scale, alpha))
    dist = Pareto(scale, alpha)
    s, a = (Fraction(x.item()) for x in (scale, alpha))
    mean = a * s / (a - 1)
    variance = a * s**2 / (a - 2) - mean**2
    print(f"{dtype}, scale={scale.item():.9g}, alpha={alpha.item():.9g}")
    print(f"  mean     {dist.mean.item():.16g}  reference {float(mean):.16g}")
    print(f"  variance {dist.variance.item():.16g}  reference {float(variance):.16g}")
