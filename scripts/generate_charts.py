#!/usr/bin/env python3
"""Generate standalone vector icons (assets/icons/) and dark-studio SVG charts (charts/)."""

import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RESULTS_PATH = ROOT / "results" / "benchmark_results.json"
CHARTS_DIR = ROOT / "charts"
ICONS_DIR = ROOT / "assets" / "icons"

FONT = "system-ui, -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif"

# Canonical 5-stack order used across EVERY chart, table, and legend
IOS_ORDER = ["kmp_swiftui", "kmp_compose", "rn_bare", "rn_expo", "flutter"]
ANDROID_MAP = {
    "kmp_swiftui": None,
    "kmp_compose": "kmp",
    "rn_bare": "rn_bare",
    "rn_expo": "rn_expo",
    "flutter": "flutter",
}

DISPLAY_NAMES = {
    "kmp_swiftui": "KMP + SwiftUI",
    "kmp_compose": "KMP + Compose MP",
    "rn_bare": "RN Bare",
    "rn_expo": "RN Expo",
    "flutter": "Flutter",
}

PALETTE = {
    "kmp_swiftui": ("#38bdf8", "#0284c7", "#7dd3fc"),
    "kmp_compose": ("#a78bfa", "#7c3aed", "#c4b5fd"),
    "rn_bare": ("#34d399", "#059669", "#6ee7b7"),
    "rn_expo": ("#fbbf24", "#d97706", "#fcd34d"),
    "flutter": ("#fb7185", "#e11d48", "#fda4af"),
}

BG_CANVAS = "#0b1120"
BG_CARD = "#111a2e"
BORDER_OUTER = "#1e293b"
BORDER_CARD = "#23324d"
GRID_LINE = "#1e293b"
TEXT_PRIMARY = "#f8fafc"
TEXT_SECONDARY = "#94a3b8"
TEXT_MUTED = "#64748b"
BEST_BG = "#064e3b"
BEST_BORDER = "#10b981"
BEST_TEXT = "#6ee7b7"


def icon_shapes(name, standalone=False):
    """Return vector primitives inside a 24x24 coordinate system."""
    if name == "android":
        eye_cut = "#ffffff" if standalone else "#0b1120"
        return [
            '<line x1="7.5" y1="6.8" x2="5.7" y2="3.8" stroke="#3ddc84" stroke-width="1.8" stroke-linecap="round"/>',
            '<line x1="16.5" y1="6.8" x2="18.3" y2="3.8" stroke="#3ddc84" stroke-width="1.8" stroke-linecap="round"/>',
            '<path d="M4.0 15.6 C4.0 9.9 7.6 6.8 12.0 6.8 C16.4 6.8 20.0 9.9 20.0 15.6 L20.0 16.6 C20.0 17.5 19.3 18.2 18.4 18.2 L5.6 18.2 C4.7 18.2 4.0 17.5 4.0 16.6 Z" fill="#3ddc84"/>',
            f'<circle cx="9.0" cy="12.6" r="1.25" fill="{eye_cut}"/>',
            f'<circle cx="15.0" cy="12.6" r="1.25" fill="{eye_cut}"/>',
        ]
    if name == "ios":
        fill = "#8b949e" if standalone else "#f1f5f9"
        return [
            f'<path d="M12.6 5.5 C13.2 4.1 14.5 3.1 15.9 3.0 C16.0 4.5 14.8 5.9 13.4 6.2 C12.9 6.3 12.4 5.9 12.6 5.5 Z" fill="{fill}"/>',
            f'<path d="M16.4 12.7 C16.4 10.5 18.1 9.4 18.2 9.3 C17.1 7.8 15.5 7.6 14.9 7.6 C13.5 7.4 12.2 8.4 11.6 8.4 C11.0 8.4 9.9 7.6 8.8 7.6 C7.4 7.6 6.0 8.4 5.3 9.8 C3.8 12.5 4.9 16.5 6.3 18.6 C7.0 19.7 7.9 20.9 9.0 20.8 C10.1 20.8 10.6 20.1 11.9 20.1 C13.2 20.1 13.6 20.8 14.8 20.8 C16.0 20.8 16.7 19.7 17.5 18.6 C18.3 17.4 18.7 16.2 18.7 16.1 C18.6 16.0 16.4 15.1 16.4 12.7 Z" fill="{fill}"/>',
        ]
    if name == "kmp_swiftui":
        return [
            '<rect x="1" y="1" width="22" height="22" rx="6" fill="#0c192c" stroke="#38bdf8" stroke-width="1.2"/>',
            '<path d="M17.8 6.0 C19.0 8.9 18.5 12.3 16.5 14.5 C17.6 15.6 18.3 16.8 18.4 17.9 C16.8 17.1 15.1 16.9 13.5 17.5 C10.6 18.6 7.0 17.4 4.8 14.7 C6.9 15.8 9.4 15.9 11.4 14.9 C9.3 13.4 7.4 11.2 6.2 8.6 C8.2 10.4 10.5 11.8 12.7 12.6 C10.9 10.5 9.5 8.0 8.9 5.3 C10.9 7.6 13.3 9.6 15.6 10.8 C16.7 9.3 17.4 7.6 17.8 6.0 Z" fill="#38bdf8"/>',
        ]
    if name == "kmp_compose":
        return [
            '<rect x="1" y="1" width="22" height="22" rx="6" fill="#171130" stroke="#a78bfa" stroke-width="1.2"/>',
            '<polygon points="6.2,6.0 18.0,6.0 12.1,12.0 18.0,18.0 6.2,18.0" fill="#a78bfa"/>',
            '<polygon points="6.2,6.0 12.5,6.0 6.2,12.3" fill="#ddd6fe"/>',
            '<polygon points="6.2,12.3 12.1,12.0 18.0,18.0 6.2,18.0" fill="#7c3aed"/>',
        ]
    if name == "rn_bare":
        return [
            '<rect x="1" y="1" width="22" height="22" rx="6" fill="#071f19" stroke="#34d399" stroke-width="1.2"/>',
            '<circle cx="12" cy="12" r="1.65" fill="#34d399"/>',
            '<ellipse cx="12" cy="12" rx="7.6" ry="2.8" fill="none" stroke="#34d399" stroke-width="1.35"/>',
            '<ellipse cx="12" cy="12" rx="7.6" ry="2.8" fill="none" stroke="#34d399" stroke-width="1.35" transform="rotate(60 12 12)"/>',
            '<ellipse cx="12" cy="12" rx="7.6" ry="2.8" fill="none" stroke="#34d399" stroke-width="1.35" transform="rotate(120 12 12)"/>',
        ]
    if name == "rn_expo":
        return [
            '<rect x="1" y="1" width="22" height="22" rx="6" fill="#211605" stroke="#fbbf24" stroke-width="1.2"/>',
            '<path d="M12.0 5.3 C11.3 5.3 10.7 5.7 10.2 6.6 L5.2 16.4 C4.7 17.4 5.4 18.4 6.5 18.4 C7.2 18.4 7.8 18.0 8.2 17.2 L12.0 9.6 L15.8 17.2 C16.2 18.0 16.8 18.4 17.5 18.4 C18.6 18.4 19.3 17.4 18.8 16.4 L13.8 6.6 C13.3 5.7 12.7 5.3 12.0 5.3 Z" fill="#fbbf24"/>',
        ]
    if name == "flutter":
        return [
            '<rect x="1" y="1" width="22" height="22" rx="6" fill="#240b15" stroke="#fb7185" stroke-width="1.2"/>',
            '<polygon points="13.1,4.8 5.8,12.1 8.1,14.4 17.7,4.8" fill="#fda4af"/>',
            '<polygon points="13.1,11.2 9.2,15.1 13.1,19.0 17.7,19.0 13.8,15.1 17.7,11.2" fill="#fb7185"/>',
        ]
    raise ValueError(f"Unknown icon: {name}")


