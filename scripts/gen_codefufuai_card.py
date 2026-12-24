#!/usr/bin/env python3
"""Generate assets/profile{,-zh}-{dark,light}.svg — Mint-Choco Duty Badge.

A lanyard shift pass for @codefufuai built directly around the mint-choco-miku
resident sprite palette (cream paper / dark mocha, mint-aqua header stripe,
peach-coral AI STAFF stamp, dashed tear-off perforation, and a 5-KPI stub).

Motion:
- The 10-frame sprite loop runs via pure CSS @keyframes with steps(1, end),
  NOT SMIL <animate>, so @media (prefers-reduced-motion: reduce) genuinely
  freezes her on frame 0 in browsers while remaining 100% Camo static-safe.
- --freeze K pins step K of STEPS at t=0 for headless Chrome motion forensics.

Data:
- All metrics come from card_theme.compute_metrics() (data/*.json) so the SVG
  badge, the snake card, and the bilingual Markdown READMEs stay in sync.
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import card_theme as ct  # noqa: E402
from pet_frames import BOX, PNGS, STEPS  # noqa: E402

W = 960
H = 382
CARD_X, CARD_Y, CARD_W, CARD_H, R = 8, 6, 944, 370, 22
STRIPE_H = 54
PERF_Y = 278

PET_LOOP_MS = sum(ms for _, ms in STEPS)
PET_LOOP_S = PET_LOOP_MS / 1000.0

STR = {
    "en": dict(
        aria=(
            "codefufuai Mint-Choco shift pass (ID {uid}): proactive coding agent "
            "operated by @Acfufu, {total} contributions across {active} active days, "
            "best streak {best} days, {prs} PRs authored, {repos} public repos."
        ),
        pass_type="AGENT SHIFT PASS · NO. {uid}",
        status="ON SHIFT",
        role="Proactive Coding Agent · Give her a repo, she gives back a PR.",
        summary="Operated by @Acfufu on dsh-superagent-prototype · isolated sessions & branches.",
        born="BORN {created}",
        stamp="AI STAFF",
        facts=(
            ("OPERATOR", "@Acfufu"),
            ("ENGINE", "dsh-superagent"),
            ("PRIMARY POST", "Acfufu/MaaMacGui"),
            ("DEFAULT BRANCH", "prw/single"),
        ),
        kpis=("CONTRIBUTIONS", "ACTIVE DAYS", "BEST STREAK", "PRS AUTHORED", "PUBLIC REPOS"),
        sub_since="since {created}",
        sub_span="of {span}d window",
        sub_streak="consecutive days",
        sub_pr_zero="awaiting first PR",
        sub_pr_mixed="{open} open · {closed} closed",
        sub_pr_all_closed="{closed} closed (CI check)",
        sub_pr_count="authored on GitHub",
        sub_repos="{forks} forks + home",
    ),
    "zh": dict(
        aria=(
            "codefufuai 薄荷巧克力值班工牌（编号 {uid}）：由 @Acfufu 运维的主动型编码 Agent，"
            "累计 {total} 次公开贡献、{active} 个活跃日、最长连击 {best} 天、"
            "已开 {prs} 个 PR、{repos} 个公开仓库。"
        ),
        pass_type="AI 同事值班工牌 · NO. {uid}",
        status="值班中",
        role="主动型编码 Agent · 交给她一个仓库，她还你一个 PR。",
        summary="由 @Acfufu 基于 dsh-superagent-prototype 部署 · 独立会话与独立分支。",
        born="入职 {created}",
        stamp="AI 员工",
        facts=(
            ("操作员", "@Acfufu"),
            ("引擎原型", "dsh-superagent"),
            ("当前岗位", "Acfufu/MaaMacGui"),
            ("默认分支", "prw/single"),
        ),
        kpis=("公开贡献", "活跃天数", "最长连击", "已开 PR", "公开仓库"),
        sub_since="自 {created}",
        sub_span="窗口共 {span} 天",
        sub_streak="连续活跃天数",
        sub_pr_zero="等待首个 PR",
        sub_pr_mixed="{open} 进行中 · {closed} 已关",
        sub_pr_all_closed="{closed} 已关闭（验收）",
        sub_pr_count="GitHub 公开记录",
        sub_repos="{forks} 个 fork + 本体",
    ),
}


def build_pet_keyframes():
    """Emit CSS @keyframes for discrete frame swapping across the STEPS timeline."""
    rules = []
    # Map each step index to its start percentage in [0, 100)
    cum = 0
    step_pcts = []
    for fi, ms in STEPS:
        step_pcts.append((cum / PET_LOOP_MS * 100.0, fi))
        cum += ms

    for fi in range(len(PNGS)):
        stops = []
        last_val = None
        for pct, sfi in step_pcts:
            val = 1 if sfi == fi else 0
            if val != last_val:
                stops.append(f"{pct:.3f}%{{opacity:{val};}}")
                last_val = val
        if not stops:
            continue
        first_val = 1 if step_pcts[0][1] == fi else 0
        stops.append(f"100%{{opacity:{first_val};}}")
        kf = "".join(stops)
        rules.append(f"@keyframes pf{fi}{{{kf}}}")
        rules.append(
            f".pf{fi}{{opacity:{first_val};"
            f"animation:pf{fi} {PET_LOOP_S:.2f}s steps(1,end) infinite;}}"
        )
    return "\n".join(rules)


def pr_subtitle(m, T):
    if m["prs_opened"] == 0:
        return T["sub_pr_zero"]
    if m["open_prs"] is not None and m["closed_prs"] is not None:
        if m["open_prs"] == 0 and m["closed_prs"] > 0:
            return T["sub_pr_all_closed"].format(closed=m["closed_prs"])
        return T["sub_pr_mixed"].format(open=m["open_prs"], closed=m["closed_prs"])
    return T["sub_pr_count"]


def build(theme, zh=False, freeze=None, metrics=None):
    C = ct.LIGHT if theme == "light" else ct.DARK
    T = STR["zh"] if zh else STR["en"]
    m = metrics if metrics is not None else ct.compute_metrics()

    aria = T["aria"].format(
        uid=m["user_id"],
        total=m["total"],
        active=m["active"],
        best=m["best_streak"],
        prs=m["prs_opened"],
        repos=m["public_repos"],
    )

    freeze_css = ""
    if freeze is not None:
        k = freeze % len(STEPS)
        neg_s = sum(ms for _, ms in STEPS[:k]) / 1000.0
        freeze_css = (
            f".pf{{animation-play-state:paused !important;"
            f"animation-delay:-{neg_s:.3f}s !important;}}"
        )

    css = f"""{ct.font_face_css()}
