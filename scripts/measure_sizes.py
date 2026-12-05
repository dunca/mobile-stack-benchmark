#!/usr/bin/env python3
"""Measure Android APK and iOS .app/.ipa release binary sizes."""

import os
import zipfile
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def fmt_size(num_bytes):
    if num_bytes >= 1_000_000:
        return f"{num_bytes / 1e6:.2f} MB"
    return f"{num_bytes / 1e3:.1f} KB"


def inspect_apks():
    apks = [
        ("KMP (Compose MP)", ROOT / "apps/kmp/androidApp/build/outputs/apk/release/androidApp-release.apk"),
        ("RN Bare Universal", ROOT / "apps/rn-bare/android/app/build/outputs/apk/release/app-universal-release.apk"),
        ("RN Bare arm64-v8a", ROOT / "apps/rn-bare/android/app/build/outputs/apk/release/app-arm64-v8a-release.apk"),
        ("RN Expo Universal", ROOT / "apps/rn-expo/android/app/build/outputs/apk/release/app-universal-release.apk"),
        ("RN Expo arm64-v8a", ROOT / "apps/rn-expo/android/app/build/outputs/apk/release/app-arm64-v8a-release.apk"),
        ("Flutter Universal", ROOT / "apps/flutter/build/app/outputs/flutter-apk/app-release.apk"),
        ("Flutter arm64-v8a", ROOT / "apps/flutter/build/app/outputs/flutter-apk/app-arm64-v8a-release.apk"),
    ]
    print("=== Android APKs ===")
    for label, path in apks:
        if not path.exists():
            print(f"  {label}: missing ({path})")
            continue
        total = path.stat().st_size
        cats = defaultdict(int)
        with zipfile.ZipFile(path, "r") as zf:
            for info in zf.infolist():
                n = info.filename
                if n.startswith("classes") and n.endswith(".dex"):
                    cats["classes*.dex"] += info.compress_size
                elif n.startswith("lib/"):
                    cats["lib/"] += info.compress_size
                elif n.startswith("assets/"):
                    cats["assets/"] += info.compress_size
                elif n.startswith("res/") or n == "resources.arsc":
                    cats["res/"] += info.compress_size
                else:
                    cats["other"] += info.compress_size
        print(f"  {label:20s}: {fmt_size(total):>9s}  (lib={fmt_size(cats['lib/'])}, dex={fmt_size(cats['classes*.dex'])}, assets={fmt_size(cats['assets/'])}, res={fmt_size(cats['res/'])})")


def inspect_ios():
    apps = [
        ("KMP + SwiftUI", "kmp_swiftui", ROOT / "apps/kmp/iosSwiftUiApp/build/Build/Products/Release-iphoneos/PushBenchKmpSwiftUI.app"),
        ("KMP + Compose MP", "kmp_compose", ROOT / "apps/kmp/iosComposeApp/build/Build/Products/Release-iphoneos/PushBenchKmpCompose.app"),
        ("RN Bare", "rn_bare", ROOT / "apps/rn-bare/ios/build/Build/Products/Release-iphoneos/RnBareDemo.app"),
        ("RN Expo", "rn_expo", ROOT / "apps/rn-expo/ios/build/Build/Products/Release-iphoneos/PushBenchExpo.app"),
        ("Flutter", "flutter", ROOT / "apps/flutter/build/ios_signed/Build/Products/Release-iphoneos/Runner.app"),
    ]
    ipa_dir = ROOT / "ios-ipas"
    ipa_dir.mkdir(exist_ok=True)
    print("\n=== iOS .app & .ipa ===")
    for label, slug, app_path in apps:
        if not app_path.exists():
            print(f"  {label}: missing ({app_path})")
            continue
        ipa_path = ipa_dir / f"{slug}.ipa"
        raw_total = 0
        with zipfile.ZipFile(ipa_path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
            for r, _, files in os.walk(app_path):
                for f in files:
                    full = Path(r) / f
                    rel = full.relative_to(app_path)
                    zf.write(full, Path("Payload") / app_path.name / rel)
                    raw_total += full.stat().st_size
        print(f"  {label:20s}: .ipa={fmt_size(ipa_path.stat().st_size):>9s}  .app={fmt_size(raw_total):>9s}")


if __name__ == "__main__":
    inspect_apks()
    inspect_ios()
