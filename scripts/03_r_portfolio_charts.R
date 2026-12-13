suppressPackageStartupMessages(library(ggplot2))

counts <- utils::read.csv("results/stack_repo_counts.csv", stringsAsFactors = FALSE)
utils::write.csv(counts, "results/polyglot_stack_summary.csv", row.names = FALSE)

p_stack <- ggplot(counts, aes(x = reorder(language_stack, repo_count), y = repo_count, fill = language_stack)) +
  geom_col(show.legend = FALSE, width = 0.6) +
  geom_text(aes(label = repo_count), hjust = -0.2, size = 3.6) +
  coord_flip(ylim = c(0, max(counts$repo_count) + 2)) +
  labs(
    title = "Portfolio Repositories by Language Stack",
    subtitle = "From registry/portfolio_registry.csv via SQL",
    x = NULL,
    y = "Repository count"
  ) +
  theme_minimal(base_size = 11)
ggsave("results/polyglot_stack_distribution.png", plot = p_stack, width = 7.6, height = 4.5, dpi = 300)

comp <- utils::read.csv("results/portfolio_compliance.csv", stringsAsFactors = FALSE)
checks <- c(
  has_readme = "README", has_runner = "Runner", has_results = "Results",
  has_license = "Licence", has_citation = "Citation", has_tests = "Tests",
  has_ci = "CI workflow", ci_ok = "CI passing"
)
long <- do.call(rbind, lapply(names(checks), function(col) {
  data.frame(
    repo_name = comp$repo_name,
    tier = comp$tier,
    check = checks[[col]],
    passed = as.logical(comp[[col]]),
    stringsAsFactors = FALSE
  )
}))
long$passed[is.na(long$passed)] <- FALSE
long$status <- ifelse(long$passed, "Pass", "Gap")
long$check <- factor(long$check, levels = unname(checks))
long$tier <- factor(long$tier, levels = c("flagship", "supporting", "legacy"))
long$repo_name <- factor(long$repo_name, levels = rev(sort(unique(comp$repo_name))))

p_comp <- ggplot(long, aes(x = check, y = repo_name, fill = status)) +
  geom_tile(colour = "white", linewidth = 0.6) +
  scale_fill_manual(values = c(Pass = "#2b8a3e", Gap = "#f08c00")) +
  facet_grid(tier ~ ., scales = "free_y", space = "free_y") +
  labs(
    title = "Portfolio Compliance Matrix",
    subtitle = "Audited through the GitHub API; flagship repositories must pass every check",
    x = NULL, y = NULL, fill = NULL
  ) +
  theme_minimal(base_size = 10) +
  theme(axis.text.x = element_text(angle = 30, hjust = 1), panel.grid = element_blank())
ggsave("results/portfolio_compliance_matrix.png", plot = p_comp, width = 8.5, height = 9.5, dpi = 300)
cat("Wrote results/polyglot_stack_distribution.png and results/portfolio_compliance_matrix.png\n")