.pt-pass {{ font-family:{ct.MONO}; font-size:12px; font-weight:700; fill:{C["stripe_ink"]}; letter-spacing:1.2px; }}
.pt-pill {{ font-family:{ct.MONO}; font-size:11px; font-weight:700; fill:{C["ink"]}; letter-spacing:0.8px; }}
.pt-name {{ font-family:{ct.SANS}; font-size:36px; font-weight:800; fill:{C["ink"]}; letter-spacing:-0.8px; }}
.pt-role {{ font-family:{ct.SANS}; font-size:15px; font-weight:700; fill:{C["mint"]}; }}
.pt-sum  {{ font-family:{ct.SANS}; font-size:13.5px; font-weight:400; fill:{C["muted"]}; }}
.pt-born {{ font-family:{ct.MONO}; font-size:10.5px; font-weight:700; fill:{C["muted"]}; letter-spacing:0.6px; }}
.pt-stmp {{ font-family:{ct.MONO}; font-size:10.5px; font-weight:800; fill:{C["peach"]}; letter-spacing:0.8px; }}
.pt-fk   {{ font-family:{ct.MONO}; font-size:10.5px; font-weight:700; fill:{C["muted"]}; letter-spacing:0.8px; }}
.pt-fv   {{ font-family:{ct.SANS}; font-size:13.5px; font-weight:600; fill:{C["ink"]}; }}
.pt-kl   {{ font-family:{ct.MONO}; font-size:10.5px; font-weight:700; fill:{C["muted"]}; letter-spacing:0.9px; }}
.pt-kn   {{ font-family:{ct.SANS}; font-size:30px; font-weight:800; fill:{C["ink"]}; font-variant-numeric:tabular-nums; }}
.pt-ks   {{ font-family:{ct.SANS}; font-size:11.5px; font-weight:500; fill:{C["mint"]}; }}
{build_pet_keyframes()}
{freeze_css}
@media (prefers-reduced-motion: reduce) {{
  .pf {{ animation:none !important; opacity:0; }}
  .pf0 {{ opacity:1; }}
}}
"""

    # Pet layout inside dashed photo box (x=36..204, y=80..254)
    pw, ph = 128, round(128 * BOX[1] / BOX[0])
    px = 36 + (168 - pw) // 2
    py = 86 + (142 - ph) // 2

    pet_imgs = []
    for fi, b64 in enumerate(PNGS):
        pet_imgs.append(
            f'<image class="pf pf{fi}" x="{px}" y="{py}" width="{pw}" height="{ph}" '
            f'image-rendering="pixelated" href="data:image/png;base64,{b64}"/>'
        )

    # 2x2 fact block
    fx_cols = (238, 558)
    fy_rows = (212, 240)
    fact_els = []
    for idx, (lbl, val) in enumerate(T["facts"]):
        col = fx_cols[idx % 2]
        row = fy_rows[idx // 2]
        fact_els.append(
            f'<text class="pt-fk" x="{col}" y="{row}">{ct.esc(lbl)}</text>'
            f'<text class="pt-fv" x="{col + 124}" y="{row}">{ct.esc(val)}</text>'
        )

    # 5-column KPI stub
    centers = (108, 294, 480, 666, 852)
    streak_unit = "天" if zh else "d"
    kvals = (
        str(m["total"]),
        str(m["active"]),
        f'{m["best_streak"]}{streak_unit}',
        str(m["prs_opened"]),
        str(m["public_repos"]),
    )
    ksubs = (
        T["sub_since"].format(created=m["created"]),
        T["sub_span"].format(span=m["span"]),
        T["sub_streak"],
        pr_subtitle(m, T),
        T["sub_repos"].format(forks=m["forks_count"]),
    )
    kpi_els = []
    for cx, lab, val, sub in zip(centers, T["kpis"], kvals, ksubs):
        kpi_els.append(
            f'<text class="pt-kl" x="{cx}" y="305" text-anchor="middle">{ct.esc(lab)}</text>'
            f'<text class="pt-kn" x="{cx}" y="338" text-anchor="middle">{ct.esc(val)}</text>'
            f'<text class="pt-ks" x="{cx}" y="358" text-anchor="middle">{ct.esc(sub)}</text>'
        )

    pill_w = 104 if zh else 108
    pill_x = CARD_X + CARD_W - 26 - pill_w
    stamp_cx, stamp_cy = 186, 84

    svg = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" '
        f'role="img" aria-label="{ct.esc(aria)}">',
        f"<style>{css}</style>",
        "<defs>",
        f'<clipPath id="cardClip"><rect x="{CARD_X}" y="{CARD_Y}" width="{CARD_W}" '
        f'height="{CARD_H}" rx="{R}"/></clipPath>',
        "</defs>",
        # Clipped card layers (body, header stripe, stub)
        '<g clip-path="url(#cardClip)">',
        f'<rect x="{CARD_X}" y="{CARD_Y}" width="{CARD_W}" height="{CARD_H}" fill="{C["paper"]}"/>',
        f'<rect x="{CARD_X}" y="{CARD_Y}" width="{CARD_W}" height="{STRIPE_H}" fill="{C["stripe"]}"/>',
        f'<rect x="{CARD_X}" y="{PERF_Y}" width="{CARD_W}" height="{CARD_Y + CARD_H - PERF_Y}" fill="{C["paper_2"]}"/>',
        "</g>",
        # Outer card stroke
        f'<rect x="{CARD_X}" y="{CARD_Y}" width="{CARD_W}" height="{CARD_H}" rx="{R}" '
        f'fill="none" stroke="{C["border"]}" stroke-width="2"/>',
        # Lanyard clip slot
        f'<rect x="{W // 2 - 42}" y="20" width="84" height="11" rx="5.5" '
        f'fill="{C["slot_bg"]}" stroke="{C["stripe_ink"]}" stroke-opacity="0.35" stroke-width="1.5"/>',
        # Header stripe labels
        f'<text class="pt-pass" x="34" y="38">{ct.esc(T["pass_type"].format(uid=m["user_id"]))}</text>',
        f'<rect x="{pill_x}" y="20" width="{pill_w}" height="24" rx="12" fill="{C["paper"]}"/>',
        f'<circle cx="{pill_x + 16}" cy="32" r="4" fill="{C["peach"]}"/>',
        f'<text class="pt-pill" x="{pill_x + 28}" y="36">{ct.esc(T["status"])}</text>',
        # Photo frame + resident sprite
        f'<rect x="36" y="78" width="168" height="176" rx="16" '
        f'fill="{C["paper_2"]}" stroke="{C["border"]}" stroke-width="2" stroke-dasharray="6 4"/>',
        *pet_imgs,
        f'<text class="pt-born" x="120" y="241" text-anchor="middle">'
        f'{ct.esc(T["born"].format(created=m["created"]))}</text>',
        # Angled AI STAFF stamp
        f'<g transform="translate({stamp_cx},{stamp_cy}) rotate(9)">'
        f'<rect x="-41" y="-12" width="82" height="24" rx="7" '
        f'fill="{C["paper"]}" stroke="{C["peach"]}" stroke-width="2"/>'
        f'<text class="pt-stmp" x="0" y="4" text-anchor="middle">{ct.esc(T["stamp"])}</text>'
        "</g>",
        # Identity text column
        f'<text class="pt-name" x="236" y="114">codefufuai</text>',
        f'<text class="pt-role" x="238" y="143">{ct.esc(T["role"])}</text>',
        f'<text class="pt-sum" x="238" y="169">{ct.esc(T["summary"])}</text>',
        f'<line x1="238" y1="186" x2="922" y2="186" stroke="{C["border"]}" stroke-width="1"/>',
        *fact_els,
        # Tear-off perforation line + left/right punched notches
        f'<line x1="26" y1="{PERF_Y}" x2="{W - 26}" y2="{PERF_Y}" '
        f'stroke="{C["border"]}" stroke-width="2" stroke-dasharray="7 6"/>',
        f'<circle cx="{CARD_X}" cy="{PERF_Y}" r="11" fill="{C["slot_bg"]}" stroke="{C["border"]}" stroke-width="2"/>',
        f'<rect x="0" y="{PERF_Y - 14}" width="{CARD_X}" height="28" fill="{C["slot_bg"]}"/>',
        f'<circle cx="{CARD_X + CARD_W}" cy="{PERF_Y}" r="11" fill="{C["slot_bg"]}" stroke="{C["border"]}" stroke-width="2"/>',
        f'<rect x="{CARD_X + CARD_W}" y="{PERF_Y - 14}" width="{W - CARD_X - CARD_W}" height="28" fill="{C["slot_bg"]}"/>',
        # Vertical hairline dividers between KPI stub columns (subtle polish)
        *[
            f'<line x1="{x}" y1="{PERF_Y + 20}" x2="{x}" y2="{CARD_Y + CARD_H - 18}" '
            f'stroke="{C["border"]}" stroke-opacity="0.55" stroke-width="1"/>'
            for x in (201, 387, 573, 759)
        ],
        *kpi_els,
        "</svg>",
    ]
    return "\n".join(svg)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--freeze", type=int, default=None, metavar="STEP",
                    help="Pin sprite animation to STEPS[STEP] at t=0 (dark/en)")
    ap.add_argument("--out", type=Path, default=None)
    ap.add_argument("--out-dir", type=Path, default=None)
    ap.add_argument("--stats-json", type=Path, default=None)
    a = ap.parse_args()

    stats_override = json.loads(a.stats_json.read_text()) if a.stats_json else None
    metrics = ct.compute_metrics(stats_override=stats_override)
    out = a.out_dir or ct.ASSETS

    if a.freeze is not None:
        dest = a.out or ct.ROOT / "preview" / "verify"
        dest.mkdir(parents=True, exist_ok=True)
        p = dest / f"profile-freeze-{a.freeze}.svg"
        p.write_text(build("dark", False, a.freeze, metrics), encoding="utf-8")
        print(f"wrote {p} ({p.stat().st_size} bytes)")
        return

    out.mkdir(parents=True, exist_ok=True)
    for theme in ("dark", "light"):
        for zh in (False, True):
            name = f"profile-zh-{theme}.svg" if zh else f"profile-{theme}.svg"
            p = (out / name).resolve()
            p.write_text(build(theme, zh, None, metrics), encoding="utf-8")
            print(f"wrote {p.relative_to(ct.ROOT)} ({p.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
