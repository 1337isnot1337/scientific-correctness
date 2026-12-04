# NumPy trapezoid screening

On compiled main at `f14ff1a5b61f361633abe7e708e28dd055837b70`,
`np.trapezoid(np.array([200, 200], dtype=np.uint8))` yields
`72.0`. The exact area of the constant interval is 200.

NumPy PR #33395 already reports this narrow-integer addition
overflow and proposes a fix for narrow integer and boolean inputs.
A SciPy PR addresses the same mechanism in its integration functions.
The known candidate was set aside.
[NumPy PR](https://github.com/numpy/numpy/pull/33395) · [SciPy PR](https://github.com/scipy/scipy/pull/26779) · [Search log](prior-art.txt)
