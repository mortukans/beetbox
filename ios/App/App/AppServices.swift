import BeetboxCore
import Observation
import SwiftUI

/// Something that needs an answer to the age question first, and a grown-up when the answer was "under sixteen".
struct Gate: Equatable {
    enum Purpose: Equatable {
        /// Just the age question, before the first ad request.
        case age
        case paywall
        case link(URL)
        case restore
        /// Just a grown-up, for something that happens after the cover is gone: sharing, ad choices, the subscription.
        case grownUp
        /// Correcting the answer to the age question.
        case changeAge
    }

    let purpose: Purpose
}

/// Rewards that can be earned with an ad.
enum Reward: Equatable { case greenhouse, mixSlot, song }

/// How asking for a rewarded ad ended.
enum RewardOutcome: Equatable { case earned, closedEarly, noAd }

@MainActor
private protocol CoverController: AnyObject {
    var hasPicture: Bool { get set }
}

/// The time and the battery are white on the picture of the paywall, as in the design. Black drowned in the violet.
private final class CoverHost<Content: View>: UIHostingController<Content>, CoverController {
    var hasPicture = false { didSet { setNeedsStatusBarAppearanceUpdate() } }
    override var preferredStatusBarStyle: UIStatusBarStyle { hasPicture ? .lightContent : .default }
}

/// The long-lived objects of the app and the few decisions that several screens share.
@MainActor
@Observable
final class AppServices {
    let settings: AppSettings
    let library: MixLibrary
    let store: Store
    let ads: Ads
    @ObservationIgnored let engine = BandEngine()
    @ObservationIgnored let haptics = Haptics()
    @ObservationIgnored let reminders = Reminders()
    @ObservationIgnored private var isLeaving = false
    /// What happens after a passed check, and who waits for the cover to be gone.
    @ObservationIgnored private var gateAction: (@MainActor () -> Void)?
    @ObservationIgnored private var didPassGate = false
    @ObservationIgnored private var gateWaiter: CheckedContinuation<Void, Never>?

    /// The open garden. Nil on the home screen.
    private(set) var stage: StageModel?
    /// True while a question, the check or the paywall covers the screen.
    private(set) var isGateOpen = false
    /// While a rewarded ad is prepared or shown the band stays quiet, also when the person leaves the app and comes back.
    @ObservationIgnored private(set) var isEarning = false
    /// Mix that is loaded as soon as its garden is open.
    private(set) var pendingMix: Mix?

    init() {
        settings = AppSettings(defaults: LaunchOptions.demoData ? DemoData.defaults : .standard)
        library = MixLibrary(inMemory: LaunchOptions.demoData)
        store = Store()
        ads = Ads()
        haptics.isOn = settings.haptics
        if LaunchOptions.skipOnboarding {
            settings.guideStep = 3
            settings.ageBracket = LaunchOptions.asChild ? .underSixteen : .sixteenOrOlder
        }
        #if DEBUG
        if LaunchOptions.demoData { DemoData.fill(settings: settings, library: library) }
        #endif
    }

    var access: Access { settings.access(isPro: store.isPro) }
    var isChild: Bool { settings.ageBracket == .underSixteen }
    /// Pro is offered on our own initiative to grown-ups only.
    var mayAdvertisePro: Bool { settings.ageBracket == .sixteenOrOlder && !store.isPro }

    // MARK: Gardens

    /// Opens a garden when this person may enter it.
    @discardableResult
    func enter(_ garden: GardenID, with mix: Mix? = nil) -> Bool {
        guard stage == nil, access.canEnter(garden, now: Date()) else { return false }
        pendingMix = mix
        settings.lastGarden = garden
        stage = StageModel(garden: garden, allowed: access.roles(in: garden), settings: settings, engine: engine, haptics: haptics)
        return true
    }

    /// The first garden after launch: where the person was last, if the door is still open.
    func enterFirstGarden() {
        if !enter(settings.lastGarden) { enter(.morning) }
    }

    func takePendingMix() -> Mix? {
        defer { pendingMix = nil }
        return pendingMix
    }

    /// Closes the garden. The full-screen ad, if one is due, comes when the music is off and the home screen is there.
    func leaveStage() {
        guard let leaving = stage, !isLeaving else { return }
        isLeaving = true
        leaving.close { [weak self] mayShowAd in
            guard let self else { return }
            self.stage = nil
            self.isLeaving = false
            guard mayShowAd else { return }
            Task {
                // The home screen is still sliding in.
                try? await Task.sleep(for: .milliseconds(500))
                guard self.stage == nil, !self.isGateOpen else { return }
                self.ads.recordActionAndMaybeShowInterstitial()
            }
        }
    }

    // MARK: Gates

