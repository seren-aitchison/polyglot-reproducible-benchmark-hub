test_that("registry lists unique repositories with known stacks and tiers", {
  reg <- read_registry()
  expect_equal(anyDuplicated(reg$repo_name), 0L)
  expect_true(all(reg$tier %in% c("flagship", "supporting", "legacy")))
  expect_true(all(reg$stack %in% c("R", "Python", "Bioconductor", "SQL", "Polyglot")))
})

test_that("SQL stack counts add up to the registry", {
  reg <- read_registry()
  counts <- read_result("stack_repo_counts.csv")
  expect_equal(sum(counts$repo_count), nrow(reg))
  expect_equal(sum(counts$flagship_count), sum(reg$tier == "flagship"))
  expect_setequal(counts$language_stack, unique(reg$stack))
})

test_that("every registered repository was audited and exists on GitHub", {
  reg <- read_registry()
  comp <- read_result("portfolio_compliance.csv")
  expect_setequal(comp$repo_name, reg$repo_name)
  expect_true(all(as.logical(comp$exists)))
})

test_that("every flagship repository meets the full repository standard", {
  comp <- read_result("portfolio_compliance.csv")
  flag <- comp[comp$tier == "flagship", ]
  failing <- flag[!as.logical(flag$meets_standard), ]
  expect_equal(nrow(failing), 0L,
               info = paste(failing$repo_name, failing$gaps, sep = ": ", collapse = " | "))
})

test_that("the gaps column agrees with the individual checks", {
  comp <- read_result("portfolio_compliance.csv")
  expect_identical(as.logical(comp$meets_standard), comp$gaps == "none")
})
