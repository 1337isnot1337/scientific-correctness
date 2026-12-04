# PyTorch Pareto moments overflow for finite results

`torch.distributions.Pareto` can return an infinite mean and `NaN` variance for finite positive parameters whose exact moments fit in the input dtype. Both failures occur on CPU with float16 scale and shape equal to 512. [PyTorch `Pareto` documentation](https://docs.pytorch.org/docs/stable/distributions.html#pareto) · [Review PYTORCH-009](https://github.com/1337isnot1337/scientific-correctness/issues/39)

## Reproduction and reference

Run `python reproduce.py` with a development build of PyTorch installed. For scale `s` and shape `a`, integrating the Type I Pareto density gives the raw moment `E[X^k] = a*s^k/(a-k)` when `a > k`. The script evaluates the first two raw moments with exact rational arithmetic on the binary input values and computes the variance as `E[X^2] - E[X]^2`. [Pareto moment derivation](https://www.randomservices.org/random/special/Pareto.html) · [Reproducer](reproduce.py) · [Baseline output](evidence/baseline.txt) · [Patched output](evidence/patched.txt)

| dtype | Scale | Shape | Baseline mean | Exact mean, rounded for display | Baseline variance | Exact variance, rounded for display |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| float16 | 1024 | 64 | `inf` | 1040.253968 | `NaN` | 272.7137899 |
| float16 | 512 | 512 | `inf` | 513.0019569 | `NaN` | 1.007854656 |
| float32 | `1e20` | `1e20` | `inf` | `1.000000020040877e20` | `NaN` | 1 |
| float64 | `1e200` | `1e200` | `inf` | `1e200` | `NaN` | 1 |
| float64 | 3 | 3 | 4.5 | 4.5 | 6.75 | 6.75 |

## Cause and draft patch

The mean first multiplies `s*a` in the input dtype. The variance evaluates `s^2*a` and `(a-1)^2*(a-2)` separately. At scale and shape 512 both variance intermediates overflow in float16, so dividing them produces `NaN`.

The draft divides scale by `(a-1)/a` for the mean. For the variance it forms `scaled = s/(a-1)` before multiplying `scaled * (a/(a-2)) * scaled`. This applies the division before accumulating the large powers. The patch retains the clamp that produces infinity at shapes where the corresponding moment diverges. The regression tests cover both moments independently at three dtypes, plus the divergence boundaries and ordinary finite inputs. [Draft patch and regression tests](fix.patch)

## Development verification

The CPU runtime was `2.17.0.dev20261203+cpu` at `05929eeea0cdee9514cacf43f59c3356fcbc0ef5`. The Pareto implementation and the five relevant support modules matched PyTorch `main` byte for byte. The test checkout was `a4859b0e099298fe1720e9130f2cefb6e6155215` and the subsequent tip `e0139569217677d10649e85ba52e8ba7cd720cce` had identical distribution sources and tests. The overlay loads the tested moment implementations onto the installed class so the runtime's KL registrations still refer to the same class. [Upstream source](https://github.com/pytorch/pytorch/blob/e0139569217677d10649e85ba52e8ba7cd720cce/torch/distributions/pareto.py#L53-L67) · [Source verification](evidence/source-verification.txt) · [Overlay runner](evidence/run_overlay.py)

All six regression cases failed with the baseline implementation and passed with the patch. The CPU distribution suite reported 3,394 passes, 68 skips, and two passing subtests. The exact-reference grid checks 432 parameter pairs across the three tested dtypes and includes the divergent and subnormal regimes. An ordinary float64 gradient check agrees with the analytical derivatives. [Baseline test log](evidence/baseline-tests.txt) · [Patched test log](evidence/patched-tests.txt) · [Grid and gradient check](evidence/check_grid.py) · [Grid output](evidence/grid.txt)

## Prior reports and attempted fixes

On 2026-12-04, public issue and pull request searches for `Pareto.mean`, `Pareto.variance`, `Pareto overflow`, and `Pareto intermediate` found no report or patch for these moments. Issue #107821 concerns `Pareto.sample` at small shapes. Issue #203245 investigates intermediate overflow in other distributions and Uniform methods. Its umbrella issue #203520 discusses the broader problem, and the public comments checked contain no Pareto case. Searches also covered release notes and the development source. Independent review is tracked in this registry. [PyTorch tracker search](https://github.com/pytorch/pytorch/issues?q=Pareto+overflow) · [Sampling issue](https://github.com/pytorch/pytorch/issues/107821) · [Distribution overflow issue](https://github.com/pytorch/pytorch/issues/203245) · [Numerical accuracy umbrella](https://github.com/pytorch/pytorch/issues/203520)
