# Mobile Stack Benchmark: KMP vs. React Native vs. Flutter

![Tested](https://img.shields.io/badge/Tested-2026--12--18-1d4ed8?style=flat-square)
![Android](https://img.shields.io/badge/Android-Pixel%206%20%2F%20API%2037%20(arm64)-3ddc84?style=flat-square&logo=android&logoColor=white)
![iOS](https://img.shields.io/badge/iOS-27.2.1%20(iPhone%2017%20Pro)-334155?style=flat-square&logo=apple&logoColor=white)
![Kotlin](https://img.shields.io/badge/Kotlin-2.4.21-7f52ff?style=flat-square&logo=kotlin&logoColor=white)
![SwiftUI](https://img.shields.io/badge/SwiftUI-iOS%2016.4%2B-f97316?style=flat-square&logo=swift&logoColor=white)
![Compose MP](https://img.shields.io/badge/Compose%20MP-1.13.0-4285f4?style=flat-square&logo=jetpackcompose&logoColor=white)
![React Native](https://img.shields.io/badge/React%20Native-0.88.1-059669?style=flat-square&logo=react&logoColor=white)
![Expo](https://img.shields.io/badge/Expo-SDK%2058-d97706?style=flat-square&logo=expo&logoColor=white)
![Flutter](https://img.shields.io/badge/Flutter-3.50.1-0284c7?style=flat-square&logo=flutter&logoColor=white)

An apples-to-apples **Release build** benchmark comparing binary size, launch speed, CPU cost, and memory footprint across <img src="assets/icons/android.svg" width="15" height="15" alt="Android" /> **Android** and <img src="assets/icons/ios.svg" width="15" height="15" alt="iOS" /> **iOS** for a realistic lightweight utility / E2EE push-notification client.

Every chart, table, and legend follows the **same canonical stack order**:
<img src="assets/icons/kotlin.svg" width="14" height="14" alt="Kotlin" /> <img src="assets/icons/swift.svg" width="14" height="14" alt="Swift" /> **KMP + SwiftUI** · <img src="assets/icons/kotlin.svg" width="14" height="14" alt="Kotlin" /> <img src="assets/icons/compose.svg" width="14" height="14" alt="Compose" /> **KMP + Compose MP** · <img src="assets/icons/react.svg" width="14" height="14" alt="React Native" /> **RN Bare** · <img src="assets/icons/react.svg" width="14" height="14" alt="React Native" /> <img src="assets/icons/expo.svg" width="14" height="14" alt="Expo" /> **RN Expo** · <img src="assets/icons/flutter.svg" width="14" height="14" alt="Flutter" /> **Flutter**

---

## At a Glance

![Mobile Stack Benchmark Scorecard](charts/overview-scorecard.svg)

- **Smallest binaries & lowest Android cost:** `KMP` produces a **1.26 MB** universal APK (**12.6×–17.1× smaller**), **53.6 MB** foreground PSS (**22.6 MB** background), and **75 ms** startup CPU on a physical Pixel 6. Paired with SwiftUI on iOS, `:cryptoCore` trims down to a **2.27 MB `.ipa`** and **14.7 MB** steady footprint.
- **TTID vs. Time-to-Ready on Android:** `am start -W` reports nearly identical TTID for KMP (**114 ms**) and React Native (**120 ms**) because RN's native Activity paints before Hermes finishes booting. Measuring `PUSH_BENCH_OK` readiness shows **KMP + Compose** at **107 ms**, **RN Expo** at **173 ms**, **Flutter** at **208 ms**, and **RN Bare** at **282 ms**.
- **GPU & Impeller memory cost on real silicon:** On the Pixel 6 (`Mali-G78`), Flutter's Impeller allocates **72.0 MB** in `Graphics` buffers alone (**133.5 MB** FG PSS). On 120Hz iOS, Impeller pushes `physical_footprint` to **116.1 MB** steady / **168.3 MB** peak while `KMP + Compose MP` (Skiko) peaks at **87.7 MB** at launch and settles at **34.6–39.0 MB**.

### <img src="assets/icons/android.svg" width="16" height="16" alt="Android" /> Android At a Glance (Physical Pixel 6 · Android 17 / API 37 · Mali-G78)

| Stack | `arm64` APK | Universal APK | Foreground RAM (PSS) | Cold TTID / Ready | Warm Start | Startup CPU |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| <img src="assets/icons/kotlin.svg" width="15" height="15" alt="Kotlin" /> <img src="assets/icons/compose.svg" width="15" height="15" alt="Compose" /> **KMP + Compose MP** | **1.26 MB** | **1.26 MB** | **53.6 MB** | **114 ms / 107 ms** | **44 ms** | **75 ms** |
| <img src="assets/icons/react.svg" width="15" height="15" alt="React Native" /> **RN Bare** | 16.21 MB | 52.70 MB | 84.8 MB | 120 ms / 282 ms | **44 ms** | 380 ms |
| <img src="assets/icons/react.svg" width="15" height="15" alt="React Native" /> <img src="assets/icons/expo.svg" width="15" height="15" alt="Expo" /> **RN Expo** | 21.51 MB | 67.43 MB | 89.8 MB | 120 ms / 173 ms | 45 ms | 450 ms |
| <img src="assets/icons/flutter.svg" width="15" height="15" alt="Flutter" /> **Flutter** | 15.93 MB | 45.19 MB | 133.5 MB | 208 ms / 208 ms | 118 ms | 690 ms |

### <img src="assets/icons/ios.svg" width="16" height="16" alt="iOS" /> iOS At a Glance (Physical iPhone 17 Pro · iOS 27.2.1)

| Stack | `.ipa` Size | `.app` Size | Footprint (Steady / Peak) | Cold Launch | Startup CPU | ~24 MB NSE Fit |
| :--- | ---: | ---: | ---: | ---: | ---: | :---: |
| <img src="assets/icons/kotlin.svg" width="15" height="15" alt="Kotlin" /> <img src="assets/icons/swift.svg" width="15" height="15" alt="Swift" /> **KMP + SwiftUI** | **2.27 MB** | **9.20 MB** | 14.7 MB / **14.9 MB** | 414 ms | **99.5 ms** | ✅ Yes |
| <img src="assets/icons/kotlin.svg" width="15" height="15" alt="Kotlin" /> <img src="assets/icons/compose.svg" width="15" height="15" alt="Compose" /> **KMP + Compose MP** | 10.13 MB | 33.44 MB | 39.0 MB / 87.7 MB | 438 ms | 104.2 ms | ✅ Core only (`:cryptoCore`) |
| <img src="assets/icons/react.svg" width="15" height="15" alt="React Native" /> **RN Bare** | 6.17 MB | 21.99 MB | **14.5 MB** / 15.2 MB | **386 ms** | 101.4 ms | ❌ No JS NSE sharing |
| <img src="assets/icons/react.svg" width="15" height="15" alt="React Native" /> <img src="assets/icons/expo.svg" width="15" height="15" alt="Expo" /> **RN Expo** | 9.76 MB | 32.23 MB | 17.2 MB / 17.9 MB | 400 ms | 134.1 ms | ❌ No JS NSE sharing |
| <img src="assets/icons/flutter.svg" width="15" height="15" alt="Flutter" /> **Flutter** | 6.52 MB | 15.34 MB | 116.1 MB / 168.3 MB | 436 ms | 146.9 ms | ❌ Exceeds cap |

---

## Methodology & Caveats

- **Physical hardware & release parity:** Tested on a physical **Pixel 6** (`oriole`, Android 17 / API 37, 8 GB RAM, `Mali-G78`) and **iPhone 17 Pro** (iOS 27.2.1). Every app builds in full Release mode (`R8 + shrinkResources` on Android; `-O` AOT / Hermes on iOS).
- **Interleaved Android runs & clean idle sampling:** After an unmeasured warmup and `cmd package compile -m speed-profile -f`, Android runs are interleaved round-robin across all 4 stacks (10 cold starts, 5 warm starts, and 2 CPU/RAM passes) to prevent thermal bias. `dumpsys meminfo` runs *outside* the 10 s idle CPU windows so Binder heap scans don't inflate idle CPU.
- **TTID vs. Time-to-Ready (`PUSH_BENCH_OK`):** Cold `TTID` uses `am start -W TotalTime` (Android) and `xctrace App Launch` Initial Frame Rendering (iOS). Android `Ready` measures `logcat -v epoch` from `ActivityTaskManager: START u0` to `PUSH_BENCH_OK` (excluding ~7 ms of pre-`START` intent dispatch included in `TotalTime`). RN Bare's ~110 ms `Ready` gap vs. Expo comes from `react-native-keychain` hardware Keystore round-trips + `@notifee/react-native` Room DB setup vs. `expo-secure-store` + `expo-notifications`.
- **Scope:** Intentionally evaluates **cross-platform code-sharing stacks** on a lean 4-subsystem utility app without custom hand-authored Baseline Profiles. Standalone single-platform apps (pure Swift without KMP, or Android-only Kotlin) are omitted, with **KMP + SwiftUI / Compose** representing the shared-logic + native-UI baseline.

---

## The Benchmark App (Real Workload, Not "Hello World")

Every app executes all 4 subsystems on startup and logs `PUSH_BENCH_OK` so dead-code elimination cannot strip dependencies away:

| Subsystem | Exercised on Startup | What Gets Linked Into the Release Binary |
| :--- | :--- | :--- |
| **AES-256-GCM E2EE** | Random 256-bit key + IV; encrypt & decrypt `{"title":"Alert","body":"Server disk 92%","topic":"ops"}` | `cryptography-kotlin` / `cryptography_flutter` / `@noble/ciphers` + CSPRNG |
| **HTTP + WebSocket** | Instantiate and retain HTTP & WebSocket client instances in memory | Ktor (`OkHttp` / `Darwin`) / `http` + `web_socket_channel` / RN networking |
| **Secure Key Storage** | Write + read-back `bench_topic_key` in platform storage | `multiplatform-settings` / `flutter_secure_storage` / `react-native-keychain` / `expo-secure-store` |
| **Local Notifications** | Initialize notification channel / `UNUserNotificationCenter` delegate | AndroidX `NotificationManagerCompat` / `flutter_local_notifications` / `@notifee` / `expo-notifications` |

---

## 1. Release Binary Size

![Release Binary Size Comparison](charts/binary-size.svg)

### <img src="assets/icons/android.svg" width="16" height="16" alt="Android" /> Android Release APK (`R8` + `shrinkResources`)

| Metric | <img src="assets/icons/kotlin.svg" width="14" height="14" alt="Kotlin" /> <img src="assets/icons/compose.svg" width="14" height="14" alt="Compose" /> KMP + Compose MP | <img src="assets/icons/react.svg" width="14" height="14" alt="React Native" /> RN Bare | <img src="assets/icons/react.svg" width="14" height="14" alt="React Native" /> <img src="assets/icons/expo.svg" width="14" height="14" alt="Expo" /> RN Expo | <img src="assets/icons/flutter.svg" width="14" height="14" alt="Flutter" /> Flutter |
| :--- | ---: | ---: | ---: | ---: |
| **Universal APK** | **1.26 MB** | 52.70 MB | 67.43 MB | 45.19 MB |
| **`arm64-v8a` Split APK** | **1.26 MB** *(all ABIs)* | 16.21 MB | 21.51 MB | 15.93 MB |
| `lib/arm64-v8a` | **10.0 KB** | 12.95 MB | 16.30 MB | 15.21 MB |
| `classes*.dex` *(compressed)* | 1.01 MB | 1.36 MB | 2.35 MB | **460.6 KB** |
| `assets/` *(compressed)* | **48.7 KB** | 1.13 MB *(Hermes)* | 1.36 MB *(Hermes)* | 124.9 KB |
| `res/` + `resources.arsc` | 71.6 KB | 548.4 KB | 1.12 MB | **50.2 KB** |

### <img src="assets/icons/ios.svg" width="16" height="16" alt="iOS" /> iOS Release `arm64` Bundle (`.ipa` Compressed & `.app` Uncompressed)

| Metric | <img src="assets/icons/kotlin.svg" width="14" height="14" alt="Kotlin" /> <img src="assets/icons/swift.svg" width="14" height="14" alt="Swift" /> KMP + SwiftUI | <img src="assets/icons/kotlin.svg" width="14" height="14" alt="Kotlin" /> <img src="assets/icons/compose.svg" width="14" height="14" alt="Compose" /> KMP + Compose MP | <img src="assets/icons/react.svg" width="14" height="14" alt="React Native" /> RN Bare | <img src="assets/icons/react.svg" width="14" height="14" alt="React Native" /> <img src="assets/icons/expo.svg" width="14" height="14" alt="Expo" /> RN Expo | <img src="assets/icons/flutter.svg" width="14" height="14" alt="Flutter" /> Flutter |
| :--- | ---: | ---: | ---: | ---: | ---: |
| **Compressed `.ipa`** | **2.27 MB** | 10.13 MB | 6.17 MB | 9.76 MB | 6.52 MB |
| **Uncompressed `.app`** | **9.20 MB** | 33.44 MB | 21.99 MB | 32.23 MB | 15.34 MB |
| Main Mach-O Binary | 9.18 MB | 33.43 MB | 654.8 KB | 2.15 MB | **405.6 KB** |
| `Frameworks/` | — *(static)* | — *(static)* | 19.84 MB | 27.03 MB | 14.82 MB |
| JS / Hermes Bundle | — | — | 1.43 MB | 1.67 MB | — |

> [!IMPORTANT]
> **iOS Notification Service Extension (NSE) compatibility:** Decrypting E2EE push payloads before display on iOS runs inside an NSE. Apple does not publish an official memory limit; an Apple engineer quotes **24 MB** ([Apple Developer Forums](https://developer.apple.com/forums/thread/807554)) as the baseline cap (newer devices/iOS versions can grant much more headroom — e.g. ~162 MB via `os_proc_available_memory()` on an iPhone 17 Pro running iOS 27 — while older devices/iOS versions can still hit ~24 MB). Standalone static `CryptoCore.framework` measures `18.04 MB` pre-link and dead-strips to **9.18 MB** inside SwiftUI (**14.7 MB** steady / **14.9 MB** peak RAM) — letting even a Compose MP app link `:cryptoCore` safely inside its NSE.

---

## 2. Runtime Memory Usage

![Runtime Memory Usage](charts/memory-usage.svg)

### <img src="assets/icons/android.svg" width="16" height="16" alt="Android" /> Android (`dumpsys meminfo`, Pixel 6 Foreground 2-pass median & Background 5s after `HOME`)

| Metric | <img src="assets/icons/kotlin.svg" width="14" height="14" alt="Kotlin" /> <img src="assets/icons/compose.svg" width="14" height="14" alt="Compose" /> KMP + Compose MP | <img src="assets/icons/react.svg" width="14" height="14" alt="React Native" /> RN Bare | <img src="assets/icons/react.svg" width="14" height="14" alt="React Native" /> <img src="assets/icons/expo.svg" width="14" height="14" alt="Expo" /> RN Expo | <img src="assets/icons/flutter.svg" width="14" height="14" alt="Flutter" /> Flutter |
| :--- | ---: | ---: | ---: | ---: |
| **Foreground `TOTAL PSS`** | **53.6 MB** | 84.8 MB | 89.8 MB | 133.5 MB |
| **Foreground `Private Dirty`** | **44.5 MB** | 64.8 MB | 67.0 MB | 107.3 MB |
| **Foreground `TOTAL RSS`** | **180.7 MB** | 217.1 MB | 222.6 MB | 270.4 MB |
| `Graphics` PSS | **34.0 MB** | 44.2 MB | 44.2 MB | 72.0 MB |
| Native Heap PSS | **5.9 MB** | 10.3 MB | 10.1 MB | 25.3 MB |
| Java Heap PSS | 2.8 MB | 5.5 MB | 6.7 MB | **1.7 MB** |
| Code PSS | **6.3 MB** | 17.1 MB | 20.0 MB | 17.1 MB |
| **Background `TOTAL PSS`** | **22.6 MB** | 41.6 MB | 45.5 MB | 66.0 MB |

### <img src="assets/icons/ios.svg" width="16" height="16" alt="iOS" /> iOS (`xctrace Activity Monitor`, 12s live capture on iPhone 17 Pro)

| Metric | <img src="assets/icons/kotlin.svg" width="14" height="14" alt="Kotlin" /> <img src="assets/icons/swift.svg" width="14" height="14" alt="Swift" /> KMP + SwiftUI | <img src="assets/icons/kotlin.svg" width="14" height="14" alt="Kotlin" /> <img src="assets/icons/compose.svg" width="14" height="14" alt="Compose" /> KMP + Compose MP | <img src="assets/icons/react.svg" width="14" height="14" alt="React Native" /> RN Bare | <img src="assets/icons/react.svg" width="14" height="14" alt="React Native" /> <img src="assets/icons/expo.svg" width="14" height="14" alt="Expo" /> RN Expo | <img src="assets/icons/flutter.svg" width="14" height="14" alt="Flutter" /> Flutter |
| :--- | ---: | ---: | ---: | ---: | ---: |
| **Physical Footprint *(Steady 5–13s)*** | 14.7 MB | 39.0 MB | **14.5 MB** | 17.2 MB | 116.1 MB |
| **Physical Footprint *(Launch Peak)*** | **14.9 MB** | 87.7 MB | 15.2 MB | 17.9 MB | 168.3 MB |
| **Real Mem *(Resident)*** | **42.6 MB** | 57.9 MB | 44.5 MB | 53.0 MB | 61.0 MB |
| **Real Private Mem** | **8.9 MB** | 11.0 MB | 10.9 MB | 13.4 MB | 21.9 MB |

> [!NOTE]
> **Why Flutter hits 116 MB steady / 168 MB peak on iOS:** Flutter `3.50` runs **Impeller** exclusively on iOS (Skia GPU rendering has been removed). While Flutter's CPU private RAM is `21.9 MB`, Impeller's Metal swapchains and offscreen render targets on a 3× Retina 120Hz ProMotion display count toward `physical_footprint` (~90–145 MB extra) — the metric iOS Jetsam uses when reclaiming background memory. Native-backed stacks (`KMP + SwiftUI`, `RN Bare`, `RN Expo`) hand compositor buffers off to UIKit/CoreAnimation.

---

## 3. Startup Speed

![App Launch Speed](charts/startup-speed.svg)

### <img src="assets/icons/android.svg" width="16" height="16" alt="Android" /> Android (`am start -W` TTID & `PUSH_BENCH_OK` Time-to-Ready, post-warmup + `ART speed-profile`)

| Metric | <img src="assets/icons/kotlin.svg" width="14" height="14" alt="Kotlin" /> <img src="assets/icons/compose.svg" width="14" height="14" alt="Compose" /> KMP + Compose MP | <img src="assets/icons/react.svg" width="14" height="14" alt="React Native" /> RN Bare | <img src="assets/icons/react.svg" width="14" height="14" alt="React Native" /> <img src="assets/icons/expo.svg" width="14" height="14" alt="Expo" /> RN Expo | <img src="assets/icons/flutter.svg" width="14" height="14" alt="Flutter" /> Flutter |
| :--- | ---: | ---: | ---: | ---: |
| **Cold TTID *(10-run median)*** | **114 ms** | 120 ms | 120 ms | 208 ms |
| **Cold Ready *(10-run median, `PUSH_BENCH_OK`)*** | **107 ms** | 282 ms | 173 ms | 208 ms |
| **Warm Start *(5-run median)*** | **44 ms** | **44 ms** | 45 ms | 118 ms |

### <img src="assets/icons/ios.svg" width="16" height="16" alt="iOS" /> iOS (`xctrace App Launch`, 3-run medians on iPhone 17 Pro)

| Metric | <img src="assets/icons/kotlin.svg" width="14" height="14" alt="Kotlin" /> <img src="assets/icons/swift.svg" width="14" height="14" alt="Swift" /> KMP + SwiftUI | <img src="assets/icons/kotlin.svg" width="14" height="14" alt="Kotlin" /> <img src="assets/icons/compose.svg" width="14" height="14" alt="Compose" /> KMP + Compose MP | <img src="assets/icons/react.svg" width="14" height="14" alt="React Native" /> RN Bare | <img src="assets/icons/react.svg" width="14" height="14" alt="React Native" /> <img src="assets/icons/expo.svg" width="14" height="14" alt="Expo" /> RN Expo | <img src="assets/icons/flutter.svg" width="14" height="14" alt="Flutter" /> Flutter |
| :--- | ---: | ---: | ---: | ---: | ---: |
| **Cold Launch *(Trace → First Frame)*** | 414 ms | 438 ms | **386 ms** | 400 ms | 436 ms |
| **UIKit Lifecycle → First Frame** | 94 ms | 114 ms | **70 ms** | 77 ms | 112 ms |

---

## 4. Cold-Start CPU & iOS Memory Trajectory

![Cold-Start CPU Cost and iOS Memory Timeline](charts/cpu-and-ios-timeline.svg)

### <img src="assets/icons/android.svg" width="16" height="16" alt="Android" /> Android (`/proc/<pid>/stat`, Pixel 6)

| Metric | <img src="assets/icons/kotlin.svg" width="14" height="14" alt="Kotlin" /> <img src="assets/icons/compose.svg" width="14" height="14" alt="Compose" /> KMP + Compose MP | <img src="assets/icons/react.svg" width="14" height="14" alt="React Native" /> RN Bare | <img src="assets/icons/react.svg" width="14" height="14" alt="React Native" /> <img src="assets/icons/expo.svg" width="14" height="14" alt="Expo" /> RN Expo | <img src="assets/icons/flutter.svg" width="14" height="14" alt="Flutter" /> Flutter |
| :--- | ---: | ---: | ---: | ---: |
| **Startup CPU *(first 3s)*** | **75 ms** | 380 ms | 450 ms | 690 ms |
| **Foreground Idle CPU *(10s)*** | **0.15%** | 6.10% | 7.45% | 0.20% |
| **Background Idle CPU *(10s)*** | **0.00%** | **0.00%** | 0.10% | **0.00%** |

### <img src="assets/icons/ios.svg" width="16" height="16" alt="iOS" /> iOS (`xctrace Activity Monitor`, 12s live trace on iPhone 17 Pro)

| Metric | <img src="assets/icons/kotlin.svg" width="14" height="14" alt="Kotlin" /> <img src="assets/icons/swift.svg" width="14" height="14" alt="Swift" /> KMP + SwiftUI | <img src="assets/icons/kotlin.svg" width="14" height="14" alt="Kotlin" /> <img src="assets/icons/compose.svg" width="14" height="14" alt="Compose" /> KMP + Compose MP | <img src="assets/icons/react.svg" width="14" height="14" alt="React Native" /> RN Bare | <img src="assets/icons/react.svg" width="14" height="14" alt="React Native" /> <img src="assets/icons/expo.svg" width="14" height="14" alt="Expo" /> RN Expo | <img src="assets/icons/flutter.svg" width="14" height="14" alt="Flutter" /> Flutter |
| :--- | ---: | ---: | ---: | ---: | ---: |
| **Startup CPU *(first ~3.3s)*** | **99.5 ms** | 104.2 ms | 101.4 ms | 134.1 ms | 146.9 ms |
| **Foreground Idle CPU *(~7.7s)*** | 0.02% | 0.07% | **0.01%** | **0.01%** | **0.01%** |
| **Total 12s CPU Time** | **101.1 ms** | 110.4 ms | 102.6 ms | 135.2 ms | 147.8 ms |

---

## Which Stack Should You Pick?

| App Profile / Requirement | Best Match | Why |
| :--- | :--- | :--- |
| **Lean E2EE / push utility + iOS Notification Service Extension** | <img src="assets/icons/kotlin.svg" width="14" height="14" alt="Kotlin" /> <img src="assets/icons/swift.svg" width="14" height="14" alt="Swift" /> **KMP + SwiftUI** *(with Compose on Android)* | **1.26 MB / 53.6 MB** Android + **2.27 MB / 14.7 MB** iOS, sharing the exact same Kotlin `:cryptoCore` module inside the iOS NSE. |
| **100% shared UI with native Android efficiency** | <img src="assets/icons/kotlin.svg" width="14" height="14" alt="Kotlin" /> <img src="assets/icons/compose.svg" width="14" height="14" alt="Compose" /> **KMP + Compose MP** | Fastest Android cold readiness (**107 ms**), lowest Android RAM & CPU (**53.6 MB / 75 ms**), reasonable **39.0 MB** steady iOS footprint, and `:cryptoCore` still shares into an NSE. |
| **Lowest iOS memory + fast launch without writing SwiftUI** | <img src="assets/icons/react.svg" width="14" height="14" alt="React Native" /> **RN Bare** *(or* <img src="assets/icons/react.svg" width="14" height="14" alt="React Native" /> <img src="assets/icons/expo.svg" width="14" height="14" alt="Expo" /> **Expo***)* | Native UIKit views under Fabric keep iOS footprint at **14.5 MB** (`RN Bare`) and iOS launch at **386 ms**. On Android, Time-to-Ready lags TTID (`173 ms` Expo / `282 ms` Bare) and Fabric/Choreographer ticks ~`6–7.5%` foreground idle CPU on Pixel 6 (`0.0–0.1%` in background). Requires Swift/Obj-C for an iOS NSE and manual `RoomDatabase` ProGuard keep rules under R8 on Android (`@notifee/react-native`). |
| **Heavy custom 2D canvas / animation-driven UIs** | <img src="assets/icons/flutter.svg" width="14" height="14" alt="Flutter" /> **Flutter** | Deterministic cross-platform pixel rendering, but **9.2×** Android startup CPU (`690 ms`), **72 MB** Mali-G78 `Graphics` buffers (**133.5 MB** FG PSS), and **116 MB** steady / **168 MB** peak iOS GPU surface footprint make it a poor fit for lean background/utility apps. |

---

## Test Environment, Versions & Reproduction

**Benchmark Dates:** December 18, 2026 (`2026-12-18` Android on Pixel 6) · December 5, 2026 (`2026-12-05` iOS on iPhone 17 Pro)

| Platform | Device Configuration | Profiling Tools |
| :--- | :--- | :--- |
| <img src="assets/icons/android.svg" width="15" height="15" alt="Android" /> **Android** | Physical Pixel 6 (`oriole`, Android 17 / `API 37` `arm64-v8a`, **8 GB RAM**, `Mali-G78`) | Interleaved 10 cold / 5 warm runs after `ART speed-profile` compile; `am start -W` TTID, `logcat -v epoch` `PUSH_BENCH_OK` Time-to-Ready, `/proc/<pid>/stat`, `adb shell dumpsys meminfo` |
| <img src="assets/icons/ios.svg" width="15" height="15" alt="iOS" /> **iOS** | Physical iPhone 17 Pro (`arm64`, **iOS `27.2.1`**) | `xcrun devicectl`, `xcrun xctrace` (`App Launch` 3 runs, `Activity Monitor` 12s live) |

<details>
<summary><strong>Frameworks & Dependencies</strong></summary>

| Stack | Runtime / Compiler | Key Libraries |
| :--- | :--- | :--- |
| <img src="assets/icons/kotlin.svg" width="15" height="15" alt="Kotlin" /> <img src="assets/icons/swift.svg" width="15" height="15" alt="Swift" /> **KMP + SwiftUI** (`apps/kmp/iosSwiftUiApp`) | Kotlin/Native `2.4.21`, SwiftUI (`Release` `-O`) | Statically links `:cryptoCore` only (`CryptoCore.framework`, no Compose/Skiko) |
| <img src="assets/icons/kotlin.svg" width="15" height="15" alt="Kotlin" /> <img src="assets/icons/compose.svg" width="15" height="15" alt="Compose" /> **KMP + Compose MP** (`apps/kmp`) | Kotlin `2.4.21`, Compose Multiplatform `1.13.0` | Ktor `3.6.2` (`OkHttp` / `Darwin`), `cryptography-kotlin` `0.6.0`, `kotlinx-serialization-json` `1.13.0`, `kotlinx-coroutines` `1.11.0`, `multiplatform-settings-no-arg` `1.3.0`, `androidx.activity:activity-compose` `1.13.0`, `androidx.core:core-ktx` `1.16.0` (resolved `1.19.0`) |
| <img src="assets/icons/react.svg" width="15" height="15" alt="React Native" /> **RN Bare** (`apps/rn-bare`) | React Native `0.88.1`, React `19.3.0`, Hermes `260318099.0.5`, New Architecture (Fabric) | `@noble/ciphers` `2.4.0`, `react-native-get-random-values` `2.1.0`, `react-native-keychain` `11.0.0`, `@notifee/react-native` `9.1.8` |
| <img src="assets/icons/react.svg" width="15" height="15" alt="React Native" /> <img src="assets/icons/expo.svg" width="15" height="15" alt="Expo" /> **RN Expo** (`apps/rn-expo`) | Expo SDK `58` (`58.1.1`), React Native `0.88.1`, React `19.3.0`, Hermes `260318099.0.5`, New Architecture (Fabric) | `@noble/ciphers` `2.4.0`, `expo-crypto` `58.0.9`, `expo-secure-store` `58.0.3`, `expo-notifications` `58.1.11` |
| <img src="assets/icons/flutter.svg" width="15" height="15" alt="Flutter" /> **Flutter** (`apps/flutter`) | Flutter `3.50.1` (`stable`, rev `ae9b586f34`), Dart `3.14.0`, **Impeller** | `material_ui` `1.12.0`, `cryptography` `2.9.0`, `cryptography_flutter` `2.3.4`, `http` `1.6.0`, `web_socket_channel` `3.0.3`, `flutter_secure_storage` `11.2.0`, `flutter_local_notifications` `23.0.4`, `desugar_jdk_libs` `2.1.5` |

</details>

<details>
<summary><strong>Build Toolchains</strong></summary>

| Tool | Exact Version |
| :--- | :--- |
| **Xcode / iOS SDK** | Xcode `27.2` (`27B52`) / iOS SDK `27.2` |
| **XcodeGen / CocoaPods** | XcodeGen `2.49.0` / CocoaPods `1.17.0` |
| **Android SDK / Build-Tools** | API `37` (`android-37.0` / `37.1`) / Build-Tools `37.0.0` |
| **Android NDK** | `28.2.13676358` (React Native), `30.0.16248370` (Flutter) |
| **JDK** | OpenJDK `25.0.4.1` |
| **Gradle** | `9.9.3` (KMP), `9.5.0` (Flutter), `9.4.1` (RN Bare & Expo) |
| **Android Gradle Plugin (AGP)** | `9.3.1` |
| **Node.js / npm** | Node.js `26.14.0` / npm `11.21.3` |

</details>

<details>
<summary><strong>Repository Structure & Reproducing Locally</strong></summary>

```text
mobile-stack-benchmark/
├── apps/
│   ├── kmp/                 # Kotlin Multiplatform (:cryptoCore + Compose MP + XcodeGen hosts)
│   ├── rn-bare/             # React Native 0.88.1 CLI (Hermes + New Architecture)
│   ├── rn-expo/             # Expo SDK 58 managed project (prebuild via `npx expo prebuild`)
│   └── flutter/             # Flutter 3.50.1 Android & iOS project (Impeller)
├── assets/icons/            # Individual vector platform & tech icons (android, ios, kotlin, swift, compose, react, expo, flutter)
├── charts/                  # Dark-studio telemetry SVG charts generated from results JSON
├── results/                 # Canonical benchmark dataset (benchmark_results.json)
└── scripts/                 # Reproducible size, Android/iOS benchmark, and chart scripts
```

#### Android Release APKs

```bash
# 1. KMP + Compose MP
(cd apps/kmp && gradle :androidApp:assembleRelease)

# 2. RN Bare
(cd apps/rn-bare && npm install && cd android && ./gradlew assembleRelease -PreactNativeArchitectures=arm64-v8a)

# 3. RN Expo (generate native folders with Expo CNG, then build)
(cd apps/rn-expo && npm install && npx expo prebuild --platform android && cd android && ./gradlew assembleRelease -PreactNativeArchitectures=arm64-v8a)

# 4. Flutter
(cd apps/flutter && flutter pub get && flutter build apk --release --split-per-abi)

# Benchmark connected device
python3 scripts/bench_android.py --serial <ANDROID_SERIAL> --install --cold-runs 10 --warm-runs 5
```

#### iOS Release `arm64` Builds

```bash
# 1. KMP frameworks & Xcode projects
(cd apps/kmp && gradle :cryptoCore:linkReleaseFrameworkIosArm64 :shared:linkReleaseFrameworkIosArm64)
(cd apps/kmp/iosSwiftUiApp && xcodegen generate && xcodebuild -project PushBenchKmpSwiftUI.xcodeproj -scheme PushBenchKmpSwiftUI -configuration Release -sdk iphoneos -arch arm64 DEVELOPMENT_TEAM=<YOUR_TEAM_ID> -allowProvisioningUpdates build)
(cd apps/kmp/iosComposeApp && xcodegen generate && xcodebuild -project PushBenchKmpCompose.xcodeproj -scheme PushBenchKmpCompose -configuration Release -sdk iphoneos -arch arm64 DEVELOPMENT_TEAM=<YOUR_TEAM_ID> -allowProvisioningUpdates build)

# 2. RN Bare
(cd apps/rn-bare && npm install && cd ios && pod install && xcodebuild -workspace RnBareDemo.xcworkspace -scheme RnBareDemo -configuration Release -sdk iphoneos -arch arm64 DEVELOPMENT_TEAM=<YOUR_TEAM_ID> -allowProvisioningUpdates build)

# 3. RN Expo
(cd apps/rn-expo && npm install && npx expo prebuild --platform ios && cd ios && pod install && xcodebuild -workspace PushBenchExpo.xcworkspace -scheme PushBenchExpo -configuration Release -sdk iphoneos -arch arm64 DEVELOPMENT_TEAM=<YOUR_TEAM_ID> -allowProvisioningUpdates build)

# 4. Flutter
(cd apps/flutter && flutter build ios --release --no-codesign && cd ios && xcodebuild -workspace Runner.xcworkspace -scheme Runner -configuration Release -sdk iphoneos -arch arm64 DEVELOPMENT_TEAM=<YOUR_TEAM_ID> -allowProvisioningUpdates build)

# Measure sizes, profile on device, and regenerate charts & icons
python3 scripts/measure_sizes.py
python3 scripts/bench_ios.py --device <IOS_DEVICE_UDID>
python3 scripts/generate_charts.py
```

</details>
