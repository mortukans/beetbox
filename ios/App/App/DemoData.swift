import BeetboxCore
import Foundation

/// Content for UI tests and store pictures.
@MainActor
enum DemoData {
    /// A drawer of its own, emptied at every start, so a test never changes the real settings.
    static let defaults: UserDefaults = {
        let name = "beetbox.demo"
        guard let drawer = UserDefaults(suiteName: name) else { return .standard }
        drawer.removePersistentDomain(forName: name)
        return drawer
    }()

    /// Full bed for the pictures of the stage.
    static let bands: [GardenID: String] = [.morning: "B1m:g1.c0.e0.h2.d1.a0.b1", .night: "B1n:f0.b1.e1.g0.c0.a2.d2", .greenhouse: "B1g:e0.f1.b0.g1.c2.d0.a1"]

    static func mix(for garden: GardenID) -> Mix? { bands[garden].flatMap { Mix(code: $0) } }

    #if DEBUG
    static func fill(settings: AppSettings, library: MixLibrary) {
        let now = Date()
        let day: TimeInterval = 24 * 3600
        if !LaunchOptions.noMixes { addMixes(to: library, now: now, day: day) }
        settings.foundCombos = [
            "morning_1": now.addingTimeInterval(-6 * day), "morning_2": now.addingTimeInterval(-3 * day),
            "night_1": now.addingTimeInterval(-2 * day), "greenhouse_1": now.addingTimeInterval(-day)
        ]
        settings.passEnds = LaunchOptions.noPass ? nil : now.addingTimeInterval(20 * 3600)
    }

    private static func addMixes(to library: MixLibrary, now: Date, day: TimeInterval) {
        if let greenhouse = mix(for: .greenhouse) { library.add(greenhouse, name: String(localized: "Tomatoes in space"), now: now.addingTimeInterval(-6 * day)) }
        if let night = Mix(code: "B1n:-.b0.-.e1.c1.a0.d2") { library.add(night, name: String(localized: "Rain on the shed"), now: now.addingTimeInterval(-2 * day)) }
        if let morning = mix(for: .morning) { library.add(morning, name: String(localized: "Sunday breakfast"), now: now.addingTimeInterval(-3_000)) }
    }
    #endif
}
