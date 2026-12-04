import math

import torch
from torch.distributions import RelaxedBernoulli


print(f"PyTorch runtime {torch.__version__} ({torch.version.git_version})")
for dtype in (torch.float32, torch.float64):
    one = torch.tensor(1.0, dtype=dtype)
    value = torch.tensor(0.5, dtype=dtype)
    logits = torch.tensor(1000.0, dtype=dtype)
    log_prob = RelaxedBernoulli(one, logits=logits).log_prob(value)
    expected_log_prob = math.log(4) - 1000 - 2 * math.log1p(math.exp(-1000))

    # The logit of a sample is (logit(U) + logits) / temperature.
    temperature = torch.tensor(20.0, dtype=dtype)
    torch.manual_seed(100)
    shifted = RelaxedBernoulli(temperature, logits=one * 100).rsample().logit()
    torch.manual_seed(100)
    unshifted = RelaxedBernoulli(temperature, logits=one * 0).rsample().logit()
    print(f"{dtype}: log_prob={log_prob.item()}, expected={expected_log_prob}")
    print(f"{dtype}: sample logit shift={(shifted - unshifted).item()}, expected=5.0")
