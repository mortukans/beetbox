import Foundation

/// The grid a change waits for.
public enum Quantum: Sendable {
    case beat, bar, loop

    public var beats: Double {
        switch self {
        case .beat: return 1
        case .bar: return Double(Bed.beatsPerBar)
        case .loop: return Double(Bed.beatsPerLoop)
        }
    }
}

/// Turns the play position of the loops (in frames) into musical time and back.
/// The length of the loop in frames is the only truth, the BPM is just a label, so the beat can never drift away from the sound.
public struct Transport: Equatable, Sendable {
    /// Frames of one loop of four bars.
    public let loopFrames: Int
    public let sampleRate: Double
    /// Beat of frame 0. Always a whole number of loops. It moves on when the players have to be started again.
    public var baseBeat: Double

    public init(loopFrames: Int, sampleRate: Double, baseBeat: Double = 0) {
        self.loopFrames = max(1, loopFrames)
        self.sampleRate = sampleRate
        self.baseBeat = baseBeat
    }

    public var framesPerBeat: Double { Double(loopFrames) / Double(Bed.beatsPerLoop) }
    public var secondsPerBeat: Double { framesPerBeat / sampleRate }

    public func beat(atFrame frame: Double) -> Double { baseBeat + frame / framesPerBeat }
    public func frame(atBeat beat: Double) -> Double { (beat - baseBeat) * framesPerBeat }
    public func beats(seconds: Double) -> Double { seconds / secondsPerBeat }
    public func seconds(beats: Double) -> Double { beats * secondsPerBeat }

    /// The first grid line that is at least `lead` beats away.
    public static func boundary(after beat: Double, quantum: Quantum, lead: Double) -> Double {
        let grid: Double = quantum.beats
        // The tiny value keeps a beat that is exactly on the line from being pushed to the next one by rounding.
        return ((beat + lead) / grid - 1e-9).rounded(.up) * grid
    }

    /// Where to go on after the players had to stop: the next loop start that was not heard yet.
    public static func restartBase(after beat: Double) -> Double {
        let loop = Double(Bed.beatsPerLoop)
        return (max(0, beat) / loop - 1e-9).rounded(.up) * loop
    }

    /// Bar number from 0, for effects that change every bar.
    public static func bar(of beat: Double) -> Int { Int((beat / Double(Bed.beatsPerBar)).rounded(.down)) }
}

/// Makes the beat for the pictures monotonic. Two clock reads can disagree by a fraction of a millisecond, and a character
/// that moves back by a pixel looks nervous. A real jump (restart, interruption) goes through.
public struct BeatSmoother: Sendable {
    private var last: Double?
    /// Backward steps smaller than this are noise.
    private let tolerance: Double

    public init(tolerance: Double = 0.25) { self.tolerance = tolerance }

    public mutating func smooth(_ beat: Double) -> Double {
        guard let previous = last, beat < previous, previous - beat < tolerance else {
            last = beat
            return beat
        }
        return previous
    }

    public mutating func reset() { last = nil }
}
