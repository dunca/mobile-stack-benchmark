#!/usr/bin/env python3
"""Generate standalone tech/platform SVG icons (assets/icons/) and telemetry SVG charts (charts/)."""

import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RESULTS_PATH = ROOT / "results" / "benchmark_results.json"
CHARTS_DIR = ROOT / "charts"
ICONS_DIR = ROOT / "assets" / "icons"

FONT = "system-ui, -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif"

# Canonical stack order used across every chart, table, and legend
IOS_ORDER = ["kmp_swiftui", "kmp_compose", "rn_bare", "rn_expo", "flutter"]
ANDROID_ORDER = ["kmp_compose", "rn_bare", "rn_expo", "flutter"]
ANDROID_KEY_MAP = {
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

STACK_ICONS = {
    "kmp_swiftui": ["kotlin", "swift"],
    "kmp_compose": ["kotlin", "compose"],
    "rn_bare": ["react"],
    "rn_expo": ["react", "expo"],
    "flutter": ["flutter"],
}

# Authentic ecosystem colors with clear visual separation
PALETTE = {
    "kmp_swiftui": ("#fb923c", "#ea580c", "#fdba74"),  # Swift orange
    "kmp_compose": ("#a78bfa", "#7c3aed", "#c4b5fd"),  # Kotlin purple
    "rn_bare": ("#34d399", "#059669", "#6ee7b7"),      # Emerald
    "rn_expo": ("#fbbf24", "#d97706", "#fcd34d"),      # Expo amber
    "flutter": ("#38bdf8", "#0284c7", "#7dd3fc"),      # Flutter sky blue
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
LIMIT_RED = "#f43f5e"
LIMIT_RED_TEXT = "#fda4af"


def icon_shapes(name, standalone=False):
    """Return crisp 24x24 vector shapes for authentic platform and framework logos."""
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
    if name == "kotlin":
        return [
            '<polygon points="3.5,3.5 20.5,3.5 12.0,12.0 20.5,20.5 3.5,20.5" fill="#7f52ff"/>',
            '<polygon points="3.5,3.5 12.4,3.5 3.5,12.4" fill="#c4b5fd"/>',
            '<polygon points="3.5,12.4 12.0,12.0 20.5,20.5 3.5,20.5" fill="#6d28d9"/>',
        ]
    if name == "swift":
        return [
            '<path d="M19.8 4.6 C21.5 8.5 20.8 13.1 18.1 16.0 C19.5 17.4 20.4 19.0 20.5 20.5 C18.4 19.4 16.1 19.1 13.9 19.9 C10.0 21.4 5.2 19.8 2.3 16.2 C5.1 17.7 8.4 17.8 11.1 16.5 C8.3 14.5 5.8 11.5 4.2 8.1 C6.8 10.5 9.9 12.3 12.8 13.4 C10.4 10.6 8.6 7.3 7.8 3.7 C10.5 6.8 13.7 9.4 16.7 11.0 C18.2 9.0 19.2 6.8 19.8 4.6 Z" fill="#f97316"/>',
        ]
    if name == "compose":
        inner = "#ffffff" if standalone else BG_CARD
        return [
            '<polygon points="12.0,2.2 20.5,7.1 20.5,16.9 12.0,21.8 3.5,16.9 3.5,7.1" fill="#4285f4"/>',
            '<polygon points="12.0,2.2 20.5,7.1 20.5,16.9 12.0,12.0" fill="#3ddc84"/>',
            '<polygon points="12.0,12.0 20.5,16.9 12.0,21.8 3.5,16.9" fill="#0ea5e9"/>',
            f'<polygon points="12.0,7.2 16.2,9.6 16.2,14.4 12.0,16.8 7.8,14.4 7.8,9.6" fill="{inner}"/>',
            '<circle cx="12.0" cy="12.0" r="2.2" fill="#38bdf8"/>',
        ]
    if name == "react":
        return [
            '<circle cx="12" cy="12" r="2.1" fill="#61dafb"/>',
            '<ellipse cx="12" cy="12" rx="9.5" ry="3.5" fill="none" stroke="#61dafb" stroke-width="1.5"/>',
            '<ellipse cx="12" cy="12" rx="9.5" ry="3.5" fill="none" stroke="#61dafb" stroke-width="1.5" transform="rotate(60 12 12)"/>',
            '<ellipse cx="12" cy="12" rx="9.5" ry="3.5" fill="none" stroke="#61dafb" stroke-width="1.5" transform="rotate(120 12 12)"/>',
        ]
    if name == "expo":
        if standalone:
            return [
                '<rect x="1" y="1" width="22" height="22" rx="6" fill="#0f172a" stroke="#334155" stroke-width="1"/>',
                '<path d="M12.0 5.3 C11.3 5.3 10.7 5.7 10.2 6.6 L5.2 16.4 C4.7 17.4 5.4 18.4 6.5 18.4 C7.2 18.4 7.8 18.0 8.2 17.2 L12.0 9.6 L15.8 17.2 C16.2 18.0 16.8 18.4 17.5 18.4 C18.6 18.4 19.3 17.4 18.8 16.4 L13.8 6.6 C13.3 5.7 12.7 5.3 12.0 5.3 Z" fill="#f8fafc"/>',
            ]
        return [
            '<path d="M12.0 4.0 C11.1 4.0 10.4 4.5 9.8 5.6 L3.8 17.4 C3.2 18.6 4.0 19.8 5.4 19.8 C6.2 19.8 7.0 19.3 7.5 18.4 L12.0 9.4 L16.5 18.4 C17.0 19.3 17.8 19.8 18.6 19.8 C20.0 19.8 20.8 18.6 20.2 17.4 L14.2 5.6 C13.6 4.5 12.9 4.0 12.0 4.0 Z" fill="#f8fafc"/>',
        ]
    if name == "flutter":
        return [
            '<polygon points="13.8,3.2 4.6,12.4 7.5,15.3 19.6,3.2" fill="#54c5f8"/>',
            '<polygon points="13.8,11.2 8.9,16.1 13.8,21.0 19.6,21.0 14.7,16.1 19.6,11.2" fill="#0284c7"/>',
        ]
    raise ValueError(f"Unknown icon: {name}")


def render_icon(lines, name, x, y, size=15):
    scale = size / 24.0
    lines.append(f'  <g transform="translate({x:.1f},{y:.1f}) scale({scale:.4f})">')
    for shape in icon_shapes(name, standalone=False):
        lines.append(f"    {shape}")
    lines.append("  </g>")


def render_stack_icons(lines, stack_key, x, y, size=15, gap=3):
    icons = STACK_ICONS[stack_key]
    for idx, icon_name in enumerate(icons):
        render_icon(lines, icon_name, x + idx * (size + gap), y, size=size)


def write_standalone_icons():
    ICONS_DIR.mkdir(parents=True, exist_ok=True)
    for name in ["android", "ios", "kotlin", "swift", "compose", "react", "expo", "flutter"]:
        body = "\n  ".join(icon_shapes(name, standalone=True))
        svg = (
            f'<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" role="img" aria-label="{html.escape(name)}">\n'
            f"  {body}\n"
            f"</svg>\n"
        )
        p = ICONS_DIR / f"{name}.svg"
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
        '      <stop offset="0%" stop-color="#38bdf8" stop-opacity="0.22"/>',
        '      <stop offset="100%" stop-color="#38bdf8" stop-opacity="0.0"/>',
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
        render_icon(lines, platform_icon, x + 16, y + 12, size=18)
        title_x = x + 40
    lines.append(f'  <text x="{title_x}" y="{y + 26}" font-family="{FONT}" font-size="14.5" font-weight="700" fill="{TEXT_PRIMARY}">{html.escape(title)}</text>')
    if sub:
        lines.append(f'  <text x="{x + 18}" y="{y + 44}" font-family="{FONT}" font-size="11" fill="{TEXT_SECONDARY}">{html.escape(sub)}</text>')


def draw_best_badge(lines, x, y):
    lines.append(f'  <rect x="{x:.1f}" y="{y:.1f}" width="38" height="16" rx="8" fill="{BEST_BG}" stroke="{BEST_BORDER}" stroke-width="0.9"/>')
    lines.append(f'  <text x="{x + 19:.1f}" y="{y + 11.5:.1f}" text-anchor="middle" font-family="{FONT}" font-size="9" font-weight="700" fill="{BEST_TEXT}">BEST</text>')


def draw_hbar_card(
    lines, x, y, w, h, title, sub, items, max_val, unit,
    platform_icon=None, grouped=False, legend=None, vline=None, label_w=160, right_pad=168, mb_decimals=2
):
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
        lines.append(f'  <line x1="{vx:.1f}" y1="{cur_y - 10}" x2="{vx:.1f}" y2="{cur_y + total_rows_h - 6}" stroke="{LIMIT_RED}" stroke-width="1.3" stroke-dasharray="4,3"/>')
        lines.append(f'  <text x="{vx + 4:.1f}" y="{cur_y - 11}" font-family="{FONT}" font-size="9.5" font-weight="600" fill="{LIMIT_RED_TEXT}">{html.escape(v_label)}</text>')

    halo = f'paint-order="stroke" stroke="{BG_CARD}" stroke-width="5" stroke-linejoin="round"'

    for item in items:
        key = item[0]
        name = DISPLAY_NAMES[key]
        gid = f"grad_{key}"
        c_light = PALETTE[key][2]

        if item[1] is None:
            placeholder_text = item[2]
            icon_y = cur_y + (9 if grouped else 5)
            text_y = cur_y + (20 if grouped else 16)
            track_y = cur_y + (5 if grouped else 2)
            track_h = 22 if grouped else 20
            render_stack_icons(lines, key, x + 16, icon_y, size=14)
            lines.append(f'  <text x="{x + 53}" y="{text_y}" font-family="{FONT}" font-size="11.5" font-weight="600" fill="{TEXT_SECONDARY}">{html.escape(name)}</text>')
            lines.append(f'  <rect x="{bar_x}" y="{track_y}" width="{bar_area_w:.1f}" height="{track_h}" rx="5" fill="#0f172a" stroke="#1e293b" stroke-width="1" stroke-dasharray="4,3"/>')
            lines.append(f'  <text x="{bar_x + bar_area_w / 2:.1f}" y="{track_y + track_h / 2 + 3.5:.1f}" text-anchor="middle" font-family="{FONT}" font-size="10" font-style="italic" fill="{TEXT_MUTED}">{html.escape(placeholder_text)}</text>')
            cur_y += row_h
            continue

        if not grouped:
            _, val, extra, is_best = item
            render_stack_icons(lines, key, x + 16, cur_y + 5, size=14)
            lines.append(f'  <text x="{x + 53}" y="{cur_y + 16}" font-family="{FONT}" font-size="11.5" font-weight="600" fill="{TEXT_PRIMARY}">{html.escape(name)}</text>')
            bw = max(4.0, (val / max_val) * bar_area_w)
            lines.append(f'  <rect x="{bar_x}" y="{cur_y + 2}" width="{bar_area_w:.1f}" height="20" rx="5" fill="#0f172a"/>')
            lines.append(f'  <rect x="{bar_x}" y="{cur_y + 2}" width="{bw:.1f}" height="20" rx="5" fill="url(#{gid})"/>')
            val_str = f"{val:.{mb_decimals}f} MB" if unit == "MB" else f"{int(round(val))} {unit}"
            txt = f"{val_str} {extra}".strip()
            tx = bar_x + bw + 8
            lines.append(f'  <text x="{tx:.1f}" y="{cur_y + 16}" {halo} font-family="{FONT}" font-size="11.5" font-weight="700" fill="{BEST_TEXT if is_best else c_light}">{html.escape(txt)}</text>')
            if is_best:
                draw_best_badge(lines, tx + len(txt) * 6.5 + 8, cur_y + 4)
            cur_y += row_h
        else:
            _, val1, val2, note1, note2, is_best = item
            render_stack_icons(lines, key, x + 16, cur_y + 9, size=14)
            lines.append(f'  <text x="{x + 53}" y="{cur_y + 20}" font-family="{FONT}" font-size="11.5" font-weight="600" fill="{TEXT_PRIMARY}">{html.escape(name)}</text>')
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
            lines.append(f'  <text x="{tx1:.1f}" y="{cur_y + 11.5}" {halo} font-family="{FONT}" font-size="11" font-weight="700" fill="{BEST_TEXT if is_best else c_light}">{html.escape(t1)}</text>')
            if is_best:
                draw_best_badge(lines, tx1 + len(t1) * 6.3 + 7, cur_y - 0.5)
            lines.append(f'  <text x="{bar_x + bw2 + 7:.1f}" y="{cur_y + 28.5}" {halo} font-family="{FONT}" font-size="10.5" fill="{TEXT_SECONDARY}">{html.escape(t2)}</text>')
            cur_y += row_h


def build_overview_scorecard_svg(data):
    w, h = 1080, 668
    date_label = data["metadata"].get("benchmark_date", "")
    lines = svg_header(
        w, h,
        "Mobile Stack Benchmark Scorecard (Lower is Better)",
        "Two separately scaled platform panels in canonical stack order  |  Release builds (R8 / AOT / Hermes)",
        date_label,
    )

    a = data["android"]["apps"]
    i = data["ios"]["apps"]
    col_xs = [252, 456, 660, 864]
    max_bw = 94.0

    def draw_platform_panel(py, ph, p_icon, p_title, p_sub, col_defs, row_keys):
        draw_card(lines, 24, py, w - 48, ph, p_title, p_sub, platform_icon=p_icon)
        hdr_y = py + 72
        for idx_c, (c_title, c_sub, _, _, _, _) in enumerate(col_defs):
            cx = col_xs[idx_c]
            lines.append(f'  <line x1="{cx - 14}" y1="{py + 54}" x2="{cx - 14}" y2="{py + ph - 12}" stroke="{BORDER_OUTER}" stroke-width="1"/>')
            lines.append(f'  <text x="{cx}" y="{hdr_y}" font-family="{FONT}" font-size="12.5" font-weight="700" fill="{TEXT_PRIMARY}">{html.escape(c_title)}</text>')
            lines.append(f'  <text x="{cx}" y="{hdr_y + 15}" font-family="{FONT}" font-size="10" fill="{TEXT_MUTED}">{html.escape(c_sub)}</text>')

        row_y0 = py + 102
        row_step = 35
        for idx_r, key in enumerate(row_keys):
            ry = row_y0 + idx_r * row_step
            lines.append(f'  <line x1="38" y1="{ry - 5}" x2="{w - 38}" y2="{ry - 5}" stroke="{BORDER_OUTER}" stroke-width="1"/>')
            render_stack_icons(lines, key, 40, ry + 5, size=14)
            lines.append(f'  <text x="77" y="{ry + 16}" font-family="{FONT}" font-size="12" font-weight="700" fill="{TEXT_PRIMARY}">{html.escape(DISPLAY_NAMES[key])}</text>')

            for idx_c, (_, _, max_v, unit, vals_fn, best_key) in enumerate(col_defs):
                cx = col_xs[idx_c]
                val = vals_fn(key)
                is_best = key == best_key
                c_light = PALETTE[key][2]
                bw = max(4.0, min(max_bw, (val / max_v) * max_bw))
                lines.append(f'  <rect x="{cx}" y="{ry + 6}" width="{max_bw:.0f}" height="12" rx="3.5" fill="#0f172a"/>')
                lines.append(f'  <rect x="{cx}" y="{ry + 6}" width="{bw:.1f}" height="12" rx="3.5" fill="url(#grad_{key})"/>')
                if unit == "MB_2":
                    vstr = f"{val:.2f} MB"
                elif unit == "MB_1":
                    vstr = f"{val:.1f} MB"
                elif unit == "ms_1":
                    vstr = f"{val:.1f} ms"
                else:
                    vstr = f"{int(round(val))} ms"
                lbl = vstr + (" ★" if is_best else "")
                lines.append(f'  <text x="{cx + max_bw + 8:.0f}" y="{ry + 16}" font-family="{FONT}" font-size="11" font-weight="700" fill="{BEST_TEXT if is_best else c_light}">{html.escape(lbl)}</text>')

    android_cols = [
        ("APK Size (arm64)", "scale 0–24 MB", 24.0, "MB_2", lambda k: a[ANDROID_KEY_MAP[k]]["apk_arm64_mb"], "kmp_compose"),
        ("Foreground RAM", "scale 0–145 MB (PSS)", 145.0, "MB_1", lambda k: a[ANDROID_KEY_MAP[k]]["fg_pss_mb"], "kmp_compose"),
        ("Cold Ready", "scale 0–320 ms (TTFD)", 320.0, "ms_0", lambda k: a[ANDROID_KEY_MAP[k]]["cold_ready_median_ms"], "kmp_compose"),
        ("Startup CPU", "scale 0–800 ms", 800.0, "ms_0", lambda k: a[ANDROID_KEY_MAP[k]]["startup_cpu_ms"], "kmp_compose"),
    ]
    draw_platform_panel(
        88, 250, "android",
        "Android (Physical Pixel 6 · API 37 · Mali-G78)",
        "Release APK + ART speed-profile · KMP + SwiftUI omitted (iOS-only)",
        android_cols, ANDROID_ORDER,
    )

    ios_cols = [
        (".ipa Size (arm64)", "scale 0–12 MB", 12.0, "MB_2", lambda k: i[k]["ipa_mb"], "kmp_swiftui"),
        ("Steady Footprint", "scale 0–130 MB", 130.0, "MB_1", lambda k: i[k]["mem_steady_mb"], "rn_bare"),
        ("Cold Launch", "scale 0–460 ms", 460.0, "ms_0", lambda k: i[k]["launch_median_ms"], "rn_bare"),
        ("Startup CPU", "scale 0–165 ms", 165.0, "ms_1", lambda k: i[k]["startup_cpu_ms"], "kmp_swiftui"),
    ]
    draw_platform_panel(
        354, 286, "ios",
        "iOS (Physical iPhone 17 Pro · iOS 27.2.1)",
        "Release arm64 .ipa + Xcode Instruments trace (App Launch & Activity Monitor)",
        ios_cols, IOS_ORDER,
    )

    lines.append(f'  <text x="{w - 28}" y="{h - 10}" text-anchor="end" font-family="{FONT}" font-size="10" fill="{TEXT_MUTED}">★ = platform winner in category</text>')
    lines.append("</svg>")
    return "\n".join(lines)


def make_binary_size_svg(data):
    w, h = 1080, 480
    date_label = data["metadata"].get("benchmark_date", "")
    lines = svg_header(
        w, h,
        "Release Binary Size Comparison (Lower is Better)",
        "Canonical 5-row parity  |  AES-256-GCM + HTTP/WS + Secure Storage + Local Notifications (R8 / AOT / Hermes)",
        date_label,
    )

    a = data["android"]["apps"]
    kmp_apk = a["kmp"]["apk_arm64_mb"]
    android_items = [
        ("kmp_swiftui", None, "Not applicable on Android"),
        ("kmp_compose", a["kmp"]["apk_arm64_mb"], "(univ 1.26)", True),
        ("rn_bare", a["rn_bare"]["apk_arm64_mb"], f"(univ 52.7) · {a['rn_bare']['apk_arm64_mb']/kmp_apk:.1f}×", False),
        ("rn_expo", a["rn_expo"]["apk_arm64_mb"], f"(univ 67.4) · {a['rn_expo']['apk_arm64_mb']/kmp_apk:.1f}×", False),
        ("flutter", a["flutter"]["apk_arm64_mb"], f"(univ 45.2) · {a['flutter']['apk_arm64_mb']/kmp_apk:.1f}×", False),
    ]
    draw_hbar_card(
        lines, 24, 90, 506, 366,
        "Android Release APK (arm64-v8a)",
        "R8 + shrinkResources · multipliers vs. KMP (1.26 MB)",
        android_items, 24.0, "MB", platform_icon="android", label_w=160, right_pad=168, mb_decimals=2,
    )

    i = data["ios"]["apps"]
    sw_ipa = i["kmp_swiftui"]["ipa_mb"]
    ios_items = [
        ("kmp_swiftui", i["kmp_swiftui"]["ipa_mb"], "(.app 9.20)", True),
        ("kmp_compose", i["kmp_compose"]["ipa_mb"], f"(.app 33.44) · {i['kmp_compose']['ipa_mb']/sw_ipa:.1f}×", False),
        ("rn_bare", i["rn_bare"]["ipa_mb"], f"(.app 21.99) · {i['rn_bare']['ipa_mb']/sw_ipa:.1f}×", False),
        ("rn_expo", i["rn_expo"]["ipa_mb"], f"(.app 32.23) · {i['rn_expo']['ipa_mb']/sw_ipa:.1f}×", False),
        ("flutter", i["flutter"]["ipa_mb"], f"(.app 15.34) · {i['flutter']['ipa_mb']/sw_ipa:.1f}×", False),
    ]
    draw_hbar_card(
        lines, 550, 90, 506, 366,
        "iOS Release .ipa (arm64, compressed)",
        "App Store zip (.ipa) · multipliers vs. KMP + SwiftUI (2.27 MB)",
        ios_items, 12.0, "MB", platform_icon="ios", label_w=160, right_pad=168, mb_decimals=2,
    )

    lines.append("</svg>")
    return "\n".join(lines)


def make_memory_svg(data):
    w, h = 1080, 495
    date_label = data["metadata"].get("benchmark_date", "")
    lines = svg_header(
        w, h,
        "Runtime Memory Usage (Lower is Better)",
        "Canonical 5-row parity  |  Android: dumpsys meminfo (FG median)  |  iOS: Activity Monitor (Physical Footprint)",
        date_label,
    )

    a = data["android"]["apps"]
    kmp_pss = a["kmp"]["fg_pss_mb"]
    android_items = [
        ("kmp_swiftui", None, "Not applicable on Android"),
        ("kmp_compose", a["kmp"]["fg_pss_mb"], a["kmp"]["fg_private_dirty_mb"], "", "priv", True),
        ("rn_bare", a["rn_bare"]["fg_pss_mb"], a["rn_bare"]["fg_private_dirty_mb"], f"({a['rn_bare']['fg_pss_mb']/kmp_pss:.1f}×)", "priv", False),
        ("rn_expo", a["rn_expo"]["fg_pss_mb"], a["rn_expo"]["fg_private_dirty_mb"], f"({a['rn_expo']['fg_pss_mb']/kmp_pss:.1f}×)", "priv", False),
        ("flutter", a["flutter"]["fg_pss_mb"], a["flutter"]["fg_private_dirty_mb"], f"({a['flutter']['fg_pss_mb']/kmp_pss:.1f}×)", "priv", False),
    ]
    draw_hbar_card(
        lines, 24, 90, 506, 381,
        "Android Foreground Memory (MB)",
        "Pixel 6 (API 37, Mali-G78), steady state after 5s",
        android_items, 145.0, "MB", platform_icon="android", grouped=True,
        legend=[("TOTAL PSS", "1.0"), ("Private Dirty", "0.45")],
        label_w=160, right_pad=122,
    )

    i = data["ios"]["apps"]
    best_ios = i["rn_bare"]["mem_steady_mb"]
    ios_items = [
        ("kmp_swiftui", i["kmp_swiftui"]["mem_steady_mb"], i["kmp_swiftui"]["mem_peak_mb"], f"({i['kmp_swiftui']['mem_steady_mb']/best_ios:.1f}×)", "peak", False),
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
        vline=(24.0, "~24 MB NSE baseline"),
        label_w=160, right_pad=122,
    )

    lines.append("</svg>")
    return "\n".join(lines)


def make_startup_svg(data):
    w, h = 1080, 495
    date_label = data["metadata"].get("benchmark_date", "")
    lines = svg_header(
        w, h,
        "App Launch Speed (Lower is Better)",
        "Canonical 5-row parity  |  Android: Time-to-Ready (PUSH_BENCH_OK) & Warm Start  |  iOS: Instruments App Launch",
        date_label,
    )

    a = data["android"]["apps"]
    best_a = a["kmp"]["cold_ready_median_ms"]
    android_items = [
        ("kmp_swiftui", None, "Not applicable on Android"),
        ("kmp_compose", a["kmp"]["cold_ready_median_ms"], a["kmp"]["warm_start_median_ms"], "", "warm", True),
        ("rn_bare", a["rn_bare"]["cold_ready_median_ms"], a["rn_bare"]["warm_start_median_ms"], f"(+{int(round(a['rn_bare']['cold_ready_median_ms'] - best_a))} ms)", "warm", False),
        ("rn_expo", a["rn_expo"]["cold_ready_median_ms"], a["rn_expo"]["warm_start_median_ms"], f"(+{int(round(a['rn_expo']['cold_ready_median_ms'] - best_a))} ms)", "warm", False),
        ("flutter", a["flutter"]["cold_ready_median_ms"], a["flutter"]["warm_start_median_ms"], f"(+{int(round(a['flutter']['cold_ready_median_ms'] - best_a))} ms)", "warm", False),
    ]
    draw_hbar_card(
        lines, 24, 90, 506, 381,
        "Android Cold Ready vs. Warm Start (ms)",
        "Pixel 6 (10 cold, 5 warm interleaved) · delta vs. fastest",
        android_items, 320.0, "ms", platform_icon="android", grouped=True,
        legend=[("Cold Ready (10-run med)", "1.0"), ("Warm Start (5-run med)", "0.45")],
        label_w=160, right_pad=122,
    )

    i = data["ios"]["apps"]
    best_i = int(round(i["rn_bare"]["launch_median_ms"]))
    ios_items = [
        ("kmp_swiftui", i["kmp_swiftui"]["launch_median_ms"], i["kmp_swiftui"]["uikit_lifecycle_median_ms"], f"(+{int(round(i['kmp_swiftui']['launch_median_ms'])) - best_i} ms)", "UIKit", False),
        ("kmp_compose", i["kmp_compose"]["launch_median_ms"], i["kmp_compose"]["uikit_lifecycle_median_ms"], f"(+{int(round(i['kmp_compose']['launch_median_ms'])) - best_i} ms)", "UIKit", False),
        ("rn_bare", i["rn_bare"]["launch_median_ms"], i["rn_bare"]["uikit_lifecycle_median_ms"], "", "UIKit", True),
        ("rn_expo", i["rn_expo"]["launch_median_ms"], i["rn_expo"]["uikit_lifecycle_median_ms"], f"(+{int(round(i['rn_expo']['launch_median_ms'])) - best_i} ms)", "UIKit", False),
        ("flutter", i["flutter"]["launch_median_ms"], i["flutter"]["uikit_lifecycle_median_ms"], f"(+{int(round(i['flutter']['launch_median_ms'])) - best_i} ms)", "UIKit", False),
    ]
    draw_hbar_card(
        lines, 550, 90, 506, 381,
        "iOS Cold Launch (ms)",
        "3 runs via Instruments App Launch · delta vs. fastest",
        ios_items, 480.0, "ms", platform_icon="ios", grouped=True,
        legend=[("Trace-to-First-Frame", "1.0"), ("UIKit Lifecycle", "0.45")],
        label_w=160, right_pad=122,
    )

    lines.append("</svg>")
    return "\n".join(lines)


def make_cpu_timeline_svg(data):
    w, h = 1080, 555
    date_label = data["metadata"].get("benchmark_date", "")
    lines = svg_header(
        w, h,
        "Cold-Start CPU Cost & iOS Memory Trajectory (0-13s)",
        "Canonical 5-row parity  |  Startup CPU time in first ~3s  |  Live iOS physical footprint on iPhone 17 Pro",
        date_label,
    )

    lx, ly, lw, lh = 24, 90, 496, 441
    draw_card(lines, lx, ly, lw, lh, "Cold-Start CPU Time (ms, first ~3s)", "Android (/proc/stat) vs. iOS (Activity Monitor)")

    a = data["android"]["apps"]
    i = data["ios"]["apps"]

    label_w = 160
    bx = lx + 18 + label_w
    bar_w = lw - 36 - label_w - 110

    # Gridlines & bottom axis ticks matching bar chart polish
    top_grid_y = ly + 74
    bot_grid_y = ly + 402
    for gv in [0, 300, 600, 900]:
        gx = bx + (gv / 900.0) * bar_w
        lines.append(f'  <line x1="{gx:.1f}" y1="{top_grid_y}" x2="{gx:.1f}" y2="{bot_grid_y}" stroke="{GRID_LINE}" stroke-width="1"/>')
        lines.append(f'  <text x="{gx:.1f}" y="{bot_grid_y + 15}" text-anchor="middle" font-family="{FONT}" font-size="10.5" fill="{TEXT_MUTED}">{gv}</text>')

    render_icon(lines, "android", bx, ly + 55, size=14)
    lines.append(f'  <text x="{bx + 18}" y="{ly + 66}" font-family="{FONT}" font-size="10.5" font-weight="700" fill="{TEXT_SECONDARY}">ANDROID (75 ms to 690 ms)</text>')
    cy = ly + 77
    kmp_cpu = a["kmp"]["startup_cpu_ms"]
    for key in IOS_ORDER:
        ak = ANDROID_KEY_MAP[key]
        render_stack_icons(lines, key, lx + 16, cy + 2, size=14)
        if ak is None:
            lines.append(f'  <text x="{lx + 53}" y="{cy + 13.5}" font-family="{FONT}" font-size="11.5" font-weight="600" fill="{TEXT_SECONDARY}">{html.escape(DISPLAY_NAMES[key])}</text>')
            lines.append(f'  <rect x="{bx}" y="{cy + 1}" width="{bar_w:.1f}" height="17" rx="4" fill="#0f172a" stroke="#1e293b" stroke-width="1" stroke-dasharray="4,3"/>')
            lines.append(f'  <text x="{bx + bar_w / 2:.1f}" y="{cy + 13}" text-anchor="middle" font-family="{FONT}" font-size="9.5" font-style="italic" fill="{TEXT_MUTED}">Not applicable</text>')
            cy += 27
            continue
        val = a[ak]["startup_cpu_ms"]
        bw = max(4.0, (val / 900.0) * bar_w)
        c_light = PALETTE[key][2]
        is_best = key == "kmp_compose"
        extra = "" if is_best else f" ({val / kmp_cpu:.1f}×)"
        lines.append(f'  <text x="{lx + 53}" y="{cy + 13.5}" font-family="{FONT}" font-size="11.5" font-weight="600" fill="{TEXT_PRIMARY}">{html.escape(DISPLAY_NAMES[key])}</text>')
        lines.append(f'  <rect x="{bx}" y="{cy + 1}" width="{bar_w:.1f}" height="17" rx="4" fill="#0f172a"/>')
        lines.append(f'  <rect x="{bx}" y="{cy + 1}" width="{bw:.1f}" height="17" rx="4" fill="url(#grad_{key})"/>')
        txt = f"{val:.0f} ms{extra}"
        tx = bx + bw + 7
        lines.append(f'  <text x="{tx:.1f}" y="{cy + 13.5}" font-family="{FONT}" font-size="11" font-weight="700" fill="{BEST_TEXT if is_best else c_light}">{html.escape(txt)}</text>')
        if is_best:
            draw_best_badge(lines, tx + len(txt) * 6.3 + 6, cy + 1.5)
        cy += 27

    cy += 22
    render_icon(lines, "ios", bx, cy - 13, size=14)
    lines.append(f'  <text x="{bx + 18}" y="{cy - 2}" font-family="{FONT}" font-size="10.5" font-weight="700" fill="{TEXT_SECONDARY}">iOS (99.5 ms to 146.9 ms)</text>')
    cy += 7
    best_ios_cpu = i["kmp_swiftui"]["startup_cpu_ms"]
    for key in IOS_ORDER:
        val = i[key]["startup_cpu_ms"]
        bw = max(4.0, (val / 900.0) * bar_w)
        c_light = PALETTE[key][2]
        is_best = key == "kmp_swiftui"
        extra = "" if is_best else f" ({val / best_ios_cpu:.1f}×)"
        render_stack_icons(lines, key, lx + 16, cy + 2, size=14)
        lines.append(f'  <text x="{lx + 53}" y="{cy + 13.5}" font-family="{FONT}" font-size="11.5" font-weight="600" fill="{TEXT_PRIMARY}">{html.escape(DISPLAY_NAMES[key])}</text>')
        lines.append(f'  <rect x="{bx}" y="{cy + 1}" width="{bar_w:.1f}" height="17" rx="4" fill="#0f172a"/>')
        lines.append(f'  <rect x="{bx}" y="{cy + 1}" width="{bw:.1f}" height="17" rx="4" fill="url(#grad_{key})"/>')
        txt = f"{val:.1f} ms{extra}"
        tx = bx + bw + 7
        lines.append(f'  <text x="{tx:.1f}" y="{cy + 13.5}" font-family="{FONT}" font-size="11" font-weight="700" fill="{BEST_TEXT if is_best else c_light}">{html.escape(txt)}</text>')
        if is_best:
            draw_best_badge(lines, tx + len(txt) * 6.3 + 6, cy + 1.5)
        cy += 27

    # Right panel: iOS memory timeline
    rx, ry, rw, rh = 538, 90, 518, 441
    draw_card(lines, rx, ry, rw, rh, "iOS Physical Footprint Over Time (0-13s)", "Dashed rose line = ~24 MB NSE baseline (Apple Forums; higher on newer devices)", platform_icon="ios")

    leg_items = [
        ("KMP+SwiftUI", "kmp_swiftui", 108),
        ("KMP+Compose", "kmp_compose", 122),
        ("RN Bare", "rn_bare", 74),
        ("RN Expo", "rn_expo", 88),
        ("Flutter", "flutter", 64),
    ]
    lx_cur = rx + 18
    for lbl, key, step_w in leg_items:
        n_icons = len(STACK_ICONS[key])
        render_stack_icons(lines, key, lx_cur, ry + 55, size=12, gap=2)
        text_off = n_icons * 14 + 3
        lines.append(f'  <text x="{lx_cur + text_off}" y="{ry + 64.5}" font-family="{FONT}" font-size="10" font-weight="600" fill="{PALETTE[key][2]}">{html.escape(lbl)}</text>')
        lx_cur += step_w

    px, py, pw, ph = rx + 62, ry + 84, 390, 310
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
    lines.append(f'  <line x1="{px}" y1="{nse_y:.1f}" x2="{px + pw}" y2="{nse_y:.1f}" stroke="{LIMIT_RED}" stroke-width="1.3" stroke-dasharray="5,4"/>')
    lines.append(f'  <text x="{px + pw * 0.48:.1f}" y="{nse_y - 5:.1f}" text-anchor="middle" font-family="{FONT}" font-size="10" font-weight="600" fill="{LIMIT_RED_TEXT}">~24 MB NSE baseline</text>')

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
        "overview-scorecard.svg": build_overview_scorecard_svg(data),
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