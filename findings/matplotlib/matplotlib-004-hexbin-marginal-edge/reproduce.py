"""Compare hexbin's reductions with exact sums, means and counts."""
from statistics import mean

from matplotlib.figure import Figure
import numpy as np


def linear(y, reducer):
    values = [3, 7]
    plot = Figure().subplots().hexbin(
        [.5, .5], y, values, gridsize=(2, 1), extent=(0, 1, 0, 1),
        marginals=True, reduce_C_function=reducer)
    print(f"{reducer.__name__}, y={y}: "
          f"hexagons={plot.get_array().tolist()}, "
          f"horizontal={plot.hbar.get_array().tolist()}, "
          f"vertical={plot.vbar.get_array().tolist()}, "
          f"expected={[float(sum(values) if reducer is np.sum else mean(values))]}")


linear([0., .25], np.sum)
linear([0., .25], np.mean)
linear([.125, .25], np.sum)

h = Figure().subplots().hexbin(
    [.5, .5, .5], [3.1, 3.1, 22.], gridsize=(2, 1), yscale="log",
    marginals=True, reduce_C_function=np.sum)
print(f"log counts: hexagon total={h.get_array().sum():g}, "
      f"vertical={h.vbar.get_array().tolist()}, expected={[2, 1]}")
