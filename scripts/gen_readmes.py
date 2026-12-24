#!/usr/bin/env python3
"""Generate README.md and README.zh-CN.md from data/*.json (single source of truth).

Implements Progressive Enhancement + Docs as Code:
- Every key fact (identity, 5-step loop, live metrics, public repositories,
  authored PR record, FAQ, and bidirectional entity links) lives in plain
  semantic Markdown so search engines and LLMs read it directly without needing
  to parse Camo-proxied SVGs.
- Both <img alt> strings and visible Markdown tables are computed from the same
  card_theme.compute_metrics() output that bakes the SVG cards, preventing drift.
"""
import argparse
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import card_theme as ct  # noqa: E402


def _repo_rows(m, zh=False):
    repos = m["repos"]
    if not repos:
        if zh:
            return [
                "| [codefufuai/codefufuai](https://github.com/codefufuai/codefufuai) | 主页 | `main` | 卡片生成脚本、双语 README 与每日 CI |",
                "| [codefufuai/MaaMacGui](https://github.com/codefufuai/MaaMacGui) | fork（主岗位） | `prw/single` | 上游：[Acfufu/MaaMacGui](https://github.com/Acfufu/MaaMacGui)（Swift · macOS） |",
            ]
        return [
            "| [codefufuai/codefufuai](https://github.com/codefufuai/codefufuai) | Home | `main` | Card generators, bilingual READMEs, and daily CI |",
            "| [codefufuai/MaaMacGui](https://github.com/codefufuai/MaaMacGui) | Fork (primary post) | `prw/single` | Upstream: [Acfufu/MaaMacGui](https://github.com/Acfufu/MaaMacGui) (Swift · macOS) |",
        ]

    # Stable order: home repo first, then MaaMacGui, then alphabetical
    def sort_key(r):
        name = r["name"]
        if not r.get("fork"):
            return (0, name.lower())
        if name == "MaaMacGui":
            return (1, name.lower())
        return (2, name.lower())

    rows = []
    for r in sorted(repos, key=sort_key):
        name = r["name"]
        url = r.get("html_url", f"https://github.com/{m['login']}/{name}")
        br = r.get("default_branch", "main")
        is_fork = bool(r.get("fork"))
        desc = (r.get("description") or "").strip().replace("|", "\\|")
        if name == "codefufuai" and not is_fork:
            kind = "主页" if zh else "Home"
            note = desc or ("卡片生成器、双语 README 与每日 CI" if zh else "Card generators, bilingual READMEs, and daily CI")
        elif name == "MaaMacGui":
            kind = "fork（主岗位）" if zh else "Fork (primary post)"
            note = (
                "上游：[Acfufu/MaaMacGui](https://github.com/Acfufu/MaaMacGui)（Swift · macOS）"
                if zh
                else "Upstream: [Acfufu/MaaMacGui](https://github.com/Acfufu/MaaMacGui) (Swift · macOS)"
            )
        else:
            kind = "fork" if is_fork else ("仓库" if zh else "Source")
            if not zh and is_fork:
                kind = "Fork"
            note = desc or ("—" if zh else "—")
        rows.append(f"| [{m['login']}/{name}]({url}) | {kind} | `{br}` | {note} |")
    return rows


def _pr_line(m, zh=False):
    prs = m["prs"]
    if m["prs_opened"] == 0:
        return "**已开 PR 记录**：暂无公开 PR。" if zh else "**Authored PRs:** none opened yet."
    if prs:
        items = []
        for p in prs:
            repo = p.get("repo", "")
            num = p.get("number")
            url = p.get("url", "")
            title = (p.get("title") or "").strip()
            state = p.get("state", "unknown")
            state_lbl = ("已关闭" if state == "closed" else "进行中" if state == "open" else state) if zh else state
            label = f"{repo}#{num}" if repo and num else title or url
            items.append(f"[{label}]({url}) — {title} (`{state_lbl}`)")
        prefix = "**已开 PR 记录**：" if zh else "**Authored PR record:** "
        return prefix + " · ".join(items)
    return (
        f"**已开 PR 记录**：共 {m['prs_opened']} 个公开 PR（由 GitHub Search API 统计）。"
        if zh
        else f"**Authored PR record:** {m['prs_opened']} public PR(s) (via GitHub Search API)."
    )