def render_inline_icon(lines, name, x, y, size=18):
    scale = size / 24.0
    lines.append(f'  <g transform="translate({x:.1f},{y:.1f}) scale({scale:.4f})">')
    for shape in icon_shapes(name, standalone=False):
        lines.append(f"    {shape}")
    lines.append("  </g>")


def write_standalone_icons():
    ICONS_DIR.mkdir(parents=True, exist_ok=True)
    slug_map = {
        "android": "android.svg",
        "ios": "ios.svg",
        "kmp_swiftui": "kmp-swiftui.svg",
        "kmp_compose": "kmp-compose.svg",
        "rn_bare": "rn-bare.svg",
        "rn_expo": "rn-expo.svg",
        "flutter": "flutter.svg",
    }
    for name, fname in slug_map.items():
        body = "\n  ".join(icon_shapes(name, standalone=True))
        svg = (
            f'<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" role="img" aria-label="{html.escape(name)}">\n'
            f"  {body}\n"
            f"</svg>\n"
        )
        p = ICONS_DIR / fname
        p.write_text(svg)
        print(f"Wrote {p}")


def defs_block():
    lines = ["  <defs>"]
    for key, (c1, c2, _) in PALETTE.items():
        lines.append(f'    <linearGradient id="grad_{key}" x1="0%" y1="0%" x2="100%" y2="0%">')
        lines.append(f'      <stop offset="0%" stop-color="{c1}"/>')
        lines.append(f'      <stop offset="100%" stop-color="{c2}"/>')
        lines.append("    </linearGradient>")
    lines.extend([
        '    <linearGradient id="area_flutter" x1="0%" y1="0%" x2="0%" y2="100%">',
        '      <stop offset="0%" stop-color="#fb7185" stop-opacity="0.24"/>',
        '      <stop offset="100%" stop-color="#fb7185" stop-opacity="0.0"/>',
        "    </linearGradient>",
        '    <linearGradient id="area_kmp_compose" x1="0%" y1="0%" x2="0%" y2="100%">',
        '      <stop offset="0%" stop-color="#a78bfa" stop-opacity="0.18"/>',
        '      <stop offset="100%" stop-color="#a78bfa" stop-opacity="0.0"/>',
        "    </linearGradient>",
        "  </defs>",
    ])
    return lines


def svg_header(width, height, title, subtitle, date_label=""):
    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-label="{html.escape(title)}">',
        *defs_block(),
        f'  <rect x="0" y="0" width="{width}" height="{height}" rx="14" fill="{BG_CANVAS}" stroke="{BORDER_OUTER}" stroke-width="1.5"/>',
        f'  <text x="28" y="38" font-family="{FONT}" font-size="20" font-weight="700" fill="{TEXT_PRIMARY}">{html.escape(title)}</text>',
    ]
    if date_label:
        pill_w = 128
        px = width - 28 - pill_w
        lines.append(f'  <rect x="{px}" y="18" width="{pill_w}" height="24" rx="12" fill="#172554" stroke="#1d4ed8" stroke-width="1"/>')
        lines.append(f'  <text x="{px + pill_w / 2:.1f}" y="34" text-anchor="middle" font-family="{FONT}" font-size="11" font-weight="600" fill="#93c5fd">{html.escape(f"Tested {date_label}")}</text>')
    lines.extend([
        f'  <text x="28" y="60" font-family="{FONT}" font-size="12.5" fill="{TEXT_SECONDARY}">{html.escape(subtitle)}</text>',
        f'  <line x1="28" y1="74" x2="{width - 28}" y2="74" stroke="{BORDER_OUTER}" stroke-width="1.2"/>',
    ])
    return lines


def draw_card(lines, x, y, w, h, title, sub="", platform_icon=None):
    lines.append(f'  <rect x="{x}" y="{y}" width="{w}" height="{h}" rx="11" fill="{BG_CARD}" stroke="{BORDER_CARD}" stroke-width="1.2"/>')
    title_x = x + 18
    if platform_icon:
        render_inline_icon(lines, platform_icon, x + 16, y + 12, size=18)
        title_x = x + 40
    lines.append(f'  <text x="{title_x}" y="{y + 26}" font-family="{FONT}" font-size="14.5" font-weight="700" fill="{TEXT_PRIMARY}">{html.escape(title)}</text>')
    if sub:
        lines.append(f'  <text x="{x + 18}" y="{y + 44}" font-family="{FONT}" font-size="11" fill="{TEXT_SECONDARY}">{html.escape(sub)}</text>')


def draw_best_badge(lines, x, y):
    lines.append(f'  <rect x="{x:.1f}" y="{y:.1f}" width="38" height="16" rx="8" fill="{BEST_BG}" stroke="{BEST_BORDER}" stroke-width="0.9"/>')
    lines.append(f'  <text x="{x + 19:.1f}" y="{y + 11.5:.1f}" text-anchor="middle" font-family="{FONT}" font-size="9" font-weight="700" fill="{BEST_TEXT}">BEST</text>')


