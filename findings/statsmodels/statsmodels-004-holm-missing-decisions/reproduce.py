from decimal import Decimal, localcontext
from math import isnan

import numpy as np
from scipy.stats import ttest_1samp
import statsmodels
from statsmodels.stats.multitest import multipletests


def reference(pvalues, alpha, method):
    """Compute step-down adjusted p-values with exact binary inputs in Decimal."""
    order = sorted(range(len(pvalues)), key=lambda i: (isnan(pvalues[i]), pvalues[i]))
    corrected = [float("nan")] * len(order)
    reject = [False] * len(order)
    with localcontext() as ctx:
        ctx.prec = 90
        threshold = Decimal.from_float(float(alpha))
        running = Decimal(0)
        for rank, i in enumerate(order):
            if isnan(pvalues[i]):
                continue
            raw = Decimal.from_float(float(pvalues[i]))
            remaining = len(order) - rank
            if method == "holm":
                adjusted = raw * remaining
            else:
                adjusted = 1 - (1 - raw)**remaining
            running = min(Decimal(1), max(running, adjusted))
            corrected[i] = float(running)
            reject[i] = running <= threshold
    return reject, corrected


def main():
    print(f"statsmodels {statsmodels.__version__}, NumPy {np.__version__}")
    differences = np.column_stack([np.arange(4., 10.), np.zeros(6), np.arange(5., 11.)])
    pvalues = ttest_1samp(differences, 0.0, axis=0).pvalue
    print("p-values from three one-sample t-tests", pvalues.tolist())
    for method in ("holm", "holm-sidak"):
        reject, adjusted, _, _ = multipletests(pvalues, method=method, alpha=0.05)
        expect_reject, expect_adjusted = reference(pvalues, 0.05, method)
        print(method)
        print("  reject", reject.tolist(), "expected", expect_reject)
        print("  adjusted", adjusted.tolist(), "expected", expect_adjusted)


if __name__ == "__main__":
    main()
