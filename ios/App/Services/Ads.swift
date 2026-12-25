import SwiftUI
import UIKit
import Observation
import AppTrackingTransparency
import BeetboxCore
#if canImport(GoogleMobileAds)
import GoogleMobileAds
#endif
#if canImport(UserMessagingPlatform)
import UserMessagingPlatform
#endif

/// All advertising goes through this type.
/// Order: age bracket -> request configuration -> Google consent form (EEA/UK/CH) -> Apple tracking prompt -> SDK start -> preload.
/// Changed from the shared kit, because children will use this app:
/// * Nothing starts before the age question is answered.
/// * Everybody gets ads rated G only.
/// * Under sixteen: child treatment for every request, under-age tag for the consent SDK, no tracking prompt.
/// * A corrected age starts everything again, consent included.
/// Written for Google Mobile Ads SDK 13.x (Swift names without the GAD prefix).
@MainActor
@Observable
final class Ads: NSObject {
    private(set) var canShowAds = false
    private(set) var privacyOptionsRequired = false
    private(set) var rewardedReady = false

    @ObservationIgnored private var didStart = false
    @ObservationIgnored private var startTask: Task<Void, Never>?
    @ObservationIgnored private var bracket: AgeBracket?
    @ObservationIgnored private var isPro = false
    @ObservationIgnored private let defaults = UserDefaults.standard
    @ObservationIgnored private var onDismiss: (() -> Void)?
    @ObservationIgnored private var didFailToPresent = false

    #if canImport(GoogleMobileAds)
    @ObservationIgnored private var interstitial: InterstitialAd?
    @ObservationIgnored private var rewarded: RewardedAd?
    @ObservationIgnored private var interstitialLoadedAt = Date.distantPast
    @ObservationIgnored private var rewardedLoadedAt = Date.distantPast
    #endif

    private enum Key {
        static let install = "ads.installDate"
        static let launches = "ads.launches"
        static let actions = "ads.actions"
        static let last = "ads.lastInterstitial"
        static let day = "ads.day"
        static let today = "ads.shownToday"
    }

    override init() {
        super.init()
        if defaults.object(forKey: Key.install) == nil { defaults.set(Date(), forKey: Key.install) }
        defaults.set(defaults.integer(forKey: Key.launches) + 1, forKey: Key.launches)
    }

    /// Ads are off for UI tests and store screenshots.
    static var isDisabledByLaunchArgument: Bool {
        ProcessInfo.processInfo.arguments.contains("-noAds")
    }

    // MARK: Start-up

    /// Call when no music plays and nothing else is on screen. Does nothing until the age question is answered.
    /// - Parameter mayAsk: asked again right before a question appears, because the network may take its time and the person may have moved on.
    ///   After a "no" the next call tries again.
    func start(isPro: Bool, bracket: AgeBracket?, mayAsk: @escaping @MainActor () -> Bool) async {
        self.isPro = isPro
        guard let bracket else { return }
        let changed: Bool = self.bracket != nil && self.bracket != bracket
        self.bracket = bracket
        // First of all, before the SDK starts and before anything is loaded.
        applyAudience(bracket)
        if changed { forgetAds() }
        guard !isPro, !Self.isDisabledByLaunchArgument else { return }
        // Somebody may want a reward while the first start is still under way.
        while let running = startTask { await running.value }
        guard !didStart else { return }
        let task = Task {
            defer { startTask = nil }
            await begin(bracket, mayAsk: mayAsk)
        }
        startTask = task
        await task.value
    }

    private func begin(_ bracket: AgeBracket, mayAsk: @escaping @MainActor () -> Bool) async {
        guard await gatherConsent(bracket, mayAsk: mayAsk) else { return }
        #if canImport(UserMessagingPlatform)
        guard ConsentInformation.shared.canRequestAds else { return }
        #endif
        if bracket == .sixteenOrOlder {
            guard mayAsk() else { return }
            await requestTrackingIfNeeded()
        }
        // The answer may have been corrected in the meantime. That call starts again.
        guard self.bracket == bracket else { return }
        didStart = true
        #if canImport(GoogleMobileAds)
        await withCheckedContinuation { (continuation: CheckedContinuation<Void, Never>) in
            MobileAds.shared.start { _ in continuation.resume() }
        }
        guard self.bracket == bracket, didStart else { return }
        canShowAds = !self.isPro
        await loadInterstitial()
        await loadRewarded()
        #endif
    }

    /// Rating G for everybody, child treatment below sixteen. Applies to every request that follows.
    private func applyAudience(_ bracket: AgeBracket) {
        #if canImport(GoogleMobileAds)
        let configuration = MobileAds.shared.requestConfiguration
        configuration.maxAdContentRating = .general
        if bracket == .underSixteen {
            configuration.ageRestrictedTreatment = .child
        } else {
            configuration.ageRestrictedTreatment = .unspecified
        }
        #endif
    }

    /// The answer was corrected: ads that were loaded for the other age are thrown away, and consent is asked with the right tag.
    private func forgetAds() {
        didStart = false
        canShowAds = false
        rewardedReady = false
        #if canImport(GoogleMobileAds)
        interstitial = nil
        rewarded = nil
        #endif
    }

