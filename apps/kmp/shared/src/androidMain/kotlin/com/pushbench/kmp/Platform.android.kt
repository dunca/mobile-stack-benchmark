package com.pushbench.kmp

import android.app.NotificationChannel
import android.app.NotificationManager
import android.content.Context
import android.os.Build
import android.util.Log
import androidx.core.app.NotificationCompat
import io.ktor.client.HttpClient
import io.ktor.client.engine.okhttp.OkHttp

private var appContext: Context? = null

fun initAndroidContext(context: Context) {
    appContext = context.applicationContext
}

actual fun createHttpClient(): HttpClient = HttpClient(OkHttp)

actual fun initNotifications(): String {
    val ctx = appContext ?: return "Notifications: missing context"
    val channelId = "push_bench_channel"
    if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
        val manager = ctx.getSystemService(Context.NOTIFICATION_SERVICE) as NotificationManager
        val channel = NotificationChannel(
            channelId,
            "Push Bench",
            NotificationManager.IMPORTANCE_DEFAULT,
        )
        manager.createNotificationChannel(channel)
    }
    NotificationCompat.Builder(ctx, channelId)
        .setSmallIcon(android.R.drawable.ic_dialog_info)
        .setContentTitle("PushBench")
        .setContentText("Ready")
    return "Notifications initialized ($channelId)"
}

actual fun logInfo(msg: String) {
    Log.i("PushBench", msg)
}
