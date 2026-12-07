# Run from the blog11 project root after analysis.py, or use run_all.py.
post <- '.'
if (!requireNamespace('coda', quietly = TRUE)) stop('Install R package coda.')
x <- read.csv(file.path(post, 'results/diagnostic_chains.csv'))
vars <- c('policy_ar1','policy_variance','mortgage_m6','starts_m12')
chains <- coda::mcmc.list(lapply(split(x,x$chain), function(z) coda::mcmc(z[,vars])))
rhat <- coda::gelman.diag(chains, autoburnin=FALSE, multivariate=FALSE)$psrf[,1]
ess <- coda::effectiveSize(chains)
write.csv(data.frame(quantity=vars,rhat=as.numeric(rhat[vars]),ess=as.numeric(ess[vars])), file.path(post,'results/diagnostics.csv'),row.names=FALSE)

writeLines(capture.output(sessionInfo()), file.path(post, 'results/R_session_info.txt'))
