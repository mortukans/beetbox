import Foundation

/// Every value that differs between test and production lives here.
enum AppConfig {
    static let appStoreID = "6851346306"              // App Store Connect record "Beetbox: Veggie Band Music"
    static let supportEmail = "mortukans@gmail.com"
    static let privacyURL = URL(string: "https://mortukans.github.io/beetbox/privacy.html")!
    static let termsURL = URL(string: "https://www.apple.com/legal/internet-services/itunes/dev/stdeula/")!

    enum ProductID {
        static let monthly = "com.beetbox.app.pro.monthly"
        static let yearly = "com.beetbox.app.pro.yearly"
        static let lifetime = "com.beetbox.app.pro.lifetime"
        static let all = [monthly, yearly, lifetime]
    }

    /// Google's public test units in Debug, the owner's AdMob units in Release (TestFlight and App Store).
    enum AdUnit {
        #if DEBUG
        static let banner = "ca-app-pub-3940256099942544/2435281174"
        static let interstitial = "ca-app-pub-3940256099942544/4411468910"
        static let rewarded = "ca-app-pub-3940256099942544/1712485313"
        #else
        // AdMob app "Beetbox: Veggie Band Music" (ca-app-pub-8093231342012061~6883705484), created 2026-12-26.
        static let banner = "ca-app-pub-8093231342012061/2523631957"
        static let interstitial = "ca-app-pub-8093231342012061/9607594257"
        static let rewarded = "ca-app-pub-8093231342012061/4547160068"
        #endif
    }

    /// An "action" is one visit to the stage with at least three minutes of music (`PlaySession.minimumForAd`).
    enum AdRules {
        static let minimumLaunches = 3
        static let graceAfterInstall: TimeInterval = 24 * 3600
        static let actionsBetweenInterstitials = 2
        static let minimumGap: TimeInterval = 600
        static let maxInterstitialsPerDay = 3
    }
}
