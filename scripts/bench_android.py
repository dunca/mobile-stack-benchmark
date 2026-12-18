#!/usr/bin/env python3
"""Benchmark Android release APKs (cold/warm startup, Time-to-Ready, CPU, and RAM via adb)."""

import argparse
import json
import re
import statistics
import subprocess
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

DEFAULT_APPS = [
    {
        "key": "kmp",
        "name": "KMP (Compose MP)",
        "pkg": "com.pushbench.kmp",
        "activity": "com.pushbench.kmp/.MainActivity",
        "apk": "apps/kmp/androidApp/build/outputs/apk/release/androidApp-release.apk",
    },
    {
        "key": "rn_bare",
        "name": "RN Bare",
        "pkg": "com.pushbench.rnbare",
        "activity": "com.pushbench.rnbare/.MainActivity",
        "apk": "apps/rn-bare/android/app/build/outputs/apk/release/app-arm64-v8a-release.apk",
    },
    {
        "key": "rn_expo",
        "name": "RN Expo",
        "pkg": "com.pushbench.rnexpo",
        "activity": "com.pushbench.rnexpo/.MainActivity",
        "apk": "apps/rn-expo/android/app/build/outputs/apk/release/app-arm64-v8a-release.apk",
    },
    {
        "key": "flutter",
        "name": "Flutter",
        "pkg": "com.pushbench.flutter_demo",
        "activity": "com.pushbench.flutter_demo/.MainActivity",
        "apk": "apps/flutter/build/app/outputs/flutter-apk/app-arm64-v8a-release.apk",
    },
]

_EPOCH_LINE_RE = re.compile(r"^\s*(\d+\.\d+)\s+")


def adb(serial, *args, check=True):
    cmd = ["adb", "-s", serial, *args]
    res = subprocess.run(cmd, capture_output=True, text=True, check=check)
    return res.stdout


def get_device_info(serial):
    model = adb(serial, "shell", "getprop", "ro.product.model", check=False).strip()
    device = adb(serial, "shell", "getprop", "ro.product.device", check=False).strip()
    release = adb(serial, "shell", "getprop", "ro.build.version.release", check=False).strip()
    sdk = adb(serial, "shell", "getprop", "ro.build.version.sdk", check=False).strip()
    abi = adb(serial, "shell", "getprop", "ro.product.cpu.abi", check=False).strip()
    sf = adb(serial, "shell", "dumpsys SurfaceFlinger | grep -i GLES", check=False).strip()
    gles = ""
    for line in sf.splitlines():
        if line.strip().startswith("GLES:"):
            gles = line.strip().removeprefix("GLES:").strip()
            break
    mem_raw = adb(serial, "shell", "grep MemTotal /proc/meminfo", check=False).strip()
    return {
        "serial": serial,
        "model": model,
        "device": device,
        "android_release": release,
        "sdk": sdk,
        "abi": abi,
        "gles": gles,
        "mem_total": mem_raw,
    }


def get_clk_tck(serial):
    out = adb(serial, "shell", "getconf", "CLK_TCK", check=False).strip()
    return int(out) if out.isdigit() else 100


def read_proc_cpu_ms(serial, pid, clk_tck):
    raw = adb(serial, "shell", "cat", f"/proc/{pid}/stat").strip()
    after = raw.rsplit(")", 1)[1].strip().split()
    utime = int(after[11])
    stime = int(after[12])
    return (utime + stime) * 1000.0 / clk_tck


def get_pid(serial, pkg):
    out = adb(serial, "shell", "pidof", "-s", pkg, check=False).strip()
    return int(out) if out.isdigit() else None


def start_wait(serial, activity):
    out = adb(serial, "shell", "am", "start", "-W", activity)
    total = re.search(r"TotalTime:\s*(\d+)", out)
    wait = re.search(r"WaitTime:\s*(\d+)", out)
    return (int(total.group(1)) if total else None, int(wait.group(1)) if wait else None)


