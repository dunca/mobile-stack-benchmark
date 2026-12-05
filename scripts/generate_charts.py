#!/usr/bin/env python3
"""Generate SVG comparison charts from results/benchmark_results.json."""

import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RESULTS_PATH = ROOT / "results" / "benchmark_results.json"
CHARTS_DIR = ROOT / "charts"

COLORS = {
    "kmp_swiftui": "#0ea5e9",
    "kmp": "#6366f1",
    "kmp_compose": "#6366f1",
    "rn_bare": "#10b981",
    "rn_expo": "#f59e0b",
    "flutter": "#ef4444",
}

FONT = "system-ui, -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif"


def svg_header(width, height, title, subtitle, date_label=""):
    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-label="{html.escape(title)}">',
        f'  <rect x="0" y="0" width="{width}" height="{height}" rx="12" fill="#ffffff" stroke="#e2e8f0" stroke-width="1.5"/>',
        f'  <text x="28" y="38" font-family="{FONT}" font-size="19" font-weight="700" fill="#0f172a">{html.escape(title)}</text>',
    ]
    if date_label:
        lines.append(f'  <text x="{width - 28}" y="36" text-anchor="end" font-family="{FONT}" font-size="11.5" fill="#94a3b8">{html.escape(f"Tested {date_label}")}</text>')
    lines.extend([
        f'  <text x="28" y="59" font-family="{FONT}" font-size="12.5" fill="#64748b">{html.escape(subtitle)}</text>',
        f'  <line x1="28" y1="73" x2="{width - 28}" y2="73" stroke="#f1f5f9" stroke-width="1.5"/>',
    ])
    return lines


def draw_panel_title(lines, x, y, title, sub=""):
    lines.append(f'  <text x="{x}" y="{y}" font-family="{FONT}" font-size="14.5" font-weight="700" fill="#1e293b">{html.escape(title)}</text>')
    if sub:
        lines.append(f'  <text x="{x}" y="{y + 17}" font-family="{FONT}" font-size="11" fill="#64748b">{html.escape(sub)}</text>')


def draw_hbar_panel(lines, x, y, w, title, sub, items, max_val, unit, grouped=False, legend=None, right_pad=88):
    draw_panel_title(lines, x, y, title, sub)
    cur_y = y + 36
    if legend:
        lx = x
        for lbl, col, op in legend:
            lines.append(f'  <rect x="{lx}" y="{cur_y - 10}" width="11" height="11" rx="2.5" fill="{col}" fill-opacity="{op}"/>')
            lines.append(f'  <text x="{lx + 15}" y="{cur_y}" font-family="{FONT}" font-size="11" fill="#475569">{html.escape(lbl)}</text>')
            lx += 15 + len(lbl) * 6.4 + 14
        cur_y += 22

    label_w = 112
    bar_area_w = w - label_w - right_pad
    bar_x = x + label_w

    steps = 4
    total_rows_h = len(items) * (50 if grouped else 46)
    for s in range(steps + 1):
        gx = bar_x + (bar_area_w * s / steps)
        gv = max_val * s / steps
        lines.append(f'  <line x1="{gx:.1f}" y1="{cur_y - 6}" x2="{gx:.1f}" y2="{cur_y + total_rows_h - 10}" stroke="#f1f5f9" stroke-width="1"/>')
        lbl_txt = f"{gv:.0f}" if gv == int(gv) else f"{gv:.1f}"
        lines.append(f'  <text x="{gx:.1f}" y="{cur_y + total_rows_h + 6}" text-anchor="middle" font-family="{FONT}" font-size="10.5" fill="#94a3b8">{lbl_txt}</text>')

    for item in items:
        if not grouped:
            name, val, color, extra = item
            bw = max(3.0, (val / max_val) * bar_area_w)
            lines.append(f'  <text x="{bar_x - 8}" y="{cur_y + 17}" text-anchor="end" font-family="{FONT}" font-size="12" font-weight="600" fill="#334155">{html.escape(name)}</text>')
            lines.append(f'  <rect x="{bar_x}" y="{cur_y + 2}" width="{bw:.1f}" height="22" rx="5" fill="{color}"/>')
            if unit == "MB":
                val_str = f"{val:.2f} MB" if val < 15 else f"{val:.1f} MB"
            else:
                val_str = f"{int(round(val))} {unit}"
            txt = val_str if not extra else f"{val_str} ({extra})"
            lines.append(f'  <text x="{bar_x + bw + 7:.1f}" y="{cur_y + 17}" font-family="{FONT}" font-size="11.5" font-weight="600" fill="#0f172a">{html.escape(txt)}</text>')
            cur_y += 46
        else:
            name, val1, val2, color = item
            bw1 = max(3.0, (val1 / max_val) * bar_area_w)
            bw2 = max(3.0, (val2 / max_val) * bar_area_w)
            lines.append(f'  <text x="{bar_x - 8}" y="{cur_y + 21}" text-anchor="end" font-family="{FONT}" font-size="12" font-weight="600" fill="#334155">{html.escape(name)}</text>')
            lines.append(f'  <rect x="{bar_x}" y="{cur_y}" width="{bw1:.1f}" height="15" rx="4" fill="{color}"/>')
            lines.append(f'  <rect x="{bar_x}" y="{cur_y + 18}" width="{bw2:.1f}" height="13" rx="3.5" fill="{color}" fill-opacity="0.42"/>')
            v1s = f"{val1:.1f} {unit}" if unit == "MB" else f"{int(round(val1))} {unit}"
            v2s = f"{val2:.1f} {unit}" if unit == "MB" else f"{int(round(val2))} {unit}"
            lines.append(f'  <text x="{bar_x + bw1 + 6:.1f}" y="{cur_y + 11.5}" font-family="{FONT}" font-size="11" font-weight="600" fill="#0f172a">{html.escape(v1s)}</text>')
            lines.append(f'  <text x="{bar_x + bw2 + 6:.1f}" y="{cur_y + 28.5}" font-family="{FONT}" font-size="10.5" fill="#475569">{html.escape(v2s)}</text>')
            cur_y += 50


