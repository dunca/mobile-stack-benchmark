# Mobile Stack Benchmark: KMP vs. React Native vs. Flutter

![Tested](https://img.shields.io/badge/Tested-2026--12--05-1d4ed8?style=flat-square)
![Android](https://img.shields.io/badge/Android-API%2037%20(arm64)-3ddc84?style=flat-square&logo=android&logoColor=white)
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

### <img src="assets/icons/android.svg" width="16" height="16" alt="Android" /> Android At a Glance

| Stack | `arm64` APK | Universal APK | Foreground RAM (PSS) | Cold / Warm Start | Startup CPU |
| :--- | ---: | ---: | ---: | ---: | ---: |
| <img src="assets/icons/kotlin.svg" width="15" height="15" alt="Kotlin" /> <img src="assets/icons/compose.svg" width="15" height="15" alt="Compose" /> **KMP + Compose MP** | **1.26 MB** | **1.26 MB** | **22.6 MB** | 262 ms / 128 ms | **100 ms** |
| <img src="assets/icons/react.svg" width="15" height="15" alt="React Native" /> **RN Bare** | 16.21 MB | 52.70 MB | 43.1 MB | 281 ms / 133 ms | 250 ms |
| <img src="assets/icons/react.svg" width="15" height="15" alt="React Native" /> <img src="assets/icons/expo.svg" width="15" height="15" alt="Expo" /> **RN Expo** | 21.51 MB | 67.43 MB | 48.6 MB | **232 ms** / **110 ms** | 270 ms |
| <img src="assets/icons/flutter.svg" width="15" height="15" alt="Flutter" /> **Flutter** | 15.93 MB | 45.19 MB | 64.8 MB | 400 ms / 376 ms | 840 ms |

### <img src="assets/icons/ios.svg" width="16" height="16" alt="iOS" /> iOS At a Glance

| Stack | `.ipa` Size | `.app` Size | Footprint (Steady / Peak) | Cold Launch | Startup CPU | 24 MB NSE Fit |
| :--- | ---: | ---: | ---: | ---: | ---: | :---: |
| <img src="assets/icons/kotlin.svg" width="15" height="15" alt="Kotlin" /> <img src="assets/icons/swift.svg" width="15" height="15" alt="Swift" /> **KMP + SwiftUI** | **2.27 MB** | **9.20 MB** | 14.7 MB / **14.9 MB** | 414 ms | **99.5 ms** | ✅ Yes |
| <img src="assets/icons/kotlin.svg" width="15" height="15" alt="Kotlin" /> <img src="assets/icons/compose.svg" width="15" height="15" alt="Compose" /> **KMP + Compose MP** | 10.13 MB | 33.44 MB | 39.0 MB / 87.7 MB | 438 ms | 104.2 ms | ✅ Core only (`:cryptoCore`) |
| <img src="assets/icons/react.svg" width="15" height="15" alt="React Native" /> **RN Bare** | 6.17 MB | 21.99 MB | **14.5 MB** / 15.2 MB | **386 ms** | 101.4 ms | ❌ No JS NSE sharing |
| <img src="assets/icons/react.svg" width="15" height="15" alt="React Native" /> <img src="assets/icons/expo.svg" width="15" height="15" alt="Expo" /> **RN Expo** | 9.76 MB | 32.23 MB | 17.2 MB / 17.9 MB | 400 ms | 134.1 ms | ❌ No JS NSE sharing |
| <img src="assets/icons/flutter.svg" width="15" height="15" alt="Flutter" /> **Flutter** | 6.52 MB | 15.34 MB | 116.1 MB / 168.3 MB | 436 ms | 146.9 ms | ❌ Exceeds cap |

- **Smallest binaries & Android footprint:** `KMP` produces a **1.26 MB** universal APK (**12.6×–17.1× smaller**) and **22.6 MB** Android RAM with **100 ms** startup CPU. Paired with SwiftUI on iOS, `:cryptoCore` trims down to a **2.27 MB `.ipa`** and **14.7 MB** footprint.
- **Fastest cold launch on both platforms:** Modern React Native (`Hermes` + `New Architecture`) leads launch latency on Android (**232 ms** Expo) and iOS (**386 ms** Bare), while keeping iOS footprint low (**14.5–17.2 MB**) because UIKit/Fabric views leave compositor buffers with the OS.
- **Impeller vs. Skiko memory cost on 120Hz iOS:** Flutter (`3.50.1`, Impeller only) consumes **116.1 MB** steady / **168.3 MB** peak `physical_footprint` on iPhone 17 Pro (**8.0×** RN Bare) due to Metal swapchains and render surfaces. `KMP + Compose MP` (Skiko) spikes to **87.7 MB** at launch and releases ~48 MB at `t ≈ 2.3s` to settle at **34.6–39.0 MB**.

---

## The Benchmark App (Real Workload, Not "Hello World")

Every app compiles under full Release optimizations (**R8 + resource shrinking** on Android; **AOT / Hermes / Xcode `-O` Release** on iOS) and **executes all 4 subsystems on startup**, logging `PUSH_BENCH_OK` so dead-code elimination cannot strip dependencies away:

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
> **iOS Notification Service Extension (NSE) compatibility:** Decrypting E2EE push payloads before display on iOS runs inside an NSE capped by Apple at **24 MB RAM**. Standalone static `CryptoCore.framework` measures `18.04 MB` pre-link and dead-strips to **9.18 MB** inside SwiftUI (**14.7 MB** steady / **14.9 MB** peak RAM) — letting even a Compose MP app link `:cryptoCore` safely inside its NSE.

---

## 2. Runtime Memory Usage

![Runtime Memory Usage](charts/memory-usage.svg)

### <img src="assets/icons/android.svg" width="16" height="16" alt="Android" /> Android (`dumpsys meminfo`, Foreground 3-run median & Background 5s after `HOME`)

| Metric | <img src="assets/icons/kotlin.svg" width="14" height="14" alt="Kotlin" /> <img src="assets/icons/compose.svg" width="14" height="14" alt="Compose" /> KMP + Compose MP | <img src="assets/icons/react.svg" width="14" height="14" alt="React Native" /> RN Bare | <img src="assets/icons/react.svg" width="14" height="14" alt="React Native" /> <img src="assets/icons/expo.svg" width="14" height="14" alt="Expo" /> RN Expo | <img src="assets/icons/flutter.svg" width="14" height="14" alt="Flutter" /> Flutter |
| :--- | ---: | ---: | ---: | ---: |
| **Foreground `TOTAL PSS`** | **22.6 MB** | 43.1 MB | 48.6 MB | 64.8 MB |
| **Foreground `Private Dirty`** | **12.5 MB** | 22.4 MB | 23.9 MB | 33.0 MB |
| **Foreground `TOTAL RSS`** | **144.5 MB** | 170.2 MB | 173.9 MB | 189.2 MB |
| Native Heap PSS | **7.8 MB** | 12.1 MB | 11.9 MB | 23.4 MB |
| Java Heap PSS | 2.7 MB | 5.4 MB | 6.8 MB | **1.7 MB** |
| Code PSS | **4.8 MB** | 14.4 MB | 18.7 MB | 22.4 MB |
| **Background `TOTAL PSS`** | **22.6 MB** | 41.2 MB | 46.3 MB | 63.3 MB |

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

### <img src="assets/icons/android.svg" width="16" height="16" alt="Android" /> Android (`am start -W`, post-warmup medians)

| Metric | <img src="assets/icons/kotlin.svg" width="14" height="14" alt="Kotlin" /> <img src="assets/icons/compose.svg" width="14" height="14" alt="Compose" /> KMP + Compose MP | <img src="assets/icons/react.svg" width="14" height="14" alt="React Native" /> RN Bare | <img src="assets/icons/react.svg" width="14" height="14" alt="React Native" /> <img src="assets/icons/expo.svg" width="14" height="14" alt="Expo" /> RN Expo | <img src="assets/icons/flutter.svg" width="14" height="14" alt="Flutter" /> Flutter |
| :--- | ---: | ---: | ---: | ---: |
| **Cold Start *(5-run median)*** | 262 ms | 281 ms | **232 ms** | 400 ms |
| **Warm Start *(3-run median)*** | 128 ms | 133 ms | **110 ms** | 376 ms |

### <img src="assets/icons/ios.svg" width="16" height="16" alt="iOS" /> iOS (`xctrace App Launch`, 3-run medians on iPhone 17 Pro)

| Metric | <img src="assets/icons/kotlin.svg" width="14" height="14" alt="Kotlin" /> <img src="assets/icons/swift.svg" width="14" height="14" alt="Swift" /> KMP + SwiftUI | <img src="assets/icons/kotlin.svg" width="14" height="14" alt="Kotlin" /> <img src="assets/icons/compose.svg" width="14" height="14" alt="Compose" /> KMP + Compose MP | <img src="assets/icons/react.svg" width="14" height="14" alt="React Native" /> RN Bare | <img src="assets/icons/react.svg" width="14" height="14" alt="React Native" /> <img src="assets/icons/expo.svg" width="14" height="14" alt="Expo" /> RN Expo | <img src="assets/icons/flutter.svg" width="14" height="14" alt="Flutter" /> Flutter |
| :--- | ---: | ---: | ---: | ---: | ---: |
| **Cold Launch *(Trace → First Frame)*** | 414 ms | 438 ms | **386 ms** | 400 ms | 436 ms |
| **UIKit Lifecycle → First Frame** | 94 ms | 114 ms | **70 ms** | 77 ms | 112 ms |

---

## 4. Cold-Start CPU & iOS Memory Trajectory

![Cold-Start CPU Cost and iOS Memory Timeline](charts/cpu-and-ios-timeline.svg)

### <img src="assets/icons/android.svg" width="16" height="16" alt="Android" /> Android (`/proc/<pid>/stat`)

| Metric | <img src="assets/icons/kotlin.svg" width="14" height="14" alt="Kotlin" /> <img src="assets/icons/compose.svg" width="14" height="14" alt="Compose" /> KMP + Compose MP | <img src="assets/icons/react.svg" width="14" height="14" alt="React Native" /> RN Bare | <img src="assets/icons/react.svg" width="14" height="14" alt="React Native" /> <img src="assets/icons/expo.svg" width="14" height="14" alt="Expo" /> RN Expo | <img src="assets/icons/flutter.svg" width="14" height="14" alt="Flutter" /> Flutter |
| :--- | ---: | ---: | ---: | ---: |
| **Startup CPU *(first 3s)*** | **100 ms** | 250 ms | 270 ms | 840 ms |
| **Foreground Idle CPU *(10s)*** | 0.15% | 1.20% | 1.85% | **0.10%** |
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
| **Lean E2EE / push utility + iOS Notification Service Extension** | <img src="assets/icons/kotlin.svg" width="14" height="14" alt="Kotlin" /> <img src="assets/icons/swift.svg" width="14" height="14" alt="Swift" /> **KMP + SwiftUI** *(with Compose on Android)* | **1.26 MB / 22.6 MB** Android + **2.27 MB / 14.7 MB** iOS, sharing the exact same Kotlin `:cryptoCore` module inside the iOS NSE. |
| **100% shared UI with native Android efficiency** | <img src="assets/icons/kotlin.svg" width="14" height="14" alt="Kotlin" /> <img src="assets/icons/compose.svg" width="14" height="14" alt="Compose" /> **KMP + Compose MP** | Native Compose speed & footprint on Android (**1.26 MB / 22.6 MB / 100 ms CPU**), reasonable **39.0 MB** steady iOS footprint, and `:cryptoCore` still shares into an NSE. |
| **Lowest iOS memory + fastest launch without writing SwiftUI** | <img src="assets/icons/react.svg" width="14" height="14" alt="React Native" /> **RN Bare** *(or* <img src="assets/icons/react.svg" width="14" height="14" alt="React Native" /> <img src="assets/icons/expo.svg" width="14" height="14" alt="Expo" /> **Expo***)* | Native UIKit views under Fabric keep iOS footprint at **14.5 MB** (`RN Bare`) and launch at **232 ms** Android / **386 ms** iOS. Requires Swift/Obj-C for an iOS NSE and manual `RoomDatabase` ProGuard keep rules under R8 on Android (`@notifee/react-native`). |
| **Heavy custom 2D canvas / animation-driven UIs** | <img src="assets/icons/flutter.svg" width="14" height="14" alt="Flutter" /> **Flutter** | Deterministic cross-platform pixel rendering, but **8.4×** Android startup CPU (`840 ms`) and **116 MB** steady / **168 MB** peak iOS GPU surface footprint make it a poor fit for lean background/utility apps. |

---

## Test Environment & Exact Versions

**Benchmark Date:** December 5, 2026 (`2026-12-05`)

### Target Runtime Environments

| Platform | Device / Emulator Configuration | Profiling Tools |
| :--- | :--- | :--- |
| <img src="assets/icons/android.svg" width="15" height="15" alt="Android" /> **Android** | Android 37 (`API 37.0` `arm64-v8a` emulator, **4 GB RAM**, `swiftshader_indirect`) | `am start -W` (post-warmup), `/proc/<pid>/stat`, `adb shell dumpsys meminfo` |
| <img src="assets/icons/ios.svg" width="15" height="15" alt="iOS" /> **iOS** | Physical iPhone 17 Pro (`arm64`, **iOS `27.2.1`**) | `xcrun devicectl`, `xcrun xctrace` (`App Launch` 3 runs, `Activity Monitor` 12s live) |

### Frameworks & Dependencies

| Stack | Runtime / Compiler | Key Libraries |
| :--- | :--- | :--- |
| <img src="assets/icons/kotlin.svg" width="15" height="15" alt="Kotlin" /> <img src="assets/icons/swift.svg" width="15" height="15" alt="Swift" /> **KMP + SwiftUI** (`apps/kmp/iosSwiftUiApp`) | Kotlin/Native `2.4.21`, SwiftUI (`Release` `-O`) | Statically links `:cryptoCore` only (`CryptoCore.framework`, no Compose/Skiko) |
| <img src="assets/icons/kotlin.svg" width="15" height="15" alt="Kotlin" /> <img src="assets/icons/compose.svg" width="15" height="15" alt="Compose" /> **KMP + Compose MP** (`apps/kmp`) | Kotlin `2.4.21`, Compose Multiplatform `1.13.0` | Ktor `3.6.2` (`OkHttp` / `Darwin`), `cryptography-kotlin` `0.6.0`, `kotlinx-serialization-json` `1.13.0`, `kotlinx-coroutines` `1.11.0`, `multiplatform-settings-no-arg` `1.3.0`, `androidx.activity:activity-compose` `1.13.0`, `androidx.core:core-ktx` `1.16.0` (resolved `1.19.0`) |
| <img src="assets/icons/react.svg" width="15" height="15" alt="React Native" /> **RN Bare** (`apps/rn-bare`) | React Native `0.88.1`, React `19.3.0`, Hermes `260318099.0.5`, New Architecture (Fabric) | `@noble/ciphers` `2.4.0`, `react-native-get-random-values` `2.1.0`, `react-native-keychain` `11.0.0`, `@notifee/react-native` `9.1.8` |
| <img src="assets/icons/react.svg" width="15" height="15" alt="React Native" /> <img src="assets/icons/expo.svg" width="15" height="15" alt="Expo" /> **RN Expo** (`apps/rn-expo`) | Expo SDK `58` (`58.1.1`), React Native `0.88.1`, React `19.3.0`, Hermes `260318099.0.5`, New Architecture (Fabric) | `@noble/ciphers` `2.4.0`, `expo-crypto` `58.0.9`, `expo-secure-store` `58.0.3`, `expo-notifications` `58.1.11` |
| <img src="assets/icons/flutter.svg" width="15" height="15" alt="Flutter" /> **Flutter** (`apps/flutter`) | Flutter `3.50.1` (`stable`, rev `ae9b586f34`), Dart `3.14.0`, **Impeller** | `material_ui` `1.12.0`, `cryptography` `2.9.0`, `cryptography_flutter` `2.3.4`, `http` `1.6.0`, `web_socket_channel` `3.0.3`, `flutter_secure_storage` `11.2.0`, `flutter_local_notifications` `23.0.4`, `desugar_jdk_libs` `2.1.5` |

### Build Toolchains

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

---

## Repository Structure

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

---

## Reproducing Locally

### <img src="assets/icons/android.svg" width="15" height="15" alt="Android" /> Android Release APKs

```bash
# 1. KMP + Compose MP
(cd apps/kmp && gradle :androidApp:assembleRelease)

# 2. RN Bare
(cd apps/rn-bare && npm install && cd android && ./gradlew assembleRelease -PreactNativeArchitectures=arm64-v8a)

# 3. RN Expo (generate native folders with Expo CNG, then build)
(cd apps/rn-expo && npm install && npx expo prebuild --platform android && cd android && ./gradlew assembleRelease -PreactNativeArchitectures=arm64-v8a)

# 4. Flutter
(cd apps/flutter && flutter pub get && flutter build apk --release --split-per-abi)

# Benchmark connected device / emulator
python3 scripts/bench_android.py --serial emulator-5554
```

### <img src="assets/icons/ios.svg" width="15" height="15" alt="iOS" /> iOS Release `arm64` Builds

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