def wait_for_bench_ok(serial, pkg, timeout_s=6.0):
    deadline = time.time() + timeout_s
    while time.time() < deadline:
        logs = adb(serial, "logcat", "-d", "-v", "epoch", check=False)
        ts_start = None
        for line in logs.splitlines():
            m_ts = _EPOCH_LINE_RE.match(line)
            ts = float(m_ts.group(1)) if m_ts else None
            if ts is not None and pkg in line and (
                "START u0" in line or "ActivityTaskManager" in line
            ):
                if ts_start is None:
                    ts_start = ts
            if "PUSH_BENCH_OK" in line:
                ready_ms = round((ts - ts_start) * 1000.0, 1) if (ts is not None and ts_start is not None) else None
                return True, line, ready_ms
            if "FATAL EXCEPTION" in line or "PUSH_BENCH_FAIL" in line:
                return False, line, None
        time.sleep(0.2)
    return False, "PUSH_BENCH_OK not found", None


def parse_meminfo(serial, pkg):
    out = adb(serial, "shell", "dumpsys", "meminfo", pkg)
    data = {}
    m_tot = re.search(r"^\s*TOTAL\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)", out, re.MULTILINE)
    if m_tot:
        data["total_pss_kb"] = int(m_tot.group(1))
        data["private_dirty_kb"] = int(m_tot.group(2))
        data["total_rss_kb"] = int(m_tot.group(5))
    for field, key in [
        ("Java Heap", "java_heap_kb"),
        ("Native Heap", "native_heap_kb"),
        ("Code", "code_kb"),
        ("Stack", "stack_kb"),
        ("Graphics", "graphics_kb"),
        ("Private Other", "private_other_kb"),
        ("System", "system_kb"),
    ]:
        m = re.search(rf"^\s*{re.escape(field)}:\s*(\d+)", out, re.MULTILINE)
        if m:
            data[key] = int(m.group(1))
    return data


def install_apks(serial, apps):
    print("=== Installing release APKs ===")
    for app in apps:
        apk_path = ROOT / app["apk"]
        if not apk_path.exists():
            raise FileNotFoundError(f"Missing APK: {apk_path}")
        print(f"  Installing {app['name']}: {apk_path.name}")
        adb(serial, "install", "-r", "-t", str(apk_path))


def warmup_and_compile(serial, apps):
    print("\n=== Unmeasured Warmup + ART speed-profile compile ===")
    for app in apps:
        pkg, act = app["pkg"], app["activity"]
        adb(serial, "shell", "am", "force-stop", pkg)
        adb(serial, "shell", "logcat", "-c")
        total, _ = start_wait(serial, act)
        ok, msg, ready_ms = wait_for_bench_ok(serial, pkg, 6.0)
        if not ok:
            raise RuntimeError(f"{pkg} failed warmup check: {msg}")
        time.sleep(2.5)
        adb(serial, "shell", "am", "force-stop", pkg)
        comp = adb(serial, "shell", "cmd", "package", "compile", "-m", "speed-profile", "-f", pkg, check=False).strip()
        print(f"  {app['name']:16s} | warmup TTID={total} ms, ready={ready_ms} ms | compile: {comp or 'done'}")


