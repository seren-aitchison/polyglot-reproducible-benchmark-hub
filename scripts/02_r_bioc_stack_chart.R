suppressPackageStartupMessages(library(ggplot2))

df <- utils::read.csv("results/stack_repo_counts.csv", stringsAsFactors = FALSE)
has_bioc <- requireNamespace("BiocGenerics", quietly = TRUE)
df$bioc_available <- has_bioc

utils::write.csv(df, "results/polyglot_stack_summary.csv", row.names = FALSE)

p <- ggplot(df, aes(x = reorder(language_stack, repo_count), y = repo_count, fill = language_stack)) +
geom_col(show.legend = FALSE, width = 0.6) +
geom_text(aes(label = repo_count), hjust = -0.2, size = 3.6) +
coord_flip(ylim = c(0, max(df$repo_count) + 2)) +
labs(
title = "Polyglot Portfolio Distribution Across R, Python, Bioconductor & SQL",
x = "Stack / Track",
y = "Repository Count"
) +
theme_minimal(base_size = 11)

ggsave("results/polyglot_stack_distribution.png", plot = p, width = 7.6, height = 4.5, dpi = 300)
