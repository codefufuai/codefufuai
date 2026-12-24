#!/usr/bin/env python3
"""Shared Mint-Choco design tokens, embedded font loader, and SSOT metric computation.

Every generator (gen_codefufuai_card.py, gen_snake_card.py, gen_readmes.py) reads
its palette and live metrics from here so the SVGs, Markdown prose, tables, and
<img alt> strings never drift apart.
"""
import getpass
import json
import tempfile
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
ASSETS = ROOT / "assets"
CACHE = Path(tempfile.gettempdir()) / f"dahan-replica-cache-{getpass.getuser()}"
REPO_CACHE = ASSETS / "gen-cache"

# Mint-Choco palette sampled from the resident mint-choco-miku sprite
# and tuned for WCAG readability on GitHub's light (#ffffff) / dark (#0d1117) canvases.
LIGHT = {
    "paper": "#fcf7f0",
    "paper_2": "#f4ebe0",
    "stripe": "#8ad3cf",
    "stripe_ink": "#3c1f1b",
    "border": "#d8c2b0",
    "ink": "#441f1a",
    "muted": "#6e524a",
    "mint": "#247d78",
    "peach": "#c95b3e",
    "slot_bg": "#ffffff",
    "acc": "#8c5a2b",
    "snake": ("#f2a58c", "#df7f65", "#c95b3e"),
    "snake_tail": ("#c47c6a", "#a38379"),
    "HM": ["#efe4d8", "#cbe8e2", "#8fd2cc", "#4aa9a3", "#247d78"],
}

DARK = {
    "paper": "#1b1514",
    "paper_2": "#241b19",
    "stripe": "#244749",
    "stripe_ink": "#d9f3ea",
    "border": "#4a3732",
    "ink": "#f7ece0",
    "muted": "#b9a096",
    "mint": "#89d8d3",
    "peach": "#f2aa93",
    "slot_bg": "#0d1117",
    "acc": "#f0c97a",
    "snake": ("#ffe0d6", "#f7b59f", "#e88f74"),
    "snake_tail": ("#c47c6a", "#8d6259"),
    "HM": ["#29201d", "#1e4242", "#2d6b69", "#52a6a1", "#89d8d3"],
}

SANS = (
    "-apple-system,BlinkMacSystemFont,'Segoe UI','PingFang SC',"
    "'Hiragino Sans GB','Microsoft YaHei','Noto Sans CJK SC',Helvetica,Arial,sans-serif"
)
MONO = "'Plex',ui-monospace,'SF Mono',Menlo,Consolas,monospace"


def esc(s):
    return (
        str(s)
        .replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )


def font_face_css():
    """Embed the Latin Plex monospace subset from cache (Camo blocks external font loads)."""
    parts = []
    for weight, name in (("normal", "reg"), ("bold", "bold")):
        for base in (REPO_CACHE, CACHE):
            p = base / f"plex-{name}.b64"
            if p.exists():
                b64 = p.read_text().strip()
                parts.append(
                    f"@font-face{{font-family:'Plex';font-style:normal;"
                    f"font-weight:{weight};"
                    f"src:url(data:font/truetype;base64,{b64}) format('truetype');}}"
                )
                break
    return "".join(parts)


def load_json(path, default=None):
    p = Path(path)
    if not p.exists():
        return default
    return json.loads(p.read_text(encoding="utf-8"))


def compute_metrics(data_dir=None, stats_override=None):
    """Return a single normalized dict shared by SVGs and Markdown templates."""
    ddir = Path(data_dir) if data_dir else DATA
    cal_env = load_json(ddir / "contribs.json")
    user = load_json(ddir / "user.json") or {}
    stats = stats_override if stats_override is not None else (load_json(ddir / "stats.json") or {})
    repos_raw = load_json(ddir / "repos.json") or []

    if cal_env and "data" in cal_env:
        u_node = cal_env["data"]["user"]
        created_iso = u_node["createdAt"][:10]
        cal = u_node["contributionsCollection"]["contributionCalendar"]
        cal_days = {
            d["date"][:10]: d.get("contributionCount", 0)
            for w in cal.get("weeks", [])
            for d in w.get("contributionDays", [])
        }
        cal_total = cal.get("totalContributions", sum(cal_days.values()))
    else:
        created_iso = (user.get("created_at") or "2026-10-31")[:10]
        cal_days = {}
        cal_total = 0

    created_d = date.fromisoformat(created_iso)
    snapshot_d = max((date.fromisoformat(k) for k in cal_days), default=created_d)
    window_days = {}
    cur = created_d
    while cur <= snapshot_d:
        window_days[cur.isoformat()] = cal_days.get(cur.isoformat(), 0)
        cur += timedelta(days=1)

    ordered = sorted(window_days)
    best_streak = run = 0
    for k in ordered:
        run = run + 1 if window_days[k] > 0 else 0
        best_streak = max(best_streak, run)

    cur_streak = 0
    for k in reversed(ordered):
        if window_days[k] > 0:
            cur_streak += 1
        elif k == snapshot_d.isoformat():
            # Today in the snapshot may still be rolling; allow streak ending yesterday.
            continue
        else:
            break

    peak_day = max(ordered, key=lambda k: window_days[k]) if ordered else created_iso
    peak_count = window_days.get(peak_day, 0)

    public_repos = user.get("public_repos", len(repos_raw) or 3)
    forks_count = sum(1 for r in repos_raw if r.get("fork")) if repos_raw else max(public_repos - 1, 0)

    prs_opened = int(stats.get("prs_opened", 0))
    prs_list = stats.get("prs") or []
    open_prs = sum(1 for p in prs_list if p.get("state") == "open") if prs_list else None
    closed_prs = sum(1 for p in prs_list if p.get("state") == "closed") if prs_list else None

    return {
        "login": user.get("login", "codefufuai"),
        "name": user.get("name", "Codefufuai"),
        "user_id": user.get("id", 350872588),
        "created": created_iso,
        "snapshot": snapshot_d.isoformat(),
        "total": cal_total,
        "active": sum(1 for v in window_days.values() if v > 0),
        "span": len(window_days),
        "best_streak": best_streak,
        "cur_streak": cur_streak,
        "peak_day": peak_day,
        "peak_count": peak_count,
        "prs_opened": prs_opened,
        "prs": prs_list,
        "open_prs": open_prs,
        "closed_prs": closed_prs,
        "public_repos": public_repos,
        "forks_count": forks_count,
        "followers": user.get("followers", 0),
        "following": user.get("following", 0),
        "repos": repos_raw,
        "cal_days": cal_days,
    }
