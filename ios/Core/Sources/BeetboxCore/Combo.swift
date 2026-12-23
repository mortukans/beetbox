import Foundation

/// One of the nine secret combinations.
public struct Combo: Equatable, Sendable, Identifiable {
    /// Same id as the picture `diary_<id>` and the texts.
    public typealias ID = String

    public struct Part: Equatable, Sendable {
        public let role: Role
        /// Loop 0 to 2, or nil when any loop will do.
        public let voice: Int?

        public init(role: Role, voice: Int?) {
            self.role = role
            self.voice = voice
        }
    }

    public let id: ID
    public let garden: GardenID
    public let parts: [Part]
    /// Number of vegetables that have to sing together, for the combo with the full bed.
    public let minimumSingers: Int

    init(_ garden: GardenID, _ number: Int, _ parts: [(Role, Int?)], minimumSingers: Int = 0) {
        id = "\(garden.rawValue)_\(number)"
        self.garden = garden
        self.parts = parts.map { Part(role: $0.0, voice: $0.1) }
        self.minimumSingers = minimumSingers
    }

    /// First combo of each garden: easy. Second: one loop has to be right. Third: a real find.
    /// Both first combos of Night Soil can be found with the five free vegetables.
    public static let all: [Combo] = [
        Combo(.morning, 1, [(.beet, nil), (.carrot, nil), (.corn, nil)]),
        Combo(.morning, 2, [(.onion, 1), (.aubergine, nil), (.mushroom, nil)]),
        Combo(.morning, 3, [(.beet, 2), (.pea, 2), (.chili, 2)]),
        Combo(.night, 1, [(.pea, nil), (.carrot, nil), (.onion, nil)]),
        Combo(.night, 2, [(.beet, nil), (.onion, 2), (.corn, 1)]),
        Combo(.night, 3, [(.aubergine, 1), (.chili, nil), (.mushroom, 2)]),
        Combo(.greenhouse, 1, [(.beet, nil), (.corn, nil), (.aubergine, nil)]),
        Combo(.greenhouse, 2, [(.pea, nil), (.carrot, 2), (.chili, 1)]),
        Combo(.greenhouse, 3, [], minimumSingers: Bed.holeCount)
    ]

    public static func combo(id: ID) -> Combo? { all.first { $0.id == id } }
    public static func combos(in garden: GardenID) -> [Combo] { all.filter { $0.garden == garden } }

    /// Extra singers do not hurt.
    public func matches(_ singers: [ComboTracker.Singer]) -> Bool {
        guard singers.count >= minimumSingers else { return false }
        return parts.allSatisfy { part in
            singers.contains { $0.role == part.role && (part.voice == nil || part.voice == $0.voice) }
        }
    }
}

/// The short performance after a find.
public struct ComboShow: Equatable, Sendable {
    public static let beats = 16.0

    public let combo: Combo.ID
    public let start: Double

    public var end: Double { start + Self.beats }

    /// 0 outside, rises in one beat and falls in the last two, 1 in between.
    public func glow(at beat: Double) -> Double {
        guard beat >= start, beat < end else { return 0 }
        return min(1, min(beat - start, (end - beat) / 2))
    }
}

/// Watches the band and starts a show when a combination has been held for a whole bar.
public struct ComboTracker: Equatable, Sendable {
    public struct Singer: Equatable, Hashable, Sendable {
        public let role: Role
        public let voice: Int

        public init(role: Role, voice: Int) {
            self.role = role
            self.voice = voice
        }
    }

    /// Time a combination has to stand before its show starts.
    public static let holdBeats = 4.0

    /// Beat since which each combination is complete.
    private var since: [Combo.ID: Double] = [:]
    /// Combinations whose show was already played since they were last broken up.
    private var done: Set<Combo.ID> = []

    public init() {}

    /// Returns a show that starts now, at most one at a time. The hardest combination wins.
    public mutating func update(garden: GardenID, singers: [Singer], beat: Double, isShowRunning: Bool) -> ComboShow? {
        var found: Combo?
        for combo in Combo.combos(in: garden) {
            guard combo.matches(singers) else {
                since[combo.id] = nil
                done.remove(combo.id)
                continue
            }
            let start: Double = since[combo.id] ?? beat.rounded(.down)
            since[combo.id] = start
            if beat - start >= Self.holdBeats && !done.contains(combo.id) { found = combo }
        }
        guard let found, !isShowRunning else { return nil }
        done.insert(found.id)
        return ComboShow(combo: found.id, start: beat.rounded(.down))
    }
}
