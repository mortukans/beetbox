import Foundation

/// `loops.json` as written by the sound designer. Field names follow the file, see `audio/CONTRACT.md`.
public struct LoopCatalog: Decodable, Sendable {
    public struct Master: Decodable, Sendable {
        public let preGainDB: Double
        public let ceilingDBTP: Double

        enum CodingKeys: String, CodingKey {
            case preGainDB = "pre_gain_db"
            case ceilingDBTP = "ceiling_dbtp"
        }
    }

    public struct Effects: Decodable, Sendable {
        public let build: String
        public let drop: String
    }

    public struct Garden: Decodable, Sendable {
        public let id: String
        public let tempo: Double
        public let samplesPerLoop: Int
        public let fx: Effects
        public let loops: [Loop]

        enum CodingKeys: String, CodingKey {
            case id, tempo, fx, loops
            case samplesPerLoop = "samples_per_loop"
        }
    }

    public struct Loop: Decodable, Sendable {
        public let character: String
        public let variation: Int
        public let file: String
        public let channels: Int
        public let energy64: [Double]
        public let mouth: [Mouth]
        public let hits: [Hit]
    }

    /// Time in seconds from the start of the loop.
    public struct Mouth: Decodable, Sendable {
        public let t: Double
        public let d: Double
        public let shape: String
        public let open: Double
    }

    public struct Hit: Decodable, Sendable {
        public let t: Double
        public let v: Double
        public let kind: String
        public let who: Int?
        public let note: Double?
    }

    public struct Sound: Decodable, Sendable {
        public let id: String
        public let file: String
    }

    public let sampleRate: Double
    public let master: Master
    public let gardens: [Garden]
    public let ui: [Sound]

    enum CodingKeys: String, CodingKey {
        case master, gardens, ui
        case sampleRate = "sample_rate"
    }

    public static func load(from data: Data) throws -> LoopCatalog { try JSONDecoder().decode(LoopCatalog.self, from: data) }

    public func garden(_ id: GardenID) -> Garden? { gardens.first { $0.id == id.rawValue } }

    public func transport(for id: GardenID) -> Transport? {
        guard let garden = self.garden(id), garden.samplesPerLoop > 0 else { return nil }
        return Transport(loopFrames: garden.samplesPerLoop, sampleRate: sampleRate)
    }
}

extension LoopCatalog.Garden {
    /// - Parameter voice: 0 to 2. The file counts from 1.
    public func loop(_ role: Role, _ voice: Int) -> LoopCatalog.Loop? {
        loops.first { $0.character == role.soundID && $0.variation == voice + 1 }
    }
}

/// The four mouth pictures.
public enum MouthShape: UInt8, Sendable {
    case smile, m, a, o

    init(name: String) {
        switch name {
        case "a": self = .a
        case "o": self = .o
        case "smile": self = .smile
        default: self = .m
        }
    }
}

/// Everything the picture of one loop needs, laid out in a fixed grid over four bars. Reading it costs one array access
/// and no memory, because it happens for seven vegetables in every frame.
public struct LoopTrack: Sendable {
    public static let stepsPerBeat = 32
    public static let stepCount = stepsPerBeat * Bed.beatsPerLoop
    /// Heads of the pea, kernels of the corn, drumsticks of the beet.
    public static let laneCount = 4

    private var energy: [Float]
    private var flow: [Float]
    private var shapes: [MouthShape]
    private var openness: [Float]
    private var lanes: [[Float]]

    /// A loop without a sound: quiet, smiling.
    public init() {
        energy = Array(repeating: 0, count: 64)
        flow = energy
        shapes = Array(repeating: .smile, count: Self.stepCount)
        openness = Array(repeating: 0, count: Self.stepCount)
        lanes = Array(repeating: Array(repeating: 0, count: Self.stepCount), count: Self.laneCount)
    }

    public init(loop: LoopCatalog.Loop, role: Role, secondsPerBeat: Double) {
        self.init()
        if loop.energy64.count == 64 { energy = loop.energy64.map { Float(min(max($0, 0), 1)) } }
        flow = Self.smoothed(energy)
        fillMouth(loop.mouth, secondsPerBeat: secondsPerBeat)
        fillLanes(loop.hits, role: role, secondsPerBeat: secondsPerBeat)
    }

    /// Average with a triangle of one beat to both sides, around the seam.
    private static func smoothed(_ values: [Float]) -> [Float] {
        let count: Int = values.count
        return values.indices.map { (index: Int) -> Float in
            var sum: Float = 0
            for offset in -3 ... 3 { sum += values[(index + offset + count) % count] * Float(4 - abs(offset)) }
            return sum / 16
        }
    }

