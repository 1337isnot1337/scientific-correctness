"""Independent rational FFT bin labels and public compatibility controls."""
from fractions import Fraction
import math
import platform
import numpy as np


def labels(n, real):
    if real:
        return list(range(n//2+1))
    return [(k+n//2) % n-n//2 for k in range(n)]


def truth(k, n, d):
    value = Fraction(k, n)/Fraction(d)
    try:
        return float(value)
    except OverflowError:
        return math.inf if value > 0 else -math.inf


def main():
    shapes = [1, 2, 3, 8, 9, 27, 32, 101]
    spacings = [1., -.125, 2, np.int8(25), np.uint8(193), np.int16(30000),
                np.float16(65504), np.float32(3e38), np.float64(1.5e308),
                np.nextafter(0.,1.), np.nextafter(0.,-1.), 1e-308,
                np.array(3,dtype=np.int16), Fraction(3, 7)]
    finite_rows = 0
    for func in (np.fft.fftfreq,np.fft.rfftfreq):
        real=func is np.fft.rfftfreq
        for n in shapes:
            ks=labels(n,real)
            for d in spacings:
                spacing=Fraction(d) if isinstance(d,Fraction) else Fraction(float(d))
                with np.errstate(over="ignore",under="ignore"):
                    actual=func(np.int32(n),d,device="cpu")
                refs=[truth(k,n,spacing) for k in ks]
                np.testing.assert_array_max_ulp(actual, np.array(refs), maxulp=2)
                np.testing.assert_equal(np.isfinite(actual),np.isfinite(refs))
                finite_rows+=1
    print(finite_rows,"rationally referenced real grids matched within two ULP")
    for n in (np.uint8(4),np.uint16(8),np.uint32(17),np.uint64(33)):
        observed=np.fft.rfftfreq(n,d=np.int8(81))
        np.testing.assert_array_max_ulp(observed,[truth(k,int(n),81) for k in range(len(observed))],maxulp=2)
    print("All four unsigned length dtypes passed the one-sided spacing control")
    for fn in (np.fft.fftfreq,np.fft.rfftfreq):
        for d in [0,0.,-0.]:
            try:
                fn(6,d)
            except ZeroDivisionError:
                pass
            else:
                raise AssertionError("Python scalar zero must retain its exception")
        for d in [np.float64(0),np.float16(-0.),np.inf,-np.inf,np.nan]:
            bins=np.array(labels(6,fn is np.fft.rfftfreq))
            with np.errstate(all="ignore"):
                ref=bins*(1./(np.int64(6)*d))
                val=fn(6,d)
            np.testing.assert_equal(val,ref)
            zeros=ref==0
            np.testing.assert_equal(np.signbit(val[zeros]),np.signbit(ref[zeros]))
        for d in [np.complex64(1+2j),np.complex128(3-2j),np.clongdouble(1j)]:
            bins=np.array(labels(7,fn is np.fft.rfftfreq))
            ref=bins*(1./(7*d))
            out=fn(7,d)
            np.testing.assert_equal(out,ref)
            assert out.dtype==ref.dtype
    print("Python zero, signed NumPy zero, infinities, NaN and complex dtypes matched legacy semantics")
    for exp in (-np.finfo(np.longdouble).maxexp+4, np.finfo(np.longdouble).maxexp-2, 0):
        d=np.ldexp(np.longdouble(1),int(exp))
        for fn in (np.fft.fftfreq,np.fft.rfftfreq):
            with np.errstate(under="ignore"):
                out=fn(8,d)
                ref=np.ldexp(np.asarray(labels(8,fn is np.fft.rfftfreq),dtype=np.longdouble),-int(exp)-3)
            assert out.dtype==np.dtype(np.longdouble)
            np.testing.assert_equal(out,ref)
    print("Six long-double grids matched exact power-of-two scalings")
    xs = np.ma.array([2.,4.,8.,16.],mask=[0,0,1,0])
    freq=np.fft.fftfreq(4,xs)
    np.testing.assert_equal(freq.mask,xs.mask)
    np.testing.assert_equal(freq.compressed(),[0.,1/16,-1/64])
    print("Masked-array spacing preserved the mask and normal array broadcasting")


if __name__=="__main__":
    print(platform.python_version(),"NumPy",np.__version__,platform.machine())
    main()
