library(data.table)
setDTthreads(2L)

cat("data.table", as.character(packageVersion("data.table")), "\n")
cat("R", as.character(getRversion()), "long double digits", .Machine$longdouble.digits, "\n")
for (outlier in c(1e4, 1e10, 1e30)) {
  x = c(outlier, 1:8)
  expected = vapply(seq_along(x), function(i) {
    if (i < 3L) return(NA_real_)
    current = x[(i - 2L):i]
    var(current - current[length(current)])
  }, numeric(1L))
  cat("\nFirst observation:", outlier, "\n")
  print(rbind(fast = frollvar(x, 3L), exact = frollvar(x, 3L, algo="exact"),
              reference = expected))
  print(rbind(fast_sd = frollsd(x, 3L), exact_sd = frollsd(x, 3L, algo="exact"),
              reference_sd = sqrt(expected)))
}
