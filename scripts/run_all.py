import subprocess
import sys
import time

steps = [
    [sys.executable, "scripts/01_sql_stack_summary.py"],
    ["Rscript", "scripts/02_r_bioc_stack_chart.R"],
    [sys.executable, "scripts/03_verify_all_33_repos.py"],
]

for cmd in steps:
    t0 = time.perf_counter()
    res = subprocess.run(cmd, check=False)
    if res.returncode != 0:
        raise RuntimeError(f"Failed running {' '.join(cmd)} (exit code {res.returncode})")
    print(f"Completed {' '.join(cmd)} in {time.perf_counter() - t0:.2f}s")
