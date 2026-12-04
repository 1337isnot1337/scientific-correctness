from fractions import Fraction
from itertools import product

from sympy import Polygon, Rational


def polygon(box, rotate, reverse):
    left, bottom, right, top = box
    points = [(left, bottom), (right, bottom), (right, top), (left, top)]
    if rotate:
        points = [((4 * x - 3 * y) / 5, (3 * x + 4 * y) / 5) for x, y in points]
    if reverse:
        points.reverse()
    return Polygon(*(tuple(map(Rational, point)) for point in points))


cases = 0
for y, gap, rotate, reverse in product(
    (
        Fraction(-3, 2),
        Fraction(-1, 2),
        Fraction(0),
        Fraction(1, 2),
        Fraction(10**10 - 1, 10**10),
        Fraction(1),
        Fraction(3, 2),
    ),
    (Fraction(1), Fraction(3)),
    (False, True),
    (False, True),
):
    left_box = tuple(map(Fraction, (0, 0, 1, 1)))
    right_box = (1 + gap, y, 2 + gap, y + 1)
    dy = max(Fraction(0), y - 1, -y - 1)
    expected_squared = Rational(gap**2 + dy**2)
    first, second = (
        polygon(left_box, rotate, reverse),
        polygon(right_box, rotate, False),
    )
    for source, target in ((first, second), (second, first)):
        actual_squared = source.distance(target) ** 2
        assert actual_squared == expected_squared, (
            y,
            gap,
            rotate,
            reverse,
            actual_squared,
            expected_squared,
        )
        cases += 1

print(f"{cases} exact rectangle distances agreed with interval geometry")