    /// Call whenever the Pro state changes.
    func update(isPro: Bool) {
        self.isPro = isPro
        if isPro { canShowAds = false } else if didStart { canShowAds = true }
    }

    /// Returns false when this is no moment for a form.
    private func gatherConsent(_ bracket: AgeBracket, mayAsk: @escaping @MainActor () -> Bool) async -> Bool {
        #if canImport(UserMessagingPlatform)
        let parameters = RequestParameters()
        parameters.isTaggedForUnderAgeOfConsent = bracket == .underSixteen
        await withCheckedContinuation { (continuation: CheckedContinuation<Void, Never>) in
            ConsentInformation.shared.requestConsentInfoUpdate(with: parameters) { _ in
                continuation.resume()
            }
        }
        guard mayAsk() else { return false }
        if let controller = Self.topController() {
            try? await ConsentForm.loadAndPresentIfRequired(from: controller)
        }
        privacyOptionsRequired = ConsentInformation.shared.privacyOptionsRequirementStatus == .required
        #endif
        return true
    }

    private func requestTrackingIfNeeded() async {
        guard ATTrackingManager.trackingAuthorizationStatus == .notDetermined else { return }
        // The system drops the prompt when the scene is not active yet.
        try? await Task.sleep(for: .milliseconds(600))
        _ = await ATTrackingManager.requestTrackingAuthorization()
    }

    /// Settings > Privacy choices. Required for EEA/UK/CH users.
    func presentPrivacyOptions() async {
        #if canImport(UserMessagingPlatform)
        guard let controller = Self.topController() else { return }
        try? await ConsentForm.presentPrivacyOptionsForm(from: controller)
        #endif
    }

    // MARK: Interstitial

    /// Call after a long visit to the stage, when the music is off. Runs `then` exactly once,
    /// after the ad closes or straight away when no ad is due.
    func recordActionAndMaybeShowInterstitial(then: @escaping () -> Void = {}) {
        defaults.set(defaults.integer(forKey: Key.actions) + 1, forKey: Key.actions)
        #if canImport(GoogleMobileAds)
        if Self.isTooOld(interstitialLoadedAt) { interstitial = nil }
        guard canShowAds, currentPolicy().allowsInterstitial(now: Date(), isPro: isPro),
              let ad = interstitial, let controller = Self.topController() else {
            // A load that failed earlier (no network, no fill) gets another chance here.
            if canShowAds && interstitial == nil { Task { await loadInterstitial() } }
            then()
            return
        }
        interstitial = nil
        onDismiss = then
        ad.fullScreenContentDelegate = self
        ad.present(from: controller)
        defaults.set(0, forKey: Key.actions)
        defaults.set(Date(), forKey: Key.last)
        defaults.set(shownToday() + 1, forKey: Key.today)
        defaults.set(Self.dayStamp(), forKey: Key.day)
        #else
        then()
        #endif
    }

    private func currentPolicy() -> AdPolicy {
        AdPolicy(
            installDate: defaults.object(forKey: Key.install) as? Date ?? Date(),
            launches: defaults.integer(forKey: Key.launches),
            actionsSinceLast: defaults.integer(forKey: Key.actions),
            lastShown: defaults.object(forKey: Key.last) as? Date,
            shownToday: shownToday()
        )
    }

    private func shownToday() -> Int {
        defaults.string(forKey: Key.day) == Self.dayStamp() ? defaults.integer(forKey: Key.today) : 0
    }

    private static func dayStamp() -> String {
        let parts = Calendar.current.dateComponents([.year, .month, .day], from: Date())
        return "\(parts.year ?? 0)-\(parts.month ?? 0)-\(parts.day ?? 0)"
    }

    #if canImport(GoogleMobileAds)
    private func loadInterstitial() async {
        guard canShowAds, interstitial == nil else { return }
        let asked: AgeBracket? = bracket
        let loaded = try? await InterstitialAd.load(with: AppConfig.AdUnit.interstitial, request: Request())
        // An ad that was requested for the other age group is not kept.
        if asked == bracket {
            interstitial = loaded
            interstitialLoadedAt = Date()
        }
    }

    private func loadRewarded() async {
        guard canShowAds, rewarded == nil else { return }
        let asked: AgeBracket? = bracket
        let loaded = try? await RewardedAd.load(with: AppConfig.AdUnit.rewarded, request: Request())
        guard asked == bracket else { return }
        rewarded = loaded
        rewardedLoadedAt = Date()
        rewardedReady = rewarded != nil
    }
    #endif

    // MARK: Rewarded

