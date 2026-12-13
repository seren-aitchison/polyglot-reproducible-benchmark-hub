results_dir <- Sys.getenv("RESULTS_DIR", unset = file.path("..", "..", "results"))
registry_csv <- Sys.getenv("REGISTRY_CSV", unset = file.path("..", "..", "registry", "portfolio_registry.csv"))

read_result <- function(name) {
  path <- file.path(results_dir, name)
  if (!file.exists(path)) stop("Missing result file: ", path, call. = FALSE)
  utils::read.csv(path, check.names = FALSE, stringsAsFactors = FALSE)
}

read_registry <- function() utils::read.csv(registry_csv, stringsAsFactors = FALSE)
