import numpy as np

print(f"NumPy {np.__version__}", flush=True)
a = np.full(3, 30000, dtype=np.float16)
b = np.full((2, 1), 40000, dtype=np.float16)
print(f"nanmean {np.nanmean(a)}, mean {np.mean(a)}, expected 30000", flush=True)
print(f"nanmedian {np.nanmedian(b, axis=0).tolist()}, "
      f"median {np.median(b, axis=0).tolist()}, expected [40000]", flush=True)

for function, samples in [
    (np.mean, a),
    (np.nanmean, a),
    (np.var, [-200, 200, -200, 200]),
    (np.nanvar, [-200, 200, -200, 200, np.nan]),
    (np.std, [-300, 300]),
    (np.nanstd, [-300, 300, np.nan]),
]:
    values = np.array(samples, dtype=np.float64)
    direct = function(values, dtype=np.float64)
    narrow = function(values, dtype=np.float64, out=np.empty((), dtype=np.float16))
    print(f"{function.__name__} float64 calculation {direct}, "
          f"with float16 output {narrow}", flush=True)
