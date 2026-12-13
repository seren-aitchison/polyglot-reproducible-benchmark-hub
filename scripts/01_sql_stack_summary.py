"""Load the portfolio registry into SQLite and summarise it with SQL."""
import csv
import os
import sqlite3
from pathlib import Path

REGISTRY = Path(os.environ.get("PORTFOLIO_REGISTRY", "registry/portfolio_registry.csv"))
OUT = Path("results/stack_repo_counts.csv")

with REGISTRY.open(newline="", encoding="utf-8") as f:
    rows = [(r["repo_name"], r["stack"], r["tier"]) for r in csv.DictReader(f)]

conn = sqlite3.connect(":memory:")
# PRIMARY KEY makes a duplicated repository name fail loudly.
conn.execute("CREATE TABLE portfolio_repos (repo_name TEXT PRIMARY KEY, language_stack TEXT, tier TEXT)")
conn.executemany("INSERT INTO portfolio_repos VALUES (?, ?, ?)", rows)

res = conn.execute(Path("sql/01_benchmark_registry.sql").read_text(encoding="utf-8"))
cols = [d[0] for d in res.description]
out_rows = res.fetchall()

OUT.parent.mkdir(exist_ok=True)
with OUT.open("w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(cols)
    w.writerows(out_rows)
print(f"Wrote {len(out_rows)} stack rows for {len(rows)} repositories to {OUT}")