def draw_hbar_card(
    lines, x, y, w, h, title, sub, items, max_val, unit,
    platform_icon=None, grouped=False, legend=None, vline=None, label_w=148, right_pad=168
):
    """Render a 5-row parity horizontal bar card with tech icons and aligned baselines."""
    draw_card(lines, x, y, w, h, title, sub, platform_icon=platform_icon)
    cur_y = y + 66
    if legend:
        lx = x + 18
        for lbl, op in legend:
            lines.append(f'  <rect x="{lx}" y="{cur_y - 10}" width="11" height="11" rx="2.5" fill="#94a3b8" fill-opacity="{op}"/>')
            lines.append(f'  <text x="{lx + 16}" y="{cur_y}" font-family="{FONT}" font-size="11" fill="{TEXT_SECONDARY}">{html.escape(lbl)}</text>')
            lx += 16 + len(lbl) * 6.5 + 18
        cur_y += 24

    bar_x = x + 18 + label_w
    bar_area_w = w - 36 - label_w - right_pad
    row_h = 54 if grouped else 48
    total_rows_h = len(items) * row_h

    steps = 4
    for s in range(steps + 1):
        gx = bar_x + (bar_area_w * s / steps)
        gv = max_val * s / steps
        lines.append(f'  <line x1="{gx:.1f}" y1="{cur_y - 6}" x2="{gx:.1f}" y2="{cur_y + total_rows_h - 8}" stroke="{GRID_LINE}" stroke-width="1"/>')
        lbl_txt = f"{gv:.0f}" if gv == int(gv) else f"{gv:.1f}"
        lines.append(f'  <text x="{gx:.1f}" y="{cur_y + total_rows_h + 9}" text-anchor="middle" font-family="{FONT}" font-size="10.5" fill="{TEXT_MUTED}">{lbl_txt}</text>')

    if vline is not None:
        v_val, v_label = vline
        vx = bar_x + (v_val / max_val) * bar_area_w
        lines.append(f'  <line x1="{vx:.1f}" y1="{cur_y - 10}" x2="{vx:.1f}" y2="{cur_y + total_rows_h - 6}" stroke="#38bdf8" stroke-width="1.3" stroke-dasharray="4,3"/>')
        lines.append(f'  <text x="{vx + 4:.1f}" y="{cur_y - 11}" font-family="{FONT}" font-size="9.5" font-weight="600" fill="#7dd3fc">{html.escape(v_label)}</text>')

    for item in items:
        key = item[0]
        name = DISPLAY_NAMES[key]
        gid = f"grad_{key}"
        c_light = PALETTE[key][2]

        if item[1] is None:
            # Parity placeholder row (KMP + SwiftUI on Android cards)
            placeholder_text = item[2]
            icon_y = cur_y + (7 if grouped else 3)
            text_y = cur_y + (20 if grouped else 16)
            track_y = cur_y + (5 if grouped else 2)
            track_h = 22 if grouped else 20
            render_inline_icon(lines, key, x + 16, icon_y, size=18)
            lines.append(f'  <text x="{x + 40}" y="{text_y}" font-family="{FONT}" font-size="11.5" font-weight="600" fill="{TEXT_SECONDARY}">{html.escape(name)}</text>')
            lines.append(f'  <rect x="{bar_x}" y="{track_y}" width="{bar_area_w:.1f}" height="{track_h}" rx="5" fill="#0f172a" stroke="#1e293b" stroke-width="1" stroke-dasharray="4,3"/>')
            lines.append(f'  <text x="{bar_x + bar_area_w / 2:.1f}" y="{track_y + track_h / 2 + 3.5:.1f}" text-anchor="middle" font-family="{FONT}" font-size="10" font-style="italic" fill="{TEXT_MUTED}">{html.escape(placeholder_text)}</text>')
            cur_y += row_h
            continue

        if not grouped:
            _, val, extra, is_best = item
            render_inline_icon(lines, key, x + 16, cur_y + 3, size=18)
            lines.append(f'  <text x="{x + 40}" y="{cur_y + 16}" font-family="{FONT}" font-size="11.5" font-weight="600" fill="{TEXT_PRIMARY}">{html.escape(name)}</text>')
            bw = max(4.0, (val / max_val) * bar_area_w)
            lines.append(f'  <rect x="{bar_x}" y="{cur_y + 2}" width="{bar_area_w:.1f}" height="20" rx="5" fill="#0f172a"/>')
            lines.append(f'  <rect x="{bar_x}" y="{cur_y + 2}" width="{bw:.1f}" height="20" rx="5" fill="url(#{gid})"/>')
            val_str = (f"{val:.2f} MB" if val < 10 else f"{val:.1f} MB") if unit == "MB" else f"{int(round(val))} {unit}"
            txt = f"{val_str} {extra}".strip()
            tx = bar_x + bw + 8
            lines.append(f'  <text x="{tx:.1f}" y="{cur_y + 16}" font-family="{FONT}" font-size="11.5" font-weight="700" fill="{BEST_TEXT if is_best else c_light}">{html.escape(txt)}</text>')
            if is_best:
                draw_best_badge(lines, tx + len(txt) * 6.5 + 8, cur_y + 4)
            cur_y += row_h
        else:
            _, val1, val2, note1, note2, is_best = item
            render_inline_icon(lines, key, x + 16, cur_y + 7, size=18)
            lines.append(f'  <text x="{x + 40}" y="{cur_y + 20}" font-family="{FONT}" font-size="11.5" font-weight="600" fill="{TEXT_PRIMARY}">{html.escape(name)}</text>')
            bw1 = max(4.0, (val1 / max_val) * bar_area_w)
            bw2 = max(4.0, (val2 / max_val) * bar_area_w)
            lines.append(f'  <rect x="{bar_x}" y="{cur_y}" width="{bar_area_w:.1f}" height="15" rx="4" fill="#0f172a"/>')
            lines.append(f'  <rect x="{bar_x}" y="{cur_y + 18}" width="{bar_area_w:.1f}" height="13" rx="3.5" fill="#0f172a"/>')
            lines.append(f'  <rect x="{bar_x}" y="{cur_y}" width="{bw1:.1f}" height="15" rx="4" fill="url(#{gid})"/>')
            lines.append(f'  <rect x="{bar_x}" y="{cur_y + 18}" width="{bw2:.1f}" height="13" rx="3.5" fill="url(#{gid})" fill-opacity="0.45"/>')

            v1s = f"{val1:.1f} {unit}" if unit == "MB" else f"{int(round(val1))} {unit}"
            v2s = f"{val2:.1f} {unit}" if unit == "MB" else f"{int(round(val2))} {unit}"
            t1 = f"{v1s} {note1}".strip()
            t2 = f"{v2s} {note2}".strip()
            tx1 = bar_x + bw1 + 7
            lines.append(f'  <text x="{tx1:.1f}" y="{cur_y + 11.5}" font-family="{FONT}" font-size="11" font-weight="700" fill="{BEST_TEXT if is_best else c_light}">{html.escape(t1)}</text>')
            if is_best:
                draw_best_badge(lines, tx1 + len(t1) * 6.3 + 7, cur_y - 0.5)
            lines.append(f'  <text x="{bar_x + bw2 + 7:.1f}" y="{cur_y + 28.5}" font-family="{FONT}" font-size="10.5" fill="{TEXT_SECONDARY}">{html.escape(t2)}</text>')
            cur_y += row_h


