import numpy as np

print("NumPy", np.__version__, np.version.git_revision)
data = np.ma.array([0, 1, 1], mask=[False, True, False])
edges = [-0.5, 0.5, 1.5]
print("masked input", np.histogram(data, bins=edges)[0].tolist())
print("unmasked observations", np.histogram(data.compressed(), bins=edges)[0].tolist())

weights = [2.0**54, 1.0]
uniform, edges = np.histogram([0, 1], range=(0, 2), bins=2, weights=weights)
explicit, _ = np.histogram([0, 1], bins=edges, weights=weights)
print("two generated bins", uniform.tolist())
print("same explicit edges", explicit.tolist())
print("exact bin weights", weights)
