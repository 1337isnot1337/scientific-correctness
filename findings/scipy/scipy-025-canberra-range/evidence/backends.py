"""CPU comparisons for standard-array inputs, including pairwise dispatch."""

import numpy as np
import scipy
from scipy.spatial import distance

import array_api_strict as strict
import jax
import jax.numpy as jnp
import torch

from verify import reference


def report(xp, name, a, b, weights):
    data = xp.asarray([a, b], dtype=xp.float64)
    kwargs = {} if weights is None else {"w": xp.asarray(weights, dtype=xp.float64)}
    def scalar():
        return distance.canberra(data[0, ...], data[1, ...], **kwargs)
    def full(metric):
        return distance.cdist(data[:1, ...], data[1:, ...], metric, **kwargs)
    def condensed(metric):
        return distance.pdist(data, metric, **kwargs)
    callbacks = [scalar, lambda: full("canberra"), lambda: full(distance.canberra),
                 lambda: condensed("canberra"), lambda: condensed(distance.canberra)]
    ref = float(reference(a, b, weights))
    outputs, types = [], []
    for callback in callbacks:
        try:
            with np.errstate(all="ignore"):
                value = callback()
            answer = np.asarray(value).item()
            outputs.append(f"{answer:.17g}")
            types.append(type(value).__module__)
        except (TypeError, ValueError, NotImplementedError, IndexError) as error:
            reason = str(error).split(": [<module ", 1)[0]
            outputs.append(type(error).__name__+"("+reason[:100]+")")
            types.append("-")
    print(f"{xp.__name__} {name}: reference {ref:.17g}, observed " + " | ".join(outputs))
    if name == "base":
        print("  return type modules: " + " | ".join(types))


if __name__ == "__main__":
    print("NumPy", np.__version__, "SciPy", scipy.__version__, scipy.version.git_revision,
          "JAX", jax.__version__, jax.devices()[0].platform, "x64", jax.config.x64_enabled,
          "torch", torch.__version__, "strict", strict.__version__)
    print("Order: scalar, cdist string, cdist callable, pdist string, pdist callable")
    t = 2.0**1022
    tiny = float.fromhex("0x0.0000000000001p-1022")
    for xp in (np, strict, jnp, torch):
        inputs = xp.asarray([tiny, 2*tiny], dtype=xp.float64)
        raw_sum = inputs[0] + inputs[1]
        print(f"{xp.__name__} native subnormal sum {np.asarray(raw_sum).item():.17g}, "
              f"exact {3*tiny:.17g}")
        for example in [("base", [3.], [2.], None),
                        ("scaled", [3*t], [2*t], None),
                        ("opposite", [2*t], [-2*t], None),
                        ("subnormal", [tiny], [2*tiny], None),
                        ("weighted", [3*t, 2*t, 0], [2*t, -2*t, 0], [.5, .25, 2])]:
            report(xp, *example)
