import AVFoundation
import BeetboxCore

/// Renders a performance to a sound file, faster than real time and without the speaker.
enum SongExporter {
    enum Failure: Error { case format, render }

    private static let chunk: AVAudioFrameCount = 512

    /// - Parameter progress: 0 to 1, called on the rendering thread.
    /// - Returns: an m4a file in the temporary folder.
    static func export(
        _ song: Performance, audio: GardenAudio, name: String, progress: @escaping @Sendable (Double) -> Void
    ) async throws -> URL {
        let work = Task.detached(priority: .userInitiated) { () throws -> URL in
            let url: URL = try freshURL(name: name)
            do {
                try render(song, audio: audio, to: url, progress: progress)
            } catch {
                try? FileManager.default.removeItem(at: url)
                throw error
            }
            return url
        }
        return try await withTaskCancellationHandler { try await work.value } onCancel: { work.cancel() }
    }

    /// The file keeps the name of the mix, because people see it in the share sheet.
    private static func freshURL(name: String) throws -> URL {
        let folder: URL = FileManager.default.temporaryDirectory.appendingPathComponent("Songs", isDirectory: true)
        try? FileManager.default.removeItem(at: folder)
        try FileManager.default.createDirectory(at: folder, withIntermediateDirectories: true)
        return folder.appendingPathComponent(FileName.clean(name)).appendingPathExtension("m4a")
    }

    private static func render(_ song: Performance, audio: GardenAudio, to url: URL, progress: @Sendable (Double) -> Void) throws {
        var transport: Transport = audio.transport
        // The players can only begin at a loop line. What lies before the first beat of the song is rendered and thrown away,
        // and an earlier line is taken when a build-up was already running.
        let earliest: Double = min(song.start, song.waterRuns.map(\.start).min() ?? song.start)
        transport.baseBeat = (earliest / Double(Bed.beatsPerLoop)).rounded(.down) * Double(Bed.beatsPerLoop)

        let engine = AVAudioEngine()
        guard let format = AVAudioFormat(standardFormatWithSampleRate: transport.sampleRate, channels: 2) else { throw Failure.format }
        try engine.enableManualRenderingMode(.offline, format: format, maximumFrameCount: chunk)
        let graph = try BandGraph(engine: engine, audio: audio)
        let fade = FadeWindow(transport: transport)
        engine.prepare()
        try engine.start()
        defer {
            graph.stopLoops()
            engine.stop()
        }
        graph.startLoops(at: nil)
        // Nothing has been rendered yet, so this is in time for the very first frame.
        var cursor = 0
        graph.apply(song.plan(at: transport.baseBeat, cursor: &cursor), beat: transport.baseBeat, transport: transport, fade: fade)

        let settings: [String: Any] = [
            AVFormatIDKey: Int(kAudioFormatMPEG4AAC), AVSampleRateKey: transport.sampleRate,
            AVNumberOfChannelsKey: 2, AVEncoderBitRateKey: 192_000
        ]
        let file = try AVAudioFile(forWriting: url, settings: settings, commonFormat: .pcmFormatFloat32, interleaved: false)
        guard let buffer = AVAudioPCMBuffer(pcmFormat: engine.manualRenderingFormat, frameCapacity: engine.manualRenderingMaximumFrameCount) else {
            throw Failure.format
        }
        let first = Int(transport.frame(atBeat: song.start).rounded())
        let last = Int(transport.frame(atBeat: song.end).rounded())
        var frame = 0
        var waits = 0
        while frame < last {
            try Task.checkCancellation()
            // The lead-in ends exactly at the first frame of the song.
            let wanted: Int = frame < first ? min(Int(chunk), first - frame) : min(Int(chunk), last - frame)
            let beat: Double = transport.beat(atFrame: Double(frame + wanted))
            graph.apply(song.plan(at: beat, cursor: &cursor), beat: beat, transport: transport, fade: fade)
            graph.setMaster(Float(frame < first ? 0 : song.master(at: beat)))
            switch try engine.renderOffline(AVAudioFrameCount(wanted), to: buffer) {
            case .success:
                waits = 0
                if frame >= first { try file.write(from: buffer) }
                frame += wanted
            case .cannotDoInCurrentContext, .insufficientDataFromInputNode:
                waits += 1
                if waits > 200 { throw Failure.render }
                Thread.sleep(forTimeInterval: 0.005)
            case .error: throw Failure.render
            @unknown default: throw Failure.render
            }
            if (frame / Int(chunk)) % 64 == 0 { progress(min(1, Double(frame) / Double(max(1, last)))) }
        }
        progress(1)
    }
}

/// Turns the name of a mix into a safe file name.
enum FileName {
    static func clean(_ name: String) -> String {
        let bad: CharacterSet = CharacterSet(charactersIn: "/\\:?%*|\"<>").union(.newlines).union(.controlCharacters)
        let text: String = name.components(separatedBy: bad).joined(separator: " ").trimmingCharacters(in: .whitespaces)
        let short = String(text.prefix(48))
        return short.isEmpty || short.hasPrefix(".") ? "Beetbox" : short
    }
}
