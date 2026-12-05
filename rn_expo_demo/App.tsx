import React, { useCallback, useEffect, useRef, useState } from 'react';
import {
  Button,
  Platform,
  SafeAreaView,
  StyleSheet,
  Text,
  View,
} from 'react-native';
import { gcm } from '@noble/ciphers/aes.js';
import * as Crypto from 'expo-crypto';
import * as SecureStore from 'expo-secure-store';
import * as Notifications from 'expo-notifications';

Notifications.setNotificationHandler({
  handleNotification: async () => ({
    shouldShowBanner: true,
    shouldShowList: true,
    shouldPlaySound: false,
    shouldSetBadge: false,
  }),
});

function strToBytes(str: string): Uint8Array {
  const bytes: number[] = [];
  for (let i = 0; i < str.length; i++) {
    let c = str.charCodeAt(i);
    if (c < 0x80) {
      bytes.push(c);
    } else if (c < 0x800) {
      bytes.push(0xc0 | (c >> 6), 0x80 | (c & 0x3f));
    } else if (c < 0xd800 || c >= 0xe000) {
      bytes.push(0xe0 | (c >> 12), 0x80 | ((c >> 6) & 0x3f), 0x80 | (c & 0x3f));
    } else {
      i++;
      c = 0x10000 + (((c & 0x3ff) << 10) | (str.charCodeAt(i) & 0x3ff));
      bytes.push(
        0xf0 | (c >> 18),
        0x80 | ((c >> 12) & 0x3f),
        0x80 | ((c >> 6) & 0x3f),
        0x80 | (c & 0x3f),
      );
    }
  }
  return new Uint8Array(bytes);
}

function bytesToStr(bytes: Uint8Array): string {
  let out = '';
  for (let i = 0; i < bytes.length; ) {
    const b0 = bytes[i++];
    if (b0 < 0x80) {
      out += String.fromCharCode(b0);
    } else if ((b0 & 0xe0) === 0xc0) {
      const b1 = bytes[i++];
      out += String.fromCharCode(((b0 & 0x1f) << 6) | (b1 & 0x3f));
    } else if ((b0 & 0xf0) === 0xe0) {
      const b1 = bytes[i++];
      const b2 = bytes[i++];
      out += String.fromCharCode(
        ((b0 & 0x0f) << 12) | ((b1 & 0x3f) << 6) | (b2 & 0x3f),
      );
    } else {
      const b1 = bytes[i++];
      const b2 = bytes[i++];
      const b3 = bytes[i++];
      const cp =
        (((b0 & 0x07) << 18) |
          ((b1 & 0x3f) << 12) |
          ((b2 & 0x3f) << 6) |
          (b3 & 0x3f)) -
        0x10000;
      out += String.fromCharCode(0xd800 | (cp >> 10), 0xdc00 | (cp & 0x3ff));
    }
  }
  return out;
}

function bytesToHex(bytes: Uint8Array): string {
  let hex = '';
  for (let i = 0; i < bytes.length; i++) {
    hex += bytes[i].toString(16).padStart(2, '0');
  }
  return hex;
}

interface BenchResult {
  ok: boolean;
  cryptoStatus: string;
  netStatus: string;
  storageStatus: string;
  notifStatus: string;
}

export default function App() {
  const [result, setResult] = useState<BenchResult | null>(null);
  const [running, setRunning] = useState(false);
  const netRef = useRef<{ req: Request; wsCtor: typeof WebSocket; fetchFn: typeof fetch } | null>(null);

  const runBench = useCallback(async () => {
    setRunning(true);

    let cryptoOk = false;
    let cryptoStatus: string;
    try {
      const key = Crypto.getRandomBytes(32);
      const nonce = Crypto.getRandomBytes(12);

      const payload = JSON.stringify({
        title: 'Alert',
        body: 'Server disk 92%',
        topic: 'ops',
      });
      const cipher = gcm(key, nonce);
      const ct = cipher.encrypt(strToBytes(payload));
      const pt = bytesToStr(cipher.decrypt(ct));
      const decoded = JSON.parse(pt) as { title: string; body: string };
      cryptoOk = pt === payload;
      cryptoStatus = `AES-256-GCM OK (${ct.length}B ct) -> ${decoded.title}: ${decoded.body}`;
    } catch (e: unknown) {
      cryptoStatus = `Crypto error: ${String(e)}`;
    }

    let netStatus: string;
    try {
      const req = new Request('https://example.invalid/ops', { method: 'POST' });
      netRef.current = { req, wsCtor: WebSocket, fetchFn: fetch };
      netStatus = `HTTP+WS ready (${req.method} example.invalid, wss, ws=${typeof netRef.current.wsCtor})`;
    } catch (e: unknown) {
      netStatus = `Net error: ${String(e)}`;
    }

    let storageStatus: string;
    try {
      const keyBytes = new Uint8Array(32);
      for (let i = 0; i < 32; i++) keyBytes[i] = i + 1;
      const testVal = bytesToHex(keyBytes);
      await SecureStore.setItemAsync('bench_topic_key', testVal);
      const readBack = await SecureStore.getItemAsync('bench_topic_key');
      storageStatus =
        readBack === testVal
          ? `SecureStore OK (${readBack.length} hex)`
          : 'SecureStore mismatch';
    } catch (e: unknown) {
      storageStatus = `Storage error: ${String(e)}`;
    }

    let notifStatus: string;
    try {
      if (Platform.OS === 'android') {
        await Notifications.setNotificationChannelAsync('push_bench_channel', {
          name: 'Push Bench',
          importance: Notifications.AndroidImportance.DEFAULT,
        });
      }
      notifStatus = 'Notifications initialized (push_bench_channel)';
    } catch (e: unknown) {
      notifStatus = `Notif error: ${String(e)}`;
    }

    const res: BenchResult = {
      ok: cryptoOk,
      cryptoStatus,
      netStatus,
      storageStatus,
      notifStatus,
    };

    if (cryptoOk) {
      console.log(
        `PUSH_BENCH_OK crypto="${cryptoStatus}" net="${netStatus}" storage="${storageStatus}" notif="${notifStatus}"`,
      );
    } else {
      console.log(`PUSH_BENCH_FAIL ${cryptoStatus}`);
    }

    setResult(res);
    setRunning(false);
  }, []);

  useEffect(() => {
    runBench();
  }, [runBench]);

  return (
    <SafeAreaView style={styles.container}>
      <Text style={styles.header}>PushBench RN Expo</Text>
      <View style={styles.card}>
        {result == null ? (
          <Text style={styles.line}>Running checks...</Text>
        ) : (
          <>
            <Text style={styles.title}>
              {result.ok ? 'Status: OK' : 'Status: ERROR'}
            </Text>
            <Text style={styles.line}>Crypto: {result.cryptoStatus}</Text>
            <Text style={styles.line}>Network: {result.netStatus}</Text>
            <Text style={styles.line}>Storage: {result.storageStatus}</Text>
            <Text style={styles.line}>Notif: {result.notifStatus}</Text>
          </>
        )}
      </View>
      <Button
        title={running ? 'Running...' : 'Re-run Check'}
        disabled={running}
        onPress={runBench}
      />
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1, padding: 16, backgroundColor: '#f5f5f5' },
  header: { fontSize: 22, fontWeight: '600', marginBottom: 16 },
  card: {
    backgroundColor: '#ffffff',
    borderRadius: 12,
    padding: 16,
    marginBottom: 16,
  },
  title: { fontSize: 16, fontWeight: '600', marginBottom: 8 },
  line: { fontSize: 14, marginBottom: 4 },
});
