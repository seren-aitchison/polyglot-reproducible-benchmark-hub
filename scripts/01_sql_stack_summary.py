import csv
import sqlite3
from pathlib import Path

sql_q = Path("sql/01_benchmark_registry.sql").read_text(encoding="utf-8")
conn = sqlite3.connect(":memory:")
cur = conn.cursor()
cur.execute("CREATE TABLE portfolio_repos (repo_name TEXT, language_stack TEXT)")

repos_data = [
    ("bioinformatics-curve-model", "R"),
    ("pharmacogenomics-drug-response-ml", "R"),
    ("cheminformatics-sar-and-potency-ml", "R"),
    ("single-cell-expression-qc-and-clustering", "R"),
    ("statistical-methods-and-cv-bias-benchmark", "R"),
    ("multi-omics-integration-and-biomarker-qc", "R"),
    ("target-prioritization-and-pathway-scoring", "R"),
    ("biomarker-evaluation-and-decision-auditing", "R"),
    ("computational-biology-ml-portfolio", "R"),
    ("py-sar-group-cv-applicability-domain", "Python"),
    ("py-pharmacogenomics-calibration-nulls", "Python"),
    ("py-single-cell-qc-and-clustering", "Python"),
    ("py-multi-omics-integration-qc", "Python"),
    ("py-multiple-testing-and-cv-bias-sim", "Python"),
    ("py-target-prioritization-sensitivity", "Python"),
    ("py-reproducible-pipeline-runner", "Python"),
    ("bioc-summarized-experiment-qc", "Bioconductor"),
    ("bioc-differential-expression-fdr", "Bioconductor"),
    ("bioc-single-cell-sce-workflow", "Bioconductor"),
    ("bioc-pathway-enrichment-benchmark", "Bioconductor"),
    ("bioc-multi-assay-integration-se", "Bioconductor"),
    ("bioc-genomic-ranges-and-intervals", "Bioconductor"),
    ("bioc-reproducible-workflow-audit", "Bioconductor"),
    ("sql-clinical-cohort-and-censoring", "SQL"),
    ("sql-screening-assay-and-potency-qc", "SQL"),
    ("sql-multi-omics-sample-joins", "SQL"),
    ("sql-window-functions-and-ranking", "SQL"),
    ("sql-cv-fold-and-group-split-audit", "SQL"),
    ("sql-pipeline-run-telemetry-warehouse", "SQL"),
    ("sql-biomarker-threshold-decision-tables", "SQL"),
    ("polyglot-omics-sql-bioc-ml", "Polyglot"),
    ("polyglot-sar-sql-py-r-pipeline", "Polyglot"),
    ("polyglot-reproducible-benchmark-hub", "Polyglot"),
]

cur.executemany("INSERT INTO portfolio_repos VALUES (?, ?)", repos_data)
res = cur.execute(sql_q)
cols = [d[0] for d in res.description]
rows = res.fetchall()

out_path = Path("results/stack_repo_counts.csv")
with out_path.open("w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow(cols)
    writer.writerows(rows)
print(f"Wrote {len(rows)} stack rows to {out_path}")
