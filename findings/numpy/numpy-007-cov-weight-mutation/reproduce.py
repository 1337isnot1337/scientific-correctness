import numpy as np

print(f"NumPy {np.__version__}, revision {np.version.git_revision}")
x = [0.0, 1.0, 3.0]
expected = 22 / 13
for shared in (False, True):
    f = np.array([2.0, 1.0, 1.0])
    a = f if shared else f.copy()
    print(f"shared={shared}, expected={expected:.16g}")
    for trial in (1, 2):
        actual = np.cov(x, fweights=f, aweights=a)
        print(f"  call {trial}: actual={actual:.16g}, f={f.tolist()}, a={a.tolist()}")
