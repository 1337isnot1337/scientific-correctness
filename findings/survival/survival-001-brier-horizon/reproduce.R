library(survival)
d <- data.frame(time = c(1, 2, 4), status = c(1, 0, 1), x = 0:2)
fit <- coxph(Surv(time, status) ~ x, data = d, ties = "breslow",
             init = log(2), control = coxph.control(iter.max = 0))
times <- c(2, 2.25, 3)
score <- brier(fit, times = times, detail = TRUE)
p <- -expm1(-2^d$x / 7)
loss <- (c(1, 0, 0) - p)^2
expected <- c(mean(loss), sum(c(1, 0, 2) * loss) / 3,
              sum(c(1, 0, 2) * loss) / 3)
reference_weights <- rttright(Surv(time, status) ~ 1, data = d,
                              times = times)
cat("survival", as.character(packageVersion("survival")), "\n")
options(digits = 16)
print(data.frame(time = times, expected = expected, actual = score$brier,
                 rttright = drop(crossprod(loss, reference_weights)),
                 actual_effective_n = score$eff.n), row.names = FALSE)
cat("Observed and expected event probabilities agree:",
    isTRUE(all.equal(unname(score$phat[1, ]), p)), "\n")
