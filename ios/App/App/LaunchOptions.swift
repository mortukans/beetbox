import Foundation

/// Launch arguments for UI tests and store screenshots. Ignored in release builds,
/// except `-noAds`, which only ever hides ads and is read by `Ads`.
enum LaunchOptions {
    /// Three saved mixes, four found pages, a band on the stage. Nothing is written to the real database.
    static let demoData = has("-demoData")
    /// With `-demoData`: the bed stays empty.
    static let emptyStage = has("-emptyStage")
    /// With `-demoData`: no running visit to the Greenhouse.
    static let noPass = has("-noPass")
    /// With `-demoData`: no saved mixes.
    static let noMixes = has("-noMixes")
    /// Shows what happens when the sounds of a garden cannot be read.
    static let failSound = has("-failSound")
    /// Skips the guided first seed and answers the age question with "sixteen or older".
    static let skipOnboarding = has("-skipOnboarding")
    /// With `-skipOnboarding`: answers the age question with "under sixteen".
    static let asChild = has("-asChild")
    /// Never asks for notification permission, for UI tests (the system alert would cover the screen).
    static let noReminders = has("-noReminders")
    /// Name of a screen, see docs/ARCHITECTURE.md.
    static let screen: String? = value(after: "-screen")

    private static func has(_ name: String) -> Bool {
        #if DEBUG
        return ProcessInfo.processInfo.arguments.contains(name)
        #else
        return false
        #endif
    }

    private static func value(after name: String) -> String? {
        #if DEBUG
        let arguments: [String] = ProcessInfo.processInfo.arguments
        guard let index = arguments.firstIndex(of: name), index + 1 < arguments.count else { return nil }
        return arguments[index + 1]
        #else
        return nil
        #endif
    }
}
