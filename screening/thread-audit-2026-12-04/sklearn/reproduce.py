import numpy as np
import sklearn
from scipy.stats import f_oneway
from sklearn.feature_selection import f_classif
from sklearn.metrics import d2_pinball_score

print(f"scikit-learn {sklearn.__version__}")
x = np.arange(6.0) + 10**10
y = [0, 0, 0, 1, 1, 1]
f, p = f_classif(x[:, None], y)
f_ref, p_ref = f_oneway(x[:3], x[3:])
print(f"ANOVA F: expected {f_ref:.16g}; actual {f[0]:.16g}")
print(f"ANOVA p: expected {p_ref:.16g}; actual {p[0]:.16g}")
for scale in (1.0, 2.0**-60):
    result = d2_pinball_score([0.0, 2.0], [0.0, 0.0],
                              sample_weight=[2 * scale, scale])
    print(f"D2 pinball with scale {scale:.16g}: expected 0; actual {result:.16g}")
