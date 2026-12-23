import BeetboxCore
import SwiftUI

/// Jumps straight to a screen for the UI tests and the store pictures. `-screen <name>`, names in docs/ARCHITECTURE.md.
@MainActor
enum DebugScreens {
    /// Page of the home screen that a launch argument asks for.
    static var homeTab: HomeView.Tab {
        switch LaunchOptions.screen {
        case "mixes": return .mixes
        case "diary": return .diary
        case "settings": return .settings
        default: return .gardens
        }
    }

    /// Returns true when it took over the start of the app.
    static func open(_ app: AppServices) -> Bool {
        guard let name = LaunchOptions.screen else { return false }
        switch name {
        case "morning", "night", "greenhouse":
            if let garden = GardenID(rawValue: name) { app.enter(garden) }
        case "mixes", "diary", "settings", "gardens": break
        case "paywall": later { app.open(.paywall) }
        case "age": later { app.open(.age) }
        case "changeAge": later { app.open(.changeAge) }
        default: return false
        }
        return true
    }

    /// The window has to be on screen before anything can be presented on it.
    private static func later(_ action: @escaping @MainActor () -> Void) {
        Task {
            try? await Task.sleep(for: .milliseconds(900))
            action()
        }
    }
}
