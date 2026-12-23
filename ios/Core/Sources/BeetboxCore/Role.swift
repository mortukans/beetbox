import Foundation

/// The eight vegetables. Raw values are the ids of `rig.json` and of the picture names; the sound files say `peas` for the pea. The order is the order of the seed tray.
public enum Role: String, CaseIterable, Codable, Hashable, Sendable, Identifiable {
    case beet, pea, carrot, onion, corn, aubergine, chili, mushroom

    public var id: String { rawValue }

    /// Id in `loops.json` and stem of the sound files.
    public var soundID: String { self == .pea ? "peas" : rawValue }

    /// Position in `allCases`, used for arrays with one entry per vegetable.
    public var index: Int {
        switch self {
        case .beet: return 0
        case .pea: return 1
        case .carrot: return 2
        case .onion: return 3
        case .corn: return 4
        case .aubergine: return 5
        case .chili: return 6
        case .mushroom: return 7
        }
    }

    /// What the vegetable does for the band.
    public var duty: Duty {
        switch self {
        case .beet, .pea, .mushroom: return .rhythm
        case .carrot: return .bass
        case .onion, .corn, .aubergine, .chili: return .melody
        }
    }

    public static func at(_ index: Int) -> Role? {
        allCases.indices.contains(index) ? allCases[index] : nil
    }
}

/// The three jobs every good surprise mix needs.
public enum Duty: String, CaseIterable, Codable, Hashable, Sendable {
    case rhythm, bass, melody
}

/// The three gardens. Raw values are the ids of the sound and picture files.
public enum GardenID: String, CaseIterable, Codable, Hashable, Sendable, Identifiable {
    case morning, night, greenhouse

    public var id: String { rawValue }

    /// Letter in a mix code.
    var letter: Character {
        switch self {
        case .morning: return "m"
        case .night: return "n"
        case .greenhouse: return "g"
        }
    }
}

/// Fixed sizes of the game.
public enum Bed {
    /// Holes in the raised bed: 0 to 3 in the back row, 4 to 6 in the front row.
    public static let holeCount = 7
    /// Loops every vegetable knows.
    public static let voicesPerRole = 3
    public static let beatsPerBar = 4
    public static let barsPerLoop = 4
    public static let beatsPerLoop = 16
    /// Order in which holes are filled when a seed is tapped instead of dragged: the middle of the front row first.
    public static let fillOrder = [5, 1, 2, 4, 6, 0, 3]
}
