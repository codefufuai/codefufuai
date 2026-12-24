#!/usr/bin/env python3
"""Refresh all of codefufuai's cards and bilingual READMEs from live public GitHub data.

Single-source pipeline (Docs as Code):
1. Fetch public contribution wall (GraphQL contributionCalendar) → data/contribs.json
2. Fetch authored PR count + recent summary (Search API) → data/stats.json
3. Fetch public profile facts (REST /users/{owner}) → data/user.json
4. Fetch public repo list (REST /users/{owner}/repos) → data/repos.json
5. Regenerate Mint-Choco Duty Badge (4 SVGs) + Punch-Card Snake (4 SVGs)
6. Regenerate README.md and README.zh-CN.md from the same data/*.json snapshot
"""
import json
import os
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
HERE = Path(__file__).resolve().parent

CALENDAR_QUERY = (
    "query($l:String!){user(login:$l){createdAt "
    "contributionsCollection{contributionCalendar{totalContributions "
    "weeks{contributionDays{date contributionCount color}}}}}}"
)


def gh(*args):
    r = subprocess.run(["gh", *args], check=True, capture_output=True, text=True)
    return r.stdout


def main():
    owner = os.environ.get("GITHUB_REPOSITORY_OWNER", "codefufuai")
    DATA.mkdir(parents=True, exist_ok=True)

    cal = gh("api", "graphql", "-f", f"query={CALENDAR_QUERY}", "-f", f"l={owner}")
    (DATA / "contribs.json").write_text(cal, encoding="utf-8")

    # Search API: single request for total_count + up to 5 latest authored PRs
    res = json.loads(gh("api", f"search/issues?q=author:{owner}+type:pr&sort=created&order=desc&per_page=5"))
    prs = []
    for item in res.get("items", []):
        repo_url = item.get("repository_url", "")
        repo_name = "/".join(repo_url.rstrip("/").split("/")[-2:]) if repo_url else ""
        prs.append({
            "number": item.get("number"),
            "title": item.get("title", ""),
            "state": item.get("state", "unknown"),
            "url": item.get("html_url", ""),
            "repo": repo_name,
        })
    stats = {"prs_opened": res["total_count"], "prs": prs}
    (DATA / "stats.json").write_text(json.dumps(stats, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    # REST profile facts
    (DATA / "user.json").write_text(gh("api", f"users/{owner}"), encoding="utf-8")

    # REST public repositories (compact, deterministic fields)
    raw_repos = json.loads(gh("api", f"users/{owner}/repos?per_page=100&sort=updated"))
    repos = [
        {
            "name": r["name"],
            "fork": bool(r.get("fork")),
            "description": r.get("description"),
            "language": r.get("language"),
            "default_branch": r.get("default_branch", "main"),
            "html_url": r.get("html_url"),
        }
        for r in raw_repos
        if not r.get("private")
    ]
    repos.sort(key=lambda r: (bool(r["fork"]), r["name"].lower()))
    (DATA / "repos.json").write_text(json.dumps(repos, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    v = int(time.time())
    subprocess.run([sys.executable, str(HERE / "gen_codefufuai_card.py")], check=True)
    subprocess.run([sys.executable, str(HERE / "gen_snake_card.py")], check=True)
    subprocess.run([sys.executable, str(HERE / "gen_readmes.py"), "--version", str(v)], check=True)

    total = json.loads(cal)["data"]["user"]["contributionsCollection"]["contributionCalendar"]["totalContributions"]
    print(f"refreshed: wall total={total}, prs_opened={stats['prs_opened']}, repos={len(repos)}, v={v}")


if __name__ == "__main__":
    main()
