import AVFoundation
import BeetboxCore

/// Something is wrong with a sound file. The message is for the log, the app shows its own friendly text.
enum GardenAudioError: Error {
    case missing(String)
    case unreadable(String)
}

/// All sounds of one garden, decoded and ready. About 105 MB in Night Soil, so there is only ever one in memory:
/// the stage keeps it while it is open and lets go of it when it closes.
final class GardenAudio: @unchecked Sendable {
    let garden: GardenID
    let transport: Transport
    let preGainDB: Double
    /// Three loops per vegetable, in the order of `Role.allCases`.
    let loops: [[AVAudioPCMBuffer]]
    let build: AVAudioPCMBuffer
    let drop: AVAudioPCMBuffer
    /// Short sounds by name, all with two channels. A missing one is not worth a failure.
    let sounds: [String: AVAudioPCMBuffer]
    /// Mouths, loudness and hits for the pictures, three per vegetable.
    let tracks: [[LoopTrack]]

    private init(
        source: LoopCatalog.Garden, garden: GardenID, transport: Transport, preGainDB: Double, loops: [[AVAudioPCMBuffer]],
        sounds: [String: AVAudioPCMBuffer]
    ) throws {
        self.garden = garden
        self.transport = transport
        self.preGainDB = preGainDB
        self.loops = loops
        self.sounds = sounds
        build = try GardenAudio.buffer(source.fx.build, frames: transport.loopFrames)
        drop = try GardenAudio.buffer(source.fx.drop, frames: transport.loopFrames)
        tracks = Role.allCases.map { (role: Role) -> [LoopTrack] in
            (0 ..< Bed.voicesPerRole).map { (voice: Int) -> LoopTrack in
                guard let loop = source.loop(role, voice) else { return LoopTrack() }
                return LoopTrack(loop: loop, role: role, secondsPerBeat: transport.secondsPerBeat)
            }
        }
    }

    /// Decodes on a background thread. Takes a fraction of a second.
    static func load(_ garden: GardenID) async throws -> GardenAudio {
        try await Task.detached(priority: .userInitiated) { () throws -> GardenAudio in
            guard let catalog = SoundLibrary.catalog else { throw GardenAudioError.missing("loops.json") }
            return try decode(garden, catalog: catalog)
        }.value
    }

    private static func decode(_ garden: GardenID, catalog: LoopCatalog) throws -> GardenAudio {
        guard let source = catalog.garden(garden), let transport = catalog.transport(for: garden) else {
            throw GardenAudioError.missing(garden.rawValue)
        }
        var loops: [[AVAudioPCMBuffer]] = []
        for role in Role.allCases {
            var voices: [AVAudioPCMBuffer] = []
            for voice in 0 ..< Bed.voicesPerRole {
                guard let loop = source.loop(role, voice) else { throw GardenAudioError.missing("\(garden.rawValue) \(role.rawValue) \(voice + 1)") }
                try Task.checkCancellation()
                voices.append(try buffer(loop.file, frames: transport.loopFrames))
            }
            loops.append(voices)
        }
        var sounds: [String: AVAudioPCMBuffer] = [:]
        for sound in catalog.ui {
            if let raw = try? buffer(sound.file, frames: nil) { sounds[sound.id] = stereo(raw) }
        }
        return try GardenAudio(source: source, garden: garden, transport: transport, preGainDB: catalog.master.preGainDB, loops: loops, sounds: sounds)
    }

    private static let longestPadding = 8_192

    /// Reads a file of the sound folder.
    /// - Parameter frames: exact length. A longer file is cut, a shorter one gets silence, so every loop has the same length to
    ///   the sample whatever a decoder does at the end of a file. Nil keeps the length of the file.
    static func buffer(_ path: String, frames: Int?) throws -> AVAudioPCMBuffer {
        guard let url = SoundLibrary.file(path) else { throw GardenAudioError.missing(path) }
        let file = try AVAudioFile(forReading: url)
        let available: Int = Int(file.length)
        let length: Int = frames ?? available
        guard length > 0, let buffer = AVAudioPCMBuffer(pcmFormat: file.processingFormat, frameCapacity: AVAudioFrameCount(length)) else {
            throw GardenAudioError.unreadable(path)
        }
        let wanted: Int = min(length, available)
        try file.read(into: buffer, frameCount: AVAudioFrameCount(wanted))
        guard let channels = buffer.floatChannelData else { throw GardenAudioError.unreadable(path) }
        var decoded: Int = Int(buffer.frameLength)
        // A decoder may hand over less than asked for in one go.
        while decoded > 0, decoded < wanted {
            guard let rest = AVAudioPCMBuffer(pcmFormat: file.processingFormat, frameCapacity: AVAudioFrameCount(wanted - decoded)) else { break }
            try file.read(into: rest)
            let count: Int = Int(rest.frameLength)
            guard count > 0, let source = rest.floatChannelData else { break }
            for channel in 0 ..< Int(buffer.format.channelCount) { (channels[channel] + decoded).update(from: source[channel], count: count) }
            decoded += count
        }
        // Missing padding is filled up, a damaged file is an error and not a loop with a hole.
        guard decoded > 0, length - decoded <= Self.longestPadding else { throw GardenAudioError.unreadable(path) }
        buffer.frameLength = AVAudioFrameCount(decoded)
        if decoded < length {
            for channel in 0 ..< Int(buffer.format.channelCount) {
                (channels[channel] + decoded).update(repeating: 0, count: length - decoded)
            }
            buffer.frameLength = AVAudioFrameCount(length)
        }
        return buffer
    }

    /// The same sound with two channels, for players that share one stereo connection.
    static func stereo(_ buffer: AVAudioPCMBuffer) -> AVAudioPCMBuffer? {
        guard buffer.format.channelCount == 1 else { return buffer }
        guard let format = AVAudioFormat(standardFormatWithSampleRate: buffer.format.sampleRate, channels: 2),
              let copy = AVAudioPCMBuffer(pcmFormat: format, frameCapacity: buffer.frameLength),
              let source = buffer.floatChannelData, let target = copy.floatChannelData else { return nil }
        for channel in 0 ..< 2 { target[channel].update(from: source[0], count: Int(buffer.frameLength)) }
        copy.frameLength = buffer.frameLength
        return copy
    }
}

/// `loops.json` from the bundle, read once.
enum SoundLibrary {
    static let catalog: LoopCatalog? = {
        guard let index = file("loops.json"), let data = try? Data(contentsOf: index) else { return nil }
        return try? LoopCatalog.load(from: data)
    }()

    /// A file of the bundled folder `Sound`, or nil when it is not there.
    static func file(_ path: String) -> URL? {
        guard let folder = Bundle.main.resourceURL else { return nil }
        let target: URL = folder.appendingPathComponent("Sound").appendingPathComponent(path)
        return FileManager.default.fileExists(atPath: target.path) ? target : nil
    }
}
