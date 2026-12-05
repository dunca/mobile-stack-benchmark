#!/usr/bin/env python3
"""Benchmark signed release iOS apps on a connected iPhone via devicectl + xctrace."""

import argparse
import os
import shutil
import statistics
import subprocess
import time
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

APPS = [
    {
        "name": "KMP + SwiftUI",
        "bundle_id": "com.pushbench.kmpswiftui",
        "proc_hint": "PushBench KMP SwiftUI",
        "app_path": ROOT / "kmp_demo/iosSwiftUiApp/build/Build/Products/Release-iphoneos/PushBenchKmpSwiftUI.app",
    },
    {
        "name": "KMP + Compose MP",
        "bundle_id": "com.pushbench.kmp",
        "proc_hint": "PushBench KMP Compose",
        "app_path": ROOT / "kmp_demo/iosComposeApp/build/Build/Products/Release-iphoneos/PushBenchKmpCompose.app",
    },
    {
        "name": "Flutter",
        "bundle_id": "com.pushbench.flutterDemo",
        "proc_hint": "Runner",
        "app_path": ROOT / "flutter_demo/build/ios_signed/Build/Products/Release-iphoneos/Runner.app",
    },
    {
        "name": "RN Bare",
        "bundle_id": "com.pushbench.rnbare",
        "proc_hint": "RnBareDemo",
        "app_path": ROOT / "rn_bare_demo/ios/build/Build/Products/Release-iphoneos/RnBareDemo.app",
    },
    {
        "name": "RN Expo",
        "bundle_id": "com.pushbench.rnexpo",
        "proc_hint": "PushBenchExpo",
        "app_path": ROOT / "rn_expo_demo/ios/build/Build/Products/Release-iphoneos/PushBenchExpo.app",
    },
]


def run(cmd, timeout=60, check=True):
    return subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, check=check)


def terminate_app(device, proc_hint):
    res = run(["xcrun", "devicectl", "device", "info", "processes", "--device", device], check=False)
    for line in res.stdout.splitlines():
        if proc_hint in line:
            parts = line.strip().split()
            if parts and parts[0].isdigit():
                run(["xcrun", "devicectl", "device", "process", "terminate", "--device", device, "--pid", parts[0], "--kill"], check=False)
                time.sleep(0.5)


def record_trace(device, template, time_limit, out_path, bundle_id, proc_hint):
    for attempt in range(1, 3):
        terminate_app(device, proc_hint)
        if os.path.exists(out_path):
            shutil.rmtree(out_path)
        time.sleep(2.0)
        res = run(
            ["xcrun", "xctrace", "record", "--device", device, "--template", template, "--time-limit", time_limit, "--output", str(out_path), "--launch", "--", bundle_id],
            timeout=90,
            check=False,
        )
        if res.returncode == 0 and os.path.exists(out_path):
            return
        print(f"  [retry {attempt}] xctrace failed: {(res.stderr or res.stdout)[-250:]}")
        time.sleep(3.0)
    raise RuntimeError(f"xctrace {template} failed for {bundle_id}")


