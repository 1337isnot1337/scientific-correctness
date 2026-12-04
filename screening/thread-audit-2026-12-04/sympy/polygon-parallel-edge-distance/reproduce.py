from fractions import Fraction

from sympy import Polygon, Rational, __version__

first = Polygon((0, 0), (1, 0), (1, 1), (0, 1))
print(f"SymPy {__version__}")
for vertical_offset in (Fraction(1, 2), Fraction(10**10 - 1, 10**10)):
    y = Rational(vertical_offset)
    second = Polygon((2, y), (3, y), (3, y + 1), (2, y + 1))
    # The horizontal projections are one unit apart. The vertical
    # projections overlap, so this gap is attainable at a shared height.
    expected_squared = (2 - 1) ** 2 + max(0, vertical_offset - 1) ** 2
    actual = first.distance(second)
    print(f"Offset {vertical_offset}")
    print(f"  expected squared distance {expected_squared}")
    print(f"  distance {actual}, squared {actual**2}")
    print(f"  reverse-order distance {second.distance(first)}")