    /// Shows a rewarded ad and says how it ended.
    /// - Parameter mayShow: asked again when the ad is there, because loading takes time and the person may have moved on.
    func showRewarded(mayShow: @MainActor () -> Bool) async -> RewardOutcome {
        #if canImport(GoogleMobileAds)
        if Self.isTooOld(rewardedLoadedAt) { rewarded = nil }
        if rewarded == nil { await loadRewarded() }
        guard let ad = rewarded, let controller = Self.topController() else { return .noAd }
        guard mayShow() else { return .closedEarly }
        rewarded = nil
        rewardedReady = false
        didFailToPresent = false
        var earned = false
        await withCheckedContinuation { (continuation: CheckedContinuation<Void, Never>) in
            onDismiss = { continuation.resume() }
            ad.fullScreenContentDelegate = self
            ad.present(from: controller) { earned = true }
        }
        let failed: Bool = didFailToPresent
        Task { await loadRewarded() }
        return earned ? .earned : failed ? .noAd : .closedEarly
        #else
        return .noAd
        #endif
    }

    // MARK: Helpers

    /// Google drops loaded ads after an hour. Somebody who plays longer than that would get an error instead of the reward.
    nonisolated static func isTooOld(_ loadedAt: Date, now: Date = Date()) -> Bool { abs(now.timeIntervalSince(loadedAt)) > 55 * 60 }

    static func topController() -> UIViewController? {
        let scene = UIApplication.shared.connectedScenes
            .compactMap { $0 as? UIWindowScene }
            .first { $0.activationState == .foregroundActive }
        var top = scene?.windows.first { $0.isKeyWindow }?.rootViewController
        while let presented = top?.presentedViewController, !presented.isBeingDismissed { top = presented }
        return top
    }

    private func finishFullScreen() {
        let completion = onDismiss
        onDismiss = nil
        completion?()
        #if canImport(GoogleMobileAds)
        Task { await loadInterstitial() }
        #endif
    }
}

#if canImport(GoogleMobileAds)
extension Ads: FullScreenContentDelegate {
    func adDidDismissFullScreenContent(_ ad: FullScreenPresentingAd) { finishFullScreen() }
    func ad(_ ad: FullScreenPresentingAd, didFailToPresentFullScreenContentWithError error: Error) {
        didFailToPresent = true
        finishFullScreen()
    }
}
#endif

// MARK: - Banner

/// Drop-in banner. Never appears for Pro users. The full height is reserved before the ad
/// arrives, so a late ad never pushes a button away from under a finger. Without an ad the space closes until `round` changes.
struct AdBanner: View {
    @Environment(Ads.self) private var ads
    @Environment(Store.self) private var store
    /// Raise this when the screen comes back, to try again after a failure.
    var round: Int = 0
    /// Distance to whatever is above. Part of the banner, so nothing is left when there is no ad.
    var topSpace: CGFloat = 24
    /// Together with the 6 points inside the bar below, its buttons are 24 points away as well.
    var bottomSpace: CGFloat = 18
    @State private var loadedHeight: CGFloat = 0
    @State private var failedRound: Int = -1

    #if canImport(GoogleMobileAds)
    private static var expectedHeight: CGFloat {
        max(1, largeAnchoredAdaptiveBanner(width: UIScreen.main.bounds.width).size.height)
    }
    #endif

    var body: some View {
        #if canImport(GoogleMobileAds)
        if ads.canShowAds && !store.isPro && failedRound != round {
            GeometryReader { proxy in
                if proxy.size.width > 0 {
                    BannerRepresentable(width: proxy.size.width, loadedHeight: $loadedHeight, onFailure: { failedRound = round })
                        .id(Int(proxy.size.width))
                }
            }
            .frame(height: loadedHeight > 0 ? loadedHeight : Self.expectedHeight)
            .opacity(loadedHeight > 0 ? 1 : 0)
            .accessibilityLabel(Text("Advertisement"))
            .padding(.top, topSpace)
            .padding(.bottom, bottomSpace)
        }
        #else
        EmptyView()
        #endif
    }
}

#if canImport(GoogleMobileAds)
private struct BannerRepresentable: UIViewRepresentable {
    let width: CGFloat
    @Binding var loadedHeight: CGFloat
    let onFailure: () -> Void

    func makeCoordinator() -> Coordinator { Coordinator(loadedHeight: $loadedHeight, onFailure: onFailure) }

    func makeUIView(context: Context) -> BannerView {
        let banner = BannerView(adSize: largeAnchoredAdaptiveBanner(width: width))
        banner.adUnitID = AppConfig.AdUnit.banner
        banner.rootViewController = Ads.topController()
        banner.delegate = context.coordinator
        banner.load(Request())
        return banner
    }

    func updateUIView(_ uiView: BannerView, context: Context) {}

    final class Coordinator: NSObject, BannerViewDelegate {
        private let loadedHeight: Binding<CGFloat>
        private let onFailure: () -> Void

        init(loadedHeight: Binding<CGFloat>, onFailure: @escaping () -> Void) {
            self.loadedHeight = loadedHeight
            self.onFailure = onFailure
        }

        func bannerViewDidReceiveAd(_ bannerView: BannerView) {
            loadedHeight.wrappedValue = bannerView.adSize.size.height
        }
        func bannerView(_ bannerView: BannerView, didFailToReceiveAdWithError error: Error) {
            // A failed refresh keeps the ad that is already there.
            if loadedHeight.wrappedValue == 0 { onFailure() }
        }
    }
}
#endif
