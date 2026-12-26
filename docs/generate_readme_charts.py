"""Generate the 4 SVG research charts embedded in README.md.

Reads directly from eval/eval-results/*/summary.json so every pass rate,
confidence interval, McNemar p-value, and error count matches the raw data.
Skill trigger rates come from Table III of docs/project-report-and-paper.pdf
(printed p. 44, PDF p. 54).

Usage:
    python docs/generate_readme_charts.py
"""

from __future__ import annotations

import json
import math
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RESULTS_DIR = ROOT / "eval" / "eval-results"
OUT_DIR = ROOT / "docs" / "images"

# Consistent model order: descending pooled pass rate across all 52 runs
MODELS = [
    ("github-copilot_claude-sonnet-4.6", "Sonnet 4.6"),
    ("github-copilot_gpt-5.3-codex", "GPT-5.3"),
    ("opencode_minimax-m2.5-free", "MiniMax"),
    ("github-copilot_grok-code-fast-1", "Grok Fast"),
    ("github-copilot_gemini-3-flash-preview", "Gemini Flash"),
]

SUITES = [
    ("web-browsing-hard-playwright-mcp", "playwright-mcp", 10),
    ("web-browsing-hard-agent-browser", "agent-browser", 10),
    ("web-browsing-hard-pinchtab", "pinchtab", 10),
    ("file-management-skills", "file-management-skills", 14),
    ("google-workspace-gws-cli", "google-workspace-gws-cli", 8),
]

SVG_STYLE = (
    "<style>"
    'text{font-family:system-ui,-apple-system,"Segoe UI",Helvetica,Arial,sans-serif;}'
    "</style>"
)


def wilson_ci(k: int, n: int, z: float = 1.959963984540054) -> tuple[float, float]:
    p = k / n
    denom = 1 + (z * z) / n
    center = (p + (z * z) / (2 * n)) / denom
    half = (z * math.sqrt((p * (1 - p) + (z * z) / (4 * n)) / n)) / denom
    return 100.0 * (center - half), 100.0 * (center + half)


def exact_mcnemar(b: int, c: int) -> float:
    n = b + c
    if n == 0:
        return 1.0
    k = min(b, c)
    p = sum(math.comb(n, i) for i in range(k + 1)) / (2**n)
    return min(1.0, 2.0 * p)


def load_summary(model_dir: str, suite_id: str) -> dict:
    path = RESULTS_DIR / model_dir / suite_id / "summary.json"
    return json.loads(path.read_text(encoding="utf-8"))


def wcag_cell_style(pct: float) -> tuple[str, str, str]:
    """Return (bg_hex, fg_hex, sub_hex) with >= 4.5:1 text contrast everywhere."""
    if pct >= 85:
        return "#0f5132", "#ffffff", "#d1fae5"
    if pct >= 70:
        return "#198754", "#ffffff", "#ecfdf5"
    if pct >= 55:
        return "#a7d7c5", "#0f172a", "#334155"
    if pct >= 40:
        return "#d8e6e2", "#0f172a", "#334155"
    return "#f1f5f9", "#0f172a", "#475569"


