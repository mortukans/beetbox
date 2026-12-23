import Foundation
import ReplayKit

/// Records the stage with its sound through ReplayKit. Nothing leaves the phone, the film is a file in the temporary folder.
@MainActor
final class ScreenRecorder {
    enum Problem: Error {
        /// No screen recording on this device right now, for example while AirPlay runs.
        case unavailable
        /// The person said no in the question of iOS.
        case refused
        case broken
    }

    private let recorder = RPScreenRecorder.shared()

    var isAvailable: Bool { recorder.isAvailable }
    var isRecording: Bool { recorder.isRecording }

    /// iOS asks for permission the first time. Returns when the recording runs.
    func start() async throws {
        guard recorder.isAvailable, !recorder.isRecording else { throw Problem.unavailable }
        recorder.isMicrophoneEnabled = false
        recorder.isCameraEnabled = false
        try await withCheckedThrowingContinuation { (continuation: CheckedContinuation<Void, Error>) in
            recorder.startRecording { error in
                guard let error else {
                    continuation.resume()
                    return
                }
                let isRefusal: Bool = (error as NSError).code == RPRecordingErrorCode.userDeclined.rawValue
                continuation.resume(throwing: isRefusal ? Problem.refused : Problem.broken)
            }
        }
    }

    /// Ends the recording and returns the film.
    func stop(name: String) async throws -> URL {
        guard recorder.isRecording else { throw Problem.broken }
        let folder: URL = FileManager.default.temporaryDirectory.appendingPathComponent("Films", isDirectory: true)
        try? FileManager.default.removeItem(at: folder)
        try FileManager.default.createDirectory(at: folder, withIntermediateDirectories: true)
        let url: URL = folder.appendingPathComponent(FileName.clean(name)).appendingPathExtension("mp4")
        try await withCheckedThrowingContinuation { (continuation: CheckedContinuation<Void, Error>) in
            recorder.stopRecording(withOutput: url) { error in
                if let error { continuation.resume(throwing: error) } else { continuation.resume() }
            }
        }
        return url
    }

    /// Ends the recording and throws the film away.
    func cancel() async {
        guard let url = try? await stop(name: "Beetbox") else { return }
        try? FileManager.default.removeItem(at: url)
    }
}
