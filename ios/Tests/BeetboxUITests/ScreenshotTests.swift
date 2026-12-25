import StoreKitTest
import XCTest

/// Saves one picture per screen, named like the design references in design/screens/png.
/// Run with `make screenshots`; other languages: set SHOT_LANGUAGE and SHOT_LOCALE in the scheme or on the command line.
final class ScreenshotTests: XCTestCase {
    private var session: SKTestSession?

    override func setUpWithError() throws {
        continueAfterFailure = true
        // Prices for the paywall. If the session cannot start, the paywall shows its error state and only that picture suffers.
        session = try? SKTestSession(configurationFileNamed: "Products")
        session?.disableDialogs = true
        session?.clearTransactions()
    }

    override func tearDown() { session = nil }

    /// Waits until the garden has loaded its pictures and sounds. Slow simulators need far longer than a phone.
    @MainActor
    private func waitForStage(_ app: XCUIApplication, timeout: TimeInterval = 120) {
        let loading: XCUIElement = app.descendants(matching: .any)["stageLoading"].firstMatch
        let gone = XCTNSPredicateExpectation(predicate: NSPredicate(format: "exists == false"), object: loading)
        _ = XCTWaiter().wait(for: [gone], timeout: timeout)
    }

    @MainActor
    private func shoot(_ name: String, screen: String, extra: [String] = [], wait: TimeInterval = 2.5,
                       prepare: (@MainActor (XCUIApplication) -> Void)? = nil) {
        let environment = ProcessInfo.processInfo.environment
        let app = XCUIApplication()
        app.launchArguments = ["-demoData", "-noAds", "-screen", screen] + extra
        if !extra.contains("-AppleLanguages") {
            app.launchArguments += ["-AppleLanguages", "(\(environment["SHOT_LANGUAGE"] ?? "en"))", "-AppleLocale", environment["SHOT_LOCALE"] ?? "en_US"]
        }
        app.launch()
        if ["morning", "night", "greenhouse"].contains(screen) {
            _ = app.descendants(matching: .any)["leaveStage"].firstMatch.waitForExistence(timeout: 60)
            waitForStage(app)
        }
        if screen == "paywall" { _ = app.buttons["buy"].waitForExistence(timeout: 30) }
        prepare?(app)
        _ = app.wait(for: .runningForeground, timeout: 5)
        // The band needs a bar or two until everybody has come up.
        Thread.sleep(forTimeInterval: wait)
        let attachment = XCTAttachment(screenshot: XCUIScreen.main.screenshot())
        attachment.name = "\(name).png"
        attachment.lifetime = .keepAlways
        add(attachment)
        app.terminate()
    }

    /// The one tap or press that leads to a state.
    @MainActor
    private func tap(_ id: String, in app: XCUIApplication, after seconds: TimeInterval = 0, hold: TimeInterval = 0) {
        let element: XCUIElement = app.descendants(matching: .any)[id].firstMatch
        guard element.waitForExistence(timeout: 20) else { return XCTFail("\(id) is missing") }
        if seconds > 0 { Thread.sleep(forTimeInterval: seconds) }
        if hold > 0 { element.press(forDuration: hold) } else { element.tap() }
    }

    @MainActor
    func testStages() {
        shoot("01_first_seed", screen: "morning", extra: ["-emptyStage", "-forceFree"])
        shoot("02_stage_morning", screen: "morning", extra: ["-skipOnboarding", "-forcePro"], wait: 12)
        shoot("03_stage_night", screen: "night", extra: ["-skipOnboarding", "-forcePro"], wait: 12)
        shoot("04_stage_greenhouse", screen: "greenhouse", extra: ["-skipOnboarding", "-forcePro"], wait: 14)
        shoot("23_night_free", screen: "night", extra: ["-skipOnboarding", "-forceFree"], wait: 12)
        shoot("22_garden_quiet", screen: "morning", extra: ["-skipOnboarding", "-failSound"])
    }

    @MainActor
    func testMoments() {
        let full = ["-skipOnboarding", "-forcePro"]
        shoot("05_stage_solo", screen: "morning", extra: full, wait: 2.5) { app in
            // Hold opens the menu, "Alone" keeps the beet singing alone: the design shows the menu with "All".
            self.tap("hole_5", in: app, after: 6, hold: 1)
            let alone: XCUIElement = app.buttons["Alone"]
            if alone.waitForExistence(timeout: 10) { alone.tap() }
        }
        shoot("06_stage_water", screen: "morning", extra: full, wait: 1) { app in self.tap("water", in: app, after: 6) }
        // Seven singers are the third secret of the Greenhouse, found one bar after they came in.
        shoot("07_combo_found", screen: "greenhouse", extra: full, wait: 5.5)
        shoot("12_record_sheet", screen: "morning", extra: full, wait: 1) { app in self.tap("record", in: app, after: 5) }
        shoot("13_recording", screen: "night", extra: ["-skipOnboarding", "-forceFree"], wait: 6) { app in
            self.tap("record", in: app, after: 5)
            self.tap("recordSound", in: app)
        }
        shoot("14_film_ready", screen: "night", extra: full, wait: 1.5) { app in
            self.tap("record", in: app, after: 5)
            self.tap("recordSound", in: app)
            self.tap("stopTake", in: app, after: 9)
        }
        shoot("20_save_mix", screen: "morning", extra: full, wait: 1) { app in self.tap("saveMix", in: app, after: 5) }
    }