def make_binary_size_svg(data):
    w, h = 960, 425
    date_label = data["metadata"].get("benchmark_date", "")
    lines = svg_header(w, h, "Release Binary Size Comparison (Lower is Better)", "Minimal E2EE push client (AES-256-GCM, HTTP/WS, Secure Storage, Notifications) - Release R8 / AOT / Hermes", date_label)

    a = data["android"]["apps"]
    android_items = [
        ("KMP (Compose)", a["kmp"]["apk_arm64_mb"], COLORS["kmp"], "univ 1.26"),
        ("Flutter", a["flutter"]["apk_arm64_mb"], COLORS["flutter"], "univ 45.2"),
        ("RN Bare", a["rn_bare"]["apk_arm64_mb"], COLORS["rn_bare"], "univ 52.7"),
        ("RN Expo", a["rn_expo"]["apk_arm64_mb"], COLORS["rn_expo"], "univ 67.4"),
    ]
    draw_hbar_panel(lines, 28, 104, 430, "Android Release APK (arm64-v8a)", "Parentheses show universal multi-ABI APK (MB)", android_items, 24.0, "MB", right_pad=115)

    lines.append('  <line x1="480" y1="92" x2="480" y2="398" stroke="#e2e8f0" stroke-width="1"/>')

    i = data["ios"]["apps"]
    ios_items = [
        ("KMP + SwiftUI", i["kmp_swiftui"]["ipa_mb"], COLORS["kmp_swiftui"], ".app 9.2"),
        ("RN Bare", i["rn_bare"]["ipa_mb"], COLORS["rn_bare"], ".app 22.0"),
        ("Flutter", i["flutter"]["ipa_mb"], COLORS["flutter"], ".app 15.3"),
        ("RN Expo", i["rn_expo"]["ipa_mb"], COLORS["rn_expo"], ".app 32.2"),
        ("KMP + Compose", i["kmp_compose"]["ipa_mb"], COLORS["kmp_compose"], ".app 33.4"),
    ]
    draw_hbar_panel(lines, 502, 104, 430, "iOS Release .ipa (arm64, compressed)", "Parentheses show uncompressed .app bundle (MB)", ios_items, 12.0, "MB", right_pad=115)

    lines.append("</svg>")
    return "\n".join(lines)


