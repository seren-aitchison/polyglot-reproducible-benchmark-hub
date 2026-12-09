import csv
from pathlib import Path
import subprocess

base_dir = Path.home() / "Desktop"
repos = [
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

def run_git(repo_path: Path, args: list[str]) -> str:
    res = subprocess.run(["git", "-C", str(repo_path), *args], capture_output=True, text=True, check=False)
    return res.stdout.strip() if res.returncode == 0 else ""

manifest_rows = []
for repo_name, stack in repos:
    rdir = base_dir / repo_name
    exists = rdir.is_dir() and (rdir / ".git").is_dir()
    has_readme = (rdir / "README.md").is_file()
    has_runner = (rdir / "scripts/run_all.R").is_file() or (rdir / "scripts/run_all.py").is_file()
    result_files = list((rdir / "results").glob("*")) if (rdir / "results").is_dir() else []
    dirty_lines = run_git(rdir, ["status", "-s"]).splitlines() if exists else []
    local_sha = run_git(rdir, ["rev-parse", "--short", "HEAD"])[:7] if exists else "MISSING"
    remote_out = run_git(rdir, ["ls-remote", "origin", "main"]) if exists else ""
    remote_sha = remote_out.split()[0][:7] if remote_out else "NONE"

    manifest_rows.append({
        "repo_name": repo_name,
        "stack": stack,
        "git_repo_present": exists,
        "has_readme": has_readme,
        "has_runner": has_runner,
        "n_result_artifacts": len(result_files),
        "dirty_files": len(dirty_lines),
        "local_sha": local_sha,
        "remote_sha": remote_sha,
        "synced_main": exists and (local_sha == remote_sha) and (local_sha != "MISSING"),
    })

out_csv = Path("results/portfolio_33_repo_manifest.csv")
fieldnames = list(manifest_rows[0].keys())
with out_csv.open("w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerows(manifest_rows)

synced_count = sum(1 for r in manifest_rows if r["synced_main"])
print(f"Wrote manifest for {len(manifest_rows)} repos ({synced_count}/{len(manifest_rows)} synced to origin/main) -> {out_csv}")