def write_cross_domain_heatmap(summaries: dict[tuple[str, str], dict]) -> None:
    W, H = 820, 356
    lx, ty = 132, 92
    cw, ch, gap = 128, 42, 6
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
        SVG_STYLE,
        f'<rect width="{W}" height="{H}" rx="10" fill="#ffffff" stroke="#cbd5e1" stroke-width="1"/>',
        '<text x="24" y="34" font-size="16" font-weight="700" fill="#0f172a">Pass rate across all 5 suites and 5 models (n = 260 runs)</text>',
        '<text x="24" y="54" font-size="11.5" fill="#475569">Single run per cell. Pass threshold: score 80 or above. Rows sorted by pooled pass rate (52 runs each).</text>',
    ]

    for j, (_, label, n_tasks) in enumerate(SUITES):
        cx = lx + j * (cw + gap) + cw / 2
        short = "gws-cli" if label == "google-workspace-gws-cli" else ("file-mgmt-skills" if label == "file-management-skills" else label)
        parts.append(f'<text x="{cx:.1f}" y="{ty - 20}" text-anchor="middle" font-size="11" font-weight="700" fill="#0f172a">{short}</text>')
        parts.append(f'<text x="{cx:.1f}" y="{ty - 6}" text-anchor="middle" font-size="10" fill="#475569">n = {n_tasks} tasks</text>')

    for i, (m_dir, m_label) in enumerate(MODELS):
        y = ty + i * (ch + gap)
        parts.append(f'<text x="{lx - 12}" y="{y + ch/2 + 4:.1f}" text-anchor="end" font-size="12" font-weight="600" fill="#0f172a">{m_label}</text>')
        for j, (s_id, _, n_tasks) in enumerate(SUITES):
            results = summaries[(m_dir, s_id)]["results"]
            k = sum(1 for r in results if r.get("status") == "pass")
            n = len(results)
            pct = 100.0 * k / n
            x = lx + j * (cw + gap)
            bg, fg, sub = wcag_cell_style(pct)
            parts.append(f'<rect x="{x}" y="{y}" width="{cw}" height="{ch}" rx="6" fill="{bg}"/>')
            parts.append(f'<text x="{x + cw/2:.1f}" y="{y + 19}" text-anchor="middle" font-size="13" font-weight="700" fill="{fg}">{pct:.1f}%</text>')
            parts.append(f'<text x="{x + cw/2:.1f}" y="{y + 34}" text-anchor="middle" font-size="10" fill="{sub}">{k}/{n}</text>')

    parts.append('<text x="24" y="340" font-size="10.5" fill="#64748b">Source: eval/eval-results/*/summary.json. file-mgmt-skills = file-management-skills; gws-cli = google-workspace-gws-cli.</text>')
    parts.append("</svg>")
    (OUT_DIR / "cross-domain-pass-rate.svg").write_text("\n".join(parts), encoding="utf-8")


