import torch


print(f"PyTorch {torch.__version__} ({torch.version.git_version})")
for dtype in (torch.float32, torch.float64):
    limit = torch.finfo(dtype).max
    data = torch.tensor([-limit, limit], dtype=dtype)
    probabilities = torch.tensor([0.0, 0.25, 0.5, 0.75, 1.0], dtype=dtype)
    expected = [-limit, -limit / 2, 0.0, limit / 2, limit]
    print(f"{dtype} linear: {torch.quantile(data, probabilities).tolist()}")
    print(f"{dtype} expected: {expected}")
    print(f"{dtype} midpoint median: {torch.quantile(data, 0.5, interpolation='midpoint').item()}")
