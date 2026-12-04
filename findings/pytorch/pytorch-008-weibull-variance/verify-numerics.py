import math
import mpmath as mp
import torch
from torch.distributions import Weibull

mp.mp.dps = 85


def unit_variance(t):
    return mp.gamma(1 + 2*t) - mp.gamma(1 + t)**2


def reference(scale, shape):
    # Supply enough digits for two cancellations and for the derivative.
    with mp.workdps(max(85, 3 * max(0, int(math.log10(shape))) + 60)):
        s, k = mp.mpf(scale), mp.mpf(shape)
        t = 1/k
        value = s**2 * unit_variance(t)
        derivative = 2*s**2*t**2 * (
            mp.gamma(1+t)**2 * mp.digamma(1+t)
            - mp.gamma(1+2*t) * mp.digamma(1+2*t)
        )
        return tuple(float(i) for i in (value, 2*value/s, derivative))


def check_grid(dtype, tol):
    limit = 32 if dtype == torch.float64 else 8
    center = torch.tensor(limit, dtype=dtype)
    boundary = [torch.nextafter(center, torch.tensor(v, dtype=dtype)).item()
                for v in (0., math.inf)]
    shapes = sorted(set([0.5, 1., 2., 1e3, 1e4, 1e5, 1e8, 1e16, *boundary]
                        + [2**(i / 4) for i in range(0, 81)]))
    if dtype == torch.float64:
        shapes += [1e100, 1e200]
    else:
        shapes += [1e20, 1e32]
    worst = [0., 0., 0.]
    for shape in shapes:
        # Scale equals shape, but both are independent differentiable parameters.
        k = torch.tensor(shape, dtype=dtype, requires_grad=True)
        s = k.detach().clone().requires_grad_()
        value = Weibull(s,k).variance
        observed = [value.item(), *(g.item() for g in torch.autograd.grad(value, (s,k)))]
        expected = reference(s.item(), k.item())
        for i,(a,b) in enumerate(zip(observed, expected)):
            err = abs(a-b) / abs(b)
            assert math.isfinite(err) and err <= tol, (dtype,shape,observed,expected,err)
            worst[i] = max(worst[i],err)
    print(dtype, len(shapes), 'value, scale-gradient, shape-gradient worst relative errors:', worst)


for dtype, tol in [(torch.float32, 1e-5), (torch.float64, 2e-12)]:
    check_grid(dtype,tol)

for dtype in (torch.float16, torch.bfloat16):
    shapes = [16., 32., 64., 128., 512., 2048.]
    for shape in shapes:
        s = torch.tensor(shape, dtype=dtype)
        got = Weibull(s,s).variance.item()
        expected = reference(s.item(),s.item())[0]
        assert abs(got / expected - 1) < 3*torch.finfo(dtype).eps
    print(dtype, 'passed', len(shapes), 'concentrated controls')

# Independent integration with X = scale * E**(1/k), E ~ Exponential(1).
for k in (mp.mpf('1e5'), mp.mpf('1e16')):
    def shifted(z):
        return k * mp.expm1(mp.log(z)/k)
    moments = [mp.quad(lambda z: mp.exp(-z) * shifted(z)**p, [0,1,mp.inf])
               for p in (1,2)]
    integral = (moments[1]-moments[0]**2)/k**2
    assert mp.almosteq(integral / unit_variance(1/k), 1, rel_eps=mp.mpf('1e-49'))
    print('Unit-scale centered quadrature, k =',k,mp.nstr(integral,24))

# Derive both polynomial coefficient lists from the analytic gamma formula.
series = mp.taylor(unit_variance, 0, 10)[2:]
num, den = mp.pade(series, 4, 4)
print('Pade numerator, ascending powers:', [float(v) for v in num])
print('Pade denominator, ascending powers:', [float(v) for v in den])
for endpoint in (mp.mpf(1)/32, mp.mpf(1)/8):
    errors = []
    for i in range(1,1025):
        t = endpoint*i/1024
        approx = mp.polyval(num[::-1],t)/mp.polyval(den[::-1],t)
        errors.append(abs(t*t*approx / unit_variance(t)-1))
    print('Max high-precision relative error on 1024 grid points up to',endpoint,mp.nstr(max(errors),8))
