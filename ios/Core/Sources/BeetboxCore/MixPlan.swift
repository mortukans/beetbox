import Foundation

/// How long before the grid line a change of volume starts and ends, in beats. The change is over just before the line,
/// so the first drum hit after it is heard in full and the last note before it is not cut into.
public struct FadeWindow: Equatable, Sendable {
    public let start: Double
    public let end: Double

    public init(start: Double, end: Double) {
        self.start = start
        self.end = end
    }

    public static let startSeconds = 0.042
    public static let endSeconds = 0.010

    public init(transport: Transport) {
        self.init(start: transport.beats(seconds: Self.startSeconds), end: transport.beats(seconds: Self.endSeconds))
    }

    /// 0 before the change, 1 from the end of the window on.
    func progress(at beat: Double, change: Double) -> Double {
        let from: Double = change - start
        let to: Double = change - end
        if beat <= from { return 0 }
        if beat >= to { return 1 }
        return (beat - from) / (to - from)
    }
}

/// Volume of one thing over time: a list of moments from which a new value holds.
public struct GainLane: Equatable, Sendable {
    public struct Point: Equatable, Sendable {
        public let beat: Double
        public let value: Double
    }

    public private(set) var points: [Point]

    /// Starts with a value that has always been there.
    public init(value: Double = 0) { points = [Point(beat: -.greatestFiniteMagnitude, value: value)] }

    /// The value after everything that is planned.
    public var target: Double { points.last?.value ?? 0 }

    /// Plans `value` from `beat` on and forgets everything that was planned for that beat or later.
    public mutating func set(_ value: Double, at beat: Double) {
        points.removeAll { $0.beat >= beat }
        if points.last?.value != value { points.append(Point(beat: beat, value: value)) }
    }

    /// Volume at a beat, with a short fade in front of every point.
    public func value(at beat: Double, fade: FadeWindow) -> Double {
        var result: Double = points.first?.value ?? 0
        for point in points.dropFirst() {
            let progress: Double = fade.progress(at: beat, change: point.beat)
            if progress <= 0 { break }
            result += (point.value - result) * progress
        }
        return result
    }

    /// Removes moments that are over. Keeps the last one before `beat`.
    public mutating func forget(before beat: Double) {
        guard let keep = points.lastIndex(where: { $0.beat <= beat }), keep > 0 else { return }
        points.removeFirst(keep)
    }
}

/// Everything the audio engine needs to know: which loop of which vegetable is open when, and the watering effect.
/// Pure data. The live engine and the offline export ask it the same question, "how loud at beat x", so they sound the same.
public struct MixPlan: Equatable, Sendable {
    /// One lane per vegetable and loop. All loops always run, these lanes decide which one is heard.
    private var voices: [GainLane]
    /// One lane per vegetable: closed while it is pulled into the soil, silenced by a solo or gone.
    private var gates: [GainLane]
    public private(set) var water: WaterRun?

    public init() {
        voices = Array(repeating: GainLane(), count: Role.allCases.count * Bed.voicesPerRole)
        gates = Array(repeating: GainLane(), count: Role.allCases.count)
    }

    static func lane(_ role: Role, _ voice: Int) -> Int { role.index * Bed.voicesPerRole + voice }

    /// Volume of one loop inside its vegetable, 0 to 1. Goes to the player node.
    public func voiceGain(role: Role, voice: Int, at beat: Double, fade: FadeWindow) -> Double {
        voices[Self.lane(role, voice)].value(at: beat, fade: fade)
    }

    /// Volume of a vegetable, 0 to 1. Goes to its mixer node.
    public func gateGain(role: Role, at beat: Double, fade: FadeWindow) -> Double {
        gates[role.index].value(at: beat, fade: fade)
    }

    /// What is heard of a loop: both volumes together.
    public func gain(role: Role, voice: Int, at beat: Double, fade: FadeWindow) -> Double {
        gateGain(role: role, at: beat, fade: fade) * voiceGain(role: role, voice: voice, at: beat, fade: fade)
    }

    mutating func choose(voice: Int, of role: Role, at beat: Double) {
        for candidate in 0 ..< Bed.voicesPerRole {
            voices[Self.lane(role, candidate)].set(candidate == voice ? 1 : 0, at: beat)
        }
    }

    mutating func setGate(_ isOpen: Bool, of role: Role, at beat: Double) { gates[role.index].set(isOpen ? 1 : 0, at: beat) }

    func gateTarget(of role: Role) -> Bool { gates[role.index].target > 0 }

    mutating func setWater(_ run: WaterRun?) { water = run }

    /// Drops what is over, so the lists stay short in a long session.
    public mutating func forget(before beat: Double) {
        for index in voices.indices { voices[index].forget(before: beat) }
        for index in gates.indices { gates[index].forget(before: beat) }
        if let water, water.end < beat { self.water = nil }
    }
}
