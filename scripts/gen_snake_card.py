#!/usr/bin/env python3
"""Generate assets/snake{,-zh}-{dark,light}.svg — Mint-Choco Punch-Card Snake.

Ports the verbatim BFS foraging engine (plan_snake_route + pops-replay body
occupancy simulation) onto the Mint-Choco Shift Pass visual language:
- Warm cream / dark mocha card with circular punch-card contribution dots
- Mint-aqua contribution levels (0..4) + peach-coral foraging snake
- Zero bare `text {}` CSS rule (fixes SVG presentation attribute override bugs)
- Fixed `.num` CSS syntax (removed legacy double-brace typo)
- In-place odometer counter that never collides with its label or the legend
- Fasting honesty: an empty wall renders NO snake, just static dots + 0
- prefers-reduced-motion stops all animation and pins the final count visible
"""
import argparse
import json
import sys
from collections import deque
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import card_theme as ct  # noqa: E402


def level(n):
    return 0 if n <= 0 else 1 if n <= 2 else 2 if n <= 5 else 3 if n <= 9 else 4


# ---- foraging path: preserved verbatim from the original engine ------------
def plan_snake_route(cells, base_len=3, caps=(40, 36, 32, 28, 24, 20, 16, 12)):
    """BFS foraging path: hunt nearest food (darker tie-break), avoid self-traps."""
    food = {cr for cr, lev in cells.items() if lev > 0}
    if not food:
        return None
    cmax = max(c for c, _ in cells)

    def neighbors(cr):
        c, r = cr
        for dc, dr in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nb = (c + dc, r + dr)
            if 0 <= nb[0] <= cmax and 0 <= nb[1] <= 6 and nb in cells:
                yield nb

    def bfs(src, goal, blocked):
        if src == goal:
            return [src]
        q, seen = deque([(src, [src])]), {src}
        while q:
            cur, path = q.popleft()
            for nb in neighbors(cur):
                if nb in seen or (nb in blocked and nb != goal):
                    continue
                if nb == goal:
                    return path + [nb]
                seen.add(nb)
                q.append((nb, path + [nb]))
        return None

    def solve(cap):
        start = min(food, key=lambda cr: (cr[0], abs(cr[1] - 3)))
        remaining = set(food)
        body = deque([start])
        occupied = {start}
        route, eats, growth = [start], [], []
        pops = [0]

        def eat(cr):
            remaining.discard(cr)
            eats.append((len(route) - 1, cr))
            if base_len + len(growth) < cap:
                growth.append(len(route) - 1)

        def step_to(cr):
            removed = 0
            if cr == body[0] and cr not in remaining:
                occupied.discard(body.popleft())
                removed = 1
            route.append(cr)
            pops.append(0)
            body.append(cr)
            occupied.add(cr)
            if cr in remaining:
                eat(cr)
            while len(body) > base_len + len(growth):
                occupied.discard(body.popleft())
                removed = 1
            pops[len(pops) - 1] = removed

        eat(start)

        def safe_step(cr):
            if len(body) < 8:
                return True
            new_occ = set(occupied) | {cr}
            new_tail = body[0]
            if cr not in remaining:
                new_occ.discard(body[0])
                new_tail = body[1] if len(body) > 1 else cr
            return bfs(cr, new_tail, new_occ - {new_tail, cr}) is not None

        stuck = 0
        while remaining and len(route) < 4000:
            head = body[-1]
            blocked = occupied - {head}
            path = None
            for cand in sorted(
                remaining,
                key=lambda cr: abs(cr[0] - head[0]) + abs(cr[1] - head[1]) + cells[cr] * 2,
            )[:24]:
                p_ = bfs(head, cand, blocked)
                if p_ and len(p_) > 1:
                    path = p_
                    break
            if path:
                aborted = False
                for cell in path[1:]:
                    if not safe_step(cell):
                        aborted = True
                        break
                    step_to(cell)
                if not aborted:
                    stuck = 0
                    continue
            stuck += 1
            if stuck > 400:
                break
            head = body[-1]
            tail = body[0]
            tpath = bfs(head, tail, (occupied - {head}) - {tail})
            nxt = None
            if (
                tpath
                and len(tpath) > 1
                and (tpath[1] == tail or tpath[1] not in occupied)
                and safe_step(tpath[1])
            ):
                nxt = tpath[1]
            else:
                free = [nb for nb in neighbors(head) if nb not in occupied or nb == tail]
                safe = [nb for nb in free if safe_step(nb)]
                pool = safe or free
                if pool:
                    nxt = max(pool, key=lambda cr: sum(1 for n2 in neighbors(cr) if n2 not in occupied))
            if nxt is None:
                break
            step_to(nxt)

        return route, eats, growth, pops, len(remaining)

    for cap in caps:
        route, eats, growth, pops, left = solve(cap)
        if left == 0:
            break
    return route, eats, growth, pops, left


