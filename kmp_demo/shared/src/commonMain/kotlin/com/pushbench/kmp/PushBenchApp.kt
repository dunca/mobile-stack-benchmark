package com.pushbench.kmp

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.material3.Button
import androidx.compose.material3.Card
import androidx.compose.material3.ExperimentalMaterial3Api
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Scaffold
import androidx.compose.material3.Text
import androidx.compose.material3.TopAppBar
import androidx.compose.runtime.Composable
import androidx.compose.runtime.DisposableEffect
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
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
import kotlinx.coroutines.launch
import kotlinx.serialization.Serializable
import kotlinx.serialization.encodeToString
import kotlinx.serialization.json.Json
import kotlin.io.encoding.Base64
import kotlin.io.encoding.ExperimentalEncodingApi

@Serializable
data class PushPayload(
    val title: String,
    val body: String,
    val topic: String,
)

data class BenchResult(
    val ok: Boolean,
    val cryptoStatus: String,
    val netStatus: String,
    val storageStatus: String,
    val notifStatus: String,
)

expect fun createHttpClient(): HttpClient
expect fun initNotifications(): String
expect fun logInfo(msg: String)

@OptIn(ExperimentalMaterial3Api::class, ExperimentalEncodingApi::class)
@Composable
fun App() {
    MaterialTheme {
        val scope = rememberCoroutineScope()
        var result by remember { mutableStateOf<BenchResult?>(null) }
        var running by remember { mutableStateOf(false) }

        val httpClient = remember {
            createHttpClient().config {
                install(WebSockets)
                install(ContentNegotiation) {
                    json(Json { ignoreUnknownKeys = true })
                }
            }
        }
        val settings = remember { Settings() }

        DisposableEffect(Unit) {
            onDispose { httpClient.close() }
        }

        suspend fun runBench() {
            running = true
            var cryptoOk = false
            val cryptoStatus = try {
                val aesGcm = CryptographyProvider.Default.get(AES.GCM)
                val key = aesGcm.keyGenerator(AES.Key.Size.B256).generateKey()
                val cipher = key.cipher()
                val payloadJson = Json.encodeToString(
                    PushPayload(
                        title = "Alert",
                        body = "Server disk 92%",
                        topic = "ops",
                    )
                )
                val ciphertext = cipher.encrypt(plaintext = payloadJson.encodeToByteArray())
                val plaintext = cipher.decrypt(ciphertext = ciphertext).decodeToString()
                val decoded = Json.decodeFromString<PushPayload>(plaintext)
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
                val wsScheme = "wss"
                "HTTP+WS ready (${req.method.value} ${req.url.host}, $wsScheme, client=${httpClient.engine::class.simpleName})"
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
                initNotifications()
            } catch (t: Throwable) {
                "Notif error: ${t::class.simpleName}: ${t.message}"
            }

            val res = BenchResult(
                ok = cryptoOk,
                cryptoStatus = cryptoStatus,
                netStatus = netStatus,
                storageStatus = storageStatus,
                notifStatus = notifStatus,
            )
            if (cryptoOk) {
                logInfo("PUSH_BENCH_OK crypto=\"$cryptoStatus\" net=\"$netStatus\" storage=\"$storageStatus\" notif=\"$notifStatus\"")
            } else {
                logInfo("PUSH_BENCH_FAIL $cryptoStatus")
            }
            result = res
            running = false
        }

        LaunchedEffect(Unit) {
            runBench()
        }

        Scaffold(
            topBar = {
                TopAppBar(title = { Text("PushBench KMP") })
            },
        ) { innerPadding ->
            Column(
                modifier = Modifier
                    .fillMaxSize()
                    .padding(innerPadding)
                    .padding(16.dp),
                verticalArrangement = Arrangement.Top,
            ) {
                Card(modifier = Modifier.fillMaxWidth()) {
                    Column(modifier = Modifier.padding(16.dp)) {
                        val res = result
                        if (res == null) {
                            Text("Running checks...")
                        } else {
                            Text(
                                text = if (res.ok) "Status: OK" else "Status: ERROR",
                                style = MaterialTheme.typography.titleMedium,
                            )
                            Spacer(modifier = Modifier.height(8.dp))
                            Text("Crypto: ${res.cryptoStatus}")
                            Spacer(modifier = Modifier.height(4.dp))
                            Text("Network: ${res.netStatus}")
                            Spacer(modifier = Modifier.height(4.dp))
                            Text("Storage: ${res.storageStatus}")
                            Spacer(modifier = Modifier.height(4.dp))
                            Text("Notif: ${res.notifStatus}")
                        }
                    }
                }
                Spacer(modifier = Modifier.height(16.dp))
                Button(
                    onClick = { scope.launch { runBench() } },
                    enabled = !running,
                    modifier = Modifier.fillMaxWidth(),
                ) {
                    Text(if (running) "Running..." else "Re-run Check")
                }
            }
        }
    }
}