def run_benchmarks(serial, apps, clk_tck, cold_runs, warm_runs):
    results = {
        app["key"]: {
            "label": app["name"],
            "pkg": app["pkg"],
            "cold_totals": [],
            "cold_ready_ms": [],
            "warm_totals": [],
            "startup_cpus": [],
            "fg_idles": [],
            "fg_mem": [],
            "bg_mem": [],
            "bg_idles": [],
        }
        for app in apps
    }

    if cold_runs > 0:
        print(f"\n=== Interleaved Cold Starts ({cold_runs} rounds) ===")
        for r in range(1, cold_runs + 1):
            for app in apps:
                pkg, act, key = app["pkg"], app["activity"], app["key"]
                adb(serial, "shell", "am", "force-stop", pkg)
                time.sleep(1.5)
                adb(serial, "shell", "logcat", "-c")
                total, _ = start_wait(serial, act)
                ok, msg, ready_ms = wait_for_bench_ok(serial, pkg, 6.0)
                if not ok:
                    raise RuntimeError(f"{pkg} failed check on cold round {r}: {msg}")
                results[key]["cold_totals"].append(total)
                if ready_ms is not None:
                    results[key]["cold_ready_ms"].append(ready_ms)
                print(f"  [Round {r:2d}/{cold_runs}] {app['name']:16s}: TTID={total:4d} ms | Ready={ready_ms} ms")

    if warm_runs > 0:
        print(f"\n=== Interleaved Warm Starts ({warm_runs} rounds) ===")
        for app in apps:
            adb(serial, "shell", "am", "force-stop", app["pkg"])
            time.sleep(1.0)
            start_wait(serial, app["activity"])
            time.sleep(1.5)
            adb(serial, "shell", "input", "keyevent", "4")
            time.sleep(1.0)
        for r in range(1, warm_runs + 1):
            for app in apps:
                pkg, act, key = app["pkg"], app["activity"], app["key"]
                total, _ = start_wait(serial, act)
                results[key]["warm_totals"].append(total)
                time.sleep(0.8)
                adb(serial, "shell", "input", "keyevent", "4")
                time.sleep(1.2)
                print(f"  [Warm {r}/{warm_runs}] {app['name']:16s}: {total:4d} ms")

    print("\n=== Interleaved CPU & Memory (2 passes) ===")
    for p in range(1, 3):
        for app in apps:
            pkg, act, key = app["pkg"], app["activity"], app["key"]
            adb(serial, "shell", "am", "force-stop", pkg)
            time.sleep(1.5)
            start_wait(serial, act)
            time.sleep(3.0)
            pid = get_pid(serial, pkg)
            if pid is None:
                raise RuntimeError(f"{pkg} died before CPU measurement")
            t0 = read_proc_cpu_ms(serial, pid, clk_tck)
            results[key]["startup_cpus"].append(round(t0, 1))
            time.sleep(10.0)
            t1 = read_proc_cpu_ms(serial, pid, clk_tck)
            results[key]["fg_idles"].append(round(t1 - t0, 1))
            fg_m = parse_meminfo(serial, pkg)
            results[key]["fg_mem"].append(fg_m)

            adb(serial, "shell", "input", "keyevent", "3")
            time.sleep(3.0)
            t2 = read_proc_cpu_ms(serial, pid, clk_tck)
            time.sleep(10.0)
            t3 = read_proc_cpu_ms(serial, pid, clk_tck)
            results[key]["bg_idles"].append(round(t3 - t2, 1))
            bg_m = parse_meminfo(serial, pkg)
            results[key]["bg_mem"].append(bg_m)
            adb(serial, "shell", "am", "force-stop", pkg)
            print(
                f"  [Pass {p}/2] {app['name']:16s}: startup_cpu={t0:.0f} ms, "
                f"fg_idle={(t1-t0)/100:.2f}%, bg_idle={(t3-t2)/100:.2f}%, "
                f"fg_pss={fg_m.get('total_pss_kb', 0)/1024:.1f} MB, "
                f"gfx={fg_m.get('graphics_kb', 0)/1024:.1f} MB"
            )

    summary = {}
    print("\n=== Summary ===")
    for key, d in results.items():
        fg_pss = round(statistics.median(m["total_pss_kb"] for m in d["fg_mem"]) / 1024.0, 1)
        fg_priv = round(statistics.median(m["private_dirty_kb"] for m in d["fg_mem"]) / 1024.0, 1)
        fg_rss = round(statistics.median(m["total_rss_kb"] for m in d["fg_mem"]) / 1024.0, 1)
        fg_native = round(statistics.median(m.get("native_heap_kb", 0) for m in d["fg_mem"]) / 1024.0, 1)
        fg_java = round(statistics.median(m.get("java_heap_kb", 0) for m in d["fg_mem"]) / 1024.0, 1)
        fg_code = round(statistics.median(m.get("code_kb", 0) for m in d["fg_mem"]) / 1024.0, 1)
        fg_gfx = round(statistics.median(m.get("graphics_kb", 0) for m in d["fg_mem"]) / 1024.0, 1)
        bg_pss = round(statistics.median(m["total_pss_kb"] for m in d["bg_mem"]) / 1024.0, 1)
        bg_priv = round(statistics.median(m["private_dirty_kb"] for m in d["bg_mem"]) / 1024.0, 1)

        cold_med = round(statistics.median(d["cold_totals"])) if d["cold_totals"] else None
        cold_mean = round(statistics.mean(d["cold_totals"]), 1) if d["cold_totals"] else None
        ready_med = round(statistics.median(d["cold_ready_ms"]), 1) if d["cold_ready_ms"] else None
        ready_mean = round(statistics.mean(d["cold_ready_ms"]), 1) if d["cold_ready_ms"] else None
        warm_med = round(statistics.median(d["warm_totals"])) if d["warm_totals"] else None
        warm_mean = round(statistics.mean(d["warm_totals"]), 1) if d["warm_totals"] else None
        cpu_med = round(statistics.median(d["startup_cpus"]), 1)
        fg_idle_pct = round(statistics.median(d["fg_idles"]) / 100.0, 2)
        bg_idle_pct = round(statistics.median(d["bg_idles"]) / 100.0, 2)

        summary[key] = {
            "label": d["label"],
            "cold_start_runs_ms": d["cold_totals"],
            "cold_start_median_ms": cold_med,
            "cold_start_mean_ms": cold_mean,
            "cold_ready_runs_ms": d["cold_ready_ms"],
            "cold_ready_median_ms": ready_med,
            "cold_ready_mean_ms": ready_mean,
            "warm_start_runs_ms": d["warm_totals"],
            "warm_start_median_ms": warm_med,
            "warm_start_mean_ms": warm_mean,
            "startup_cpu_runs_ms": d["startup_cpus"],
            "startup_cpu_ms": cpu_med,
            "fg_idle_cpu_pct": fg_idle_pct,
            "bg_idle_cpu_pct": bg_idle_pct,
            "fg_pss_mb": fg_pss,
            "fg_private_dirty_mb": fg_priv,
            "fg_rss_mb": fg_rss,
            "fg_native_heap_mb": fg_native,
            "fg_java_heap_mb": fg_java,
            "fg_code_mb": fg_code,
            "fg_graphics_mb": fg_gfx,
            "bg_pss_mb": bg_pss,
            "bg_private_dirty_mb": bg_priv,
        }
        print(
            f"  {d['label']:16s} | Cold TTID={cold_med} ms | Ready={ready_med} ms | "
            f"Warm={warm_med} ms | CPU={cpu_med} ms | FG PSS={fg_pss} MB (Gfx={fg_gfx} MB) | BG PSS={bg_pss} MB"
        )
    return summary


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--serial", default="emulator-5554", help="adb device serial")
    parser.add_argument("--install", action="store_true", help="install arm64 release APKs before running")
    parser.add_argument("--cold-runs", type=int, default=10, help="number of interleaved cold runs")
    parser.add_argument("--warm-runs", type=int, default=5, help="number of interleaved warm runs")
    parser.add_argument("--json-out", type=Path, default=None, help="optional path to save JSON results")
    args = parser.parse_args()

    dev = get_device_info(args.serial)
    print(f"Device: {dev['model']} ({dev['device']}) | Android {dev['android_release']} (API {dev['sdk']}) | {dev['gles']}")

    adb(args.serial, "shell", "svc", "power", "stayon", "usb", check=False)
    adb(args.serial, "shell", "input", "keyevent", "KEYCODE_WAKEUP", check=False)
    try:
        if args.install:
            install_apks(args.serial, DEFAULT_APPS)
        warmup_and_compile(args.serial, DEFAULT_APPS)
        clk_tck = get_clk_tck(args.serial)
        summary = run_benchmarks(args.serial, DEFAULT_APPS, clk_tck, args.cold_runs, args.warm_runs)
    finally:
        adb(args.serial, "shell", "svc", "power", "stayon", "false", check=False)

    if args.json_out:
        payload = {"device": dev, "apps": summary}
        args.json_out.parent.mkdir(parents=True, exist_ok=True)
        args.json_out.write_text(json.dumps(payload, indent=2), encoding="utf-8")
        print(f"\nSaved JSON to {args.json_out}")


if __name__ == "__main__":
    main()
