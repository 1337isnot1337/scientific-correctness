from fractions import Fraction
from math import nextafter
from statistics import correlation, covariance, linear_regression
import sys

print(sys.version)
for x in ([1., nextafter(1., 2.)], [0.1] * 3, [1., 2.]):
    y = x[::-1]
    X, Y = list(map(Fraction, x)), list(map(Fraction, y))
    n = len(x)
    xx = [a - sum(X) / n for a in X]
    yy = [a - sum(Y) / n for a in Y]
    xy = sum(a * b for a, b in zip(xx, yy))
    ss = sum(a * a for a in xx)
    # For reversed two-point series, the exact correlation equals the slope.
    print('x', x)
    print('observed correlation, covariance, fit:', correlation(x, y),
          covariance(x, y), linear_regression(x, y))
    print('reference correlation, covariance, fit:',
          float(xy / ss) if ss else 'undefined', float(xy / (n - 1)),
          (float(xy / ss), float((sum(Y) - xy / ss * sum(X)) / n))
          if ss else 'undefined')
