"""Compare bounded KDEs with exact uniform integrals and translated kernels."""
from fractions import Fraction
from math import inf, isclose, nextafter, ulp
from statistics import kde


def uniform(sample, h, query):
    q, width = Fraction(query), Fraction(h)
    t = [(q - Fraction(p)) / width for p in sample]
    pdf = sum(abs(v) <= 1 for v in t) / (2 * width * len(t))
    cdf = sum(min(1, max(0, (v + 1) / 2)) for v in t) / len(t)
    return float(pdf), float(cdf)


def run(f, cases):
    count = 0
    for points, h, queries in cases:
        pdf, cdf = (f(points, h, 'uniform', cumulative=c) for c in [False, True])
        for q in queries:
            expected = uniform(points, h, q)
            observed = pdf(q), cdf(q)
            for a, b in zip(expected, observed):
                assert isclose(a, b, rel_tol=1e-15, abs_tol=1e-16), (points, h, q, expected, observed)
            count += 1
    return count


if __name__ == '__main__':
    cases = []
    for center in (-16., -1., 0.125, 1., 16., 2.**51, 2.**52, 2.**54):
        below, above = nextafter(center, -inf), nextafter(center, inf)
        sample = [below, below, center, above, above]
        for scale in (0.25, 0.5, 0.75, 1., 1.25, 2.):
            cases.append((sample, ulp(center) * scale,
                          [nextafter(below, -inf), below, center, above, nextafter(above, inf)]))
    for epoch in (2**53, 2**55, 1_700_000_000_000_000_000):
        sample = [float(epoch), epoch + 1, epoch + 1, epoch - 2]
        for h in (1, 2, 2.5):
            cases.append((sample, h, [epoch - 4, epoch - 2, epoch, float(epoch), epoch + 1, epoch + 4]))
    cases.append(([nextafter(-.5, -inf)], 1., [.5]))
    print('Exact uniform PDF and CDF comparisons:', run(kde, cases))

    kernels = ['uniform', 'triangular', 'parabolic', 'quartic', 'triweight', 'cosine']
    shift = 1_700_000_000_000_000_000
    relative = [-2, 1, 1, 4]
    moved = [shift + v for v in relative]
    count = 0
    for k in kernels:
        for cumulative in (False, True):
            around_zero = kde(relative, 2, k, cumulative=cumulative)
            around_epoch = kde(moved, 2, k, cumulative=cumulative)
            for x in range(-5, 8):
                assert around_epoch(shift + x) == around_zero(x), (k, cumulative, x)
                count += 1
    print('Translation comparisons across six kernels:', count)
