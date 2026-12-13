# Portfolio Audit Hub

[![Reproduce pipeline](https://github.com/seren-aitchison/polyglot-reproducible-benchmark-hub/actions/workflows/reproduce.yml/badge.svg)](https://github.com/seren-aitchison/polyglot-reproducible-benchmark-hub/actions/workflows/reproduce.yml)

Audits **every repository in the portfolio** against the published [repository standard](https://github.com/seren-aitchison/seren-aitchison/blob/main/STANDARDS.md), using the GitHub API. No local clones are needed. It runs on every push and every Monday, so the badge goes red if any flagship repository stops meeting the standard or its CI starts failing.

**Latest audit:** [`results/portfolio_compliance.md`](results/portfolio_compliance.md)

![Portfolio compliance matrix](results/portfolio_compliance_matrix.png)

## Pipeline

One runner (`python3 scripts/run_all.py`), three languages:

| Step | Language | What it does |
| :--- | :--- | :--- |
| `scripts/01_sql_stack_summary.py` + `sql/01_benchmark_registry.sql` | Python → SQL | Loads `registry/portfolio_registry.csv` into SQLite (duplicate names fail on a primary key) and summarises repositories by stack and tier |
| `scripts/02_audit_repos_via_github_api.py` | Python | For each repository, reads its file tree and latest CI run from the GitHub REST API and checks README, runner, results, licence, citation, tests, CI workflow and CI status |
| `scripts/03_r_portfolio_charts.R` | R | Draws the stack distribution and the compliance matrix |

**Tiers.** *Flagship* repositories must pass every check, including passing CI. *Supporting* repositories must have a README, runner, results and licence. *Legacy* repositories are listed but not held to the standard.

## Run it locally

Set a token first to avoid the anonymous limit of 60 requests per hour:

    export GITHUB_TOKEN=$(gh auth token)
    python3 scripts/run_all.py
    Rscript tests/run_tests.R

## Tests

`tests/testthat/` checks that the registry has no duplicates, that the SQL counts add up to the registry, that every registered repository was audited, that **every flagship repository meets the full standard**, and that the gaps column agrees with the individual checks.

## Caveats

* The audit checks that required files **exist** and that CI **passes**. It does not judge scientific quality; the claim tests inside each repository do that.
* The hub audits itself from its own working tree, because its own CI run is still in progress while the audit executes.
