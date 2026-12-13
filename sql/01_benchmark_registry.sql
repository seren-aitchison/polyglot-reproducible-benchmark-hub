SELECT
  language_stack,
  COUNT(*) AS repo_count,
  SUM(CASE WHEN tier = 'flagship' THEN 1 ELSE 0 END) AS flagship_count
FROM portfolio_repos
GROUP BY language_stack
ORDER BY repo_count DESC, language_stack;
