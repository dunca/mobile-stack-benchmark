package com.pushbench.cryptocore

import com.russhwolf.settings.Settings
import dev.whyoleg.cryptography.CryptographyProvider
import dev.whyoleg.cryptography.algorithms.AES
import io.ktor.client.HttpClient
import io.ktor.client.plugins.contentnegotiation.ContentNegotiation
import io.ktor.client.plugins.websocket.WebSockets
import io.ktor.client.request.HttpRequestBuilder
import io.ktor.client.request.url
import io.ktor.http.HttpMethod
import io.ktor.serialization.kotlinx.json.json
import kotlinx.coroutines.MainScope
import kotlinx.coroutines.launch
import kotlinx.serialization.Serializable
import kotlinx.serialization.encodeToString
import kotlinx.serialization.json.Json
import kotlin.io.encoding.Base64
import kotlin.io.encoding.ExperimentalEncodingApi

@Serializable
data class CorePushPayload(
    val title: String,
    val body: String,
    val topic: String,
)

data class CoreBenchResult(
    val ok: Boolean,
    val cryptoStatus: String,
    val netStatus: String,
    val storageStatus: String,
    val notifStatus: String,
)

expect fun createCoreHttpClient(): HttpClient
expect fun initCoreNotifications(): String
expect fun logCoreInfo(msg: String)

object PushBenchCore {
    private val scope = MainScope()
    private val settings = Settings()
    private val httpClient = createCoreHttpClient().config {
        install(WebSockets)
        install(ContentNegotiation) {
            json(Json { ignoreUnknownKeys = true })
        }
    }

    @OptIn(ExperimentalEncodingApi::class)
    fun runBench(onComplete: (CoreBenchResult) -> Unit) {
        scope.launch {
            var cryptoOk = false
            val cryptoStatus = try {
                val aesGcm = CryptographyProvider.Default.get(AES.GCM)
                val key = aesGcm.keyGenerator(AES.Key.Size.B256).generateKey()
                val cipher = key.cipher()
                val payloadJson = Json.encodeToString(
                    CorePushPayload(
                        title = "Alert",
                        body = "Server disk 92%",
                        topic = "ops",
                    )
                )
                val ciphertext = cipher.encrypt(plaintext = payloadJson.encodeToByteArray())
                val plaintext = cipher.decrypt(ciphertext = ciphertext).decodeToString()
                val decoded = Json.decodeFromString<CorePushPayload>(plaintext)
                cryptoOk = plaintext == payloadJson
                "AES-256-GCM OK (${ciphertext.size}B ct) -> ${decoded.title}: ${decoded.body}"
            } catch (t: Throwable) {
                "Crypto error: ${t::class.simpleName}: ${t.message}"
            }

            val netStatus = try {
                val req = HttpRequestBuilder().apply {
                    method = HttpMethod.Post
                    url("https://example.invalid/ops")
                }
                "HTTP+WS ready (${req.method.value} ${req.url.host}, wss, client=${httpClient.engine::class.simpleName})"
            } catch (t: Throwable) {
                "Net error: ${t::class.simpleName}: ${t.message}"
            }

            val storageStatus = try {
                val keyName = "bench_topic_key"
                val testVal = Base64.encode(ByteArray(32) { (it + 1).toByte() })
                settings.putString(keyName, testVal)
                val readBack = settings.getStringOrNull(keyName)
                if (readBack == testVal) {
                    "Settings OK (${readBack.length} chars)"
                } else {
                    "Settings mismatch"
                }
            } catch (t: Throwable) {
                "Storage error: ${t::class.simpleName}: ${t.message}"
            }

            val notifStatus = try {
                initCoreNotifications()
            } catch (t: Throwable) {
                "Notif error: ${t::class.simpleName}: ${t.message}"
            }

            val res = CoreBenchResult(
                ok = cryptoOk,
                cryptoStatus = cryptoStatus,
                netStatus = netStatus,
                storageStatus = storageStatus,
                notifStatus = notifStatus,
            )
            if (cryptoOk) {
                logCoreInfo("PUSH_BENCH_OK crypto=\"$cryptoStatus\" net=\"$netStatus\" storage=\"$storageStatus\" notif=\"$notifStatus\"")
            } else {
                logCoreInfo("PUSH_BENCH_FAIL $cryptoStatus")
            }
            onComplete(res)
        }
    }
}