def make_overview_scorecard_svg(data):
    w, h = 1080, 455
    date_label = data["metadata"].get("benchmark_date", "")
    lines = svg_header(
        w, h,
        "Mobile Stack Benchmark Scorecard (Lower is Better)",
        "100% row parity across all metrics  |  Top bar: Android (API 37)  |  Bottom bar: iOS (iPhone 17 Pro)",
        date_label,
    )

    a = data["android"]["apps"]
    i = data["ios"]["apps"]

    lines.append(f'  <rect x="24" y="88" width="{w - 48}" height="345" rx="11" fill="{BG_CARD}" stroke="{BORDER_CARD}" stroke-width="1.2"/>')

    # Platform icons in top-left header
    lines.append(f'  <text x="42" y="113" font-family="{FONT}" font-size="12" font-weight="700" fill="{TEXT_PRIMARY}">STACK</text>')
    render_inline_icon(lines, "android", 42, 121, size=13)
    lines.append(f'  <text x="58" y="131" font-family="{FONT}" font-size="10.5" fill="{TEXT_SECONDARY}">Android</text>')
    render_inline_icon(lines, "ios", 112, 120, size=13)
    lines.append(f'  <text x="128" y="131" font-family="{FONT}" font-size="10.5" fill="{TEXT_SECONDARY}">iOS</text>')

    cols = [
        ("Binary Size", "arm64 APK / .ipa", 242, [
            ("kmp_swiftui", None, i["kmp_swiftui"]["ipa_mb"], 24.0, 12.0, "MB", False, True),
            ("kmp_compose", a["kmp"]["apk_arm64_mb"], i["kmp_compose"]["ipa_mb"], 24.0, 12.0, "MB", True, False),
            ("rn_bare", a["rn_bare"]["apk_arm64_mb"], i["rn_bare"]["ipa_mb"], 24.0, 12.0, "MB", False, False),
            ("rn_expo", a["rn_expo"]["apk_arm64_mb"], i["rn_expo"]["ipa_mb"], 24.0, 12.0, "MB", False, False),
            ("flutter", a["flutter"]["apk_arm64_mb"], i["flutter"]["ipa_mb"], 24.0, 12.0, "MB", False, False),
        ]),
        ("Steady Memory", "FG PSS / Footprint", 446, [
            ("kmp_swiftui", None, i["kmp_swiftui"]["mem_steady_mb"], 80.0, 130.0, "MB", False, False),
            ("kmp_compose", a["kmp"]["fg_pss_mb"], i["kmp_compose"]["mem_steady_mb"], 80.0, 130.0, "MB", True, False),
            ("rn_bare", a["rn_bare"]["fg_pss_mb"], i["rn_bare"]["mem_steady_mb"], 80.0, 130.0, "MB", False, True),
            ("rn_expo", a["rn_expo"]["fg_pss_mb"], i["rn_expo"]["mem_steady_mb"], 80.0, 130.0, "MB", False, False),
            ("flutter", a["flutter"]["fg_pss_mb"], i["flutter"]["mem_steady_mb"], 80.0, 130.0, "MB", False, False),
        ]),
        ("Cold Launch", "am start / First Frame", 650, [
            ("kmp_swiftui", None, i["kmp_swiftui"]["launch_median_ms"], 460.0, 460.0, "ms", False, False),
            ("kmp_compose", a["kmp"]["cold_start_median_ms"], i["kmp_compose"]["launch_median_ms"], 460.0, 460.0, "ms", False, False),
            ("rn_bare", a["rn_bare"]["cold_start_median_ms"], i["rn_bare"]["launch_median_ms"], 460.0, 460.0, "ms", False, True),
            ("rn_expo", a["rn_expo"]["cold_start_median_ms"], i["rn_expo"]["launch_median_ms"], 460.0, 460.0, "ms", True, False),
            ("flutter", a["flutter"]["cold_start_median_ms"], i["flutter"]["launch_median_ms"], 460.0, 460.0, "ms", False, False),
        ]),
        ("Startup CPU", "First ~3s CPU time", 854, [
            ("kmp_swiftui", None, i["kmp_swiftui"]["startup_cpu_ms"], 900.0, 165.0, "ms_cpu", False, True),
            ("kmp_compose", a["kmp"]["startup_cpu_ms"], i["kmp_compose"]["startup_cpu_ms"], 900.0, 165.0, "ms_cpu", True, False),
            ("rn_bare", a["rn_bare"]["startup_cpu_ms"], i["rn_bare"]["startup_cpu_ms"], 900.0, 165.0, "ms_cpu", False, False),
            ("rn_expo", a["rn_expo"]["startup_cpu_ms"], i["rn_expo"]["startup_cpu_ms"], 900.0, 165.0, "ms_cpu", False, False),
            ("flutter", a["flutter"]["startup_cpu_ms"], i["flutter"]["startup_cpu_ms"], 900.0, 165.0, "ms_cpu", False, False),
        ]),
    ]

    for title, sub, cx, _ in cols:
        lines.append(f'  <line x1="{cx - 12}" y1="98" x2="{cx - 12}" y2="420" stroke="{BORDER_OUTER}" stroke-width="1"/>')
        lines.append(f'  <text x="{cx}" y="114" font-family="{FONT}" font-size="13" font-weight="700" fill="{TEXT_PRIMARY}">{html.escape(title)}</text>')
        lines.append(f'  <text x="{cx}" y="129" font-family="{FONT}" font-size="10" fill="{TEXT_SECONDARY}">{html.escape(sub)}</text>')

    row_y0 = 146
    row_step = 55
    for idx, key in enumerate(IOS_ORDER):
        ry = row_y0 + idx * row_step
        lines.append(f'  <line x1="36" y1="{ry - 5}" x2="{w - 36}" y2="{ry - 5}" stroke="{BORDER_OUTER}" stroke-width="1"/>')
        render_inline_icon(lines, key, 40, ry + 11, size=24)
        lines.append(f'  <text x="72" y="{ry + 21}" font-family="{FONT}" font-size="12.5" font-weight="700" fill="{TEXT_PRIMARY}">{html.escape(DISPLAY_NAMES[key])}</text>')
        sub_tag = {
            "kmp_swiftui": "iOS only · NSE-safe core",
            "kmp_compose": "Android + iOS shared UI",
            "rn_bare": "Hermes + New Arch",
            "rn_expo": "Expo SDK 58 + Hermes",
            "flutter": "Dart AOT + Impeller",
        }[key]
        lines.append(f'  <text x="72" y="{ry + 36}" font-family="{FONT}" font-size="10" fill="{TEXT_SECONDARY}">{html.escape(sub_tag)}</text>')

    max_bw = 94.0
    for _, _, cx, rows in cols:
        for idx, (key, av, iv, amax, imax, unit, abest, ibest) in enumerate(rows):
            ry = row_y0 + idx * row_step + 7
            gid = f"grad_{key}"
            c_light = PALETTE[key][2]

            if av is None:
                lines.append(f'  <text x="{cx}" y="{ry + 10}" font-family="{FONT}" font-size="10" font-style="italic" fill="{TEXT_MUTED}">Android: iOS native only</text>')
            else:
                abw = max(4.0, min(max_bw, (av / amax) * max_bw))
                lines.append(f'  <rect x="{cx}" y="{ry + 1}" width="{max_bw:.0f}" height="10" rx="3" fill="#0f172a"/>')
                lines.append(f'  <rect x="{cx}" y="{ry + 1}" width="{abw:.1f}" height="10" rx="3" fill="url(#{gid})"/>')
                av_str = (f"{av:.2f} MB" if av < 10 else f"{av:.1f} MB") if unit == "MB" else f"{int(round(av))} ms"
                lbl = av_str + (" ★" if abest else "")
                lines.append(f'  <text x="{cx + max_bw + 8:.0f}" y="{ry + 10}" font-family="{FONT}" font-size="10.5" font-weight="700" fill="{BEST_TEXT if abest else c_light}">{html.escape(lbl)}</text>')

            ibw = max(4.0, min(max_bw, (iv / imax) * max_bw))
            lines.append(f'  <rect x="{cx}" y="{ry + 18}" width="{max_bw:.0f}" height="10" rx="3" fill="#0f172a"/>')
            lines.append(f'  <rect x="{cx}" y="{ry + 18}" width="{ibw:.1f}" height="10" rx="3" fill="url(#{gid})" fill-opacity="0.50"/>')
            if unit == "MB":
                iv_str = f"{iv:.2f} MB" if iv < 10 else f"{iv:.1f} MB"
            elif unit == "ms_cpu":
                iv_str = f"{iv:.1f} ms"
            else:
                iv_str = f"{int(round(iv))} ms"
            lbl_i = iv_str + (" ★" if ibest else "")
            lines.append(f'  <text x="{cx + max_bw + 8:.0f}" y="{ry + 27}" font-family="{FONT}" font-size="10.5" font-weight="700" fill="{BEST_TEXT if ibest else TEXT_SECONDARY}">{html.escape(lbl_i)}</text>')

    lines.append(f'  <text x="{w - 28}" y="447" text-anchor="end" font-family="{FONT}" font-size="10" fill="{TEXT_MUTED}">★ = platform winner in category</text>')
    lines.append("</svg>")
    return "\n".join(lines)


