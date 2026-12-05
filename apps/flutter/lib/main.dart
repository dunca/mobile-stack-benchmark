import 'dart:convert';
import 'dart:typed_data';

import 'package:cryptography_flutter/cryptography_flutter.dart';
import 'package:material_ui/material_ui.dart';
import 'package:flutter_local_notifications/flutter_local_notifications.dart';
import 'package:flutter_secure_storage/flutter_secure_storage.dart';
import 'package:http/http.dart' as http;
import 'package:web_socket_channel/io.dart';
import 'package:web_socket_channel/web_socket_channel.dart';

void main() {
  WidgetsFlutterBinding.ensureInitialized();
  runApp(const PushBenchApp());
}

class PushBenchApp extends StatelessWidget {
  const PushBenchApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'PushBench Flutter',
      theme: ThemeData(
        colorSchemeSeed: Colors.indigo,
        useMaterial3: true,
      ),
      home: const BenchHomePage(),
    );
  }
}

class BenchResult {
  final bool ok;
  final String cryptoStatus;
  final String netStatus;
  final String storageStatus;
  final String notifStatus;

  const BenchResult({
    required this.ok,
    required this.cryptoStatus,
    required this.netStatus,
    required this.storageStatus,
    required this.notifStatus,
  });
}

class BenchHomePage extends StatefulWidget {
  const BenchHomePage({super.key});

  @override
  State<BenchHomePage> createState() => _BenchHomePageState();
}

class _BenchHomePageState extends State<BenchHomePage> {
  BenchResult? _result;
  bool _running = false;
  http.Client? _httpClient;
  WebSocketChannel Function(Uri)? _wsFactory;
  final FlutterSecureStorage _storage = const FlutterSecureStorage();
  final FlutterLocalNotificationsPlugin _notifications =
      FlutterLocalNotificationsPlugin();

  @override
  void initState() {
    super.initState();
    _runBench();
  }

  @override
  void dispose() {
    _httpClient?.close();
    super.dispose();
  }

  Future<void> _runBench() async {
    setState(() => _running = true);

    String cryptoStatus;
    bool cryptoOk = false;
    try {
      final algorithm = FlutterCryptography.defaultInstance.aesGcm(
        secretKeyLength: 32,
      );
      final secretKey = await algorithm.newSecretKey();
      final payload = jsonEncode(<String, String>{
        'title': 'Alert',
        'body': 'Server disk 92%',
        'topic': 'ops',
      });
      final nonce = algorithm.newNonce();
      final secretBox = await algorithm.encrypt(
        utf8.encode(payload),
        secretKey: secretKey,
        nonce: nonce,
      );
      final clearBytes = await algorithm.decrypt(
        secretBox,
        secretKey: secretKey,
      );
      final decoded = jsonDecode(utf8.decode(clearBytes)) as Map<String, dynamic>;
      final match = utf8.decode(clearBytes) == payload;
      cryptoOk = match;
      cryptoStatus =
          'AES-256-GCM OK (${secretBox.cipherText.length}B ct) -> ${decoded['title']}: ${decoded['body']}';
    } catch (e) {
      cryptoStatus = 'Crypto error: $e';
    }

    String netStatus;
    try {
      _httpClient ??= http.Client();
      _wsFactory = (Uri uri) => IOWebSocketChannel.connect(uri);
      final httpReq = http.Request('POST', Uri.parse('https://example.invalid/ops'));
      final wsUri = Uri.parse('wss://example.invalid/ops/ws');
      netStatus =
          'HTTP+WS ready (${httpReq.method} ${httpReq.url.host}, ${wsUri.scheme}, factory=${_wsFactory != null})';
    } catch (e) {
      netStatus = 'Net error: $e';
    }

    String storageStatus;
    try {
      const key = 'bench_topic_key';
      final testVal = base64Encode(Uint8List.fromList(List<int>.generate(32, (i) => i + 1)));
      await _storage.write(key: key, value: testVal);
      final readBack = await _storage.read(key: key);
      storageStatus = readBack == testVal
          ? 'SecureStorage OK (${readBack?.length ?? 0} chars)'
          : 'SecureStorage mismatch';
    } catch (e) {
      storageStatus = 'Storage error: $e';
    }

    String notifStatus;
    try {
      const initSettings = InitializationSettings(
        android: AndroidInitializationSettings('@mipmap/ic_launcher'),
        iOS: DarwinInitializationSettings(
          requestAlertPermission: false,
          requestBadgePermission: false,
          requestSoundPermission: false,
        ),
      );
      await _notifications.initialize(settings: initSettings);
      const androidDetails = AndroidNotificationDetails(
        'push_bench_channel',
        'Push Bench',
        importance: Importance.defaultImportance,
      );
      notifStatus = 'Notifications initialized (${androidDetails.channelId})';
    } catch (e) {
      notifStatus = 'Notif error: $e';
    }

    final result = BenchResult(
      ok: cryptoOk,
      cryptoStatus: cryptoStatus,
      netStatus: netStatus,
      storageStatus: storageStatus,
      notifStatus: notifStatus,
    );

    if (cryptoOk) {
      debugPrint(
        'PUSH_BENCH_OK crypto="$cryptoStatus" net="$netStatus" storage="$storageStatus" notif="$notifStatus"',
      );
    } else {
      debugPrint('PUSH_BENCH_FAIL $cryptoStatus');
    }

    if (mounted) {
      setState(() {
        _result = result;
        _running = false;
      });
    }
  }

  @override
  Widget build(BuildContext context) {
    final res = _result;
    return Scaffold(
      appBar: AppBar(title: const Text('PushBench Flutter')),
      body: Padding(
        padding: const EdgeInsets.all(16),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            Card(
              child: Padding(
                padding: const EdgeInsets.all(16),
                child: res == null
                    ? const Text('Running checks...')
                    : Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          Text(
                            res.ok ? 'Status: OK' : 'Status: ERROR',
                            style: Theme.of(context).textTheme.titleMedium,
                          ),
                          const SizedBox(height: 8),
                          Text('Crypto: ${res.cryptoStatus}'),
                          const SizedBox(height: 4),
                          Text('Network: ${res.netStatus}'),
                          const SizedBox(height: 4),
                          Text('Storage: ${res.storageStatus}'),
                          const SizedBox(height: 4),
                          Text('Notif: ${res.notifStatus}'),
                        ],
                      ),
              ),
            ),
            const SizedBox(height: 16),
            FilledButton(
              onPressed: _running ? null : _runBench,
              child: Text(_running ? 'Running...' : 'Re-run Check'),
            ),
          ],
        ),
      ),
    );
  }
}
