import Foundation

/// A band that can be saved: garden, seven holes, loop and state of every vegetable.
public struct Mix: Equatable, Hashable, Sendable {
    public struct Slot: Equatable, Hashable, Sendable {
        public let role: Role
        public let voice: Int
        public let isPulled: Bool

        public init(role: Role, voice: Int, isPulled: Bool = false) {
            self.role = role
            self.voice = min(max(voice, 0), Bed.voicesPerRole - 1)
            self.isPulled = isPulled
        }
    }

    public let garden: GardenID
    public let slots: [Slot?]

    /// Always seven slots. A vegetable that is listed twice keeps its first place.
    public init(garden: GardenID, slots: [Slot?]) {
        self.garden = garden
        var seen: Set<Role> = []
        var clean: [Slot?] = []
        for index in 0 ..< Bed.holeCount {
            guard index < slots.count, let slot = slots[index], seen.insert(slot.role).inserted else {
                clean.append(nil)
                continue
            }
            clean.append(slot)
        }
        self.slots = clean
    }

    public var roles: [Role] { slots.compactMap { $0?.role } }
    public var isEmpty: Bool { roles.isEmpty }
    public func slot(of role: Role) -> Slot? { slots.compactMap { $0 }.first { $0.role == role } }

    /// The same mix without vegetables that are locked for this person.
    public func limited(to allowed: Set<Role>) -> Mix {
        Mix(garden: garden, slots: slots.map { (slot: Slot?) -> Slot? in
            guard let slot, allowed.contains(slot.role) else { return nil }
            return slot
        })
    }

    // MARK: Code

    static let codeVersion = "B1"

    /// Short text form for the database, for example `B1m:a0.-.c2x.-.-.-.-`. Letter = vegetable, digit = loop, x = pulled.
    public var code: String {
        let parts: [String] = slots.map { slot in
            guard let slot else { return "-" }
            let letter = Character(UnicodeScalar(UInt8(97 + slot.role.index)))
            return "\(letter)\(slot.voice)" + (slot.isPulled ? "x" : "")
        }
        return Self.codeVersion + String(garden.letter) + ":" + parts.joined(separator: ".")
    }

    /// Nil for anything that is not exactly the form above.
    public init?(code: String) {
        let halves: [Substring] = code.split(separator: ":", omittingEmptySubsequences: false)
        guard halves.count == 2, halves[0].count == 3, halves[0].hasPrefix(Self.codeVersion),
              let letter = halves[0].last, let garden = GardenID.allCases.first(where: { $0.letter == letter }) else { return nil }
        let parts: [Substring] = halves[1].split(separator: ".", omittingEmptySubsequences: false)
        guard parts.count == Bed.holeCount else { return nil }
        var slots: [Slot?] = []
        var seen: Set<Role> = []
        for part in parts {
            if part == "-" {
                slots.append(nil)
                continue
            }
            let characters: [Character] = Array(part)
            guard characters.count == 2 || (characters.count == 3 && characters[2] == "x"),
                  let ascii = characters[0].asciiValue, ascii >= 97, let role = Role.at(Int(ascii) - 97),
                  let voice = characters[1].wholeNumberValue, voice < Bed.voicesPerRole,
                  seen.insert(role).inserted else { return nil }
            slots.append(Slot(role: role, voice: voice, isPulled: characters.count == 3))
        }
        self.init(garden: garden, slots: slots)
    }
}

/// Small, fast and the same on every device. Not for secrets.
public struct SplitMix64: RandomNumberGenerator, Sendable {
    private var state: UInt64

    public init(seed: UInt64) { state = seed }

    public mutating func next() -> UInt64 {
        state &+= 0x9E37_79B9_7F4A_7C15
        var z: UInt64 = state
        z = (z ^ (z >> 30)) &* 0xBF58_476D_1CE4_E5B9
        z = (z ^ (z >> 27)) &* 0x94D0_49BB_1331_11EB
        return z ^ (z >> 31)
    }

    /// 0 to `count` - 1. Written out, because the standard library does not promise the same numbers in every version.
    public mutating func below(_ count: Int) -> Int { Int(next() % UInt64(max(1, count))) }

    public mutating func shuffled<T>(_ items: [T]) -> [T] {
        var result: [T] = items
        for index in stride(from: result.count - 1, to: 0, by: -1) { result.swapAt(index, below(index + 1)) }
        return result
    }
}

/// Shake the phone, get a band. There is always a rhythm, the bass and something with a melody.
public enum SurpriseMix {
    /// - Parameter previous: this band never comes out again, so a shake always changes something.
    public static func make(garden: GardenID, allowed: Set<Role>, seed: UInt64, avoiding previous: Mix? = nil) -> Mix {
        var random = SplitMix64(seed: seed)
        var mix: Mix = draw(garden: garden, allowed: allowed, random: &random)
        var tries = 0
        while mix == previous && tries < 8 {
            mix = draw(garden: garden, allowed: allowed, random: &random)
            tries += 1
        }
        return mix
    }

    private static func draw(garden: GardenID, allowed: Set<Role>, random: inout SplitMix64) -> Mix {
        let available: [Role] = Role.allCases.filter { allowed.contains($0) }
        var picked: [Role] = []
        for duty in [Duty.rhythm, .bass, .melody] {
            let candidates: [Role] = available.filter { $0.duty == duty }
            if !candidates.isEmpty { picked.append(candidates[random.below(candidates.count)]) }
        }
        // Four to seven singers, a full bed is rare.
        let sizes: [Int] = [4, 5, 5, 6, 6, 7]
        let size: Int = min(sizes[random.below(sizes.count)], available.count, Bed.holeCount)
        let rest: [Role] = random.shuffled(available.filter { !picked.contains($0) })
        picked += rest.prefix(max(0, size - picked.count))
        var slots: [Mix.Slot?] = Array(repeating: nil, count: Bed.holeCount)
        let order: [Int] = random.shuffled(Array(0 ..< Bed.holeCount))
        for (role, hole) in zip(picked, order) {
            slots[hole] = Mix.Slot(role: role, voice: random.below(Bed.voicesPerRole))
        }
        return Mix(garden: garden, slots: slots)
    }
}
