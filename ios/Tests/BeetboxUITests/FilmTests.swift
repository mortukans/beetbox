import StoreKitTest
import XCTest

/// The flows of docs/TEST_PLAN.md, part C, slow enough to watch. `.github/mac-tests.sh` films the simulator meanwhile.
/// Simulator films have no sound.
@MainActor
final class FilmTests: XCTestCase {
    override func setUp() async throws { continueAfterFailure = false }

    private func launch(_ arguments: [String], ads: Bool = false) -> XCUIApplication {
        let app = XCUIApplication()
        app.launchArguments = (ads ? [] : ["-noAds"]) + ["-noReminders", "-AppleLanguages", "(en)", "-AppleLocale", "en_US"] + arguments
        app.launch()
        return app
    }

    private func element(_ id: String, in app: XCUIApplication) -> XCUIElement { app.descendants(matching: .any)[id].firstMatch }
    private func pause(_ seconds: Double) { Thread.sleep(forTimeInterval: seconds) }

    private func waitForStage(_ app: XCUIApplication) {
        XCTAssertTrue(element("packet_beet", in: app).waitForExistence(timeout: 180))
        _ = element("stageLoading", in: app).waitForNonExistence(timeout: 300)
    }

    /// The hole in which this vegetable stands.
    private func hole(of name: String, in app: XCUIApplication) -> XCUIElement {
        app.descendants(matching: .any).matching(NSPredicate(format: "identifier BEGINSWITH 'hole_' AND label BEGINSWITH %@", name)).firstMatch
    }

    private func tapIfThere(_ element: XCUIElement, within seconds: Double) -> Bool {
        guard element.waitForExistence(timeout: seconds), element.isHittable else { return false }
        element.tap()
        return true
    }

    func test1FirstLaunchToFullBand() {
        let app = launch(["-demoData", "-emptyStage", "-forceFree"])
        waitForStage(app)
        pause(3)
        element("packet_beet", in: app).tap()
        pause(5)
        element("hole_5", in: app).tap()
        pause(4)
        for role in ["carrot", "corn", "pea", "onion", "aubergine", "chili"] {
            element("packet_\(role)", in: app).tap()
            pause(3)
        }
        pause(10)
        XCTAssertTrue(app.buttons["record"].isEnabled)
    }

    func test2EveryGardenWithSevenVegetables() {
        for garden in ["morning", "night", "greenhouse"] {
            let app = launch(["-demoData", "-skipOnboarding", "-forcePro", "-screen", garden])
            waitForStage(app)
            pause(16)
            app.terminate()
        }
    }

    /// Real settings of a fresh install, so every page is new. Solutions from docs/ARCHITECTURE.md.
    func test3AllNineSecrets() {
        typealias Singer = (packet: String, name: String, taps: Int)
        let secrets: [(garden: String, band: [Singer])] = [
            ("morning", [("beet", "Beet", 0), ("carrot", "Carrot", 0), ("corn", "Corn", 0)]),
            ("morning", [("onion", "Onion", 1), ("aubergine", "Aubergine", 0), ("mushroom", "Mushroom", 0)]),
            ("morning", [("beet", "Beet", 2), ("pea", "Pea", 2), ("chili", "Chili", 2)]),
            ("night", [("pea", "Pea", 0), ("carrot", "Carrot", 0), ("onion", "Onion", 0)]),
            ("night", [("beet", "Beet", 0), ("onion", "Onion", 2), ("corn", "Corn", 1)]),
            ("night", [("aubergine", "Aubergine", 1), ("mushroom", "Mushroom", 2), ("chili", "Chili", 0)]),
            ("greenhouse", [("beet", "Beet", 0), ("corn", "Corn", 0), ("aubergine", "Aubergine", 0)]),
            ("greenhouse", [("pea", "Pea", 0), ("carrot", "Carrot", 2), ("chili", "Chili", 1)]),
            ("greenhouse", [
                ("beet", "Beet", 0), ("pea", "Pea", 0), ("carrot", "Carrot", 0), ("onion", "Onion", 0), ("corn", "Corn", 0), ("chili", "Chili", 0),
                ("mushroom", "Mushroom", 0)
            ])
        ]
        for (index, secret) in secrets.enumerated() {
            let app = launch(["-skipOnboarding", "-forcePro", "-screen", secret.garden])
            waitForStage(app)
            for singer in secret.band {
                element("packet_\(singer.packet)", in: app).tap()
                let place: XCUIElement = hole(of: singer.name, in: app)
                XCTAssertTrue(place.waitForExistence(timeout: 30), "\(index) \(singer.name)")
                for _ in 0 ..< singer.taps { place.tap() }
            }
            XCTAssertTrue(element("foundCard", in: app).waitForExistence(timeout: 25), "secret \(index + 1) was not found")
            pause(3)
            app.terminate()
        }
        let app = launch(["-skipOnboarding", "-forcePro", "-screen", "diary"])
        XCTAssertTrue(app.staticTexts["diaryCount"].waitForExistence(timeout: 90))
        XCTAssertTrue(app.staticTexts["diaryCount"].label.hasPrefix("9"), app.staticTexts["diaryCount"].label)
        pause(3)
    }

