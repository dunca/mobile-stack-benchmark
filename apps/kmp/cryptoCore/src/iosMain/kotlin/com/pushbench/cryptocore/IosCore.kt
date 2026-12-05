package com.pushbench.cryptocore

import io.ktor.client.HttpClient
import io.ktor.client.engine.darwin.Darwin
import kotlinx.cinterop.ExperimentalForeignApi
import platform.UserNotifications.UNUserNotificationCenter
import platform.posix.fflush

actual fun createCoreHttpClient(): HttpClient = HttpClient(Darwin)

actual fun initCoreNotifications(): String {
    val center = UNUserNotificationCenter.currentNotificationCenter()
    return "Notifications initialized (iOS: $center)"
}

@OptIn(ExperimentalForeignApi::class)
actual fun logCoreInfo(msg: String) {
    println("PushBench: $msg")
    fflush(null)
}
