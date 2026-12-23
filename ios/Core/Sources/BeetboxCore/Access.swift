import Foundation

/// Who may use what. Everything else in the app asks here and nowhere else.
public struct Access: Equatable, Sendable {
    public static let freeMixes = 3
    /// Length of the Greenhouse visit earned with an ad.
    public static let passDuration: TimeInterval = 24 * 3600
    /// The free part of the band in Night Soil.
    public static let freeNightRoles: Set<Role> = [.beet, .pea, .carrot, .onion, .corn]

    public let isPro: Bool
    /// End of an earned Greenhouse visit.
    public let passEnds: Date?
    /// Mix slots earned with ads.
    public let extraMixes: Int

    public init(isPro: Bool, passEnds: Date?, extraMixes: Int) {
        self.isPro = isPro
        self.passEnds = passEnds
        self.extraMixes = max(0, extraMixes)
    }

    /// A pass that ends further away than its full length comes from a changed clock and does not count.
    public func hasPass(now: Date) -> Bool {
        guard let passEnds else { return false }
        let left: TimeInterval = passEnds.timeIntervalSince(now)
        return left > 0 && left <= Self.passDuration
    }

    public func canEnter(_ garden: GardenID, now: Date) -> Bool {
        garden != .greenhouse || isPro || hasPass(now: now)
    }

    public func roles(in garden: GardenID) -> Set<Role> {
        garden == .night && !isPro ? Self.freeNightRoles : Set(Role.allCases)
    }

    /// Mixes that are already saved always stay, also after Pro has ended.
    public func canSaveMix(existing: Int) -> Bool { isPro || existing < Self.freeMixes + extraMixes }

    public func freeSpots(existing: Int) -> Int? { isPro ? nil : max(0, Self.freeMixes + extraMixes - existing) }
}

/// The only thing that is remembered from the age question.
public enum AgeBracket: String, Codable, Sendable {
    case underSixteen, sixteenOrOlder

    /// Years offered on the wheel, newest first.
    public static func years(now: Date, calendar: Calendar) -> [Int] {
        let current: Int = calendar.component(.year, from: now)
        return Array((current - 110 ... current).reversed())
    }

    /// Without a month nobody knows whether the birthday has been. In doubt the younger age counts.
    public init(birthYear: Int, now: Date, calendar: Calendar) {
        let current: Int = calendar.component(.year, from: now)
        let certainAge: Int = current - birthYear - 1
        self = certainAge >= 16 ? .sixteenOrOlder : .underSixteen
    }
}

/// A multiplication that children who cannot read a paywall cannot solve either.
public struct GrownUpCheck: Equatable, Sendable {
    public let left: Int
    public let right: Int

    public init(seed: UInt64) {
        var random = SplitMix64(seed: seed)
        left = 12 + random.below(8)
        right = 6 + random.below(4)
    }

    public var answer: Int { left * right }

    public func accepts(_ text: String) -> Bool { Int(text.trimmingCharacters(in: .whitespaces)) == answer }
}

/// Counts how long somebody has really played, for the one place where a full-screen ad may follow.
public struct PlaySession: Equatable, Sendable {
    /// Leaving the stage earlier than this never shows an ad.
    public static let minimumForAd: TimeInterval = 180

    public private(set) var played: TimeInterval = 0
    private var runningSince: TimeInterval?

    public init() {}

    /// Times are seconds of a clock that does not jump, for example the system uptime.
    public mutating func setPlaying(_ isPlaying: Bool, at time: TimeInterval) {
        if let since = runningSince { played += max(0, time - since) }
        runningSince = isPlaying ? time : nil
    }

    public func total(at time: TimeInterval) -> TimeInterval { played + (runningSince.map { max(0, time - $0) } ?? 0) }
    public func allowsAd(at time: TimeInterval) -> Bool { total(at: time) >= Self.minimumForAd }
}
