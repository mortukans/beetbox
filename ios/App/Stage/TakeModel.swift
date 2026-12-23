import BeetboxCore
import Foundation

/// Where a recording is right now.
enum TakeState: Equatable {
    case idle
    /// iOS is asked for permission, the controls are already gone.
    case preparing
    /// Runs from the next bar on.
    case waiting(start: Double, end: Double)
    case running(start: Double, end: Double)
    case finishing

    var isActive: Bool { self != .idle }
}

/// A finished recording, ready to share.
struct TakeResult: Identifiable {
    let id = UUID()
    let garden: GardenID
    let performance: Performance
    /// Nil when only the sound was recorded.
    let film: URL?
    let seconds: Double
}

enum TakeProblem: Identifiable {
    case refused, unavailable, filmLost
    var id: Self { self }
}

/// Recording: a film of the stage with ReplayKit and, at the same time, the list of everything that was played.
/// The sound file is rendered later from that list, so it is clean even when the film could not be made.
extension StageModel {
    /// Progress of the running recording from 0 to 1 and the seconds that are left.
    var takeProgress: (part: Double, secondsLeft: Int) {
        guard case .running(let start, let end) = take, end > start else { return (0, settings.takeLength.rawValue) }
        let beat: Double = min(max(audibleBeat ?? start, start), end)
        return ((beat - start) / (end - start), Int(transport.seconds(beats: end - beat).rounded(.up)))
    }

    func startTake(withFilm: Bool) async {
        guard phase == .ready, !take.isActive, status == .playing, !stage.isEmpty else { return }
        take = .preparing
        engineSound("record_start")
        if withFilm {
            // The controls fade out first, the film should show only the garden.
            try? await Task.sleep(for: .milliseconds(450))
            do {
                try await recorder.start()
            } catch {
                take = .idle
                let problem: ScreenRecorder.Problem = error as? ScreenRecorder.Problem ?? .broken
                takeProblem = problem == .refused ? .refused : .unavailable
                return
            }
        }
        // The question of iOS may have taken a while, and a lot can happen in that time.
        guard take == .preparing, status == .playing, !stage.isEmpty else {
            if withFilm { await recorder.cancel() }
            take = .idle
            return
        }
        let start: Double = Transport.boundary(after: renderedBeat, quantum: .bar, lead: 0.5)
        performance = Performance(garden: garden, start: start, plan: stage.plan)
        take = .waiting(start: start, end: settings.takeLength.end(from: start, secondsPerBeat: transport.secondsPerBeat))
    }

    /// Called with every tick of the clock.
    func takeTick(heard: Double) {
        switch take {
        case .waiting(let start, let end) where heard >= start: take = .running(start: start, end: end)
        case .running(_, let end) where heard >= end: finishTake(early: false)
        default: break
        }
    }

    /// - Parameter early: the person pressed stop, or something interrupted the music. The piece ends where it was.
    func finishTake(early: Bool) {
        var end: Double
        switch take {
        case .running(_, let planned): end = planned
        case .waiting, .preparing:
            cancelTake()
            return
        case .idle, .finishing: return
        }
        guard var piece = performance else {
            cancelTake()
            return
        }
        if early { end = min(end, max(renderedBeat, piece.start + Double(Bed.beatsPerBar))) }
        piece.finish(at: end)
        performance = nil
        take = .finishing
        Task { await deliver(piece) }
    }

    private func deliver(_ piece: Performance) async {
        var film: URL?
        var isFilmLost = false
        if recorder.isRecording {
            do { film = try await recorder.stop(name: "Beetbox") } catch { isFilmLost = true }
        }
        take = .idle
        engineSound("record_stop")
        haptics.success()
        takeResult = TakeResult(garden: garden, performance: piece, film: film, seconds: transport.seconds(beats: piece.beats))
        if isFilmLost { takeProblem = .filmLost }
    }

    func cancelTake() {
        performance = nil
        take = .idle
        if recorder.isRecording { Task { await recorder.cancel() } }
    }

    private func engineSound(_ name: String) {
        if settings.gardenSounds { engine.playSound(name, volume: 0.6) }
    }
}
