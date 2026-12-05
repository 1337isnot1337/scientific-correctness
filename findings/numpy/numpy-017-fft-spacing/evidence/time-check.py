import timeit
import numpy as np

with np.errstate(all="ignore"):
    for spacing in (1., 1e308, np.nextafter(0.,1.)):
        test=lambda:np.fft.rfftfreq(65536,spacing)
        runs=timeit.repeat(test,number=30,repeat=7)
        print(float(spacing),round(min(runs)/30*1e6,1),"microseconds/call")