    @MainActor
    func testHome() {
        let free = ["-skipOnboarding", "-forceFree", "-noPass"]
        // Dark mode is switched on from outside (`simctl ui appearance dark`), here it only changes the names.
        let end: String = ProcessInfo.processInfo.environment["SHOT_DARK"] == nil ? "" : "_dark"
        shoot("08_gardens" + end, screen: "gardens", extra: free)
        shoot("09_my_mixes" + end, screen: "mixes", extra: free)
        shoot("10_diary" + end, screen: "diary", extra: free)
        shoot("17_paywall" + end, screen: "paywall", extra: free, wait: 4)
        shoot("11_diary_page", screen: "diary", extra: free, wait: 1) { app in self.tap("page_morning_1", in: app) }
        shoot("18_settings", screen: "settings", extra: free)
        shoot("19_visit_greenhouse", screen: "gardens", extra: free, wait: 1) { app in self.tap("garden_greenhouse", in: app) }
        shoot("21_empty_mixes", screen: "mixes", extra: free + ["-noMixes"])
        shoot("15_age_question", screen: "gardens", extra: ["-forceFree"])
        shoot("16_grown_up_check", screen: "changeAge", extra: ["-skipOnboarding", "-asChild", "-forceFree"])
    }

    /// Main screens at the largest accessibility text but two (AX XXL), light.
    @MainActor
    func testLargeText() {
        let big = ["-UIPreferredContentSizeCategoryName", "UICTContentSizeCategoryAccessibilityXXL"]
        let free = ["-skipOnboarding", "-forceFree", "-noPass"] + big
        shoot("xxl_01_first_seed", screen: "morning", extra: ["-emptyStage", "-forceFree"] + big)
        shoot("xxl_02_stage_morning", screen: "morning", extra: ["-skipOnboarding", "-forcePro"] + big, wait: 8)
        shoot("xxl_08_gardens", screen: "gardens", extra: free)
        shoot("xxl_09_my_mixes", screen: "mixes", extra: free)
        shoot("xxl_10_diary", screen: "diary", extra: free)
        shoot("xxl_11_diary_page", screen: "diary", extra: free, wait: 1) { app in self.tap("page_morning_1", in: app) }
        shoot("xxl_12_record_sheet", screen: "morning", extra: ["-skipOnboarding", "-forcePro"] + big, wait: 1) { app in self.tap("record", in: app, after: 5) }
        shoot("xxl_15_age_question", screen: "gardens", extra: ["-forceFree"] + big)
        shoot("xxl_16_grown_up_check", screen: "changeAge", extra: ["-skipOnboarding", "-asChild", "-forceFree"] + big)
        shoot("xxl_17_paywall", screen: "paywall", extra: free, wait: 4)
        shoot("xxl_18_settings", screen: "settings", extra: free)
        shoot("xxl_19_visit_greenhouse", screen: "gardens", extra: free, wait: 1) { app in self.tap("garden_greenhouse", in: app) }
        shoot("xxl_20_save_mix", screen: "morning", extra: ["-skipOnboarding", "-forcePro"] + big, wait: 1) { app in self.tap("saveMix", in: app, after: 5) }
    }

    @MainActor
    func testLanguages() {
        for (language, locale) in [("en", "en_US"), ("de", "de_DE"), ("fr", "fr_FR"), ("es", "es_ES"), ("lv", "lv_LV"), ("pl", "pl_PL"), ("pt-BR", "pt_BR")] {
            let extra = ["-skipOnboarding", "-forceFree", "-noPass", "-AppleLanguages", "(\(language))", "-AppleLocale", locale]
            shoot("lang_\(language)_08_gardens", screen: "gardens", extra: extra)
            shoot("lang_\(language)_17_paywall", screen: "paywall", extra: extra, wait: 4)
            shoot("lang_\(language)_18_settings", screen: "settings", extra: extra)
            shoot("lang_\(language)_01_stage", screen: "morning", extra: ["-emptyStage", "-forceFree", "-AppleLanguages", "(\(language))", "-AppleLocale", locale])
        }
    }
}
