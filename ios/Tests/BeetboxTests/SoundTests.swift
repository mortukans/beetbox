import AVFoundation
import BeetboxCore
import XCTest
@testable import Beetbox

final class SoundTests: XCTestCase {
    func testEveryGardenLoadsWithExactLoops() async throws {
        for garden in GardenID.allCases {
            let audio: GardenAudio = try await GardenAudio.load(garden)
            XCTAssertEqual(audio.loops.count, Role.allCases.count)
            XCTAssertEqual(audio.transport.loopFrames % Bed.beatsPerLoop, 0, "a beat is a whole number of frames")
            for (role, voices) in zip(Role.allCases, audio.loops) {
                XCTAssertEqual(voices.count, Bed.voicesPerRole)
                for buffer in voices {
                    XCTAssertEqual(Int(buffer.frameLength), audio.transport.loopFrames, "\(garden) \(role)")
                    XCTAssertEqual(buffer.format.sampleRate, audio.transport.sampleRate)
                    XCTAssertGreaterThan(peak(buffer), 0.01, "\(garden) \(role) is silent")
                }
            }
            for name in ["sprout_1", "sprout_2", "sprout_3", "pull", "unpull", "harvest", "water", "next", "solo", "record_start", "record_stop"] {
                XCTAssertEqual(audio.sounds[name]?.format.channelCount, 2, name)
            }
            XCTAssertNotNil(audio.sounds["combo_\(garden.rawValue)"])
        }
    }

    /// The decoder must not add or swallow frames, otherwise the loops would drift apart from the beat.
    func testFilesHaveNoPadding() throws {
        let catalog: LoopCatalog = try XCTUnwrap(SoundLibrary.catalog)
        for garden in catalog.gardens {
            for loop in garden.loops {
                let url: URL = try XCTUnwrap(SoundLibrary.file(loop.file), loop.file)
                let file = try AVAudioFile(forReading: url)
                XCTAssertEqual(Int(file.length), garden.samplesPerLoop, loop.file)
                XCTAssertEqual(Int(file.processingFormat.channelCount), loop.channels, loop.file)
            }
        }
    }

    func testAMixBecomesASongFile() async throws {
        let audio: GardenAudio = try await GardenAudio.load(.morning)
        let mix: Mix = try XCTUnwrap(Mix(code: "B1m:a0.b0.c0.d0.e0.f0.g0"))
        let song: Performance = SongArranger.song(for: mix, secondsPerBeat: audio.transport.secondsPerBeat)
        let url: URL = try await SongExporter.export(song, audio: audio, name: "Test / song", progress: { _ in })
        XCTAssertEqual(url.lastPathComponent, "Test   song.m4a")
        let samples: [Float] = try read(url)
        let seconds = Double(samples.count) / 44_100
        XCTAssertEqual(seconds, audio.transport.seconds(beats: song.beats), accuracy: 0.15)
        XCTAssertLessThanOrEqual(samples.map { abs($0) }.max() ?? 2, 1.0, "no clipping")
        // Only drums in the first bars, everybody after the drop, silence at the end.
        let start: Float = loudness(samples, from: 0.5, to: 2)
        let full: Float = loudness(samples, from: seconds - 16, to: seconds - 8)
        let end: Float = loudness(samples, from: seconds - 0.2, to: seconds - 0.12)
        XCTAssertGreaterThan(start, 0.005)
        XCTAssertGreaterThan(full, start * 0.9)
        XCTAssertLessThan(end, full * 0.1)
    }

    /// The exported loop lies exactly on the original: the best match is found without a shift.
    func testTheExportIsInTime() async throws {
        let audio: GardenAudio = try await GardenAudio.load(.morning)
        var stage = Stage(garden: .morning, timing: StageTiming(transport: audio.transport))
        stage.plant(.beet, now: 0, start: 0)
        var piece = Performance(garden: .morning, start: 4, plan: stage.plan)
        piece.finish(at: 16)
        let samples: [Float] = try read(try await SongExporter.export(piece, audio: audio, name: "time", progress: { _ in }))
        let source: AVAudioPCMBuffer = audio.loops[Role.beet.index][0]
        let original: UnsafeMutablePointer<Float> = try XCTUnwrap(source.floatChannelData)[0]
        let offset: Int = audio.transport.loopFrames / 4
        var best: (shift: Int, value: Float) = (shift: 0, value: -1)
        for shift in stride(from: -2_000, through: 2_000, by: 20) {
            var sum: Float = 0
            for index in stride(from: 30_000, to: 120_000, by: 7) { sum += samples[index + shift] * original[offset + index] }
            if sum > best.value { best = (shift: shift, value: sum) }
        }
        XCTAssertLessThan(abs(best.shift), 450, "limiter and encoder may shift by a few milliseconds, not more")
    }

    /// Emptying the bed in the middle of a build-up also takes back the drop that was already scheduled.
    func testACancelledWateringStaysSilent() async throws {
        let audio: GardenAudio = try await GardenAudio.load(.morning)
        var stage = Stage(garden: .morning, timing: StageTiming(transport: audio.transport))
        stage.plant(.beet, now: 0, start: 0)
        XCTAssertTrue(stage.water(now: 0.5))
        var piece = Performance(garden: .morning, start: 0, plan: stage.plan)
        stage.clear(now: 8)
        piece.note(stage.plan, at: 8)
        piece.finish(at: 32)
        let samples: [Float] = try read(try await SongExporter.export(piece, audio: audio, name: "cancelled", progress: { _ in }))
        let beat: Double = audio.transport.secondsPerBeat
        XCTAssertGreaterThan(loudness(samples, from: 5 * beat, to: 8 * beat), 0.005, "the build-up was heard")
        XCTAssertLessThan(loudness(samples, from: 20 * beat, to: 27 * beat), 0.0005, "no drop into an empty bed")
    }

    private func read(_ url: URL) throws -> [Float] {
        let file = try AVAudioFile(forReading: url)
        let buffer: AVAudioPCMBuffer = try XCTUnwrap(AVAudioPCMBuffer(pcmFormat: file.processingFormat, frameCapacity: AVAudioFrameCount(file.length)))
        try file.read(into: buffer)
        let channel: UnsafeMutablePointer<Float> = try XCTUnwrap(buffer.floatChannelData)[0]
        return Array(UnsafeBufferPointer(start: channel, count: Int(buffer.frameLength)))
    }

    private func loudness(_ samples: [Float], from: Double, to: Double) -> Float {
        let part: ArraySlice<Float> = samples[max(0, Int(from * 44_100)) ..< min(samples.count, Int(to * 44_100))]
        let sum: Float = part.reduce(0) { $0 + $1 * $1 }
        return (sum / Float(max(1, part.count))).squareRoot()
    }

    private func peak(_ buffer: AVAudioPCMBuffer) -> Float {
        guard let data = buffer.floatChannelData else { return 0 }
        var result: Float = 0
        for index in 0 ..< Int(buffer.frameLength) { result = max(result, abs(data[0][index])) }
        return result
    }
}