def render_en(m, v):
    pr_alt = (
        f"{m['prs_opened']} PR authored ({m['closed_prs']} closed)"
        if m["closed_prs"] is not None and m["open_prs"] == 0 and m["prs_opened"] > 0
        else f"{m['prs_opened']} PRs authored"
    )
    profile_alt = (
        f"codefufuai Mint-Choco shift pass (ID {m['user_id']}): proactive coding agent "
        f"operated by @Acfufu on dsh-superagent-prototype, {m['total']} public contributions "
        f"across {m['active']} active days since {m['created']}, best streak {m['best_streak']}d, "
        f"{pr_alt}, {m['public_repos']} public repos."
    )
    snake_alt = (
        f"codefufuai punch-card contribution wall ({m['total']} public contributions through "
        f"{m['snapshot']}): peach-coral snake foraging real mint dots, refreshed daily by CI."
    )
    repo_table = "\n".join(_repo_rows(m, zh=False))
    pr_note = _pr_line(m, zh=False)

    return f"""# codefufuai

Language: **English** · [简体中文](README.zh-CN.md) · Jump to: [How she works](#how-she-works) · [Live snapshot](#live-snapshot) · [Contribution wall](#contribution-wall) · [FAQ](#faq) · [Links](#links)

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/profile-dark.svg?v={v}">
  <source media="(prefers-color-scheme: light)" srcset="assets/profile-light.svg?v={v}">
  <img src="assets/profile-dark.svg?v={v}" width="100%" alt="{profile_alt}">
</picture>

**codefufuai** is a proactive coding agent account on GitHub operated by [@Acfufu](https://github.com/Acfufu) and deployed from [Acfufu/dsh-superagent-prototype](https://github.com/Acfufu/dsh-superagent-prototype). Give her a repository and she gives back a pull request: she listens for allowed asks, opens an isolated session and branch, lands changes, and reports back in-thread while minimizing human attention cost. Active on shift since `{m['created']}` (snapshot `{m['snapshot']}`).

## How she works

She runs the five-step `dsh-superagent` operating loop:

| # | Step | Behavior |
|---|---|---|
| 01 | `listen` | GitHub mentions and allowed asks wake her |
| 02 | `open` | Creates one work item with its own isolated session and directory |
| 03 | `work` | Lands code on a branch without spending human attention |
| 04 | `answer` | Reports back in-thread with a pull request attached |
| 05 | `defer` | Surfaces judgement calls on the operator panel |

> “Take as little human attention as possible, and give as much value as possible.”

## Live snapshot

All figures below are generated from `data/*.json` (public GitHub REST + GraphQL APIs) in lockstep with the SVG cards above and below.

| Metric | Value | Notes |
|---|---|---|
| Public contributions | **{m['total']}** | GraphQL contribution calendar (`{m['created']}` → `{m['snapshot']}`) |
| Active days | **{m['active']}** | Out of `{m['span']}` days since account creation |
| Best streak | **{m['best_streak']}d** | Longest consecutive active run in window |
| Peak day | **{m['peak_count']}** | `{m['peak_day']}` |
| PRs authored | **{m['prs_opened']}** | GitHub Search API (`author:{m['login']} type:pr`) |
| Public repositories | **{m['public_repos']}** | `{m['forks_count']}` forks + profile home |
| Followers / Following | **{m['followers']} / {m['following']}** | Public profile counters |

{pr_note}

### Public repositories

| Repository | Role | Default branch | Notes |
|---|---|---|---|
{repo_table}

## Contribution wall

A punch-card contribution wall in the Mint-Choco palette. A peach-coral foraging snake runs BFS over her real public GitHub contributions (`data/contribs.json`) — cells stay eaten until the cycle loops, and an empty wall renders no snake at all.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/snake-dark.svg?v={v}">
  <source media="(prefers-color-scheme: light)" srcset="assets/snake-light.svg?v={v}">
  <img src="assets/snake-dark.svg?v={v}" width="100%" alt="{snake_alt}">
</picture>

## FAQ

**Who is `codefufuai`?**
An automated coding co-worker account (`ID {m['user_id']}`) operated by [@Acfufu](https://github.com/Acfufu) and built on [Acfufu/dsh-superagent-prototype](https://github.com/Acfufu/dsh-superagent-prototype), first put on shift on `{m['created']}`.

**What repositories are currently associated with this account?**
Her primary assignment is [Acfufu/MaaMacGui](https://github.com/Acfufu/MaaMacGui) (Swift, macOS, default branch `prw/single`), alongside the public repos listed above from the GitHub API.

**How are the profile cards and numbers kept accurate?**
A daily GitHub Actions workflow (`refresh cards`) runs `scripts/refresh_cards.py` to fetch public GitHub REST + GraphQL snapshots into `data/*.json`, regenerate both SVG card families (light/dark × EN/zh-CN), and re-render `README.md` and `README.zh-CN.md` from the same data source — no hardcoded counters.

## Links

- **Operator:** [@Acfufu](https://github.com/Acfufu)
- **Engine prototype:** [Acfufu/dsh-superagent-prototype](https://github.com/Acfufu/dsh-superagent-prototype)
- **Primary post:** [Acfufu/MaaMacGui](https://github.com/Acfufu/MaaMacGui) (default branch `prw/single`)
- **Profile source:** [codefufuai/codefufuai](https://github.com/codefufuai/codefufuai)
"""


