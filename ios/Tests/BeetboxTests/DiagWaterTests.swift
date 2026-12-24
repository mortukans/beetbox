import AVFoundation
import BeetboxCore
import XCTest
@testable import Beetbox

/// Temporary: prints the level of the export every two beats, to find what is heard after a cancelled watering.
final class DiagWaterTests: XCTestCase {
    func testDiagLevels() async throws {
        let audio: GardenAudio = try await GardenAudio.load(.morning)
        print("DIAG rate \(audio.transport.sampleRate) spb \(audio.transport.secondsPerBeat)")
        for watered in [true, false] {
            var stage = Stage(garden: .morning, timing: StageTiming(transport: audio.transport))
            stage.plant(.beet, now: 0, start: 0)
            if watered { _ = stage.water(now: 0.5) }
            print("DIAG run \(String(describing: stage.plan.water))")
            var piece = Performance(garden: .morning, start: 0, plan: stage.plan)
            stage.clear(now: 8)
            piece.note(stage.plan, at: 8)
            piece.finish(at: 32)
            print("DIAG runs heard \(piece.waterRuns) moments \(piece.moments.count)")
            let url = try await SongExporter.export(piece, audio: audio, name: "diag\(watered)", progress: { _ in })
            let file = try AVAudioFile(forReading: url)
            let buffer = try XCTUnwrap(AVAudioPCMBuffer(pcmFormat: file.processingFormat, frameCapacity: AVAudioFrameCount(file.length)))
            try file.read(into: buffer)
            let channel = try XCTUnwrap(buffer.floatChannelData)[0]
            let rate = file.processingFormat.sampleRate
            let spb = audio.transport.secondsPerBeat
            var line = "DIAG watered=\(watered) fileRate=\(rate) len=\(buffer.frameLength):"
            for start in stride(from: 0, to: 32, by: 2) {
                let a = Int(Double(start) * spb * rate), b = min(Int(buffer.frameLength), Int(Double(start + 2) * spb * rate))
                var sum: Float = 0
                if a < b { for i in a ..< b { sum += channel[i] * channel[i] } }
                line += String(format: " b%d=%.4f", start, (sum / Float(max(1, b - a))).squareRoot())
            }
            print(line)
        }
    }
}