def make_binary_size_svg(data):
    w, h = 1080, 480
    date_label = data["metadata"].get("benchmark_date", "")
    lines = svg_header(
        w, h,
        "Release Binary Size Comparison (Lower is Better)",
        "Full parity 5-row layout  |  AES-256-GCM + HTTP/WS + Secure Storage + Notifications (R8 / AOT / Hermes)",
        date_label,
    )

    a = data["android"]["apps"]
    kmp_apk = a["kmp"]["apk_arm64_mb"]
    android_items = [
        ("kmp_swiftui", None, "iOS native only · shares :cryptoCore"),
        ("kmp_compose", a["kmp"]["apk_arm64_mb"], "(univ 1.26)", True),
        ("rn_bare", a["rn_bare"]["apk_arm64_mb"], f"(univ 52.7) · {a['rn_bare']['apk_arm64_mb']/kmp_apk:.1f}×", False),
        ("rn_expo", a["rn_expo"]["apk_arm64_mb"], f"(univ 67.4) · {a['rn_expo']['apk_arm64_mb']/kmp_apk:.1f}×", False),
        ("flutter", a["flutter"]["apk_arm64_mb"], f"(univ 45.2) · {a['flutter']['apk_arm64_mb']/kmp_apk:.1f}×", False),
    ]
    draw_hbar_card(
        lines, 24, 90, 506, 366,
        "Android Release APK (arm64-v8a)",
        "R8 + shrinkResources · multipliers vs. KMP (1.26 MB)",
        android_items, 24.0, "MB", platform_icon="android", label_w=148, right_pad=168,
    )

    i = data["ios"]["apps"]
    sw_ipa = i["kmp_swiftui"]["ipa_mb"]
    ios_items = [
        ("kmp_swiftui", i["kmp_swiftui"]["ipa_mb"], "(.app 9.2)", True),
        ("kmp_compose", i["kmp_compose"]["ipa_mb"], f"(.app 33.4) · {i['kmp_compose']['ipa_mb']/sw_ipa:.1f}×", False),
        ("rn_bare", i["rn_bare"]["ipa_mb"], f"(.app 22.0) · {i['rn_bare']['ipa_mb']/sw_ipa:.1f}×", False),
        ("rn_expo", i["rn_expo"]["ipa_mb"], f"(.app 32.2) · {i['rn_expo']['ipa_mb']/sw_ipa:.1f}×", False),
        ("flutter", i["flutter"]["ipa_mb"], f"(.app 15.3) · {i['flutter']['ipa_mb']/sw_ipa:.1f}×", False),
    ]
    draw_hbar_card(
        lines, 550, 90, 506, 366,
        "iOS Release .ipa (arm64, compressed)",
        "App Store zip (.ipa) · multipliers vs. KMP + SwiftUI (2.27 MB)",
        ios_items, 12.0, "MB", platform_icon="ios", label_w=148, right_pad=168,
    )

    lines.append("</svg>")
    return "\n".join(lines)


