# Build and TestFlight

Needs: macOS with Xcode 26.2 or newer (for this round prefer 26.x; with Xcode 27 check every bar and sheet against the design, because the iOS 27 SDK may apply Apple's glass look), Homebrew, an Apple Developer Program membership.

1. `brew install xcodegen` then in `ios/`: `xcodegen generate` and open `Beetbox.xcodeproj`.
2. **Core first**: `cd ios/Core && swift test`. These tests run on the Mac without a simulator and cover all the maths.
3. Set your Team in `project.yml` (`DEVELOPMENT_TEAM`), regenerate. Bundle id: `com.beetbox.app`. If it is taken, change it in `project.yml`,
   `AppConfig.swift`, `Products.storekit` and `store/iap.md`; the product ids start with it.
4. `make build`, then `make test`. Package versions resolve on the first build; commit `Package.resolved`.
5. Paste Google's full current `SKAdNetworkItems` list into `project.yml` (search for "SKAdNetwork" in the AdMob iOS quick start).
6. Scheme > Run > Options > StoreKit Configuration = `Products.storekit` to test purchases locally.
7. App Store Connect: create the app record with the name from `store/metadata/en-US.md`. If the name is refused, use the first backup name from
   the brief and report it. Create the subscription group and the three products from `store/iap.md`.
8. Archive, validate, upload. `ITSAppUsesNonExemptEncryption` is already false. Add the build to an internal TestFlight group with the owner's Apple ID.

Notes
* CocoaPods is not used: Google publishes new SDK versions through Swift Package Manager only since 2 December 2026.
* Building against the iOS 27.1 SDK or later will require iPhone Duo screenshots from April 2027 (Apple). Not needed for this round.
* Launch arguments for testing are listed in `docs/ARCHITECTURE.md`.
* **Listen first.** All music was composed and mixed by measurement, nobody has heard it on an iPhone. Before anything else, play `audio/demo/*.m4a` and give Mārtiņš your impression. Loops can be changed quickly (see `audio/SCORE.md`).
* The audio files in the app are copies of `audio/loops`, `audio/fx` and `audio/ui`; `ios/tools` has the import script.
* The age rules (age question, child treatment, grown-up check) are safety code. Never remove a branch to make it compile; follow the SDK names instead and report it.
* Screen recording (ReplayKit) needs a real iPhone.
* The Blender sources of the characters are included in `design/src`.
