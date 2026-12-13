"""Audit every portfolio repository against the repository standard.

Reads the registry, queries the GitHub REST API for each repository's file
tree and latest CI run, and writes a compliance table. No local clones are
needed. The hub audits itself from its own working tree, because its CI run
is still in progress while it executes.

Authentication: set GITHUB_TOKEN to avoid the anonymous limit of 60 requests
per hour (CI sets it automatically; locally: export GITHUB_TOKEN=$(gh auth token)).
"""
import csv
import json
import os
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

OWNER = os.environ.get("PORTFOLIO_OWNER", "seren-aitchison")
SELF = "polyglot-reproducible-benchmark-hub"
API = "https://api.github.com"
REGISTRY = Path(os.environ.get("PORTFOLIO_REGISTRY", "registry/portfolio_registry.csv"))
OUT_CSV = Path("results/portfolio_compliance.csv")
OUT_MD = Path("results/portfolio_compliance.md")

REQUIRED = ["has_readme", "has_runner", "has_results", "has_license"]
FLAGSHIP_EXTRA = ["has_citation", "has_tests", "has_ci", "ci_ok"]
CI_OK_STATES = {"success", "self", "in_progress", "queued", "pending", "waiting", "requested"}


def api_get(path):
    req = urllib.request.Request(
        f"{API}{path}",
        headers={
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
            "User-Agent": "portfolio-audit",
        },
    )
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        req.add_header("Authorization", f"Bearer {token}")
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                return json.load(resp)
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
            if e.code == 403 and e.headers.get("X-RateLimit-Remaining") == "0":
                raise SystemExit("GitHub API rate limit reached: set GITHUB_TOKEN and retry.")
            if e.code in (429, 500, 502, 503, 504) and attempt < 2:
                time.sleep(5 * (attempt + 1))
                continue
            raise
        except urllib.error.URLError:
            if attempt < 2:
                time.sleep(5 * (attempt + 1))
                continue
            raise


def local_paths():
    skip = {".git", ".Rproj.user", "__pycache__"}
    out = set()
    for p in Path(".").rglob("*"):
        if p.is_file() and not (set(p.parts) & skip):
            out.add(p.as_posix())
    return out


def audit(repo, stack, tier):
    row = {"repo_name": repo, "stack": stack, "tier": tier}
    if repo == SELF:
        exists, branch, license_spdx, description_set, last_push = True, "main", "see LICENSE", True, "this run"
        paths = local_paths()
        ci_status = "self"
    else:
        meta = api_get(f"/repos/{OWNER}/{repo}")
        if meta is None:
            row.update(exists=False, gaps="repository not found", meets_standard=False)
            return row
        exists = True
        branch = meta["default_branch"]
        license_spdx = (meta.get("license") or {}).get("spdx_id") or "none"
        description_set = bool(meta.get("description"))
        last_push = meta.get("pushed_at", "")
        tree = api_get(f"/repos/{OWNER}/{repo}/git/trees/{branch}?recursive=1") or {}
        paths = {t["path"] for t in tree.get("tree", []) if t.get("type") == "blob"}
        ci_status = "none"

    workflows = [p for p in paths if p.startswith(".github/workflows/") and p.endswith((".yml", ".yaml"))]
    if workflows and repo != SELF:
        runs = api_get(f"/repos/{OWNER}/{repo}/actions/runs?branch={branch}&per_page=1") or {}
        latest = (runs.get("workflow_runs") or [None])[0]
        if latest:
            ci_status = latest.get("conclusion") or latest.get("status") or "unknown"

    row.update(
        exists=exists,
        default_branch=branch,
        description_set=description_set,
        license_spdx=license_spdx,
        has_readme="README.md" in paths,
        has_runner=bool(paths & {"scripts/run_all.R", "scripts/run_all.py"}),
        n_result_files=sum(1 for p in paths if p.startswith("results/")),
        has_license=any(p in paths for p in ("LICENSE", "LICENSE.md", "LICENSE.txt")),
        has_citation="CITATION.cff" in paths,
        has_tests=any(p.startswith("tests/") for p in paths),
        has_ci=bool(workflows),
        ci_status=ci_status,
        last_push=last_push,
    )
    row["has_results"] = row["n_result_files"] > 0
    row["ci_ok"] = row["has_ci"] and ci_status in CI_OK_STATES

    checks = REQUIRED + (FLAGSHIP_EXTRA if tier == "flagship" else [])
    if tier == "legacy":
        checks = []
    gaps = [c.replace("has_", "").replace("_ok", " passing") for c in checks if not row[c]]
    row["gaps"] = "; ".join(gaps) if gaps else "none"
    row["meets_standard"] = not gaps
    return row


def main():
    with REGISTRY.open(newline="", encoding="utf-8") as f:
        registry = list(csv.DictReader(f))

    rows = [audit(r["repo_name"], r["stack"], r["tier"]) for r in registry]

    fields = [
        "repo_name", "stack", "tier", "exists", "meets_standard", "gaps",
        "has_readme", "has_runner", "has_results", "n_result_files", "has_license",
        "license_spdx", "has_citation", "has_tests", "has_ci", "ci_status", "ci_ok",
        "description_set", "default_branch", "last_push",
    ]
    OUT_CSV.parent.mkdir(exist_ok=True)
    with OUT_CSV.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields, restval="")
        w.writeheader()
        w.writerows(rows)

    mark = lambda v: "✅" if v is True else ("—" if v in ("", None) else "·")
    stamp = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    lines = [
        "# Portfolio compliance audit",
        "",
        f"Audited {stamp} via the GitHub API against the "
        f"[repository standard](https://github.com/{OWNER}/{OWNER}/blob/main/STANDARDS.md). "
        "Flagship repositories must pass every column; supporting repositories the first four.",
        "",
        "| Repository | Tier | README | Runner | Results | Licence | Citation | Tests | CI | CI status | Gaps |",
        "| :--- | :--- | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :--- | :--- |",
    ]
    for r in rows:
        lines.append(
            f"| [`{r['repo_name']}`](https://github.com/{OWNER}/{r['repo_name']}) | {r['tier']} | "
            + " | ".join(mark(r.get(k, "")) for k in
                         ["has_readme", "has_runner", "has_results", "has_license", "has_citation", "has_tests", "has_ci"])
            + f" | {r.get('ci_status', '')} | {r['gaps']} |"
        )
    OUT_MD.write_text("\n".join(lines) + "\n", encoding="utf-8")

    for tier in ("flagship", "supporting", "legacy"):
        t = [r for r in rows if r["tier"] == tier]
        if t:
            ok = sum(1 for r in t if r["meets_standard"])
            print(f"{tier:<11} {ok}/{len(t)} meet the standard")
    for r in rows:
        if r["tier"] == "flagship" and not r["meets_standard"]:
            print(f"  FLAGSHIP GAP: {r['repo_name']}: {r['gaps']}")
    print(f"Wrote {OUT_CSV} and {OUT_MD}")


if __name__ == "__main__":
    main()
