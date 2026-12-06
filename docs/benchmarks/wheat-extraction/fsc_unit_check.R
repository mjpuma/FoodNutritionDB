# Run in the pinned FSC repository; PILOT_OUTPUT names an existing directory.
suppressPackageStartupMessages(library(dplyr))
source("main/FSC_component_funcs.R")
source("main/FSC_sim_funcs.R")
out <- Sys.getenv("PILOT_OUTPUT")
stopifnot(dir.exists(out))
# Reuse the official annual network constructors, not the XLSX entry point.
# Load only these two function assignments, none of the surrounding workflow.
annual_dir <- "outputs/export_for_partners/annual_networks_2002_2024"
needed <- c("read_annual","build_year_network")
loaded <- character()
for (expr in parse("main/run_flood_shocks.R")) {
  if (is.call(expr) && identical(expr[[1]], as.name("<-")) &&
      is.symbol(expr[[2]]) && as.character(expr[[2]]) %in% needed) {
    eval(expr)
    loaded <- c(loaded,as.character(expr[[2]]))
  }
}
stopifnot(setequal(needed,loaded))
net <- build_year_network(read_annual("wheat"), 2020)
composition <- read.csv(file.path(out,"pilot-energy-records.csv"))
factor <- composition$kcal_per_t[composition$product=="wheat_grain"]
stopifnot(length(factor)==1,is.finite(factor),factor>0)
fields <- c("P","R","E","C","dR","shortage")
knet <- net
for (p in fields) knet[[p]] <- net[[p]] * factor
# Scale the one-tonne solver tolerance to exactly one tonne of grain in kcal.
rows <- list()
for (label in c("100_tonnes","5_percent_USA")) {
  shock <- setNames(rep(0,net$nc),net$iso)
  shock["USA"] <- if (label=="100_tonnes") -100 else -.05*net$P["USA"]
  for (a in c(0,1)) {
    t <- sim_cascade_split(net,shock,rfrac=a,tol=1)
    k <- sim_cascade_split(knet,shock*factor,rfrac=a,tol=factor)
    flow_match <- identical(t$E>0,k$E>0)
    max_error <- max(sapply(fields,function(p) max(abs(t[[p]]-k[[p]]/factor))))
    stopifnot(t$cascade_converged,k$cascade_converged,t$cascade_iterations==k$cascade_iterations,flow_match,max_error<1e-6)
    rows[[length(rows)+1]] <- data.frame(scenario=label,year=2020,allocation_rule="stock_then_split",
      alpha=a,shock_t=-shock["USA"],factor_kcal_per_t=factor,tolerance_t=1,tolerance_kcal=factor,
      iterations_t=t$cascade_iterations,iterations_kcal=k$cascade_iterations,max_abs_state_diff_t=max_error,
      positive_trade_links_match=flow_match,both_converged=TRUE,row.names=NULL)
  }
}
write.csv(do.call(rbind,rows),file.path(out,"fsc-unit-check.csv"),row.names=FALSE)
cat("PASS: 4 paired stock-then-split runs, tonnes vs kcal\n")
