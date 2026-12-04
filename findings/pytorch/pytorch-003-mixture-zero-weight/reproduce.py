import torch
from scipy.stats import t
from torch.distributions import Categorical, MixtureSameFamily, StudentT


print(f"PyTorch {torch.__version__} ({torch.version.git_version}), CPU")
df = torch.tensor([[0.5, 8.0], [1.5, 8.0]], dtype=torch.float64)
loc = torch.tensor([[0.0, 3.0], [0.0, 3.0]], dtype=df.dtype, requires_grad=True)
mixture = MixtureSameFamily(Categorical(df.new_tensor([0.0, 1.0])), StudentT(df, loc))
mean, variance = mixture.mean, mixture.variance
variance_gradient = torch.autograd.grad(variance.sum(), loc)[0]
reference = t.stats(8, loc=3, moments="mv")
print(f"Component means: {mixture.component_distribution.mean.tolist()}")
print(f"Component variances: {mixture.component_distribution.variance.tolist()}")
print(f"Mixture means: {mean.tolist()}")
print(f"Mixture variances: {variance.tolist()}")
print(f"Variance gradients with respect to location: {variance_gradient.tolist()}")
print(f"Selected distribution mean and variance (SciPy): {tuple(map(float, reference))}")
print(f"Selected distribution variance (analytic): {8 / (8 - 2)}")