    private mutating func fillMouth(_ events: [LoopCatalog.Mouth], secondsPerBeat: Double) {
        guard !events.isEmpty else { return }
        // Short gaps between notes keep the lips closed, longer rests become a smile.
        var taken: [Bool] = Array(repeating: false, count: Self.stepCount)
        for event in events {
            let first = Int((event.t / secondsPerBeat * Double(Self.stepsPerBeat)).rounded())
            let length = max(2, Int((event.d / secondsPerBeat * Double(Self.stepsPerBeat)).rounded()))
            for offset in 0 ..< min(length, Self.stepCount) {
                let step: Int = (first + offset) % Self.stepCount
                shapes[step] = MouthShape(name: event.shape)
                openness[step] = Float(min(max(event.open, 0), 1))
                taken[step] = true
            }
        }
        closeShortGaps(taken)
    }

    private mutating func closeShortGaps(_ taken: [Bool]) {
        let longest: Int = Self.stepsPerBeat / 2
        guard let anchor = taken.firstIndex(of: true) else { return }
        var gap: [Int] = []
        // One lap from a sung step, so a gap across the seam is seen as one.
        for offset in 0 ... Self.stepCount {
            let step: Int = (anchor + offset) % Self.stepCount
            if taken[step] {
                if gap.count <= longest { for index in gap { shapes[index] = .m } }
                gap.removeAll(keepingCapacity: true)
            } else {
                gap.append(step)
            }
        }
    }

    private mutating func fillLanes(_ hits: [LoopCatalog.Hit], role: Role, secondsPerBeat: Double) {
        let notes: [Double] = Array(Set(hits.compactMap(\.note))).sorted()
        let fadeSteps: Double = Double(Self.stepsPerBeat) * 0.22
        for (number, hit) in hits.enumerated() {
            let lane: Int = Self.lane(of: hit, number: number, role: role, notes: notes)
            let first = Int((hit.t / secondsPerBeat * Double(Self.stepsPerBeat)).rounded())
            for offset in 0 ..< Self.stepsPerBeat {
                let step: Int = (first + offset) % Self.stepCount
                let value = Float(min(max(hit.v, 0), 1) * exp(-Double(offset) / fadeSteps))
                lanes[lane][step] = max(lanes[lane][step], value)
            }
        }
    }

    /// Which head, kernel or stick a hit belongs to.
    static func lane(of hit: LoopCatalog.Hit, number: Int, role: Role, notes: [Double]) -> Int {
        switch role {
        case .pea: return min(max(hit.who ?? number % 3, 0), 2)
        case .corn:
            guard let note = hit.note, let rank = notes.firstIndex(of: note) else { return number % laneCount }
            return rank % laneCount
        case .beet:
            if hit.kind.hasPrefix("kick") { return 0 }
            return hit.kind.hasPrefix("snare") || hit.kind.hasPrefix("clap") || hit.kind.hasPrefix("rim") ? 1 : 2
        // The last lane is kept for hot air, so the picture can let it out at the right moment.
        default: return hit.kind == "steam" ? laneCount - 1 : number % 2
        }
    }

    // MARK: Reading

    private static func wrapped(_ beat: Double) -> Double {
        let loop = Double(Bed.beatsPerLoop)
        let rest: Double = beat.truncatingRemainder(dividingBy: loop)
        return rest < 0 ? rest + loop : rest
    }

    private static func step(_ beat: Double) -> Int { min(stepCount - 1, Int(wrapped(beat) * Double(stepsPerBeat))) }

    /// Loudness from 0 to 1, smooth between the sixteenths.
    public func energy(at beat: Double) -> Double { Self.read(energy, at: beat) }
    /// Loudness of the surrounding two beats, for movements that should not jerk.
    public func flow(at beat: Double) -> Double { Self.read(flow, at: beat) }

    private static func read(_ values: [Float], at beat: Double) -> Double {
        let position: Double = wrapped(beat) * 4
        let index = min(63, Int(position))
        let fraction = Float(position - Double(index))
        return Double(values[index] + (values[(index + 1) % 64] - values[index]) * fraction)
    }

    public func mouth(at beat: Double) -> MouthShape { shapes[Self.step(beat)] }
    public func openness(at beat: Double) -> Double { Double(openness[Self.step(beat)]) }
    /// 1 on a hit, then fading within a quarter of a beat.
    public func hit(lane: Int, at beat: Double) -> Double { Double(lanes[lane][Self.step(beat)]) }
}