def write_browsing_pooled_ci(summaries: dict[tuple[str, str], dict]) -> None:
    browsing = [
        ("web-browsing-hard-playwright-mcp", "playwright-mcp"),
        ("web-browsing-hard-pinchtab", "pinchtab"),
        ("web-browsing-hard-agent-browser", "agent-browser"),
    ]
    pass_map: dict[tuple[str, str, str], bool] = {}
    pooled = []
    for s_id, label in browsing:
        k = n = 0
        for m_dir, m_label in MODELS:
            for r in summaries[(m_dir, s_id)]["results"]:
                ok = r.get("status") == "pass"
                pass_map[(m_label, s_id, r["id"])] = ok
                k += int(ok)
                n += 1
        lo, hi = wilson_ci(k, n)
        pooled.append((s_id, label, k, n, 100.0 * k / n, lo, hi))

    def pair_stats(a: str, b: str) -> tuple[int, int, float]:
        only_a = only_b = 0
        for m_dir, m_label in MODELS:
            for r in summaries[(m_dir, a)]["results"]:
                va = pass_map[(m_label, a, r["id"])]
                vb = pass_map[(m_label, b, r["id"])]
                if va and not vb:
                    only_a += 1
                elif vb and not va:
                    only_b += 1
        return only_a, only_b, exact_mcnemar(only_a, only_b)

    ab_p = pair_stats("web-browsing-hard-playwright-mcp", "web-browsing-hard-agent-browser")
    pt_p = pair_stats("web-browsing-hard-playwright-mcp", "web-browsing-hard-pinchtab")

    # Right panel: per-model playwright-mcp vs best CLI tool delta (in tasks passed out of 10)
    W, H = 820, 290
    px0, px1 = 152, 470
    def sx(pct: float) -> float:
        return px0 + (pct / 100.0) * (px1 - px0)

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
        SVG_STYLE,
        f'<rect width="{W}" height="{H}" rx="10" fill="#ffffff" stroke="#cbd5e1" stroke-width="1"/>',
        '<text x="24" y="34" font-size="16" font-weight="700" fill="#0f172a">Pooled browsing pass rate with Wilson 95% confidence intervals</text>',
        '<text x="24" y="54" font-size="11.5" fill="#475569">Left: pooled across 5 models (n = 50 per tool). Right: per-model paired pass counts (n = 10 per cell, wide CIs).</text>',
        '<text x="24" y="84" font-size="11" font-weight="700" fill="#334155">POOLED (n = 50)</text>',
        '<text x="518" y="84" font-size="11" font-weight="700" fill="#334155">PER-MODEL PASSES (OUT OF 10)</text>',
    ]

    for pct in [0, 25, 50, 75, 100]:
        x = sx(pct)
        parts.append(f'<line x1="{x:.1f}" y1="96" x2="{x:.1f}" y2="210" stroke="#e2e8f0" stroke-width="1"/>')
        parts.append(f'<text x="{x:.1f}" y="226" text-anchor="middle" font-size="10" fill="#475569">{pct}%</text>')

    colors = {"playwright-mcp": "#0f5132", "pinchtab": "#475569", "agent-browser": "#64748b"}
    for i, (_, label, k, n, pct, lo, hi) in enumerate(pooled):
        y = 118 + i * 38
        c = colors[label]
        parts.append(f'<text x="{px0 - 14}" y="{y + 4}" text-anchor="end" font-size="12" font-weight="600" fill="#0f172a">{label}</text>')
        parts.append(f'<line x1="{sx(lo):.1f}" y1="{y}" x2="{sx(hi):.1f}" y2="{y}" stroke="{c}" stroke-width="3.5" stroke-linecap="round"/>')
        parts.append(f'<line x1="{sx(lo):.1f}" y1="{y - 6}" x2="{sx(lo):.1f}" y2="{y + 6}" stroke="{c}" stroke-width="2"/>')
        parts.append(f'<line x1="{sx(hi):.1f}" y1="{y - 6}" x2="{sx(hi):.1f}" y2="{y + 6}" stroke="{c}" stroke-width="2"/>')
        parts.append(f'<circle cx="{sx(pct):.1f}" cy="{y}" r="6.5" fill="{c}"/>')
        parts.append(f'<text x="{sx(pct):.1f}" y="{y - 11}" text-anchor="middle" font-size="10.5" font-weight="700" fill="#0f172a">{pct:.1f}% ({k}/{n})</text>')

    parts.append(f'<text x="24" y="250" font-size="10.5" fill="#334155">Paired exact McNemar: playwright-mcp vs agent-browser +{ab_p[0]}/-{ab_p[1]} (p = {ab_p[2]:.4f}); vs pinchtab +{pt_p[0]}/-{pt_p[1]} (p = {pt_p[2]:.4f}).</text>')

    # Divider
    parts.append('<line x1="496" y1="74" x2="496" y2="232" stroke="#e2e8f0" stroke-width="1"/>')

    # Right mini-table (crisp, zero overlap)
    headers = [("Model", 518, "start"), ("PW", 636, "end"), ("PT", 686, "end"), ("AB", 736, "end"), ("PW-AB", 796, "end")]
    for txt, hx, anc in headers:
        parts.append(f'<text x="{hx}" y="106" text-anchor="{anc}" font-size="10" font-weight="700" fill="#475569">{txt}</text>')
    parts.append('<line x1="518" y1="112" x2="796" y2="112" stroke="#cbd5e1" stroke-width="1"/>')

    for i, (_, m_label) in enumerate(MODELS):
        y = 132 + i * 24
        pw_k = sum(int(pass_map[(m_label, "web-browsing-hard-playwright-mcp", r["id"])]) for r in summaries[(MODELS[i][0], "web-browsing-hard-playwright-mcp")]["results"])
        pt_k = sum(int(pass_map[(m_label, "web-browsing-hard-pinchtab", r["id"])]) for r in summaries[(MODELS[i][0], "web-browsing-hard-pinchtab")]["results"])
        ab_k = sum(int(pass_map[(m_label, "web-browsing-hard-agent-browser", r["id"])]) for r in summaries[(MODELS[i][0], "web-browsing-hard-agent-browser")]["results"])
        diff = pw_k - ab_k
        d_txt = f"+{diff}" if diff > 0 else f"{diff}"
        d_col = "#0f5132" if diff > 0 else "#475569"
        parts.append(f'<text x="518" y="{y}" text-anchor="start" font-size="11.5" font-weight="600" fill="#0f172a">{m_label}</text>')
        parts.append(f'<text x="636" y="{y}" text-anchor="end" font-size="11.5" font-weight="700" fill="#0f5132">{pw_k}</text>')
        parts.append(f'<text x="686" y="{y}" text-anchor="end" font-size="11.5" fill="#334155">{pt_k}</text>')
        parts.append(f'<text x="736" y="{y}" text-anchor="end" font-size="11.5" fill="#334155">{ab_k}</text>')
        parts.append(f'<text x="796" y="{y}" text-anchor="end" font-size="11.5" font-weight="700" fill="{d_col}">{d_txt}</text>')

    parts.append('<text x="24" y="272" font-size="10.5" fill="#64748b">PW = playwright-mcp, PT = pinchtab, AB = agent-browser. Pooled gain is largest on Gemini Flash (+6 tasks vs AB).</text>')
    parts.append("</svg>")
    (OUT_DIR / "browsing-pooled-ci.svg").write_text("\n".join(parts), encoding="utf-8")


