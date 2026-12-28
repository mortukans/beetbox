import BeetboxCore
import Foundation
import Observation

/// Everything small that has to survive a restart, kept in UserDefaults.
@MainActor
@Observable
final class AppSettings {
    /// Answer to the age question. Only the bracket, never the year. Nil until somebody answered.
    var ageBracket: AgeBracket? = nil { didSet { defaults.set(ageBracket?.rawValue, forKey: Key.age) } }
    /// Step of the guided first seed. 3 = finished.
    var guideStep: Int = 0 { didSet { defaults.set(guideStep, forKey: Key.guide) } }
    var followsSilentSwitch: Bool = false { didSet { defaults.set(followsSilentSwitch, forKey: Key.silent) } }
    var mixesWithOthers: Bool = false { didSet { defaults.set(mixesWithOthers, forKey: Key.others) } }
    var gardenSounds: Bool = true { didSet { defaults.set(gardenSounds, forKey: Key.sounds) } }
    var haptics: Bool = true { didSet { defaults.set(haptics, forKey: Key.haptics) } }
    /// Moves the garden a little when the phone is tilted.
    var tilt: Bool = true { didSet { defaults.set(tilt, forKey: Key.tilt) } }
    /// Up to two quiet reminders after some days away. Only once iOS allows notifications.
    var reminders: Bool = true { didSet { defaults.set(reminders, forKey: Key.reminders) } }
    var takeLength: TakeLength = .short { didSet { defaults.set(takeLength.rawValue, forKey: Key.take) } }
    var lastGarden: GardenID = .morning { didSet { defaults.set(lastGarden.rawValue, forKey: Key.garden) } }
    /// End of a Greenhouse visit earned with an ad.
    var passEnds: Date? = nil { didSet { defaults.set(passEnds, forKey: Key.pass) } }
    /// Mix slots earned with ads. They stay.
    var extraMixes: Int = 0 { didSet { defaults.set(extraMixes, forKey: Key.slots) } }
    /// Sound files earned with ads and not used yet.
    var songCredits: Int = 0 { didSet { defaults.set(songCredits, forKey: Key.credits) } }
    /// Pages of the Garden Diary: id of the combination and the day it was found.
    var foundCombos: [String: Date] = [:] { didSet { defaults.set(foundCombos, forKey: Key.combos) } }
    /// Last band of every garden as mix code, to bring it back.
    var lastBands: [String: String] = [:] { didSet { defaults.set(lastBands, forKey: Key.bands) } }

    @ObservationIgnored private let defaults: UserDefaults

    private enum Key {
        static let age = "settings.ageBracket", guide = "settings.guide", silent = "settings.silentSwitch", others = "settings.mixesWithOthers"
        static let sounds = "settings.gardenSounds", haptics = "settings.haptics", tilt = "settings.tilt", reminders = "settings.reminders", take = "settings.takeLength"
        static let garden = "settings.garden", pass = "access.greenhousePass", slots = "access.extraMixes", credits = "access.songCredits"
        static let combos = "diary.found", bands = "stage.lastBands"
    }

    init(defaults: UserDefaults = .standard) {
        self.defaults = defaults
        ageBracket = AgeBracket(rawValue: defaults.string(forKey: Key.age) ?? "")
        guideStep = defaults.integer(forKey: Key.guide)
        followsSilentSwitch = defaults.bool(forKey: Key.silent)
        mixesWithOthers = defaults.bool(forKey: Key.others)
        gardenSounds = defaults.object(forKey: Key.sounds) as? Bool ?? true
        haptics = defaults.object(forKey: Key.haptics) as? Bool ?? true
        tilt = defaults.object(forKey: Key.tilt) as? Bool ?? true
        reminders = defaults.object(forKey: Key.reminders) as? Bool ?? true
        takeLength = TakeLength(rawValue: defaults.integer(forKey: Key.take)) ?? .short
        lastGarden = GardenID(rawValue: defaults.string(forKey: Key.garden) ?? "") ?? .morning
        passEnds = defaults.object(forKey: Key.pass) as? Date
        extraMixes = defaults.integer(forKey: Key.slots)
        songCredits = defaults.integer(forKey: Key.credits)
        foundCombos = defaults.dictionary(forKey: Key.combos) as? [String: Date] ?? [:]
        lastBands = defaults.dictionary(forKey: Key.bands) as? [String: String] ?? [:]
    }

    var soundBehaviour: SoundBehaviour { SoundBehaviour(followsSilentSwitch: followsSilentSwitch, mixesWithOthers: mixesWithOthers) }
    var isGuiding: Bool { guideStep < 3 }

    func access(isPro: Bool) -> Access { Access(isPro: isPro, passEnds: passEnds, extraMixes: extraMixes) }

    /// Writes a page of the diary. Returns true when it is a new one.
    func remember(combo id: Combo.ID, now: Date) -> Bool {
        guard foundCombos[id] == nil else { return false }
        foundCombos[id] = now
        return true
    }
}
