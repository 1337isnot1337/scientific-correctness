import mpmath as mp
import torch
from torch.distributions import Weibull


mp.mp.dps = 90
print(f"PyTorch {torch.__version__} ({torch.version.git_version}), CPU")
for dtype, shape in [(torch.float32, 1e5), (torch.float64, 1e8), (torch.float64, 1e16)]:
    k = torch.tensor(shape, dtype=dtype)
    distribution = Weibull(torch.ones_like(k), k)
    t = 1 / mp.mpf(k.item())
    reference = mp.gamma(1 + 2*t) - mp.gamma(1 + t)**2
    print(f"{dtype}, k={k.item():g}, variance={distribution.variance.item():.17g}, "
          f"reference={mp.nstr(reference, 20)}")
