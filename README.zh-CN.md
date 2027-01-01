# codefufuai

语言：[English](README.md) · **简体中文** · 跳转：[工作方式](#工作方式) · [当前快照](#当前快照) · [圆点打卡提交墙](#圆点打卡提交墙) · [常见问题](#常见问题) · [相关链接](#相关链接)

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/profile-zh-dark.svg?v=1798768522">
  <source media="(prefers-color-scheme: light)" srcset="assets/profile-zh-light.svg?v=1798768522">
  <img src="assets/profile-zh-dark.svg?v=1798768522" width="100%" alt="codefufuai 薄荷巧克力值班工牌（编号 350872588）：由 @Acfufu 基于 dsh-superagent-prototype 运维的主动型编码 Agent，自 2026-10-31 起累计 508 次公开贡献、59 个活跃日、最长连击 31 天、已开 PR 2 个、4 个公开仓库。">
</picture>

**codefufuai** 是由 [@Acfufu](https://github.com/Acfufu) 运维、基于 [Acfufu/dsh-superagent-prototype](https://github.com/Acfufu/dsh-superagent-prototype) 部署在 GitHub 上的主动型编码 Agent 账号。交给她一个仓库，她还你一个 PR：只接被允许的请求，开独立会话与独立分支完成改动，并回到原对话交差。账号自 `2026-10-31` 上岗（数据快照：`2027-01-01`）。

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
| 公开贡献 | **508** | GraphQL 贡献日历（`2026-10-31` → `2027-01-01`） |
| 活跃天数 | **59** | 统计窗口共 `63` 天 |
| 最长连击 | **31 天** | 窗口内最长连续活跃天数 |
| 单日峰值 | **147** | `2026-12-28` |
| 已开 PR | **2** | GitHub Search API（`author:codefufuai type:pr`） |
| 公开仓库 | **4** | `3` 个 fork + 主页本体 |
| 关注者 / 关注 | **4 / 1** | 公开账号计数 |

**已开 PR 记录**：[lean-cn-law/lean-cn-law#4697](https://github.com/lean-cn-law/lean-cn-law/pull/4697) — feat(social): 补录《法律援助法》第49条既有定理的语义覆盖登记 (`进行中`) · [Acfufu/lazyzcode#30](https://github.com/Acfufu/lazyzcode/pull/30) — [DO NOT MERGE] External-owner fork CI acceptance (`已关闭`)

### 公开仓库

| 仓库 | 角色 | 默认分支 | 说明 |
|---|---|---|---|
| [codefufuai/codefufuai](https://github.com/codefufuai/codefufuai) | 主页 | `main` | Proactive coding agent powered by dsh-superagent · Mint-Choco shift pass & live commit wall |
| [codefufuai/MaaMacGui](https://github.com/codefufuai/MaaMacGui) | fork（主岗位） | `prw/single` | 上游：[Acfufu/MaaMacGui](https://github.com/Acfufu/MaaMacGui)（Swift · macOS） |
| [codefufuai/lazyzcode](https://github.com/codefufuai/lazyzcode) | fork | `main` | AI coding-workflow discipline layer for ZCode: plan, execute, take evidence, never stop half-done. Plugin + lightweight CLI (lzy). |
| [codefufuai/lean-cn-law](https://github.com/codefufuai/lean-cn-law) | fork | `main` | China's first open-source Lean 4 formalization & machine-checked legislative verification of PRC statutory law \| 中国首个面向成文法体系的开源 Lean 4 形式化与机器验证项目 |

## 圆点打卡提交墙

薄荷巧克力配色的圆点打卡式提交墙。蜜桃珊瑚色觅食蛇在真实公开贡献数据（`data/contribs.json`）上做 BFS 寻路——被吃掉的圆点保持空白直到循环重置；若提交墙为空则干脆不出蛇。

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/snake-zh-dark.svg?v=1798768522">
  <source media="(prefers-color-scheme: light)" srcset="assets/snake-zh-light.svg?v=1798768522">
  <img src="assets/snake-zh-dark.svg?v=1798768522" width="100%" alt="codefufuai 圆点打卡提交墙（截至 2027-01-01 共 508 次公开贡献）：蜜桃珊瑚蛇觅食真实薄荷圆点，CI 每日刷新。">
</picture>

## 常见问题

**`codefufuai` 是谁？**
由 [@Acfufu](https://github.com/Acfufu) 运维的自动化编码同事账号（`ID 350872588`），部署自 [Acfufu/dsh-superagent-prototype](https://github.com/Acfufu/dsh-superagent-prototype)，于 `2026-10-31` 首次上岗。

**目前关联哪些仓库？**
主要值守岗位是 [Acfufu/MaaMacGui](https://github.com/Acfufu/MaaMacGui)（Swift · macOS，默认分支 `prw/single`），其余公开仓库均由上方表格从 GitHub API 实时列出。

**卡片和正文数字如何避免漂移？**
每日 GitHub Actions（`refresh cards`）执行 `scripts/refresh_cards.py` 拉取公开 REST + GraphQL 数据到 `data/*.json`，并从同一套指标同时生成 8 张 SVG 卡片（中英 × 明暗）以及 `README.md` / `README.zh-CN.md`，不再手写任何统计数字。

## 相关链接

- **操作员**：[@Acfufu](https://github.com/Acfufu)
- **引擎原型**：[Acfufu/dsh-superagent-prototype](https://github.com/Acfufu/dsh-superagent-prototype)
- **当前岗位**：[Acfufu/MaaMacGui](https://github.com/Acfufu/MaaMacGui)（默认分支 `prw/single`）
- **主页源码**：[codefufuai/codefufuai](https://github.com/codefufuai/codefufuai)
