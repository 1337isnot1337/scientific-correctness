import importlib.util
import os
from pathlib import Path
import runpy
import sys

from torch.distributions import Pareto


source = Path(os.environ.get("PARETO_AUDIT_SOURCE", "torch/distributions/pareto.py"))
name = "_pareto_audit_source"
spec = importlib.util.spec_from_file_location(name, source)
module = importlib.util.module_from_spec(spec)
sys.modules[name] = module
spec.loader.exec_module(module)
# Keep the wheel's class identity for the KL dispatch table.
Pareto.mean = module.Pareto.mean
Pareto.variance = module.Pareto.variance

if sys.argv[1] == "reproduce":
    runpy.run_path(sys.argv[2], run_name="__main__")
else:
    import pytest

    raise SystemExit(pytest.main(sys.argv[1:]))