    /// Opens the cover on top of whatever is there, also above a sheet. SwiftUI cannot do that from the root view,
    /// so the cover is presented by the topmost controller.
    func open(_ purpose: Gate.Purpose) {
        guard !isGateOpen else { return }
        isGateOpen = true
        Task { await bringUp(purpose) }
    }

    private func bringUp(_ purpose: Gate.Purpose) async {
        // The menu or alert that led here may still be on its way out, and UIKit silently ignores a cover in that moment.
        for _ in 0 ..< 20 {
            if let top = Ads.topController(), top.presentedViewController == nil, !top.isBeingPresented, !(top is UIAlertController) {
                if cover(purpose, on: top) { return }
            }
            try? await Task.sleep(for: .milliseconds(150))
        }
        gateClosed()
    }

    /// Returns false when UIKit refused.
    private func cover(_ purpose: Gate.Purpose, on top: UIViewController) -> Bool {
        var host: UIViewController?
        let content = GateView(gate: Gate(purpose: purpose), close: { [weak self] in
            host?.dismiss(animated: true) { self?.gateClosed() }
            host = nil
        }, picture: { isPicture in (host as? any CoverController)?.hasPicture = isPicture })
        .environment(self)
        .environment(store)
        .environment(ads)
        .tint(Theme.beet)
        let controller = CoverHost(rootView: content)
        // Full screen, so it can only be left through its own buttons.
        controller.modalPresentationStyle = .fullScreen
        host = controller
        top.present(controller, animated: true)
        if controller.presentingViewController == nil { host = nil }
        return controller.presentingViewController != nil
    }

    /// The person behind the cover is old enough or has found a grown-up.
    func gatePassed() { didPassGate = true }

    private func gateClosed() {
        isGateOpen = false
        let action: (@MainActor () -> Void)? = didPassGate ? gateAction : nil
        gateAction = nil
        didPassGate = false
        gateWaiter?.resume()
        gateWaiter = nil
        if let action {
            action()
            return
        }
        // The first answer to the age question is also the first moment ads may be prepared, but never on the stage.
        if stage == nil { Task { await startAds() } }
    }

    /// Runs something that leads out of the app: at once for people of sixteen or older, for everybody else after the
    /// age question and the sum.
    func afterCheck(_ action: @escaping @MainActor () -> Void) {
        if settings.ageBracket == .sixteenOrOlder {
            action()
        } else if !isGateOpen {
            gateAction = action
            open(.grownUp)
        }
    }

    /// Asks for the age and returns when the cover is gone.
    private func askForAge() async {
        guard !isGateOpen else { return }
        await withCheckedContinuation { (continuation: CheckedContinuation<Void, Never>) in
            gateWaiter = continuation
            open(.age)
        }
    }

    /// Opens a web page or the mail app. Children need a grown-up for that, everybody else goes straight there.
    func openLink(_ url: URL, with action: OpenURLAction) {
        if settings.ageBracket == .sixteenOrOlder { action(url) } else { open(.link(url)) }
    }

    /// Starts advertising once the age is known. Only from the home screen or while the band is paused.
    func startAds() async {
        guard let bracket = settings.ageBracket else { return }
        // Nobody should meet Google's form or Apple's question in the middle of the music.
        await ads.start(isPro: store.isPro, bracket: bracket) { [weak self] in
            guard let self else { return false }
            return self.isEarning || (self.stage == nil && !self.isGateOpen)
        }
    }

    /// Shows one rewarded ad and books what was earned.
    func earn(_ reward: Reward) async -> RewardOutcome {
        // On the stage nobody may have been asked yet, and without an age there is no ad.
        if settings.ageBracket == nil { await askForAge() }
        guard settings.ageBracket != nil else { return .noAd }
        // One ad at a time, however often the button is pressed while it loads.
        guard !isEarning else { return .closedEarly }
        isEarning = true
        let place: StageModel? = stage
        stage?.setActive(false)
        defer {
            isEarning = false
            // Under a finished recording the band stays quiet.
            if stage?.takeResult == nil { stage?.setActive(true) }
        }
        // Give the music a moment to fade.
        if stage != nil { try? await Task.sleep(for: .milliseconds(200)) }
        await startAds()
        // Never above music or the paywall: whoever went somewhere else in the meantime is left alone.
        let outcome: RewardOutcome = await ads.showRewarded { [weak self] in
            guard let self else { return false }
            return self.stage === place && !self.isGateOpen
        }
        guard outcome == .earned else { return outcome }
        switch reward {
        case .greenhouse: settings.passEnds = Date().addingTimeInterval(Access.passDuration)
        case .mixSlot: settings.extraMixes += 1
        case .song: settings.songCredits += 1
        }
        return .earned
    }

    /// Pro began or ended: locked vegetables open, ads go.
    func proChanged() {
        ads.update(isPro: store.isPro)
        if let stage { stage.allowed = access.roles(in: stage.garden) }
    }
}