def write_skill_trigger_rate() -> None:
    # Exact values from Table III, docs/project-report-and-paper.pdf (printed p. 44, PDF p. 54)
    # Consistent model order matching heatmap
    trig = [
        ("Sonnet 4.6", 75, 100),
        ("GPT-5.3", 50, 100),
        ("MiniMax", 50, 75),
        ("Grok Fast", 50, 100),
        ("Gemini Flash", 50, 100),
    ]
    W, H = 820, 294
    px0, px1 = 152, 652
    def sx(pct: float) -> float:
        return px0 + (pct / 100.0) * (px1 - px0)

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
        SVG_STYLE,
        f'<rect width="{W}" height="{H}" rx="10" fill="#ffffff" stroke="#cbd5e1" stroke-width="1"/>',
        '<text x="24" y="34" font-size="16" font-weight="700" fill="#0f172a">Skill trigger rate: default vs explicit AGENTS.md</text>',
        '<text x="24" y="54" font-size="11.5" fill="#475569">4 skills tested per model (25% increments). Mean default non-invocation: 45% (directionally consistent with Vercel 56%).</text>',
        '<circle cx="566" cy="30" r="5" fill="#64748b"/>',
        '<text x="577" y="34" font-size="11" fill="#334155">Default</text>',
        '<circle cx="640" cy="30" r="5" fill="#0f5132"/>',
        '<text x="651" y="34" font-size="11" fill="#334155">Explicit AGENTS.md</text>',
    ]
    for pct in [0, 25, 50, 75, 100]:
        x = sx(pct)
        parts.append(f'<line x1="{x:.1f}" y1="74" x2="{x:.1f}" y2="242" stroke="#e2e8f0" stroke-width="1"/>')
        parts.append(f'<text x="{x:.1f}" y="259" text-anchor="middle" font-size="10.5" fill="#475569">{pct}%</text>')

    for i, (m, d, e) in enumerate(trig):
        y = 92 + i * 33
        x0, x1 = sx(d), sx(e)
        parts.append(f'<text x="{px0 - 16}" y="{y + 4}" text-anchor="end" font-size="12" font-weight="600" fill="#0f172a">{m}</text>')
        parts.append(f'<line x1="{x0:.1f}" y1="{y}" x2="{x1:.1f}" y2="{y}" stroke="#0f5132" stroke-width="3" stroke-opacity="0.32"/>')
        parts.append(f'<circle cx="{x0:.1f}" cy="{y}" r="6" fill="#64748b"/>')
        parts.append(f'<circle cx="{x1:.1f}" cy="{y}" r="6" fill="#0f5132"/>')
        parts.append(f'<text x="{x0 - 12:.1f}" y="{y + 4}" text-anchor="end" font-size="10.5" fill="#334155">{d}%</text>')
        parts.append(f'<text x="{x1 + 12:.1f}" y="{y + 4}" text-anchor="start" font-size="10.5" font-weight="700" fill="#0f5132">{e}% (+{e - d} pts)</text>')

    parts.append('<text x="24" y="280" font-size="10.5" fill="#64748b">Source: Table III, docs/project-report-and-paper.pdf (printed p. 44, PDF p. 54). Triggered = agent loaded SKILL.md during the run.</text>')
    parts.append("</svg>")
    (OUT_DIR / "skill-trigger-rate.svg").write_text("\n".join(parts), encoding="utf-8")