def parse_xctrace_rows(trace_path, schema):
    res = run(
        ["xcrun", "xctrace", "export", "--input", str(trace_path), "--xpath", f'/trace-toc/run[@number="1"]/data/table[@schema="{schema}"]'],
        timeout=60,
    )
    root = ET.fromstring(res.stdout)
    node = root.find("node")
    if node is None:
        return []
    schema_el = node.find("schema")
    cols = [c.findtext("mnemonic") for c in schema_el.findall("col")] if schema_el is not None else []
    id_map = {}
    rows = []
    for row in node.findall("row"):
        parsed = []
        for elem in list(row):
            eid, ref = elem.attrib.get("id"), elem.attrib.get("ref")
            if ref is not None:
                val, fmt = id_map.get(ref, ""), id_map.get(ref + "_fmt", "")
            else:
                val = (elem.text or "").strip()
                fmt = elem.attrib.get("fmt", "")
                if not val and len(list(elem)) > 0:
                    val = fmt
                if eid is not None:
                    id_map[eid], id_map[eid + "_fmt"] = val, fmt
            parsed.append((val, fmt))
        rows.append(dict(zip(cols, parsed)))
    return rows


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--device", default=os.environ.get("IOS_DEVICE_UDID", ""), help="Target iOS device UDID")
    parser.add_argument("--trace-dir", default=str(ROOT / "build_traces"), help="Temporary trace output folder")
    parser.add_argument("--keep-installed", action="store_true", help="Do not uninstall demo apps when finished")
    args = parser.parse_args()
    if not args.device:
        raise SystemExit("Pass --device <UDID> or set IOS_DEVICE_UDID")

    trace_dir = Path(args.trace_dir)
    trace_dir.mkdir(parents=True, exist_ok=True)

    for app in APPS:
        print(f"\n=== {app['name']} ({app['bundle_id']}) ===")
        run(["xcrun", "devicectl", "device", "install", "app", "--device", args.device, str(app["app_path"])], timeout=120)
        terminate_app(args.device, app["proc_hint"])
        try:
            subprocess.run(
                ["xcrun", "devicectl", "device", "process", "launch", "--device", args.device, "--terminate-existing", "--console", app["bundle_id"]],
                capture_output=True, text=True, timeout=6,
            )
        except subprocess.TimeoutExpired:
            pass
        terminate_app(args.device, app["proc_hint"])

        totals, lifecycles = [], []
        for i in range(1, 4):
            tr = trace_dir / f"{app['bundle_id']}_launch_{i}.trace"
            record_trace(args.device, "App Launch", "5s", tr, app["bundle_id"], app["proc_hint"])
            rows = parse_xctrace_rows(tr, "life-cycle-period")
            first_start = min(int(r["start"][0]) for r in rows)
            init_end = next(
                (int(r["start"][0]) + int(r["duration"][0]) for r in rows if "Initial Frame Rendering" in (r["period"][1] or r["period"][0])),
                max(int(r["start"][0]) + int(r["duration"][0]) for r in rows),
            )
            totals.append(init_end / 1e6)
            lifecycles.append((init_end - first_start) / 1e6)

        am = trace_dir / f"{app['bundle_id']}_am.trace"
        record_trace(args.device, "Activity Monitor", "12s", am, app["bundle_id"], app["proc_hint"])
        rows = [r for r in parse_xctrace_rows(am, "activity-monitor-process-live") if app["proc_hint"] in (r["process"][1] or "")]
        pts = sorted([
            {
                "end_s": (int(r["start"][0]) + int(r["duration"][0])) / 1e9,
                "cpu_ms": int(r["cpu-total"][0]) / 1e6 if r["cpu-total"][0].isdigit() else 0.0,
                "mem_mb": int(r["memory-physical-footprint"][0]) / 1e6 if r["memory-physical-footprint"][0].isdigit() else 0.0,
            }
            for r in rows
        ], key=lambda x: x["end_s"])
        startup_row = next((x for x in pts if x["end_s"] >= 3.0), pts[-1])
        mid_row = next((x for x in pts if x["end_s"] >= 5.0), pts[len(pts) // 2])
        last_row = pts[-1]
        idle_pct = max(0.0, last_row["cpu_ms"] - mid_row["cpu_ms"]) / ((last_row["end_s"] - mid_row["end_s"]) * 1000.0) * 100.0
        steady_mb = statistics.median([x["mem_mb"] for x in pts if x["end_s"] >= 5.0] or [x["mem_mb"] for x in pts])
        peak_mb = max(x["mem_mb"] for x in pts)
        print(f"  Launch median={statistics.median(totals):.1f} ms (UIKit={statistics.median(lifecycles):.1f} ms)")
        print(f"  Startup CPU={startup_row['cpu_ms']:.1f} ms, Idle CPU={idle_pct:.2f}%, Footprint steady={steady_mb:.2f} MB (peak={peak_mb:.2f} MB)")
        terminate_app(args.device, app["proc_hint"])

    if not args.keep_installed:
        for app in APPS:
            run(["xcrun", "devicectl", "device", "uninstall", "app", "--device", args.device, app["bundle_id"]], check=False)


if __name__ == "__main__":
    main()
