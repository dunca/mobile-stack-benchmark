# Mobile Stack Benchmark: KMP vs. Flutter vs. React Native (Bare & Expo)

An apples-to-apples **Release build** benchmark comparing binary size, launch speed, CPU usage, and memory footprint across **Android** and **iOS** for a realistic lightweight utility / E2EE push-notification client.

Instead of comparing empty "Hello World" templates, every app links and executes the exact same 4 core subsystems on startup under full Release optimizations (**R8 + resource shrinking** on Android; **AOT / Hermes / Xcode Release** on iOS) so dead-code elimination cannot strip any dependency away:

1. **AES-256-GCM encryption & decryption** of a JSON notification payload (`{"title":"Alert","body":"Server disk 92%","topic":"ops"}`) with a random 256-bit key
2. **HTTP + WebSocket client** instantiated and retained in memory
3. **Secure/key-value storage** write + read-back (`bench_topic_key`)
4. **Local notifications** channel / center initialization

**Benchmark Date:** December 5, 2026 (`2026-12-05`)

---

## Tested Stacks & Environments

### Build Toolchains

| Tool | Version |
| :--- | :--- |
| **Xcode / iOS SDK** | Xcode `27.2` (`27B52`) / iOS SDK `27.2` |
| **XcodeGen / CocoaPods** | XcodeGen `2.49.0` / CocoaPods `1.17.0` |
| **Android SDK / Build-Tools** | API `37` (`android-37.0` / `37.1`) / Build-Tools `37.0.0` |
| **Android NDK** | `28.2.13676358` (React Native), `30.0.16248370` (Flutter) |
| **JDK** | OpenJDK `25.0.4.1` |
| **Gradle** | `9.9.3` (KMP), `9.5.0` (Flutter), `9.4.1` (RN Bare & Expo) |
| **Android Gradle Plugin (AGP)** | `9.3.1` |
| **Node.js / npm** | Node.js `26.14.0` / npm `11.21.3` |

### Frameworks & Dependencies

| Stack | Runtime / Compiler | Key Libraries |
| :--- | :--- | :--- |
| **KMP + Compose Multiplatform** (`kmp_demo`) | Kotlin `2.4.21`, Compose Multiplatform `1.13.0` | Ktor `3.6.2` (`OkHttp` / `Darwin`), `cryptography-kotlin` `0.6.0`, `kotlinx-serialization-json` `1.13.0`, `kotlinx-coroutines` `1.11.0`, `multiplatform-settings-no-arg` `1.3.0`, `androidx.activity:activity-compose` `1.13.0`, `androidx.core:core-ktx` `1.16.0` (resolved `1.19.0`) |
| **KMP + SwiftUI** (`kmp_demo/iosSwiftUiApp`) | Kotlin/Native `2.4.21`, SwiftUI (`Release` `-O`) | Statically links `:cryptoCore` only (`CryptoCore.framework`, no Compose/Skiko) — also models an **iOS Notification Service Extension (NSE)** |
| **Flutter** (`flutter_demo`) | Flutter `3.50.1` (`stable`, rev `ae9b586f34`), Dart `3.14.0`, **Impeller** | `material_ui` `1.12.0`, `cryptography` `2.9.0`, `cryptography_flutter` `2.3.4`, `http` `1.6.0`, `web_socket_channel` `3.0.3`, `flutter_secure_storage` `11.2.0`, `flutter_local_notifications` `23.0.4`, `desugar_jdk_libs` `2.1.5` |
| **React Native Bare** (`rn_bare_demo`) | React Native `0.88.1`, React `19.3.0`, Hermes `260318099.0.5`, New Architecture (Fabric) | `@noble/ciphers` `2.4.0`, `react-native-get-random-values` `2.1.0`, `react-native-keychain` `11.0.0`, `@notifee/react-native` `9.1.8` |
| **React Native Expo** (`rn_expo_demo`) | Expo SDK `58` (`58.1.1`), React Native `0.88.1`, React `19.3.0`, Hermes `260318099.0.5`, New Architecture (Fabric) | `@noble/ciphers` `2.4.0`, `expo-crypto` `58.0.9`, `expo-secure-store` `58.0.3`, `expo-notifications` `58.1.11` |