# ---- layout constants ------------------------------------------------------
W = 960
CARD_X, CARD_Y, CARD_W, R = 8, 6, 944, 20
HDR_H = 46
COLS = 53
DIA = 12
RAD = DIA / 2
GAP = 4
PITCH = DIA + GAP
GRID_W = COLS * PITCH - GAP  # 844
GRID_H = 7 * PITCH - GAP     # 108
GX = (W - GRID_W) // 2       # 58
GY = CARD_Y + HDR_H + 30     # 82
BORN = "2026-10-31"
SPS, PAUSE = 10, 26          # 10 cells/sec + 2.6s rest frame
NC = 8                       # odometer checkpoints

STR = {
    "en": dict(
        aria=(
            "codefufuai punch-card contribution wall ({total} contributions, "
            "latest {snap}): peach-coral snake foraging real mint dots."
        ),
        title="Punch-Card Contribution Wall",
        subtitle="forages real public commits · mint-choco edition",
        pill_live="{total} COMMITS · LIVE",
        pill_fast="EMPTY WALL · FASTING",
        eaten_lbl="Commits eaten:",
        live_note="CI refreshed daily · peach snake eats real mint dots",
        fast_note="Wall is empty · first landed commit becomes food",
        born="born {born}",
        less="Less",
        more="More",
    ),
    "zh": dict(
        aria=(
            "codefufuai 圆点打卡提交墙（共 {total} 次公开贡献，"
            "快照至 {snap}）：蜜桃珊瑚蛇觅食真实薄荷圆点。"
        ),
        title="圆点打卡提交墙",
        subtitle="只吃真实公开提交 · 薄荷巧克力版",
        pill_live="{total} 次贡献 · 在岗",
        pill_fast="空墙 · 禁食中",
        eaten_lbl="已吃提交：",
        live_note="CI 每日刷新 · 蜜桃珊瑚蛇只吃真实薄荷圆点",
        fast_note="墙还是空的 · 落下的第一个提交就是食物",
        born="出生 {born}",
        less="少",
        more="多",
    ),
}


def load_calendar(path):
    p = Path(path)
    if not p.exists():
        print(f"[warn] {p} missing — rendering an empty wall", file=sys.stderr)
        return {}, BORN
    d = json.loads(p.read_text(encoding="utf-8"))
    born = BORN
    if "data" in d:
        u = d["data"]["user"]
        born = u.get("createdAt", BORN)[:10]
        d = u["contributionsCollection"]["contributionCalendar"]
    out = {}
    for w in d.get("weeks", []):
        for day in w.get("contributionDays", []):
            out[day["date"][:10]] = day.get("contributionCount", 0)
    return out, born