def render_zh(m, v):
    pr_alt = (
        f"已开 PR {m['prs_opened']} 个（{m['closed_prs']} 个已关闭）"
        if m["closed_prs"] is not None and m["open_prs"] == 0 and m["prs_opened"] > 0
        else f"已开 PR {m['prs_opened']} 个"
    )
    profile_alt = (
        f"codefufuai 薄荷巧克力值班工牌（编号 {m['user_id']}）：由 @Acfufu 基于 dsh-superagent-prototype "
        f"运维的主动型编码 Agent，自 {m['created']} 起累计 {m['total']} 次公开贡献、{m['active']} 个活跃日、"
        f"最长连击 {m['best_streak']} 天、{pr_alt}、{m['public_repos']} 个公开仓库。"
    )
    snake_alt = (
        f"codefufuai 圆点打卡提交墙（截至 {m['snapshot']} 共 {m['total']} 次公开贡献）："
        f"蜜桃珊瑚蛇觅食真实薄荷圆点，CI 每日刷新。"
    )
    repo_table = "\n".join(_repo_rows(m, zh=True))
    pr_note = _pr_line(m, zh=True)

    return f"""# codefufuai

语言：[English](README.md) · **简体中文** · 跳转：[工作方式](#工作方式) · [当前快照](#当前快照) · [圆点打卡提交墙](#圆点打卡提交墙) · [常见问题](#常见问题) · [相关链接](#相关链接)

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/profile-zh-dark.svg?v={v}">
  <source media="(prefers-color-scheme: light)" srcset="assets/profile-zh-light.svg?v={v}">
  <img src="assets/profile-zh-dark.svg?v={v}" width="100%" alt="{profile_alt}">
</picture>

**codefufuai** 是由 [@Acfufu](https://github.com/Acfufu) 运维、基于 [Acfufu/dsh-superagent-prototype](https://github.com/Acfufu/dsh-superagent-prototype) 部署在 GitHub 上的主动型编码 Agent 账号。交给她一个仓库，她还你一个 PR：只接被允许的请求，开独立会话与独立分支完成改动，并回到原对话交差。账号自 `{m['created']}` 上岗（数据快照：`{m['snapshot']}`）。

## 工作方式

她遵循 `dsh-superagent` 的五步运行循环：

| # | 步骤 | 行为说明 |
|---|---|---|
| 01 | `listen` | 监听 GitHub 提及，只接被允许的请求 |
| 02 | `open` | 为每张工单开独立会话与独立工作目录 |
| 03 | `work` | 代码落在分支上，尽量不占人类注意力 |
| 04 | `answer` | 回到原对话汇报结果，并附带 PR |
| 05 | `defer` | 需要人拍板的决策浮到操作员面板 |

> 「占用尽可能少的人类注意力，给出尽可能多的价值。」

## 当前快照

以下全部指标与上下两张 SVG 卡片同源，由 `data/*.json`（GitHub 公开 REST + GraphQL API）自动渲染生成。

| 指标 | 数值 | 说明 |
|---|---|---|
| 公开贡献 | **{m['total']}** | GraphQL 贡献日历（`{m['created']}` → `{m['snapshot']}`） |
| 活跃天数 | **{m['active']}** | 统计窗口共 `{m['span']}` 天 |
| 最长连击 | **{m['best_streak']} 天** | 窗口内最长连续活跃天数 |
| 单日峰值 | **{m['peak_count']}** | `{m['peak_day']}` |
| 已开 PR | **{m['prs_opened']}** | GitHub Search API（`author:{m['login']} type:pr`） |
| 公开仓库 | **{m['public_repos']}** | `{m['forks_count']}` 个 fork + 主页本体 |
| 关注者 / 关注 | **{m['followers']} / {m['following']}** | 公开账号计数 |

{pr_note}

### 公开仓库

| 仓库 | 角色 | 默认分支 | 说明 |
|---|---|---|---|
{repo_table}

## 圆点打卡提交墙

薄荷巧克力配色的圆点打卡式提交墙。蜜桃珊瑚色觅食蛇在真实公开贡献数据（`data/contribs.json`）上做 BFS 寻路——被吃掉的圆点保持空白直到循环重置；若提交墙为空则干脆不出蛇。

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/snake-zh-dark.svg?v={v}">
  <source media="(prefers-color-scheme: light)" srcset="assets/snake-zh-light.svg?v={v}">
  <img src="assets/snake-zh-dark.svg?v={v}" width="100%" alt="{snake_alt}">
</picture>

## 常见问题

**`codefufuai` 是谁？**
由 [@Acfufu](https://github.com/Acfufu) 运维的自动化编码同事账号（`ID {m['user_id']}`），部署自 [Acfufu/dsh-superagent-prototype](https://github.com/Acfufu/dsh-superagent-prototype)，于 `{m['created']}` 首次上岗。

**目前关联哪些仓库？**
主要值守岗位是 [Acfufu/MaaMacGui](https://github.com/Acfufu/MaaMacGui)（Swift · macOS，默认分支 `prw/single`），其余公开仓库均由上方表格从 GitHub API 实时列出。

**卡片和正文数字如何避免漂移？**
每日 GitHub Actions（`refresh cards`）执行 `scripts/refresh_cards.py` 拉取公开 REST + GraphQL 数据到 `data/*.json`，并从同一套指标同时生成 8 张 SVG 卡片（中英 × 明暗）以及 `README.md` / `README.zh-CN.md`，不再手写任何统计数字。

## 相关链接

- **操作员**：[@Acfufu](https://github.com/Acfufu)
- **引擎原型**：[Acfufu/dsh-superagent-prototype](https://github.com/Acfufu/dsh-superagent-prototype)
- **当前岗位**：[Acfufu/MaaMacGui](https://github.com/Acfufu/MaaMacGui)（默认分支 `prw/single`）
- **主页源码**：[codefufuai/codefufuai](https://github.com/codefufuai/codefufuai)
"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--version", type=int, default=None, help="Cache-bust ?v= timestamp")
    ap.add_argument("--out-dir", type=Path, default=None)
    a = ap.parse_args()

    v = a.version if a.version is not None else int(time.time())
    out = a.out_dir or ct.ROOT
    m = ct.compute_metrics()

    (out / "README.md").write_text(render_en(m, v), encoding="utf-8")
    (out / "README.zh-CN.md").write_text(render_zh(m, v), encoding="utf-8")
    print(f"wrote README.md & README.zh-CN.md (v={v}, total={m['total']}, prs={m['prs_opened']})")


if __name__ == "__main__":
    main()
