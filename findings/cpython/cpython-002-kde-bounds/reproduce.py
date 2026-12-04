"""Compare a one-sample rectangular KDE against its exact uniform distribution."""
from fractions import Fraction
from math import nextafter, ulp
from statistics import kde
import sys


def uniform_reference(sample, bandwidth, x):
    center, h, q = map(Fraction, (sample, bandwidth, x))
    density = 1 / (2 * h) if abs(q - center) <= h else 0
    probability = min(1, max(0, (q - center + h) / (2 * h)))
    return float(density), float(probability)


def example(label, sample, h, x):
    observed = tuple(kde([sample], h, 'uniform', cumulative=c)(x)
                     for c in (False, True))
    print(f'{label}: actual {observed}; expected {uniform_reference(sample, h, x)}')


if __name__ == '__main__':
    print(sys.version)
    point = nextafter(1.0, 2.0)
    h = 0.75 * ulp(1.0)
    example('one float step below sample', point, h, 1.0)
    example('one float step above sample', 1.0, h, point)
    epoch = 1_700_000_000_000_000_000
    example('nanosecond coordinates', epoch + 1, 2, epoch)
    example('same observations relative to epoch', 1, 2, 0)
    example('exact left endpoint', 1.0, 0.25, 0.75)
    example('exact right endpoint', 1.0, 0.25, 1.25)
    print('triangular density outside support:',
          kde([point], h, 'triangular')(1.0), '; expected 0.0')
