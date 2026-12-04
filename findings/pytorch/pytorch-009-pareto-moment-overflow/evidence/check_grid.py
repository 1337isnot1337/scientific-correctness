from fractions import Fraction
from itertools import product
import math

import torch
from torch.distributions import Pareto


def cast_reference(exact, dtype):
    try:
        value = float(exact)
    except OverflowError:
        value = math.inf
    return torch.tensor(value, dtype=dtype).item()


for dtype in (torch.float16, torch.float32, torch.float64):
    info = torch.finfo(dtype)
    alphas = [0.5, 1, 1 + info.eps, 1.5, 2, 2 + 2 * info.eps, 3, 64, 512,
              1 / info.eps, math.sqrt(info.max), info.max]
    scales = [info.tiny * info.eps, info.tiny, 2 * info.tiny, math.sqrt(info.tiny),
              0.6, 1, 3, 64, 512, math.sqrt(info.max), info.max / 4, info.max]
    matches = {"mean": [], "variance": []}
    total = 0
    for raw_a, raw_s in product(alphas, scales):
        alpha = torch.tensor(raw_a, dtype=dtype)
        scale = torch.tensor(raw_s, dtype=dtype)
        dist = Pareto(scale, alpha)
        a, s = Fraction(alpha.item()), Fraction(scale.item())
        mean = a * s / (a - 1) if a > 1 else math.inf
        var = a * s**2 / ((a - 1)**2 * (a - 2)) if a > 2 else math.inf
        for name, exact in (("mean", mean), ("variance", var)):
            expected = cast_reference(exact, dtype)
            actual = getattr(dist, name).item()
            if math.isinf(expected):
                if actual != math.inf:
                    raise AssertionError((dtype, name, a, s, expected, actual))
                continue
            if not math.isfinite(actual):
                raise AssertionError((dtype, name, a, s, expected, actual))
            if expected >= info.tiny:
                matches[name].append(abs(actual - expected) / expected)
            elif abs(actual - expected) > info.tiny * info.eps:
                raise AssertionError((dtype, name, a, s, expected, actual))
        total += 1
    print(dtype, "pairs", total, "max relative error on normal results", {
        name: f"{max(errors):.6g}" for name, errors in matches.items()})

scale = torch.tensor(3.0, dtype=torch.float64, requires_grad=True)
alpha = torch.tensor(4.0, dtype=torch.float64, requires_grad=True)
dist = Pareto(scale, alpha)
mean_scale, mean_alpha = torch.autograd.grad(dist.mean, (scale, alpha))
var_scale, var_alpha = torch.autograd.grad(dist.variance, (scale, alpha))
expected = torch.tensor([4 / 3, -1 / 3, 4 / 3, -11 / 6], dtype=torch.float64)
actual = torch.stack((mean_scale, mean_alpha, var_scale, var_alpha))
torch.testing.assert_close(actual, expected)
print("ordinary float64 gradients", actual.tolist())
