package com.pushbench.kmp

import androidx.compose.ui.window.ComposeUIViewController
import io.ktor.client.HttpClient
import io.ktor.client.engine.darwin.Darwin
import kotlinx.cinterop.ExperimentalForeignApi
import platform.UIKit.UIViewController
import platform.UserNotifications.UNUserNotificationCenter
import platform.posix.fflush

actual fun createHttpClient(): HttpClient = HttpClient(Darwin)

actual fun initNotifications(): String {
    val center = UNUserNotificationCenter.currentNotificationCenter()
    return "Notifications initialized (iOS: $center)"
}

@OptIn(ExperimentalForeignApi::class)
actual fun logInfo(msg: String) {
    println("PushBench: $msg")
    fflush(null)
}

fun MainViewController(): UIViewController = ComposeUIViewController { App() }
