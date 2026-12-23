import BeetboxCore
import SwiftUI

/// Words for the things of BeetboxCore, which itself knows no language.
extension Role {
    var title: String {
        switch self {
        case .beet: return String(localized: "Beet")
        case .pea: return String(localized: "Peas")
        case .carrot: return String(localized: "Carrot")
        case .onion: return String(localized: "Onion")
        case .corn: return String(localized: "Corn")
        case .aubergine: return String(localized: "Aubergine")
        case .chili: return String(localized: "Chili")
        case .mushroom: return String(localized: "Mushroom")
        }
    }

    /// What it plays, for VoiceOver.
    var part: String {
        switch self {
        case .beet: return String(localized: "drums")
        case .pea: return String(localized: "shakers")
        case .carrot: return String(localized: "bass")
        case .onion: return String(localized: "voice")
        case .corn: return String(localized: "bells")
        case .aubergine: return String(localized: "soft chords")
        case .chili: return String(localized: "lead")
        case .mushroom: return String(localized: "odd sounds")
        }
    }
}

extension GardenID {
    var title: String {
        switch self {
        case .morning: return String(localized: "Morning Bed")
        case .night: return String(localized: "Night Soil")
        case .greenhouse: return String(localized: "Greenhouse")
        }
    }

    var mood: String {
        switch self {
        case .morning: return String(localized: "Sunny funk")
        case .night: return String(localized: "Slow beats by moonlight")
        case .greenhouse: return String(localized: "Dreamy synths under glass")
        }
    }
}

/// Name and riddle of a secret combination.
struct ComboText {
    let name: String
    let riddle: String

    init(_ id: Combo.ID) {
        switch id {
        case "morning_1":
            name = String(localized: "First light")
            riddle = String(localized: "The drummer, the orange one and the tall one full of kernels like to meet at sunrise.")
        case "morning_2":
            name = String(localized: "Onion soup")
            riddle = String(localized: "Onion sings its second tune while something purple dozes and something knocks on wood.")
        case "morning_3":
            name = String(localized: "Three threes")
            riddle = String(localized: "Beet, Peas and Chili. Count to three with each of them.")
        case "night_1":
            name = String(localized: "Moon pod")
            riddle = String(localized: "Three heads, one long root and somebody who cries easily. The night needs no more.")
        case "night_2":
            name = String(localized: "Owl alarm")
            riddle = String(localized: "Onion on its third tune, Corn on its second. Then Beet wakes the owl.")
        case "night_3":
            name = String(localized: "Compost dream")
            riddle = String(localized: "Aubergine dreams on its second tune, Mushroom wanders to its third, Chili keeps watch.")
        case "greenhouse_1":
            name = String(localized: "Warm glass")
            riddle = String(localized: "A drum, a glow and a yawn, and the windows steam up.")
        case "greenhouse_2":
            name = String(localized: "Neon vine")
            riddle = String(localized: "Carrot digs down to its third tune, Chili climbs to its second, the Peas hold the ladder.")
        default:
            name = String(localized: "Full house")
            riddle = String(localized: "Leave no hole empty.")
        }
    }
}

extension Combo {
    /// Who has to sing, for a page that was found.
    var recipe: String {
        if parts.isEmpty { return String(localized: "Seven vegetables at once") }
        let names: [String] = parts.map { (part: Part) -> String in
            guard let voice = part.voice else { return part.role.title }
            return String(localized: "\(part.role.title) on tune \(voice + 1)")
        }
        return names.formatted(.list(type: .and))
    }

    /// A band that finds this page, for "Hear it again".
    var exampleMix: Mix {
        var slots: [Mix.Slot?] = Array(repeating: nil, count: Bed.holeCount)
        let singers: [Part] = parts.isEmpty ? Role.allCases.prefix(Bed.holeCount).map { Part(role: $0, voice: 0) } : parts
        for (part, hole) in zip(singers, Bed.fillOrder) { slots[hole] = Mix.Slot(role: part.role, voice: part.voice ?? 0) }
        return Mix(garden: garden, slots: slots)
    }
}