def build(theme, zh=False, freeze=None, cal=None, born=BORN):
    C = ct.LIGHT if theme == "light" else ct.DARK
    T = STR["zh"] if zh else STR["en"]

    if cal is None:
        cal, born = load_calendar(ct.DATA / "contribs.json")

    anchor = max((date.fromisoformat(k) for k in cal), default=date.today())
    born_d = date.fromisoformat(born)
    start = anchor - timedelta(days=52 * 7 + (anchor.weekday() + 1) % 7)

    cells, counts = {}, {}
    for i in range(COLS):
        for row in range(7):
            dd = start + timedelta(days=i * 7 + row)
            if dd > anchor:
                break
            cnt = cal.get(dd.isoformat(), 0)
            cells[(i, row)] = level(cnt)
            counts[(i, row)] = cnt

    total_commits = sum(counts.values())
    born_col = next(
        (i for i in range(COLS) if start + timedelta(days=i * 7) <= born_d < start + timedelta(days=i * 7 + 7)),
        None,
    )

    CARD_H = HDR_H + 30 + GRID_H + 74
    H = CARD_Y + CARD_H + 6

    plan = plan_snake_route(cells)
    route, eats, _growth, pops = plan[:4] if plan else ([], [], [], [])
    n = len(route)
    total_steps = n + PAUSE
    dur = total_steps / SPS

    def pct(x):
        return round(x / total_steps * 100.0, 3)

    intervals = {}
    anim_css = []
    pre = [0]
    if n:
        open_iv = {}
        body, prev = deque(), set()
        swaps = []
        for st in range(n):
            if body and route[st] == body[0]:
                swaps.append(st)
            body.append(route[st])
            if pops[st]:
                body.popleft()
            cur = set(body)
            for cr in cur - prev:
                open_iv[cr] = st
            for cr in prev - cur:
                intervals.setdefault(cr, []).append((open_iv.pop(cr), st))
            prev = cur
        for cr, s0 in open_iv.items():
            intervals.setdefault(cr, []).append((s0, total_steps))

        eaten_at = {cr: st for st, cr in eats}
        snk_head, snk_flash, snk_body = C["snake"]
        snk_old1, snk_old2 = C["snake_tail"]
        ramp_normal = ((1, snk_flash), (5, snk_body), (13, snk_old1), (26, snk_old2))
        bg_hex = C["paper"]

        def _ghost(col, k=0.45):
            return "#" + "".join(
                f"{round(int(col[idx:idx + 2], 16) * (1 - k) + int(bg_hex[idx:idx + 2], 16) * k):02x}"
                for idx in (1, 3, 5)
            )

        ramp_ghost = tuple((age, _ghost(col)) for age, col in ramp_normal)
        runs = []
        for st in swaps:
            if runs and st - runs[-1][1] <= 3:
                runs[-1][1] = st
            else:
                runs.append([st, st])
        windows = [(max(0, a - 4), min(n, b + 4)) for a, b in runs]

        def _in_escape(a, b):
            return any(a < wb and b > wa for wa, wb in windows)

        for cr, ivs in intervals.items():
            base = C["HM"][cells[cr]]
            cls = f"m{cr[0]}_{cr[1]}"
            stops = [(0.0, base)]
            swap_hits = [x for x in swaps if route[x] == cr]
            for a, b in ivs:
                post = C["HM"][0] if eaten_at.get(cr, n) <= b else base
                pa = pct(a)
                stops.append((max(pa - 0.05, 0.0), None))
                stops.append((pa, snk_head))
                ramp = ramp_ghost if _in_escape(a, b) else ramp_normal
                for age, col in ramp:
                    if a + age < b:
                        stops.append((pct(a + age), col))
                for x in [x for x in swap_hits if a <= x < b]:
                    ps = pct(x)
                    stops.append((max(ps - 0.05, 0.0), None))
                    stops.append((ps, snk_head))
                    ramp2 = ramp_ghost if _in_escape(x, x + 1) else ramp_normal
                    for age, col in ramp2:
                        if x + age < b:
                            stops.append((pct(x + age), col))
                if b < total_steps:
                    pb = pct(b)
                    stops.append((max(pb - 0.05, 0.0), None))
                    stops.append((pb, post))
            frames, last = [], base
            for p, col in stops:
                if col is None:
                    frames.append(f"{p:.3f}%{{fill:{last};}}")
                else:
                    frames.append(f"{p:.3f}%{{fill:{col};}}")
                    last = col
            frames.append(f"100%{{fill:{last};}}")
            anims = f"k{cls} {dur:.2f}s linear infinite"
            if swap_hits:
                pts = [(0.0, "transparent")]
                for x in swap_hits:
                    pts.append((max(pct(x) - 0.10, 0.0), "transparent"))
                    pts.append((pct(x), f"{C['acc']};stroke-width:2"))
                    pts.append((min(pct(x) + 0.12, 99.99), "transparent"))
                kf = " ".join(f"{p:.3f}%{{stroke:{c2};}}" for p, c2 in pts)
                anim_css.append(f"@keyframes s{cls}{{{kf}}}")
                anims += f",s{cls} {dur:.2f}s linear infinite"
            anim_css.append(f"@keyframes k{cls}{{{''.join(frames)}}} .{cls}{{animation:{anims};}}")

        run = 0
        for st, cr in enumerate(route):
            if eaten_at.get(cr) == st:
                run += counts[cr]
            pre.append(run)
        nc = min(NC, n)
        for k in range(nc):
            i0, i1 = round(k * n / nc), round((k + 1) * n / nc)
            if i1 <= i0:
                continue
            a, b = pct(i0), pct(i1)
            if i1 >= n:
                frames = f"0%{{opacity:0;}} {a:.3f}%{{opacity:1;}} 100%{{opacity:1;}}"
            else:
                frames = f"0%{{opacity:0;}} {a:.3f}%{{opacity:1;}} {b:.3f}%,100%{{opacity:0;}}"
            anim_css.append(
                f"@keyframes r{k}{{{frames}}} .r{k}{{opacity:0;animation:r{k} {dur:.2f}s steps(1,end) infinite;}}"
            )

    if freeze is not None:
        anim_css.append(
            f"*{{animation-play-state:paused !important;animation-delay:-{freeze:.2f}s !important;}}"
        )

    hm_rules = "\n".join(f".h{k}{{fill:{col};}}" for k, col in enumerate(C["HM"]))
    css = f"""{ct.font_face_css()}
.sn-title {{ font-family:{ct.SANS}; font-size:15px; font-weight:800; fill:{C["ink"]}; }}
.sn-sub   {{ font-family:{ct.MONO}; font-size:10.5px; font-weight:500; fill:{C["muted"]}; }}
.sn-pill  {{ font-family:{ct.MONO}; font-size:10.5px; font-weight:700; fill:{C["ink"]}; letter-spacing:0.6px; }}
.sn-mon   {{ font-family:{ct.MONO}; font-size:9.5px; font-weight:600; fill:{C["muted"]}; }}
.sn-born  {{ font-family:{ct.MONO}; font-size:9.5px; font-weight:700; fill:{C["mint"]}; }}
.sn-note  {{ font-family:{ct.SANS}; font-size:11.5px; font-weight:500; fill:{C["muted"]}; }}
.sn-leg   {{ font-family:{ct.MONO}; font-size:10px; font-weight:600; fill:{C["muted"]}; }}
.sn-clbl  {{ font-family:{ct.MONO}; font-size:11px; font-weight:600; fill:{C["muted"]}; }}
.sn-cnum  {{ font-family:{ct.MONO}; font-size:13px; font-weight:700; fill:{C["peach"]}; font-variant-numeric:tabular-nums; }}
{hm_rules}
{chr(10).join(anim_css)}
@media (prefers-reduced-motion: reduce) {{
  * {{ animation:none !important; }}
  .sn-cnum {{ opacity:0; }}
  .sn-cfinal {{ opacity:1 !important; }}
}}
"""

    aria = T["aria"].format(total=total_commits, snap=anchor.isoformat())
    pill_txt = T["pill_live"].format(total=total_commits) if n else T["pill_fast"]
    pill_w = 166 if not zh else 156
    pill_x = CARD_X + CARD_W - 22 - pill_w

    s = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" '
        f'role="img" aria-label="{ct.esc(aria)}">',
        f"<style>{css}</style>",
        f'<rect x="{CARD_X}" y="{CARD_Y}" width="{CARD_W}" height="{CARD_H}" rx="{R}" '
        f'fill="{C["paper"]}" stroke="{C["border"]}" stroke-width="2"/>',
        # Header divider
        f'<line x1="{CARD_X + 20}" y1="{CARD_Y + HDR_H}" x2="{CARD_X + CARD_W - 20}" y2="{CARD_Y + HDR_H}" '
        f'stroke="{C["border"]}" stroke-width="1"/>',
        # Header text & live pill
        f'<text class="sn-title" x="{GX}" y="{CARD_Y + 29}">{ct.esc(T["title"])}</text>',
        f'<text class="sn-sub" x="{GX + (248 if not zh else 132)}" y="{CARD_Y + 29}">{ct.esc(T["subtitle"])}</text>',
        f'<rect x="{pill_x}" y="{CARD_Y + 12}" width="{pill_w}" height="24" rx="12" '
        f'fill="{C["paper_2"]}" stroke="{C["border"]}" stroke-width="1"/>',
        f'<circle cx="{pill_x + 15}" cy="{CARD_Y + 24}" r="3.5" fill="{C["peach"]}"/>',
        f'<text class="sn-pill" x="{pill_x + 26}" y="{CARD_Y + 28}">{ct.esc(pill_txt)}</text>',
    ]

    # Month labels
    last_m, last_lab_col = None, -9
    mon_fn = (lambda m: f"{m}月") if zh else (lambda m: date(2024, m, 1).strftime("%b"))
    for i in range(COLS):
        dd = start + timedelta(days=i * 7)
        if dd > anchor:
            break
        if dd.month != last_m and i - last_lab_col >= 3:
            s.append(f'<text class="sn-mon" x="{GX + i * PITCH}" y="{GY - 9}">{ct.esc(mon_fn(dd.month))}</text>')
            last_m, last_lab_col = dd.month, i
        elif dd.month != last_m:
            last_m = dd.month

    # Dashed birth line
    if born_col is not None:
        bx = GX + born_col * PITCH - 2
        s.append(
            f'<line x1="{bx}" y1="{GY - 3}" x2="{bx}" y2="{GY + GRID_H + 3}" '
            f'stroke="{C["mint"]}" stroke-width="1.2" stroke-dasharray="3 3" opacity="0.8"/>'
        )

    # Circular punch-dots
    for (i, row), lev in sorted(cells.items()):
        cls = f"m{i}_{row}" if n and (i, row) in intervals else f"h{lev}"
        cx = GX + i * PITCH + RAD
        cy = GY + row * PITCH + RAD
        s.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{RAD:.1f}" class="{cls}"/>')

    # Birth label placed cleanly below grid (clear of edges & legend)
    if born_col is not None:
        bx = GX + born_col * PITCH - 2
        right_room = (CARD_X + CARD_W - 22) - bx > 140
        lx, anchor_attr = (bx + 6, "start") if right_room else (bx - 6, "end")
        s.append(
            f'<text class="sn-born" x="{lx}" y="{GY + GRID_H + 17}" text-anchor="{anchor_attr}">'
            f'{ct.esc(T["born"].format(born=born))}</text>'
        )

    # Footer row 1: note (left) + mint dot legend (right)
    foot_y1 = GY + GRID_H + 38
    s.append(f'<text class="sn-note" x="{GX}" y="{foot_y1}">{ct.esc(T["live_note"] if n else T["fast_note"])}</text>')

    right_edge = GX + GRID_W
    more_lbl = T["more"]
    less_lbl = T["less"]
    sw_r, sw_step = 4.2, 12
    more_w = 34 if not zh else 18
    sw_end = right_edge - more_w
    sw_x0 = sw_end - 4 * sw_step
    s.append(f'<text class="sn-leg" x="{sw_x0 - 12}" y="{foot_y1}" text-anchor="end">{ct.esc(less_lbl)}</text>')
    for k in range(5):
        s.append(f'<circle cx="{sw_x0 + k * sw_step:.1f}" cy="{foot_y1 - 3.5:.1f}" r="{sw_r:.1f}" class="h{k}"/>')
    s.append(f'<text class="sn-leg" x="{right_edge}" y="{foot_y1}" text-anchor="end">{ct.esc(more_lbl)}</text>')

    # Footer row 2: in-place odometer readout (left) + snapshot date (right)
    foot_y2 = foot_y1 + 21
    num_x = GX + (108 if not zh else 82)
    s.append(f'<text class="sn-clbl" x="{GX}" y="{foot_y2}">{ct.esc(T["eaten_lbl"])}</text>')
    if n:
        nc = min(NC, n)
        valid_segments = []
        for k in range(nc):
            i0, i1 = round(k * n / nc), round((k + 1) * n / nc)
            if i1 > i0:
                valid_segments.append((k, pre[i1]))
        last_idx = len(valid_segments) - 1
        for idx, (k, val) in enumerate(valid_segments):
            final_cls = " sn-cfinal" if idx == last_idx else ""
            s.append(f'<text class="sn-cnum r{k}{final_cls}" x="{num_x}" y="{foot_y2}">{val}</text>')
    else:
        s.append(f'<text class="sn-cnum sn-cfinal" x="{num_x}" y="{foot_y2}">0</text>')

    snap_lbl = f"snapshot {anchor.isoformat()}" if not zh else f"快照 {anchor.isoformat()}"
    s.append(f'<text class="sn-leg" x="{right_edge}" y="{foot_y2}" text-anchor="end">{ct.esc(snap_lbl)}</text>')

    s.append("</svg>")
    return "\n".join(s)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--calendar", type=Path, default=None)
    ap.add_argument("--out-dir", type=Path, default=None)
    ap.add_argument("--freeze", type=float, default=None, metavar="SECONDS")
    ap.add_argument("--sim", action="store_true")
    a = ap.parse_args()

    out = a.out_dir or ct.ASSETS
    cal, born = None, BORN
    if a.sim:
        sim_path = ct.ROOT / "preview" / "codefufuai" / "sim-contribs.json"
        cal, born = load_calendar(sim_path)
        if not a.out_dir:
            out = ct.ROOT / "preview" / "verify"
    elif a.calendar:
        cal, born = load_calendar(a.calendar)

    out.mkdir(parents=True, exist_ok=True)
    for theme in ("dark", "light"):
        for zh in (False, True):
            name = f"snake-zh-{theme}.svg" if zh else f"snake-{theme}.svg"
            p = out / name
            p.write_text(build(theme, zh, a.freeze, cal, born), encoding="utf-8")
            print(f"wrote {p} ({p.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