def make_memory_svg(data):
    w, h = 1080, 495
    date_label = data["metadata"].get("benchmark_date", "")
    lines = svg_header(
        w, h,
        "Runtime Memory Usage (Lower is Better)",
        "Full parity 5-row layout  |  Android: dumpsys meminfo (FG median)  |  iOS: Activity Monitor (Physical Footprint)",
        date_label,
    )

    a = data["android"]["apps"]
    kmp_pss = a["kmp"]["fg_pss_mb"]
    android_items = [
        ("kmp_swiftui", None, "iOS native only · shares :cryptoCore"),
        ("kmp_compose", a["kmp"]["fg_pss_mb"], a["kmp"]["fg_private_dirty_mb"], "", "priv", True),
        ("rn_bare", a["rn_bare"]["fg_pss_mb"], a["rn_bare"]["fg_private_dirty_mb"], f"({a['rn_bare']['fg_pss_mb']/kmp_pss:.1f}×)", "priv", False),
        ("rn_expo", a["rn_expo"]["fg_pss_mb"], a["rn_expo"]["fg_private_dirty_mb"], f"({a['rn_expo']['fg_pss_mb']/kmp_pss:.1f}×)", "priv", False),
        ("flutter", a["flutter"]["fg_pss_mb"], a["flutter"]["fg_private_dirty_mb"], f"({a['flutter']['fg_pss_mb']/kmp_pss:.1f}×)", "priv", False),
    ]
    draw_hbar_card(
        lines, 24, 90, 506, 381,
        "Android Foreground Memory (MB)",
        "API 37 arm64-v8a emulator, steady state after 5s",
        android_items, 80.0, "MB", platform_icon="android", grouped=True,
        legend=[("TOTAL PSS", "1.0"), ("Private Dirty", "0.45")],
        label_w=148, right_pad=122,
    )

    i = data["ios"]["apps"]
    best_ios = i["rn_bare"]["mem_steady_mb"]
    ios_items = [
        ("kmp_swiftui", i["kmp_swiftui"]["mem_steady_mb"], i["kmp_swiftui"]["mem_peak_mb"], f"({i['kmp_swiftui']['mem_steady_mb']/best_ios:.2f}×)", "peak", False),
        ("kmp_compose", i["kmp_compose"]["mem_steady_mb"], i["kmp_compose"]["mem_peak_mb"], f"({i['kmp_compose']['mem_steady_mb']/best_ios:.1f}×)", "peak", False),
        ("rn_bare", i["rn_bare"]["mem_steady_mb"], i["rn_bare"]["mem_peak_mb"], "", "peak", True),
        ("rn_expo", i["rn_expo"]["mem_steady_mb"], i["rn_expo"]["mem_peak_mb"], f"({i['rn_expo']['mem_steady_mb']/best_ios:.1f}×)", "peak", False),
        ("flutter", i["flutter"]["mem_steady_mb"], i["flutter"]["mem_peak_mb"], f"({i['flutter']['mem_steady_mb']/best_ios:.1f}×)", "peak", False),
    ]
    draw_hbar_card(
        lines, 550, 90, 506, 381,
        "iOS Physical Footprint (MB)",
        "iPhone 17 Pro (iOS 27.2.1); includes Metal GPU surfaces",
        ios_items, 180.0, "MB", platform_icon="ios", grouped=True,
        legend=[("Steady (5-13s)", "1.0"), ("Launch Peak", "0.45")],
        vline=(24.0, "24 MB NSE cap"),
        label_w=148, right_pad=122,
    )

    lines.append("</svg>")
    return "\n".join(lines)


def make_startup_svg(data):
    w, h = 1080, 495
    date_label = data["metadata"].get("benchmark_date", "")
    lines = svg_header(
        w, h,
        "App Launch Speed (Lower is Better)",
        "Full parity 5-row layout  |  Android: am start -W post-warmup  |  iOS: Instruments App Launch (3-run medians)",
        date_label,
    )

    a = data["android"]["apps"]
    best_a = a["rn_expo"]["cold_start_median_ms"]
    android_items = [
        ("kmp_swiftui", None, "iOS native only · shares :cryptoCore"),
        ("kmp_compose", a["kmp"]["cold_start_median_ms"], a["kmp"]["warm_start_median_ms"], f"({a['kmp']['cold_start_median_ms']/best_a:.1f}×)", "warm", False),
        ("rn_bare", a["rn_bare"]["cold_start_median_ms"], a["rn_bare"]["warm_start_median_ms"], f"({a['rn_bare']['cold_start_median_ms']/best_a:.1f}×)", "warm", False),
        ("rn_expo", a["rn_expo"]["cold_start_median_ms"], a["rn_expo"]["warm_start_median_ms"], "", "warm", True),
        ("flutter", a["flutter"]["cold_start_median_ms"], a["flutter"]["warm_start_median_ms"], f"({a['flutter']['cold_start_median_ms']/best_a:.1f}×)", "warm", False),
    ]
    draw_hbar_card(
        lines, 24, 90, 506, 381,
        "Android Cold vs. Warm Start (ms)",
        "5 cold runs, 3 warm runs per app",
        android_items, 480.0, "ms", platform_icon="android", grouped=True,
        legend=[("Cold Start (5-run med)", "1.0"), ("Warm Start (3-run med)", "0.45")],
        label_w=148, right_pad=122,
    )

    i = data["ios"]["apps"]
    best_i = i["rn_bare"]["launch_median_ms"]
    ios_items = [
        ("kmp_swiftui", i["kmp_swiftui"]["launch_median_ms"], i["kmp_swiftui"]["uikit_lifecycle_median_ms"], f"({i['kmp_swiftui']['launch_median_ms']/best_i:.2f}×)", "UIKit", False),
        ("kmp_compose", i["kmp_compose"]["launch_median_ms"], i["kmp_compose"]["uikit_lifecycle_median_ms"], f"({i['kmp_compose']['launch_median_ms']/best_i:.2f}×)", "UIKit", False),
        ("rn_bare", i["rn_bare"]["launch_median_ms"], i["rn_bare"]["uikit_lifecycle_median_ms"], "", "UIKit", True),
        ("rn_expo", i["rn_expo"]["launch_median_ms"], i["rn_expo"]["uikit_lifecycle_median_ms"], f"({i['rn_expo']['launch_median_ms']/best_i:.2f}×)", "UIKit", False),
        ("flutter", i["flutter"]["launch_median_ms"], i["flutter"]["uikit_lifecycle_median_ms"], f"({i['flutter']['launch_median_ms']/best_i:.2f}×)", "UIKit", False),
    ]
    draw_hbar_card(
        lines, 550, 90, 506, 381,
        "iOS Cold Launch (ms)",
        "3 runs via Instruments App Launch on iPhone 17 Pro",
        ios_items, 480.0, "ms", platform_icon="ios", grouped=True,
        legend=[("Trace-to-First-Frame", "1.0"), ("UIKit Lifecycle", "0.45")],
        label_w=148, right_pad=122,
    )

    lines.append("</svg>")
    return "\n".join(lines)