### Target Runtime Environments

| Platform | Target Device / Runtime | Measurement Tools |
| :--- | :--- | :--- |
| **Android** | Android 37 (`arm64-v8a` emulator, 1,536 MB RAM, `swiftshader_indirect`) | `am start -W` (post-warmup), `/proc/<pid>/stat`, `dumpsys meminfo` |
| **iOS** | Physical iPhone 17 Pro (`arm64`, iOS `27.2.1`) | `xcrun devicectl`, `xcrun xctrace` (`App Launch`, `Activity Monitor`) |

---

## 1. Release Binary Size

![Release Binary Size Comparison](charts/binary-size.svg)

### Android Release APK (`R8` + `shrinkResources`)

| Metric | KMP (Compose MP) | Flutter | RN Bare | RN Expo |
| :--- | ---: | ---: | ---: | ---: |
| **Universal APK** | **1.26 MB** | 45.19 MB | 52.70 MB | 67.43 MB |
| **`arm64-v8a` Split APK** | **1.26 MB** *(all ABIs)* | 15.93 MB | 16.21 MB | 21.51 MB |
| `lib/arm64-v8a` | **10.0 KB** | 15.21 MB | 12.95 MB | 16.30 MB |
| `classes*.dex` (compressed) | 1.01 MB | **460.6 KB** | 1.36 MB | 2.35 MB |
| `assets/` (compressed) | **48.7 KB** | 124.9 KB | 1.13 MB *(Hermes)* | 1.36 MB *(Hermes)* |
| `res/` + `resources.arsc` | 71.6 KB | **50.2 KB** | 548.4 KB | 1.12 MB |

### iOS Release `arm64` Bundle (`.ipa` Compressed & `.app` Uncompressed)

| Metric | KMP + SwiftUI | RN Bare | Flutter | RN Expo | KMP + Compose MP |
| :--- | ---: | ---: | ---: | ---: | ---: |
| **Compressed `.ipa`** | **2.27 MB** | 6.17 MB | 6.52 MB | 9.76 MB | 10.13 MB |
| **Uncompressed `.app`** | **9.20 MB** | 21.99 MB | 15.34 MB | 32.23 MB | 33.44 MB |
| Main Mach-O Binary | 9.18 MB | 654.8 KB | **405.6 KB** | 2.15 MB | 33.43 MB |
| `Frameworks/` | — *(static)* | 19.84 MB | 14.82 MB | 27.03 MB | — *(static)* |
| JS / Hermes Bundle | — | 1.43 MB | — | 1.67 MB | — |

