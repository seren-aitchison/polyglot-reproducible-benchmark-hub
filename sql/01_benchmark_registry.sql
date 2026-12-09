SELECT
language_stack,
COUNT(*) AS repo_count
FROM portfolio_repos
GROUP BY language_stack
ORDER BY repo_count DESC, language_stack;
