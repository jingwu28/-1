// Says what this Mac's speech recognition does with a sound file, errors included.
// swift scripts/speech-probe.swift speech.aiff zh-CN
import AVFoundation
import Speech

let file = URL(fileURLWithPath: CommandLine.arguments[1])
let wanted = Locale(identifier: CommandLine.arguments[2])

print("available:", SpeechTranscriber.isAvailable)
let supported = await SpeechTranscriber.supportedLocales.map(\.identifier).sorted()
print("languages:", supported.count, supported.filter { $0.hasPrefix("zh") || $0.hasPrefix("yue") || $0.hasPrefix("en_US") })
print("installed:", await SpeechTranscriber.installedLocales.map(\.identifier))
guard let locale = await SpeechTranscriber.supportedLocale(equivalentTo: wanted) else {
    print("not supported:", wanted.identifier)
    exit(2)
}
print("hearing in:", locale.identifier)
do {
    let transcriber = SpeechTranscriber(locale: locale, transcriptionOptions: [], reportingOptions: [], attributeOptions: [.audioTimeRange])
    if let request = try await AssetInventory.assetInstallationRequest(supporting: [transcriber]) {
        print("downloading the language")
        try await request.downloadAndInstall()
    }
    let results = Task {
        for try await result in transcriber.results {
            for run in result.text.runs {
                let at = run.audioTimeRange.map { String(format: "%.2f-%.2f", $0.start.seconds, $0.end.seconds) } ?? "no time"
                print("  [\(at)] \(String(result.text[run.range].characters))")
            }
        }
    }
    let analyzer = SpeechAnalyzer(modules: [transcriber])
    if let last = try await analyzer.analyzeSequence(from: AVAudioFile(forReading: file)) {
        try await analyzer.finalizeAndFinish(through: last)
    } else {
        await analyzer.cancelAndFinishNow()
    }
    try await results.value
    print("done")
} catch {
    print("error:", error)
    exit(1)
}