> **iOS Notification Service Extension (NSE) note:** The standalone static `CryptoCore.framework` binary is `18.04 MB` pre-link and dead-strips to **9.18 MB** inside the SwiftUI executable (consuming **14.7 MB** steady RAM — safely below Apple's **24 MB** NSE memory cap).

---

## 2. Runtime Memory Usage

![Runtime Memory Usage](charts/memory-usage.svg)

### Android (`dumpsys meminfo`, Foreground 3-run median & Background 5s after `HOME`)

| Metric | KMP (Compose MP) | RN Bare | RN Expo | Flutter |
| :--- | ---: | ---: | ---: | ---: |
| **Foreground `TOTAL PSS`** | **22.6 MB** | 43.1 MB | 48.6 MB | 64.8 MB |
| **Foreground `Private Dirty`** | **12.5 MB** | 22.4 MB | 23.9 MB | 33.0 MB |
| **Foreground `TOTAL RSS`** | **144.5 MB** | 170.2 MB | 173.9 MB | 189.2 MB |
| Native Heap PSS | **7.8 MB** | 12.1 MB | 11.9 MB | 23.4 MB |
| Java Heap PSS | 2.7 MB | 5.4 MB | 6.8 MB | **1.7 MB** |
| Code PSS | **4.8 MB** | 14.4 MB | 18.7 MB | 22.4 MB |
| **Background `TOTAL PSS`** | **22.6 MB** | 41.2 MB | 46.3 MB | 63.3 MB |

### iOS (`xctrace Activity Monitor`, 12s capture on iPhone 17 Pro)

| Metric | RN Bare | KMP + SwiftUI | RN Expo | KMP + Compose MP | Flutter |
| :--- | ---: | ---: | ---: | ---: | ---: |
| **Physical Footprint (Steady 5–13s)** | **14.5 MB** | 14.7 MB | 17.2 MB | 38.9 MB | 116.1 MB |
| **Physical Footprint (Launch Peak)** | 15.2 MB | **14.9 MB** | 17.9 MB | 87.7 MB | 168.3 MB |
| **Real Mem (Resident)** | 44.5 MB | **42.6 MB** | 53.0 MB | 57.9 MB | 61.0 MB |
| **Real Private Mem** | 10.9 MB | **8.9 MB** | 13.4 MB | 11.0 MB | 21.9 MB |

> **Why Flutter's iOS footprint is 116 MB steady / 168 MB peak:** Flutter 3.50 uses **Impeller** exclusively on iOS (Skia GPU rendering has been removed). While Flutter's CPU private RAM is `21.9 MB`, Impeller's Metal swapchains and offscreen render targets on a 3× Retina ProMotion display add ~90–145 MB to the app's iOS `physical_footprint` — the metric Jetsam uses to evict background apps. `KMP + Compose MP` (Skiko) spikes to `87.7 MB` during startup, then frees ~48 MB at `t ≈ 2.3s` to settle at `34.6–39.0 MB`. `KMP + SwiftUI` and `RN Bare` use native UIKit/SwiftUI views, leaving compositor buffers with the OS.

---

## 3. Startup Speed

![App Launch Speed](charts/startup-speed.svg)

| Platform & Metric | KMP + SwiftUI | KMP (Compose MP) | RN Bare | RN Expo | Flutter |
| :--- | ---: | ---: | ---: | ---: | ---: |
| **Android Cold Start (5-run median)** | — | 262 ms | 281 ms | **232 ms** | 400 ms |
| **Android Warm Start (3-run median)** | — | 128 ms | 133 ms | **110 ms** | 376 ms |
| **iOS Cold Launch (3-run median, total)** | 414 ms | 438 ms | **386 ms** | 400 ms | 436 ms |
| **iOS UIKit Lifecycle → First Frame** | 94 ms | 114 ms | **70 ms** | 77 ms | 112 ms |

---

## 4. Cold-Start CPU & iOS Memory Trajectory

![Cold-Start CPU Cost and iOS Memory Timeline](charts/cpu-and-ios-timeline.svg)

| Platform & Metric | KMP + SwiftUI | KMP (Compose MP) | RN Bare | RN Expo | Flutter |
| :--- | ---: | ---: | ---: | ---: | ---: |
| **Android Startup CPU (first 3s)** | — | **100 ms** | 250 ms | 270 ms | 840 ms |
| **Android Foreground Idle CPU (10s)** | — | 0.15% | 1.20% | 1.85% | **0.10%** |
| **Android Background Idle CPU (10s)** | — | **0.00%** | **0.00%** | 0.10% | **0.00%** |
| **iOS Startup CPU (first ~3.3s)** | **99.5 ms** | 104.2 ms | 101.4 ms | 134.1 ms | 146.9 ms |
| **iOS Foreground Idle CPU (~7.7s)** | 0.02% | 0.07% | **0.01%** | **0.01%** | **0.01%** |
| **iOS Total 12s CPU Time** | **101.1 ms** | 110.4 ms | 102.6 ms | 135.2 ms | 147.8 ms |

---

## Takeaways

1. **KMP (`:cryptoCore`) + Native UI (Compose on Android, SwiftUI on iOS)** gives the lowest overall resource profile on both platforms (**1.26 MB / 22.6 MB** Android; **2.27 MB `.ipa` / 14.7 MB** iOS) and lets you link the exact same Kotlin crypto/protocol module into an **iOS Notification Service Extension** without crossing Apple's 24 MB cap.
2. **KMP + Compose Multiplatform** gives 100% shared UI while keeping Android native-grade (**1.26 MB / 22.6 MB / 100 ms CPU**) and staying well below Flutter's iOS footprint (**38.9 MB** vs. **116.1 MB**), with `:cryptoCore` still separable for the iOS NSE.
3. **Modern React Native (Hermes + Fabric)** beat Flutter on startup speed, startup CPU, and RAM on both platforms (**14.5 MB** iOS / **43.1 MB** Android for RN Bare), though it cannot share JS crypto into an iOS NSE and required manual ProGuard keep rules (`RoomDatabase`) to prevent a Release crash under R8 on Android (`@notifee/react-native`).
4. **Flutter (Impeller)** trailed on Android startup/CPU/RAM and showed a **116 MB steady / 168 MB peak** iOS footprint on a 120Hz ProMotion iPhone — making it harder to justify for lean background/utility apps, even though it remains strong for heavy custom canvas/animation-driven UIs.

---

## Project Layout

```text
mobile-stack-benchmark/
├── kmp_demo/
│   ├── cryptoCore/          # Shared KMP crypto/net/storage core (no Compose)
│   ├── shared/              # Compose Multiplatform UI + shared logic
│   ├── androidApp/          # Android entry point (R8 enabled)
│   ├── iosSwiftUiApp/       # SwiftUI wrapper linking :cryptoCore (XcodeGen)
│   └── iosComposeApp/       # SwiftUI host for Compose MP (XcodeGen)
├── flutter_demo/            # Flutter 3.50 Android & iOS project
├── rn_bare_demo/            # React Native 0.88.1 CLI project
├── rn_expo_demo/            # Expo SDK 58 prebuilt project
├── charts/                  # Generated SVG comparison charts
├── results/                 # Canonical JSON dataset (benchmark_results.json)
└── scripts/                 # Reproducible size, benchmark, and chart scripts
```

---

## Reproducing the Builds & Benchmarks

### Android
```bash
# KMP
cd kmp_demo && gradle :androidApp:assembleRelease

# Flutter
cd flutter_demo && flutter pub get && flutter build apk --release --split-per-abi

# RN Bare / Expo
cd rn_bare_demo/android && ./gradlew assembleRelease -PreactNativeArchitectures=arm64-v8a
cd rn_expo_demo/android && ./gradlew assembleRelease -PreactNativeArchitectures=arm64-v8a

# Benchmark against connected device / emulator
python3 scripts/bench_android.py --serial emulator-5554
```

### iOS (`arm64` physical device)
```bash
# 1. KMP frameworks & Xcode projects
cd kmp_demo
gradle :cryptoCore:linkReleaseFrameworkIosArm64 :shared:linkReleaseFrameworkIosArm64
(cd iosSwiftUiApp && xcodegen generate && xcodebuild -project PushBenchKmpSwiftUI.xcodeproj -scheme PushBenchKmpSwiftUI -configuration Release -sdk iphoneos -arch arm64 DEVELOPMENT_TEAM=<YOUR_TEAM_ID> -allowProvisioningUpdates build)
(cd iosComposeApp && xcodegen generate && xcodebuild -project PushBenchKmpCompose.xcodeproj -scheme PushBenchKmpCompose -configuration Release -sdk iphoneos -arch arm64 DEVELOPMENT_TEAM=<YOUR_TEAM_ID> -allowProvisioningUpdates build)

# 2. Flutter
cd flutter_demo && flutter build ios --release --no-codesign
(cd ios && xcodebuild -workspace Runner.xcworkspace -scheme Runner -configuration Release -sdk iphoneos -arch arm64 DEVELOPMENT_TEAM=<YOUR_TEAM_ID> -allowProvisioningUpdates build)

# 3. RN Bare & Expo
(cd rn_bare_demo/ios && pod install && xcodebuild -workspace RnBareDemo.xcworkspace -scheme RnBareDemo -configuration Release -sdk iphoneos -arch arm64 DEVELOPMENT_TEAM=<YOUR_TEAM_ID> -allowProvisioningUpdates build)
(cd rn_expo_demo/ios && pod install && xcodebuild -workspace PushBenchExpo.xcworkspace -scheme PushBenchExpo -configuration Release -sdk iphoneos -arch arm64 DEVELOPMENT_TEAM=<YOUR_TEAM_ID> -allowProvisioningUpdates build)

# Measure sizes, run xctrace benchmarks, and regenerate charts
python3 scripts/measure_sizes.py
python3 scripts/bench_ios.py --device <IOS_DEVICE_UDID>
python3 scripts/generate_charts.py
```
