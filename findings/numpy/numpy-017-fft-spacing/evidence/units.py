"""Real unit-bearing spacing checks. Requires Pint and Astropy."""
import astropy
from astropy import units as u
import numpy as np
import pint

ureg=pint.UnitRegistry()
for fn, bins in ((np.fft.fftfreq,[0,1,2,3,-4,-3,-2,-1]),(np.fft.rfftfreq,[0,1,2,3,4])):
    out=fn(8,d=0.125*u.s)
    np.testing.assert_equal(out.to_value(u.Hz),bins)
    assert out.unit==1/u.s
    out=fn(8,d=0.125*ureg.second)
    np.testing.assert_equal(out.to(ureg.hertz).magnitude,bins)
    assert out.units==1/ureg.second
print("Reciprocal time units and grid values matched for fftfreq and rfftfreq with Astropy",astropy.__version__,"and Pint",pint.__version__)
