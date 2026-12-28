import SwiftUI

/// The open garden, or the home screen when none is open.
struct RootView: View {
    @Environment(AppServices.self) private var app
    @Environment(Store.self) private var store
    @Environment(\.scenePhase) private var scenePhase
    @State private var didStart = false
    @State private var showsHome = false

    var body: some View {
        ZStack {
            Theme.night.ignoresSafeArea()
            if let stage = app.stage {
                StageView(model: stage).id(ObjectIdentifier(stage)).transition(.opacity)
            } else if showsHome {
                HomeView(tab: DebugScreens.homeTab).transition(.opacity)
            }
        }
        .animation(.easeInOut(duration: 0.35), value: app.stage == nil)
        .onAppear(perform: start)
        .task {
            // Entitlements first, so people with Pro never see an ad. Prices in their own task, they may take long.
            await store.refreshEntitlements()
            Task { await store.loadProducts() }
        }
        .onChange(of: store.isPro) { _, _ in app.proChanged() }
        .onChange(of: scenePhase) { _, phase in phaseChanged(phase) }
        .onChange(of: app.library.saveFailed) { _, failed in
            guard failed else { return }
            app.library.saveFailed = false
            ProblemAlert.show(
                title: String(localized: "That could not be saved"), message: String(localized: "Free some space on your iPhone and try again.")
            )
        }
    }

    private func start() {
        guard !didStart else { return }
        didStart = true
        showsHome = true
        #if DEBUG
        if DebugScreens.open(app) { return }
        #endif
        app.enterFirstGarden()
        if app.library.isTemporary {
            ProblemAlert.show(
                title: String(localized: "Your mixes could not be opened"),
                message: String(localized: "Beetbox works without them for now. Restart your iPhone, then open the app again.")
            )
        }
    }

    private func phaseChanged(_ phase: ScenePhase) {
        switch phase {
        case .background:
            app.stage?.setActive(false, inBackground: true)
            let isOn: Bool = app.settings.reminders
            Task { await app.reminders.leaving(isOn: isOn) }
        case .active:
            app.reminders.cameBack()
            // Something that covers the stage brings the band back itself when it closes.
            if app.stage?.takeResult == nil && !app.isEarning { app.stage?.setActive(true) }
            // An expired subscription is not announced by StoreKit, and the app may stay in memory for days.
            Task { await store.refreshEntitlements() }
        default: break
        }
    }
}

/// An alert that is visible above open sheets. SwiftUI would show it on the root view, underneath.
@MainActor
enum ProblemAlert {
    static func show(title: String, message: String) {
        Task {
            // Whatever is just closing should be gone first.
            try? await Task.sleep(for: .milliseconds(500))
            let alert = UIAlertController(title: title, message: message, preferredStyle: .alert)
            alert.addAction(UIAlertAction(title: String(localized: "OK"), style: .default))
            Ads.topController()?.present(alert, animated: true)
        }
    }
}