    func test4WaterAndDrop() {
        let app = launch(["-demoData", "-skipOnboarding", "-forcePro", "-screen", "morning"])
        waitForStage(app)
        pause(7)
        app.buttons["water"].tap()
        pause(22)
    }

    /// Without a film: ReplayKit does not work in the simulator.
    func test5RecordAndShareTheSound() {
        let app = launch(["-demoData", "-skipOnboarding", "-forcePro", "-screen", "night"])
        waitForStage(app)
        pause(6)
        app.buttons["record"].tap()
        pause(2)
        app.buttons["recordSound"].tap()
        XCTAssertTrue(app.buttons["stopTake"].waitForExistence(timeout: 10))
        pause(4)
        element("hole_5", in: app).tap()
        // The take ends by itself after 30 seconds.
        XCTAssertTrue(app.buttons["makeSong"].waitForExistence(timeout: 50))
        pause(1)
        app.buttons["makeSong"].tap()
        XCTAssertTrue(app.buttons["shareSong"].waitForExistence(timeout: 90))
        app.buttons["shareSong"].tap()
        pause(5)
    }

    func test6AgeQuestionBothWays() {
        var app = launch(["-demoData", "-forceFree", "-noPass", "-screen", "gardens"])
        XCTAssertTrue(app.buttons["ageContinue"].waitForExistence(timeout: 90))
        pause(1)
        app.pickerWheels.firstMatch.adjust(toPickerWheelValue: "2018")
        app.buttons["ageContinue"].tap()
        XCTAssertTrue(app.buttons["tab_settings"].firstMatch.waitForExistence(timeout: 10))
        app.buttons["tab_settings"].firstMatch.tap()
        pause(1)
        XCTAssertFalse(element("proCard", in: app).exists, "Pro is not advertised to children")
        app.buttons["Privacy policy"].firstMatch.tap()
        XCTAssertTrue(app.textFields["sumAnswer"].waitForExistence(timeout: 30))
        for _ in 0 ..< 3 {
            app.textFields["sumAnswer"].tap()
            app.textFields["sumAnswer"].typeText("7")
            app.buttons["checkContinue"].tap()
            pause(1)
        }
        XCTAssertTrue(app.textFields["sumAnswer"].waitForNonExistence(timeout: 5), "three wrong answers close it")
        app.terminate()
        app = launch(["-demoData", "-forceFree", "-noPass", "-screen", "gardens"])
        XCTAssertTrue(app.buttons["ageContinue"].waitForExistence(timeout: 90))
        app.pickerWheels.firstMatch.adjust(toPickerWheelValue: "1990")
        app.buttons["ageContinue"].tap()
        XCTAssertTrue(app.buttons["tab_settings"].firstMatch.waitForExistence(timeout: 10))
        app.buttons["tab_settings"].firstMatch.tap()
        XCTAssertTrue(element("proCard", in: app).waitForExistence(timeout: 30))
        pause(2)
    }

    func test7PaywallAndRestore() throws {
        let session = try SKTestSession(configurationFileNamed: "Products")
        session.resetToDefaultState()
        session.disableDialogs = true
        session.clearTransactions()
        defer { session.clearTransactions() }
        let app = launch(["-demoData", "-skipOnboarding", "-noPass", "-screen", "paywall"])
        XCTAssertTrue(app.buttons["buy"].waitForExistence(timeout: 90))
        pause(3)
        app.buttons["Restore"].firstMatch.tap()
        // In the simulator Apple's check for older purchases often never answers. The paywall has to stay usable then.
        if app.alerts.buttons["OK"].waitForExistence(timeout: 15) { app.alerts.buttons["OK"].tap() } else { print("DIAG restore: no answer from the simulator") }
        app.buttons["buy"].tap()
        XCTAssertTrue(app.buttons["closePaywall"].waitForNonExistence(timeout: 20))
        pause(2)
        element("garden_greenhouse", in: app).tap()
        waitForStage(app)
        pause(4)
    }

