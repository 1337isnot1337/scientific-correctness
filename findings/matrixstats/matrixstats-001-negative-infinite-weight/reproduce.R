library(matrixStats)

x <- c(10, 20, 100)
cat(R.version.string, "\n")
cat("matrixStats", as.character(packageVersion("matrixStats")), "\n")

for (weights in list(c(Inf, Inf, -Inf), c(-Inf, Inf, Inf))) {
  expected <- median(x[weights == Inf])
  actual <- weightedMedian(x, weights)
  cat("weights:", format(weights), " actual:", actual, "expected:", expected, "\n")
}

x <- c(NA_real_, 10, 30)
weights <- c(Inf, 1, 1)
actual <- weightedMedian(x, weights, na.rm = TRUE)
cat("drop missing observation with Inf weight: actual:", actual,
    "expected:", median(x, na.rm = TRUE), "\n")
