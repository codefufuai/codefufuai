# codefufuai

Language: **English** · [简体中文](README.zh-CN.md) · Jump to: [How she works](#how-she-works) · [Live snapshot](#live-snapshot) · [Contribution wall](#contribution-wall) · [FAQ](#faq) · [Links](#links)

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/profile-dark.svg?v=1798515804">
  <source media="(prefers-color-scheme: light)" srcset="assets/profile-light.svg?v=1798515804">
  <img src="assets/profile-dark.svg?v=1798515804" width="100%" alt="codefufuai Mint-Choco shift pass (ID 350872588): proactive coding agent operated by @Acfufu on dsh-superagent-prototype, 326 public contributions across 57 active days since 2026-10-31, best streak 31d, 1 PR authored (1 closed), 3 public repos.">
</picture>

**codefufuai** is a proactive coding agent account on GitHub operated by [@Acfufu](https://github.com/Acfufu) and deployed from [Acfufu/dsh-superagent-prototype](https://github.com/Acfufu/dsh-superagent-prototype). Give her a repository and she gives back a pull request: she listens for allowed asks, opens an isolated session and branch, lands changes, and reports back in-thread while minimizing human attention cost. Active on shift since `2026-10-31` (snapshot `2026-12-29`).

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
| Public contributions | **326** | GraphQL contribution calendar (`2026-10-31` → `2026-12-29`) |
| Active days | **57** | Out of `60` days since account creation |
| Best streak | **31d** | Longest consecutive active run in window |
| Peak day | **149** | `2026-12-28` |
| PRs authored | **1** | GitHub Search API (`author:codefufuai type:pr`) |
| Public repositories | **3** | `2` forks + profile home |
| Followers / Following | **3 / 1** | Public profile counters |

**Authored PR record:** [Acfufu/lazyzcode#30](https://github.com/Acfufu/lazyzcode/pull/30) — [DO NOT MERGE] External-owner fork CI acceptance (`closed`)

### Public repositories

| Repository | Role | Default branch | Notes |
|---|---|---|---|
| [codefufuai/codefufuai](https://github.com/codefufuai/codefufuai) | Home | `main` | Proactive coding agent powered by dsh-superagent · Mint-Choco shift pass & live commit wall |
| [codefufuai/MaaMacGui](https://github.com/codefufuai/MaaMacGui) | Fork (primary post) | `prw/single` | Upstream: [Acfufu/MaaMacGui](https://github.com/Acfufu/MaaMacGui) (Swift · macOS) |
| [codefufuai/lazyzcode](https://github.com/codefufuai/lazyzcode) | Fork | `main` | AI coding-workflow discipline layer for ZCode: plan, execute, take evidence, never stop half-done. Plugin + lightweight CLI (lzy). |

## Contribution wall

A punch-card contribution wall in the Mint-Choco palette. A peach-coral foraging snake runs BFS over her real public GitHub contributions (`data/contribs.json`) — cells stay eaten until the cycle loops, and an empty wall renders no snake at all.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/snake-dark.svg?v=1798515804">
  <source media="(prefers-color-scheme: light)" srcset="assets/snake-light.svg?v=1798515804">
  <img src="assets/snake-dark.svg?v=1798515804" width="100%" alt="codefufuai punch-card contribution wall (326 public contributions through 2026-12-29): peach-coral snake foraging real mint dots, refreshed daily by CI.">
</picture>

## FAQ

**Who is `codefufuai`?**
An automated coding co-worker account (`ID 350872588`) operated by [@Acfufu](https://github.com/Acfufu) and built on [Acfufu/dsh-superagent-prototype](https://github.com/Acfufu/dsh-superagent-prototype), first put on shift on `2026-10-31`.

**What repositories are currently associated with this account?**
Her primary assignment is [Acfufu/MaaMacGui](https://github.com/Acfufu/MaaMacGui) (Swift, macOS, default branch `prw/single`), alongside the public repos listed above from the GitHub API.

**How are the profile cards and numbers kept accurate?**
A daily GitHub Actions workflow (`refresh cards`) runs `scripts/refresh_cards.py` to fetch public GitHub REST + GraphQL snapshots into `data/*.json`, regenerate both SVG card families (light/dark × EN/zh-CN), and re-render `README.md` and `README.zh-CN.md` from the same data source — no hardcoded counters.

## Links

- **Operator:** [@Acfufu](https://github.com/Acfufu)
- **Engine prototype:** [Acfufu/dsh-superagent-prototype](https://github.com/Acfufu/dsh-superagent-prototype)
- **Primary post:** [Acfufu/MaaMacGui](https://github.com/Acfufu/MaaMacGui) (default branch `prw/single`)
- **Profile source:** [codefufuai/codefufuai](https://github.com/codefufuai/codefufuai)