    /// Google's test ads, with the network. Whatever comes first (consent, Apple's question) is answered.
    func test8Ads() {
        let app = launch(["-demoData", "-skipOnboarding", "-forceFree", "-noPass", "-screen", "gardens"], ads: true)
        XCTAssertTrue(element("garden_greenhouse", in: app).waitForExistence(timeout: 90))
        let board = XCUIApplication(bundleIdentifier: "com.apple.springboard")
        for name in ["Consent", "Continue"] where tapIfThere(app.buttons[name].firstMatch, within: 40) { break }
        for name in ["Ask App Not to Track", "Allow"] where tapIfThere(board.alerts.buttons[name], within: 15) { break }
        pause(5)
        app.buttons["tab_mixes"].firstMatch.tap()
        pause(6)
        app.buttons["tab_diary"].firstMatch.tap()
        pause(5)
        app.buttons["tab_gardens"].firstMatch.tap()
        element("garden_greenhouse", in: app).tap()
        XCTAssertTrue(app.buttons["earnGreenhouse"].waitForExistence(timeout: 30))
        app.buttons["earnGreenhouse"].tap()
        pause(40)
        // "Reward granted" with its cross at the top right of Google's test ad. Nothing else on the ad is ever touched.
        app.coordinate(withNormalizedOffset: CGVector(dx: 0.94, dy: 0.1)).tap()
        pause(3)
        waitForStage(app)
        pause(4)
        app.buttons["leaveStage"].tap()
        pause(3)
    }

    /// The menu of a vegetable is open and it sings alone: the garden goes on moving and the others fade.
    func test9TheGardenMovesUnderTheMenu() {
        let app = launch(["-demoData", "-skipOnboarding", "-forcePro", "-screen", "morning"])
        waitForStage(app)
        pause(8)
        let hole: XCUIElement = element("hole_5", in: app)
        let before: Double = change(over: 3, name: "a_before")
        hole.press(forDuration: 1.5)
        XCTAssertTrue(app.buttons["Harvest"].waitForExistence(timeout: 20), "the menu opens")
        print("DIAG menu:", ["Alone", "All"].map { "\($0)=\(app.buttons[$0].exists)" }, "hole:", hole.value ?? "nil")
        let withMenu: Double = change(over: 3, name: "b_menu")
        if app.buttons["Alone"].exists { app.buttons["Alone"].tap() }
        pause(3)
        print("DIAG after Alone:", ["Alone", "All"].map { "\($0)=\(app.buttons[$0].exists)" }, "hole:", hole.value ?? "nil")
        let alone: Double = change(over: 6, name: "c_alone")
        app.coordinate(withNormalizedOffset: CGVector(dx: 0.5, dy: 0.2)).tap()
        pause(3)
        print("DIAG closed: menu", app.buttons["Harvest"].exists, "hole:", hole.value ?? "nil")
        let closed: Double = change(over: 6, name: "d_closed")
        print("DIAG movement before \(before), menu \(withMenu), alone \(alone), closed \(closed)")
        XCTAssertGreaterThan(before, 0.2)
        XCTAssertGreaterThan(withMenu, 0.2, "the picture stands still under the menu")
    }

    /// Mean difference (0 to 255) of the back row between two pictures.
    private func change(over seconds: Double, name: String) -> Double {
        func row(_ suffix: String) -> [UInt8] {
            let shot: XCUIScreenshot = XCUIScreen.main.screenshot()
            let attachment = XCTAttachment(screenshot: shot)
            attachment.name = "\(name)_\(suffix).png"
            attachment.lifetime = .keepAlways
            add(attachment)
            guard let image = shot.image.cgImage else { return [] }
            let area = CGRect(x: 0, y: Double(image.height) * 0.36, width: Double(image.width), height: Double(image.height) * 0.12)
            var pixels = [UInt8](repeating: 0, count: 200 * 50 * 4)
            guard let part = image.cropping(to: area), let context = CGContext(
                data: &pixels, width: 200, height: 50, bitsPerComponent: 8, bytesPerRow: 800, space: CGColorSpaceCreateDeviceRGB(),
                bitmapInfo: CGImageAlphaInfo.premultipliedLast.rawValue
            ) else { return [] }
            context.draw(part, in: CGRect(x: 0, y: 0, width: 200, height: 50))
            return pixels
        }
        let first: [UInt8] = row("1")
        pause(seconds)
        let second: [UInt8] = row("2")
        return zip(first, second).map { abs(Double($0) - Double($1)) }.reduce(0, +) / Double(max(1, first.count))
    }
}
