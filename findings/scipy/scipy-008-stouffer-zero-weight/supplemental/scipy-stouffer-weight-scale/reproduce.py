import math
from statistics import NormalDist

import scipy
from scipy.stats import combine_pvalues


def stouffer_reference(probabilities, weights):
    """Use ordinary-scale weights and the standard library's normal distribution."""
    normal = NormalDist()
    terms = [
        -float(w) * normal.inv_cdf(float(p))
        for p, w in zip(probabilities, weights, strict=True)
        if w != 0
    ]
    z = math.fsum(terms) / math.hypot(*weights)
    return z, math.erfc(z / math.sqrt(2)) / 2


def show(label, probabilities, weights):
    result = combine_pvalues(probabilities, method="stouffer", weights=weights)
    print(f"{label}  Z {result.statistic:.17g}, p {result.pvalue:.17g}")


def main():
    print(f"SciPy {scipy.__version__}")
    probabilities = [0.01, 0.05]
    weights = [1.0, 2.0]
    z, p = stouffer_reference(probabilities, weights)
    print(f"Analytic formula with ordinary-scale weights  Z {z:.17g}, p {p:.17g}")
    for exponent in (0, 600, -600, 1020, -1074):
        scaled = [math.ldexp(w, exponent) for w in weights]
        show(f"Weights multiplied by 2**{exponent}", probabilities, scaled)

    probabilities = [0.0, 0.05, 1.0]
    weights = [0.0, 1.0, 0.0]
    z, p = stouffer_reference(probabilities, weights)
    print(f"Reference from the single nonzero-weight study  Z {z:.17g}, p {p:.17g}")
    show("Zero-weight boundaries", probabilities, weights)


if __name__ == "__main__":
    main()