def make_memory_svg(data):
    w, h = 960, 455
    date_label = data["metadata"].get("benchmark_date", "")
    lines = svg_header(w, h, "Runtime Memory Usage (Lower is Better)", "Android: adb dumpsys meminfo (FG 3-run median PSS)  |  iOS: Instruments Activity Monitor (Physical Footprint)", date_label)

    a = data["android"]["apps"]
    android_items = [
        ("KMP (Compose)", a["kmp"]["fg_pss_mb"], COLORS["kmp"], ""),
        ("RN Bare", a["rn_bare"]["fg_pss_mb"], COLORS["rn_bare"], ""),
        ("RN Expo", a["rn_expo"]["fg_pss_mb"], COLORS["rn_expo"], ""),
        ("Flutter", a["flutter"]["fg_pss_mb"], COLORS["flutter"], ""),
    ]
    draw_hbar_panel(lines, 28, 104, 430, "Android Foreground TOTAL PSS (MB)", "API 37 arm64-v8a emulator, steady state after 5s", android_items, 80.0, "MB", right_pad=65)

    lines.append('  <line x1="480" y1="92" x2="480" y2="430" stroke="#e2e8f0" stroke-width="1"/>')

    i = data["ios"]["apps"]
    ios_items = [
        ("RN Bare", i["rn_bare"]["mem_steady_mb"], i["rn_bare"]["mem_peak_mb"], COLORS["rn_bare"]),
        ("KMP + SwiftUI", i["kmp_swiftui"]["mem_steady_mb"], i["kmp_swiftui"]["mem_peak_mb"], COLORS["kmp_swiftui"]),
        ("RN Expo", i["rn_expo"]["mem_steady_mb"], i["rn_expo"]["mem_peak_mb"], COLORS["rn_expo"]),
        ("KMP + Compose", i["kmp_compose"]["mem_steady_mb"], i["kmp_compose"]["mem_peak_mb"], COLORS["kmp_compose"]),
        ("Flutter", i["flutter"]["mem_steady_mb"], i["flutter"]["mem_peak_mb"], COLORS["flutter"]),
    ]
    legend = [("Steady (5-13s)", "#475569", "1.0"), ("Peak (Launch)", "#475569", "0.42")]
    draw_hbar_panel(lines, 502, 104, 430, "iOS Physical Footprint (MB)", "iPhone 17 Pro (iOS 27.2.1); includes Metal GPU surfaces", ios_items, 180.0, "MB", grouped=True, legend=legend, right_pad=65)

    lines.append("</svg>")
    return "\n".join(lines)


def make_startup_svg(data):
    w, h = 960, 455
    date_label = data["metadata"].get("benchmark_date", "")
    lines = svg_header(w, h, "App Launch Speed (Lower is Better)", "Android: am start -W post-warmup medians  |  iOS: Instruments App Launch (3-run medians)", date_label)

    a = data["android"]["apps"]
    android_items = [
        ("RN Expo", a["rn_expo"]["cold_start_median_ms"], a["rn_expo"]["warm_start_median_ms"], COLORS["rn_expo"]),
        ("KMP (Compose)", a["kmp"]["cold_start_median_ms"], a["kmp"]["warm_start_median_ms"], COLORS["kmp"]),
        ("RN Bare", a["rn_bare"]["cold_start_median_ms"], a["rn_bare"]["warm_start_median_ms"], COLORS["rn_bare"]),
        ("Flutter", a["flutter"]["cold_start_median_ms"], a["flutter"]["warm_start_median_ms"], COLORS["flutter"]),
    ]
    draw_hbar_panel(lines, 28, 104, 430, "Android Cold vs. Warm Start (ms)", "5 cold runs, 3 warm runs per app", android_items, 480.0, "ms", grouped=True, legend=[("Cold (5-run med)", "#475569", "1.0"), ("Warm (3-run med)", "#475569", "0.42")], right_pad=62)

    lines.append('  <line x1="480" y1="92" x2="480" y2="430" stroke="#e2e8f0" stroke-width="1"/>')

    i = data["ios"]["apps"]
    ios_items = [
        ("RN Bare", i["rn_bare"]["launch_median_ms"], i["rn_bare"]["uikit_lifecycle_median_ms"], COLORS["rn_bare"]),
        ("RN Expo", i["rn_expo"]["launch_median_ms"], i["rn_expo"]["uikit_lifecycle_median_ms"], COLORS["rn_expo"]),
        ("KMP + SwiftUI", i["kmp_swiftui"]["launch_median_ms"], i["kmp_swiftui"]["uikit_lifecycle_median_ms"], COLORS["kmp_swiftui"]),
        ("Flutter", i["flutter"]["launch_median_ms"], i["flutter"]["uikit_lifecycle_median_ms"], COLORS["flutter"]),
        ("KMP + Compose", i["kmp_compose"]["launch_median_ms"], i["kmp_compose"]["uikit_lifecycle_median_ms"], COLORS["kmp_compose"]),
    ]
    draw_hbar_panel(lines, 502, 104, 430, "iOS Cold Launch (ms)", "3 runs via Instruments App Launch on iPhone 17 Pro", ios_items, 480.0, "ms", grouped=True, legend=[("Trace-to-First-Frame", "#475569", "1.0"), ("UIKit Lifecycle", "#475569", "0.42")], right_pad=62)

    lines.append("</svg>")
    return "\n".join(lines)


