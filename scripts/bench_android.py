#!/usr/bin/env python3
"""Benchmark Android release APKs (cold/warm startup, CPU, and RAM via adb)."""

import argparse
import re
import statistics
import subprocess
import time

DEFAULT_APPS = [
    {"name": "KMP (Compose MP)", "pkg": "com.pushbench.kmp", "activity": "com.pushbench.kmp/.MainActivity"},
    {"name": "RN Bare", "pkg": "com.pushbench.rnbare", "activity": "com.pushbench.rnbare/.MainActivity"},
    {"name": "RN Expo", "pkg": "com.pushbench.rnexpo", "activity": "com.pushbench.rnexpo/.MainActivity"},
    {"name": "Flutter", "pkg": "com.pushbench.flutter_demo", "activity": "com.pushbench.flutter_demo/.MainActivity"},
]


def adb(serial, *args, check=True):
    cmd = ["adb", "-s", serial, *args]
    res = subprocess.run(cmd, capture_output=True, text=True, check=check)
    return res.stdout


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


def wait_for_bench_ok(serial, timeout_s=5.0):
    deadline = time.time() + timeout_s
    while time.time() < deadline:
        logs = adb(serial, "logcat", "-d", check=False)
        for line in logs.splitlines():
            if "PUSH_BENCH_OK" in line:
                return True, line
            if "FATAL EXCEPTION" in line or "PUSH_BENCH_FAIL" in line:
                return False, line
        time.sleep(0.25)
    return False, "PUSH_BENCH_OK not found"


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
        ("Private Other", "private_other_kb"),
        ("System", "system_kb"),
    ]:
        m = re.search(rf"^\s*{re.escape(field)}:\s*(\d+)", out, re.MULTILINE)
        if m:
            data[key] = int(m.group(1))
    return data


def benchmark_app(serial, app, clk_tck):
    pkg, act = app["pkg"], app["activity"]
    print(f"\n=== {app['name']} ({pkg}) ===")

    # Unmeasured warmup
    adb(serial, "shell", "am", "force-stop", pkg)
    start_wait(serial, act)
    time.sleep(3.0)
    adb(serial, "shell", "am", "force-stop", pkg)

    cold_totals = []
    for i in range(1, 6):
        adb(serial, "shell", "am", "force-stop", pkg)
        time.sleep(1.5)
        adb(serial, "logcat", "-c")
        total, _ = start_wait(serial, act)
        ok, msg = wait_for_bench_ok(serial, 5.0)
        if not ok:
            raise RuntimeError(f"{pkg} failed check on run {i}: {msg}")
        cold_totals.append(total)
        print(f"  Cold run {i}: {total} ms")

    warm_totals = []
    for i in range(1, 4):
        adb(serial, "shell", "input", "keyevent", "4")
        time.sleep(1.5)
        total, _ = start_wait(serial, act)
        warm_totals.append(total)
        print(f"  Warm run {i}: {total} ms")

    fg_mem, startup_cpus, fg_idles = [], [], []
    bg_mem, bg_idle = None, 0.0
    for s in range(1, 3):
        adb(serial, "shell", "am", "force-stop", pkg)
        time.sleep(1.5)
        start_wait(serial, act)
        time.sleep(3.0)
        pid = get_pid(serial, pkg)
        t0 = read_proc_cpu_ms(serial, pid, clk_tck)
        startup_cpus.append(t0)
        time.sleep(2.0)
        fg_mem.append(parse_meminfo(serial, pkg))
        time.sleep(8.0)
        t1 = read_proc_cpu_ms(serial, pid, clk_tck)
        fg_idles.append(t1 - t0)
        if s == 1:
            adb(serial, "shell", "input", "keyevent", "3")
            time.sleep(3.0)
            t2 = read_proc_cpu_ms(serial, pid, clk_tck)
            time.sleep(2.0)
            bg_mem = parse_meminfo(serial, pkg)
            time.sleep(8.0)
            t3 = read_proc_cpu_ms(serial, pid, clk_tck)
            bg_idle = t3 - t2

    adb(serial, "shell", "am", "force-stop", pkg)
    time.sleep(1.5)
    start_wait(serial, act)
    time.sleep(5.0)
    fg_mem.append(parse_meminfo(serial, pkg))
    adb(serial, "shell", "am", "force-stop", pkg)

    print(f"  Cold median={statistics.median(cold_totals)} ms, Warm median={statistics.median(warm_totals)} ms")
    print(f"  Startup CPU mean={statistics.mean(startup_cpus):.1f} ms, FG idle={statistics.mean(fg_idles)/100:.2f}%, BG idle={bg_idle/100:.2f}%")
    print(f"  FG PSS median={statistics.median(m['total_pss_kb'] for m in fg_mem)/1024:.1f} MB, BG PSS={bg_mem['total_pss_kb']/1024:.1f} MB")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--serial", default="emulator-5554", help="adb device serial")
    args = parser.parse_args()
    clk_tck = get_clk_tck(args.serial)
    for app in DEFAULT_APPS:
        benchmark_app(args.serial, app, clk_tck)


if __name__ == "__main__":
    main()
