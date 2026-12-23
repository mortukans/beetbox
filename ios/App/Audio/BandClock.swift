import AVFoundation
import BeetboxCore

/// One reading of the audio clock: at this moment of the phone's clock, that beat was rendered.
struct ClockReading: Sendable {
    let hostSeconds: Double
    let beat: Double
    let secondsPerBeat: Double
    /// Time from rendering to the ear, large with Bluetooth.
    let latency: Double

    func renderedBeat(at seconds: Double) -> Double { beat + (seconds - hostSeconds) / secondsPerBeat }
    func audibleBeat(at seconds: Double) -> Double { renderedBeat(at: seconds - latency) }
}

/// Carries the clock from the audio queue to the screen. The beat always comes from the render position of a player;
/// between two readings only the time since the last one is added.
final class BandClock: @unchecked Sendable {
    private let lock = NSLock()
    private var reading: ClockReading?

    func publish(_ value: ClockReading?) {
        lock.lock()
        reading = value
        lock.unlock()
    }

    var current: ClockReading? {
        lock.lock()
        defer { lock.unlock() }
        return reading
    }

    static func now() -> Double { AVAudioTime.seconds(forHostTime: mach_absolute_time()) }
}