def make_cpu_timeline_svg(data):
    w, h = 960, 480
    date_label = data["metadata"].get("benchmark_date", "")
    lines = svg_header(w, h, "Cold-Start CPU Cost & iOS Memory Timeline (0-13s)", "Startup CPU time consumed in first ~3s  |  iOS physical footprint trajectory over 13s", date_label)

    a = data["android"]["apps"]
    android_cpu = [
        ("KMP (Compose)", a["kmp"]["startup_cpu_ms"], COLORS["kmp"]),
        ("RN Bare", a["rn_bare"]["startup_cpu_ms"], COLORS["rn_bare"]),
        ("RN Expo", a["rn_expo"]["startup_cpu_ms"], COLORS["rn_expo"]),
        ("Flutter", a["flutter"]["startup_cpu_ms"], COLORS["flutter"]),
    ]
    draw_panel_title(lines, 28, 104, "Cold-Start CPU Time (ms, first ~3s)", "Android (top, /proc/stat) vs. iOS (bottom, Activity Monitor)")

    lx, ly, lw = 28, 145, 420
    label_w, right_pad = 110, 62
    bar_w = lw - label_w - right_pad
    bx = lx + label_w

    lines.append(f'  <text x="{bx}" y="{ly - 4}" font-family="{FONT}" font-size="10.5" font-weight="700" fill="#64748b">ANDROID (max 840 ms)</text>')
    cy = ly + 5
    for name, val, col in android_cpu:
        bw = max(3.0, (val / 900.0) * bar_w)
        lines.append(f'  <text x="{bx - 8}" y="{cy + 13}" text-anchor="end" font-family="{FONT}" font-size="11.5" font-weight="600" fill="#334155">{html.escape(name)}</text>')
        lines.append(f'  <rect x="{bx}" y="{cy + 1}" width="{bw:.1f}" height="17" rx="4" fill="{col}"/>')
        lines.append(f'  <text x="{bx + bw + 6:.1f}" y="{cy + 13}" font-family="{FONT}" font-size="11" font-weight="600" fill="#0f172a">{val:.0f} ms</text>')
        cy += 26

    i = data["ios"]["apps"]
    ios_cpu = [
        ("KMP + SwiftUI", i["kmp_swiftui"]["startup_cpu_ms"], COLORS["kmp_swiftui"]),
        ("RN Bare", i["rn_bare"]["startup_cpu_ms"], COLORS["rn_bare"]),
        ("KMP + Compose", i["kmp_compose"]["startup_cpu_ms"], COLORS["kmp_compose"]),
        ("RN Expo", i["rn_expo"]["startup_cpu_ms"], COLORS["rn_expo"]),
        ("Flutter", i["flutter"]["startup_cpu_ms"], COLORS["flutter"]),
    ]
    cy += 20
    lines.append(f'  <text x="{bx}" y="{cy - 4}" font-family="{FONT}" font-size="10.5" font-weight="700" fill="#64748b">iOS (max 147 ms)</text>')
    cy += 5
    for name, val, col in ios_cpu:
        bw = max(3.0, (val / 900.0) * bar_w)
        lines.append(f'  <text x="{bx - 8}" y="{cy + 13}" text-anchor="end" font-family="{FONT}" font-size="11.5" font-weight="600" fill="#334155">{html.escape(name)}</text>')
        lines.append(f'  <rect x="{bx}" y="{cy + 1}" width="{bw:.1f}" height="17" rx="4" fill="{col}"/>')
        lines.append(f'  <text x="{bx + bw + 6:.1f}" y="{cy + 13}" font-family="{FONT}" font-size="11" font-weight="600" fill="#0f172a">{val:.1f} ms</text>')
        cy += 26

    lines.append('  <line x1="472" y1="92" x2="472" y2="452" stroke="#e2e8f0" stroke-width="1"/>')

    # Right panel: iOS memory timeline line chart
    px, py, pw, ph = 542, 165, 385, 255
    draw_panel_title(lines, 496, 104, "iOS Physical Footprint Over Time (0-13s)", "Dashed line marks Apple's 24 MB Notification Service Extension limit")

    max_t = 13.5
    max_m = 180.0
    for mv in [0, 45, 90, 135, 180]:
        gy = py + ph - (mv / max_m) * ph
        lines.append(f'  <line x1="{px}" y1="{gy:.1f}" x2="{px + pw}" y2="{gy:.1f}" stroke="#f1f5f9" stroke-width="1"/>')
        lines.append(f'  <text x="{px - 8}" y="{gy + 4:.1f}" text-anchor="end" font-family="{FONT}" font-size="10" fill="#94a3b8">{mv} MB</text>')

    for tv in [0, 3, 6, 9, 12]:
        gx = px + (tv / max_t) * pw
        lines.append(f'  <line x1="{gx:.1f}" y1="{py}" x2="{gx:.1f}" y2="{py + ph}" stroke="#f1f5f9" stroke-width="1"/>')
        lines.append(f'  <text x="{gx:.1f}" y="{py + ph + 16}" text-anchor="middle" font-family="{FONT}" font-size="10" fill="#94a3b8">{tv}s</text>')

    nse_y = py + ph - (24.0 / max_m) * ph
    lines.append(f'  <line x1="{px}" y1="{nse_y:.1f}" x2="{px + pw}" y2="{nse_y:.1f}" stroke="#94a3b8" stroke-width="1.2" stroke-dasharray="5,4"/>')
    lines.append(f'  <text x="{px + pw - 2}" y="{nse_y - 5:.1f}" text-anchor="end" font-family="{FONT}" font-size="10" font-weight="600" fill="#64748b">24 MB NSE limit</text>')

    for key in ["flutter", "kmp_compose", "rn_expo", "kmp_swiftui", "rn_bare"]:
        pts = i[key]["timeline_mem_mb"]
        col = COLORS[key]
        poly = " ".join(f"{px + (t / max_t) * pw:.1f},{py + ph - (m / max_m) * ph:.1f}" for t, m in pts)
        lines.append(f'  <polyline fill="none" stroke="{col}" stroke-width="2.4" stroke-linejoin="round" stroke-linecap="round" points="{poly}"/>')
        lx_end = px + (pts[-1][0] / max_t) * pw
        ly_end = py + ph - (pts[-1][1] / max_m) * ph
        lines.append(f'  <circle cx="{lx_end:.1f}" cy="{ly_end:.1f}" r="3.2" fill="{col}"/>')

    # Clean end labels for top two lines
    lines.append(f'  <text x="{px + pw - 6}" y="{py + ph - (111.89 / max_m) * ph - 8:.1f}" text-anchor="end" font-family="{FONT}" font-size="10" font-weight="600" fill="{COLORS["flutter"]}">111.9 MB</text>')
    lines.append(f'  <text x="{px + pw - 6}" y="{py + ph - (34.60 / max_m) * ph - 8:.1f}" text-anchor="end" font-family="{FONT}" font-size="10" font-weight="600" fill="{COLORS["kmp_compose"]}">34.6 MB</text>')

    leg_items = [
        ("Flutter", COLORS["flutter"], 62),
        ("KMP+Compose", COLORS["kmp_compose"], 100),
        ("RN Expo", COLORS["rn_expo"], 68),
        ("KMP+SwiftUI", COLORS["kmp_swiftui"], 92),
        ("RN Bare", COLORS["rn_bare"], 62),
    ]
    lx_cur = 496
    for lbl, col, step_w in leg_items:
        lines.append(f'  <rect x="{lx_cur}" y="135" width="9" height="9" rx="2" fill="{col}"/>')
        lines.append(f'  <text x="{lx_cur + 13}" y="143" font-family="{FONT}" font-size="10.5" font-weight="600" fill="#334155">{html.escape(lbl)}</text>')
        lx_cur += step_w

    lines.append("</svg>")
    return "\n".join(lines)


def main():
    data = json.loads(RESULTS_PATH.read_text())
    CHARTS_DIR.mkdir(exist_ok=True)
    outputs = {
        "binary-size.svg": make_binary_size_svg(data),
        "memory-usage.svg": make_memory_svg(data),
        "startup-speed.svg": make_startup_svg(data),
        "cpu-and-ios-timeline.svg": make_cpu_timeline_svg(data),
    }
    for fname, content in outputs.items():
        p = CHARTS_DIR / fname
        p.write_text(content)
        print(f"Wrote {p}")


if __name__ == "__main__":
    main()
