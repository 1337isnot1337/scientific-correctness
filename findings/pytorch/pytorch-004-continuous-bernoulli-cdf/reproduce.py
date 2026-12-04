import mpmath as mp
import torch
from torch.distributions import ContinuousBernoulli


def integrated_cdf(x, p):
    probability = mp.mpf(p)

    def unnormalized_density(y):
        return probability**y * (1 - probability)**(1 - y)

    mass = mp.quad(unnormalized_density, [0, x])
    normalizer = mp.quad(unnormalized_density, [0, 1])
    return mass / normalizer


mp.mp.dps = 70
print(f"PyTorch {torch.__version__} ({torch.version.git_version}), CPU")
for dtype in (torch.float32, torch.float64):
    x = torch.tensor(1e-20, dtype=dtype)
    for p in (0.25, 0.5, 0.75):
        distribution = ContinuousBernoulli(torch.tensor(p, dtype=dtype))
        reference = integrated_cdf(x.item(), p)
        print(f"{dtype} p={p}, x={x.item():.17g}: "
              f"PyTorch={distribution.cdf(x).item():.17g}, "
              f"reference={mp.nstr(reference, 18)}")