def write_error_categories(summaries: dict[tuple[str, str], dict]) -> None:
    rows = []
    totals = Counter()
    for s_id, label, _ in SUITES:
        c = Counter()
        for m_dir, _ in MODELS:
            for r in summaries[(m_dir, s_id)]["results"]:
                if str(r.get("status", "")).lower() == "timeout":
                    cat = "timeout"
                else:
                    cat = ((r.get("analysis") or {}).get("error") or {}).get("category") or "none"
                c[cat] += 1
                totals[cat] += 1
        rows.append((label, c))

    n_all = sum(totals.values())
    n_non_clean = n_all - totals["none"]
    n_classified = totals["execution"] + totals["resource"] + totals["comprehension"] + totals["navigation"]
    exec_pct_cls = 100.0 * totals["execution"] / n_classified

    W, H = 820, 326
    bx0, bw, bh = 244, 548, 26
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
        SVG_STYLE,
        f'<rect width="{W}" height="{H}" rx="10" fill="#ffffff" stroke="#cbd5e1" stroke-width="1"/>',
        f'<text x="24" y="34" font-size="16" font-weight="700" fill="#0f172a">Error categories by suite (% of runs, n = {n_all})</text>',
        f'<text x="24" y="54" font-size="11.5" fill="#475569">Of {n_classified} classified errors, {totals["execution"]} ({exec_pct_cls:.1f}%) are execution errors. {totals["timeout"]} MiniMax timeouts are unclassified.</text>',
    ]
    # Legend (high contrast, WCAG AA)
    legend = [
        (f'No error ({totals["none"]})', "#0f5132"),
        (f'Execution ({totals["execution"]})', "#b45309"),
        (f'Comprehension ({totals["comprehension"]})', "#b91c1c"),
        (f'Resource ({totals["resource"]})', "#475569"),
        (f'Timeout ({totals["timeout"]})', "#1e293b"),
    ]
    lx = 244
    for txt, col in legend:
        parts.append(f'<rect x="{lx}" y="70" width="11" height="11" rx="2" fill="{col}"/>')
        parts.append(f'<text x="{lx + 15}" y="80" font-size="10.5" fill="#334155">{txt}</text>')
        lx += 16 + len(txt) * 6.2 + 12

    segs_def = [
        ("none", "#0f5132"),
        ("execution", "#b45309"),
        ("comprehension", "#b91c1c"),
        ("resource", "#475569"),
        ("timeout", "#1e293b"),
    ]
    for i, (label, c) in enumerate(rows):
        y = 100 + i * 35
        tot = sum(c.values())
        parts.append(f'<text x="{bx0 - 14}" y="{y + bh/2 + 4:.1f}" text-anchor="end" font-size="11.5" font-weight="600" fill="#0f172a">{label} (n={tot})</text>')
        cx = bx0
        for key, col in segs_def:
            cnt = c[key]
            if cnt <= 0:
                continue
            w = (cnt / tot) * bw
            parts.append(f'<rect x="{cx:.2f}" y="{y}" width="{w:.2f}" height="{bh}" fill="{col}"/>')
            pct = 100.0 * cnt / tot
            if w >= 46:
                parts.append(f'<text x="{cx + w/2:.2f}" y="{y + bh/2 + 4:.1f}" text-anchor="middle" font-size="10.5" font-weight="700" fill="#ffffff">{pct:.1f}%</text>')
            cx += w

    for pct in [0, 25, 50, 75, 100]:
        x = bx0 + (pct / 100.0) * bw
        parts.append(f'<text x="{x:.1f}" y="286" text-anchor="middle" font-size="10" fill="#475569">{pct}%</text>')

    parts.append(f'<text x="24" y="309" font-size="10.5" fill="#64748b">Source: eval/eval-results/*/summary.json. Navigation errors: 0. Total non-clean runs: {n_non_clean} ({totals["timeout"]} unscored timeouts).</text>')
    parts.append("</svg>")
    (OUT_DIR / "error-categories-all-suites.svg").write_text("\n".join(parts), encoding="utf-8")


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    summaries = {
        (m_dir, s_id): load_summary(m_dir, s_id)
        for m_dir, _ in MODELS
        for s_id, _, _ in SUITES
    }
    write_cross_domain_heatmap(summaries)
    write_browsing_pooled_ci(summaries)
    write_skill_trigger_rate()
    write_error_categories(summaries)
    print("Generated 4 SVGs in", OUT_DIR)


if __name__ == "__main__":
    main()
