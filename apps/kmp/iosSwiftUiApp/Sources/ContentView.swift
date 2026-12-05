import SwiftUI
import CryptoCore

@main
struct PushBenchKmpSwiftUIApp: App {
    var body: some Scene {
        WindowGroup {
            ContentView()
        }
    }
}

struct ContentView: View {
    @State private var result: CoreBenchResult?
    @State private var running = false

    var body: some View {
        NavigationView {
            VStack(alignment: .leading, spacing: 16) {
                VStack(alignment: .leading, spacing: 6) {
                    if let res = result {
                        Text(res.ok ? "Status: OK" : "Status: ERROR")
                            .font(.headline)
                        Text("Crypto: \(res.cryptoStatus)")
                        Text("Network: \(res.netStatus)")
                        Text("Storage: \(res.storageStatus)")
                        Text("Notif: \(res.notifStatus)")
                    } else {
                        Text("Running checks...")
                    }
                }
                .padding()
                .frame(maxWidth: .infinity, alignment: .leading)
                .background(Color(.secondarySystemBackground))
                .cornerRadius(12)

                Button(running ? "Running..." : "Re-run Check") {
                    runBench()
                }
                .buttonStyle(.borderedProminent)
                .disabled(running)
                .frame(maxWidth: .infinity)

                Spacer()
            }
            .padding()
            .navigationTitle("PushBench KMP SwiftUI")
            .onAppear {
                runBench()
            }
        }
    }

    private func runBench() {
        running = true
        PushBenchCore.shared.runBench { res in
            self.result = res
            self.running = false
        }
    }
}
