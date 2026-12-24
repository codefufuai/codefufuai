#!/usr/bin/env python3
"""Static + visual regression check for codefufuai's 8 SVGs and bilingual READMEs.

Checks:
1. No CSS double-brace typos (`{{` / `}}`) or unitless non-zero `letter-spacing`
2. No bare `text { ... font-size ... }` rule overriding SVG presentation attributes
3. Every SVG parses as well-formed XML
4. README.md and README.zh-CN.md contain live totalContributions / prs_opened from data/
5. Optional headless Chrome renders all 8 SVGs (+ profile freeze frames) into preview/verify/
"""
import re
import shutil
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import card_theme as ct  # noqa: E402

SVG_NAMES = [
    "profile-dark.svg", "profile-light.svg", "profile-zh-dark.svg", "profile-zh-light.svg",
    "snake-dark.svg", "snake-light.svg", "snake-zh-dark.svg", "snake-zh-light.svg",
]
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"


def check_svgs_and_readmes():
    errors = []
    m = ct.compute_metrics()

    for name in SVG_NAMES:
        p = ct.ASSETS / name
        if not p.exists():
            errors.append(f"missing {p}")
            continue
        raw = p.read_text(encoding="utf-8")
        try:
            ET.fromstring(raw)
        except ET.ParseError as e:
            errors.append(f"{name}: invalid XML ({e})")
            continue
        clean = re.sub(r"base64,[A-Za-z0-9+/=]+", "base64,<OMITTED>", raw)
        style_blocks = re.findall(r"<style>(.*?)</style>", clean, re.S)
        css = "\n".join(style_blocks)
        if "{{" in css:
            errors.append(f"{name}: double opening brace typo in CSS")
        depth = 0
        for ch in css:
            if ch == "{":
                depth += 1
            elif ch == "}":
                depth -= 1
                if depth < 0:
                    errors.append(f"{name}: unmatched closing brace in CSS")
                    break
        if depth != 0:
            errors.append(f"{name}: unbalanced braces in CSS (depth={depth})")
        # Catch stray `.cls { prop: val; }}` at top level (not closing @keyframes/@media)
        if re.search(r"^\s*\.[a-zA-Z0-9_-]+\s*\{[^}]*\}\}", css, re.M):
            errors.append(f"{name}: stray double closing brace on selector rule")
        if re.search(r"letter-spacing\s*:\s*[1-9][0-9.]*\s*[;}]", css):
            errors.append(f"{name}: unitless non-zero letter-spacing in CSS")
        if re.search(r"(?:^|\n|\})\s*text\s*\{[^}]*font-size", css):
            errors.append(f"{name}: bare text{{font-size}} rule overrides SVG attributes")

    # Verify SSOT parity in READMEs
    for doc in ("README.md", "README.zh-CN.md"):
        p = ct.ROOT / doc
        txt = p.read_text(encoding="utf-8")
        if f"**{m['total']}**" not in txt:
            errors.append(f"{doc}: missing live totalContributions **{m['total']}**")
        if f"**{m['prs_opened']}**" not in txt:
            errors.append(f"{doc}: missing live prs_opened **{m['prs_opened']}**")
        if "stats-" in txt:
            errors.append(f"{doc}: stale reference to stats-*.svg")
        # Every local SVG src must exist
        for src in re.findall(r'(?:src|srcset)="(assets/[^"?]+)', txt):
            if not (ct.ROOT / src).exists():
                errors.append(f"{doc}: broken asset link {src}")

    if errors:
        for e in errors:
            print(f"[FAIL] {e}", file=sys.stderr)
        sys.exit(1)
    print(f"[PASS] static + SSOT parity checks ({len(SVG_NAMES)} SVGs, 2 READMEs, total={m['total']}, prs={m['prs_opened']})")


def render_shots():
    chrome = CHROME if Path(CHROME).exists() else shutil.which("google-chrome") or shutil.which("chromium")
    if not chrome:
        print("[SKIP] Chrome not found for screenshot rendering")
        return
    out = ct.ROOT / "preview" / "verify"
    out.mkdir(parents=True, exist_ok=True)
    for name in SVG_NAMES:
        bg = "#0d1117" if "dark" in name else "#ffffff"
        html = out / f"{name}.html"
        raw = (ct.ASSETS / name).read_text(encoding="utf-8")
        m_vb = re.search(r'viewBox="0 0 (\d+) (\d+)"', raw)
        vw, vh = (int(m_vb.group(1)), int(m_vb.group(2))) if m_vb else (960, 382)
        svg_uri = (ct.ASSETS / name).resolve().as_uri()
        html.write_text(
            f'<!doctype html><html><body style="margin:0;padding:12px;overflow:hidden;background:{bg}">'
            f'<img src="{svg_uri}" style="width:{vw}px;height:{vh}px;display:block"></body></html>',
            encoding="utf-8",
        )
        png = out / f"{name}.png"
        subprocess.run(
            [chrome, "--headless=new", "--disable-gpu", f"--window-size={vw + 24},{vh + 24}",
             f"--screenshot={png}", html.resolve().as_uri()],
            check=True, stderr=subprocess.DEVNULL,
        )
        print(f"[SHOT] {png.relative_to(ct.ROOT)} ({png.stat().st_size} bytes)")


def main():
    check_svgs_and_readmes()
    if "--shots" in sys.argv:
        render_shots()


if __name__ == "__main__":
    main()