def make_cpu_timeline_svg(data):
    w, h = 1080, 545
    date_label = data["metadata"].get("benchmark_date", "")
    lines = svg_header(
        w, h,
        "Cold-Start CPU Cost & iOS Memory Trajectory (0-13s)",
        "Full 5-stack parity  |  Startup CPU time in first ~3s  |  Live iOS physical footprint on iPhone 17 Pro",
        date_label,
    )

    lx, ly, lw, lh = 24, 90, 496, 431
    draw_card(lines, lx, ly, lw, lh, "Cold-Start CPU Time (ms, first ~3s)", "Android (/proc/stat) vs. iOS (Activity Monitor)")

    a = data["android"]["apps"]
    i = data["ios"]["apps"]

    label_w = 148
    bx = lx + 18 + label_w
    bar_w = lw - 36 - label_w - 118

    render_inline_icon(lines, "android", bx, ly + 56, size=14)
    lines.append(f'  <text x="{bx + 18}" y="{ly + 67}" font-family="{FONT}" font-size="10.5" font-weight="700" fill="{TEXT_SECONDARY}">ANDROID (Emulator arm64 · 100 ms to 840 ms)</text>')
    cy = ly + 77
    kmp_cpu = a["kmp"]["startup_cpu_ms"]
    for key in IOS_ORDER:
        ak = ANDROID_MAP[key]
        render_inline_icon(lines, key, lx + 16, cy + 1, size=17)
        if ak is None:
            lines.append(f'  <text x="{lx + 38}" y="{cy + 13.5}" font-family="{FONT}" font-size="11.5" font-weight="600" fill="{TEXT_SECONDARY}">{html.escape(DISPLAY_NAMES[key])}</text>')
            lines.append(f'  <rect x="{bx}" y="{cy + 1}" width="{bar_w:.1f}" height="17" rx="4" fill="#0f172a" stroke="#1e293b" stroke-width="1" stroke-dasharray="4,3"/>')
            lines.append(f'  <text x="{bx + bar_w / 2:.1f}" y="{cy + 13}" text-anchor="middle" font-family="{FONT}" font-size="9.5" font-style="italic" fill="{TEXT_MUTED}">iOS native only</text>')
            cy += 27
            continue
        val = a[ak]["startup_cpu_ms"]
        bw = max(4.0, (val / 900.0) * bar_w)
        c_light = PALETTE[key][2]
        is_best = key == "kmp_compose"
        extra = "" if is_best else f" ({val / kmp_cpu:.1f}×)"
        lines.append(f'  <text x="{lx + 38}" y="{cy + 13.5}" font-family="{FONT}" font-size="11.5" font-weight="600" fill="{TEXT_PRIMARY}">{html.escape(DISPLAY_NAMES[key])}</text>')
        lines.append(f'  <rect x="{bx}" y="{cy + 1}" width="{bar_w:.1f}" height="17" rx="4" fill="#0f172a"/>')
        lines.append(f'  <rect x="{bx}" y="{cy + 1}" width="{bw:.1f}" height="17" rx="4" fill="url(#grad_{key})"/>')
        txt = f"{val:.0f} ms{extra}"
        tx = bx + bw + 7
        lines.append(f'  <text x="{tx:.1f}" y="{cy + 13.5}" font-family="{FONT}" font-size="11" font-weight="700" fill="{BEST_TEXT if is_best else c_light}">{html.escape(txt)}</text>')
        if is_best:
            draw_best_badge(lines, tx + len(txt) * 6.3 + 6, cy + 1.5)
        cy += 27

    cy += 22
    render_inline_icon(lines, "ios", bx, cy - 13, size=14)
    lines.append(f'  <text x="{bx + 18}" y="{cy - 2}" font-family="{FONT}" font-size="10.5" font-weight="700" fill="{TEXT_SECONDARY}">iOS (iPhone 17 Pro · 99.5 ms to 146.9 ms)</text>')
    cy += 7
    best_ios_cpu = i["kmp_swiftui"]["startup_cpu_ms"]
    for key in IOS_ORDER:
        val = i[key]["startup_cpu_ms"]
        bw = max(4.0, (val / 900.0) * bar_w)
        c_light = PALETTE[key][2]
        is_best = key == "kmp_swiftui"
        extra = "" if is_best else f" ({val / best_ios_cpu:.2f}×)"
        render_inline_icon(lines, key, lx + 16, cy + 1, size=17)
        lines.append(f'  <text x="{lx + 38}" y="{cy + 13.5}" font-family="{FONT}" font-size="11.5" font-weight="600" fill="{TEXT_PRIMARY}">{html.escape(DISPLAY_NAMES[key])}</text>')
        lines.append(f'  <rect x="{bx}" y="{cy + 1}" width="{bar_w:.1f}" height="17" rx="4" fill="#0f172a"/>')
        lines.append(f'  <rect x="{bx}" y="{cy + 1}" width="{bw:.1f}" height="17" rx="4" fill="url(#grad_{key})"/>')
        txt = f"{val:.1f} ms{extra}"
        tx = bx + bw + 7
        lines.append(f'  <text x="{tx:.1f}" y="{cy + 13.5}" font-family="{FONT}" font-size="11" font-weight="700" fill="{BEST_TEXT if is_best else c_light}">{html.escape(txt)}</text>')
        if is_best:
            draw_best_badge(lines, tx + len(txt) * 6.3 + 6, cy + 1.5)
        cy += 27

    # Right panel: iOS memory timeline
    rx, ry, rw, rh = 538, 90, 518, 431
    draw_card(lines, rx, ry, rw, rh, "iOS Physical Footprint Over Time (0-13s)", "Dashed line = Apple 24 MB Notification Service Extension limit", platform_icon="ios")

    leg_items = [
        ("KMP+SwiftUI", "kmp_swiftui", 96),
        ("KMP+Compose", "kmp_compose", 104),
        ("RN Bare", "rn_bare", 72),
        ("RN Expo", "rn_expo", 72),
        ("Flutter", "flutter", 60),
    ]
    lx_cur = rx + 18
    for lbl, key, step_w in leg_items:
        render_inline_icon(lines, key, lx_cur, ry + 54, size=13)
        lines.append(f'  <text x="{lx_cur + 16}" y="{ry + 64}" font-family="{FONT}" font-size="10" font-weight="600" fill="{TEXT_PRIMARY}">{html.escape(lbl)}</text>')
        lx_cur += step_w

    px, py, pw, ph = rx + 62, ry + 84, 390, 300
    max_t, max_m = 13.5, 180.0

    for mv in [0, 45, 90, 135, 180]:
        gy = py + ph - (mv / max_m) * ph
        lines.append(f'  <line x1="{px}" y1="{gy:.1f}" x2="{px + pw}" y2="{gy:.1f}" stroke="{GRID_LINE}" stroke-width="1"/>')
        lines.append(f'  <text x="{px - 8}" y="{gy + 3.5:.1f}" text-anchor="end" font-family="{FONT}" font-size="10" fill="{TEXT_MUTED}">{mv} MB</text>')

    for tv in [0, 3, 6, 9, 12]:
        gx = px + (tv / max_t) * pw
        lines.append(f'  <line x1="{gx:.1f}" y1="{py}" x2="{gx:.1f}" y2="{py + ph}" stroke="{GRID_LINE}" stroke-width="1"/>')
        lines.append(f'  <text x="{gx:.1f}" y="{py + ph + 16}" text-anchor="middle" font-family="{FONT}" font-size="10" fill="{TEXT_MUTED}">{tv}s</text>')

    nse_y = py + ph - (24.0 / max_m) * ph
    lines.append(f'  <line x1="{px}" y1="{nse_y:.1f}" x2="{px + pw}" y2="{nse_y:.1f}" stroke="#38bdf8" stroke-width="1.2" stroke-dasharray="5,4"/>')
    lines.append(f'  <text x="{px + pw * 0.48:.1f}" y="{nse_y - 5:.1f}" text-anchor="middle" font-family="{FONT}" font-size="10" font-weight="600" fill="#7dd3fc">24 MB NSE limit</text>')

    for area_key in ["flutter", "kmp_compose"]:
        pts = i[area_key]["timeline_mem_mb"]
        coords = [f"{px + (t / max_t) * pw:.1f},{py + ph - (m / max_m) * ph:.1f}" for t, m in pts]
        x_end = px + (pts[-1][0] / max_t) * pw
        x_start = px + (pts[0][0] / max_t) * pw
        poly_area = f"{x_start:.1f},{py + ph:.1f} " + " ".join(coords) + f" {x_end:.1f},{py + ph:.1f}"
        lines.append(f'  <polygon points="{poly_area}" fill="url(#area_{area_key})"/>')

    for key in ["flutter", "kmp_compose", "rn_expo", "kmp_swiftui", "rn_bare"]:
        pts = i[key]["timeline_mem_mb"]
        c1, _, c_light = PALETTE[key]
        poly = " ".join(f"{px + (t / max_t) * pw:.1f},{py + ph - (m / max_m) * ph:.1f}" for t, m in pts)
        lines.append(f'  <polyline fill="none" stroke="{c1}" stroke-width="2.5" stroke-linejoin="round" stroke-linecap="round" points="{poly}"/>')
        lx_end = px + (pts[-1][0] / max_t) * pw
        ly_end = py + ph - (pts[-1][1] / max_m) * ph
        lines.append(f'  <circle cx="{lx_end:.1f}" cy="{ly_end:.1f}" r="3.4" fill="{c_light}"/>')

    fl_peak_x = px + (2.23 / max_t) * pw
    fl_peak_y = py + ph - (168.31 / max_m) * ph
    lines.append(f'  <text x="{fl_peak_x + 8:.1f}" y="{fl_peak_y + 3:.1f}" font-family="{FONT}" font-size="10" font-weight="600" fill="{PALETTE["flutter"][2]}">168.3 MB peak (Impeller)</text>')

    kc_peak_x = px + (2.26 / max_t) * pw
    kc_peak_y = py + ph - (87.74 / max_m) * ph
    lines.append(f'  <text x="{kc_peak_x + 8:.1f}" y="{kc_peak_y + 3:.1f}" font-family="{FONT}" font-size="10" font-weight="600" fill="{PALETTE["kmp_compose"][2]}">87.7 MB launch spike (Skiko)</text>')

    label_x = px + pw - 2
    lines.append(f'  <text x="{label_x}" y="{py + ph - (111.89 / max_m) * ph - 8:.1f}" text-anchor="end" font-family="{FONT}" font-size="10.5" font-weight="700" fill="{PALETTE["flutter"][2]}">111.9 MB</text>')
    lines.append(f'  <text x="{label_x}" y="{py + ph - (34.60 / max_m) * ph - 8:.1f}" text-anchor="end" font-family="{FONT}" font-size="10.5" font-weight="700" fill="{PALETTE["kmp_compose"][2]}">34.6 MB</text>')
    lines.append(f'  <text x="{label_x}" y="{py + ph - (14.42 / max_m) * ph + 15:.1f}" text-anchor="end" font-family="{FONT}" font-size="10" font-weight="600" fill="#6ee7b7">14.4–17.1 MB (Native / RN)</text>')

    lines.append("</svg>")
    return "\n".join(lines)


def main():
    data = json.loads(RESULTS_PATH.read_text())
    write_standalone_icons()
    CHARTS_DIR.mkdir(exist_ok=True)
    outputs = {
        "overview-scorecard.svg": make_overview_scorecard_svg(data),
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