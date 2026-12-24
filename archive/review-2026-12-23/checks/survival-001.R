# usage: Rscript survival001.R path/to/brier.R
suppressMessages(library(survival)); a <- commandArgs(TRUE)
ns <- asNamespace("survival"); b <- new.env(parent=ns); sys.source(a[1], envir=b); brier <- b$brier; environment(brier) <- ns
cat("survival", as.character(packageVersion("survival")), "with brier from", a[1], "\n")
# reference: redistribute the weight of each censored subject to those still observed, deaths first at ties
rttr <- function(time, status, w, t) {
  w <- w/sum(w)
  for (cc in sort(unique(time[status==0 & time < t]))) {
    out <- time==cc & status==0; stay <- time > cc
    if (!any(stay)) next
    m <- sum(w[out]); w[stay] <- w[stay]*(1 + m/sum(w[stay])); w[out] <- 0
  }
  w
}
set.seed(1)
res <- list()
for (k in 1:1500) {
  n <- sample(4:12, 1); d <- data.frame(time=sample(1:8, n, TRUE), status=rbinom(n, 1, .6), x=rnorm(n), w=if (k%%2) 1 else sample(1:4, n, TRUE))
  if (sum(d$status) < 2 || length(unique(d$time)) < 3) next
  if (all(d$status==1)) next
  fit <- coxph(Surv(time, status) ~ x, data=d, weights=w, ties="breslow", init=.4, control=coxph.control(iter.max=0), model=TRUE, x=TRUE)
  mx <- max(d$time[d$status==1]); on <- sort(unique(d$time[d$time<=mx])); between <- on[-length(on)]+runif(length(on)-1)*.45
  for (kind in c("at an observed time","just after an observed time","midway or later")) {
    tt <- list("at an observed time"=on, "just after an observed time"=between, "midway or later"=on[-length(on)]+.75)[[kind]]; if (!length(tt)) next
    s <- tryCatch(brier(fit, times=tt, detail=TRUE), error=function(e) NULL)
    H <- sapply(tt, function(u) sum(vapply(sort(unique(d$time[d$status==1 & d$time<=u])), function(v) sum(d$w[d$time==v & d$status==1])/sum((d$w*exp(.4*d$x))[d$time>=v]), 0)))
    e <- sapply(seq_along(tt), function(j) { W <- rttr(d$time, d$status, d$w, tt[j]); p <- 1-exp(-H[j]*exp(.4*d$x)); y <- as.numeric(d$time<=tt[j] & d$status==1); sum(W*(y-p)^2) })
    bad <- if (is.null(s)) rep(NA, length(tt)) else !(abs(s$brier-e) < 1e-9)
    r <- res[[kind]]; if (is.null(r)) r <- c(0,0,0); res[[kind]] <- r + c(sum(bad, na.rm=TRUE), length(tt), sum(is.na(bad)))
  }
}
for (k in names(res)) cat(k, ": wrong", res[[k]][1], "of", res[[k]][2], "horizons, errors", res[[k]][3], "\n")
