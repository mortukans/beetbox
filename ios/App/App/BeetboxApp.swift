import SwiftUI

@main
struct BeetboxApp: App {
    @State private var services = AppServices()

    var body: some Scene {
        WindowGroup {
            RootView()
                .environment(services)
                .environment(services.store)
                .environment(services.ads)
                .tint(Theme.beet)
        }
    }
}
