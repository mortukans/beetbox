import XCTest

/// Walks the main paths without ads. Sound runs in the simulator, so the band really has to start and keep time.
final class FlowTests: XCTestCase {
    override func setUp() { continueAfterFailure = false }

    /// Waits until the garden has loaded its pictures and sounds. Slow simulators need far longer than a phone.
    @MainActor
    private func waitForStage(_ app: XCUIApplication, timeout: TimeInterval = 120) {
        let loading: XCUIElement = app.descendants(matching: .any)["stageLoading"].firstMatch
        let gone = XCTNSPredicateExpectation(predicate: NSPredicate(format: "exists == false"), object: loading)
        _ = XCTWaiter().wait(for: [gone], timeout: timeout)
    }

    @MainActor
    private func launch(_ arguments: [String]) -> XCUIApplication {
        let app = XCUIApplication()
        app.launchArguments = ["-noAds"] + arguments
        app.launch()
        return app
    }

    @MainActor
    private func element(_ id: String, in app: XCUIApplication) -> XCUIElement { app.descendants(matching: .any)[id].firstMatch }

    @MainActor
    private func waitForValue(_ element: XCUIElement, containing text: String, timeout: TimeInterval = 20) {
        let expected = XCTNSPredicateExpectation(predicate: NSPredicate(format: "value CONTAINS %@", text), object: element)
        XCTAssertEqual(XCTWaiter().wait(for: [expected], timeout: timeout), .completed, "\(element.label): \(String(describing: element.value))")
    }

    /// From a fresh install to the first singing vegetable: one tap, no question, no paywall.
    @MainActor
    func testFirstSeed() {
        let app = launch(["-demoData", "-emptyStage", "-forceFree"])
        let beet: XCUIElement = element("packet_beet", in: app)
        XCTAssertTrue(beet.waitForExistence(timeout: 60))
        waitForStage(app)
        XCTAssertTrue(element("hint", in: app).waitForExistence(timeout: 10))
        beet.tap()
        waitForValue(beet, containing: "planted")
        // The first seed goes into the middle of the front row.
        let hole: XCUIElement = element("hole_5", in: app)
        waitForValue(hole, containing: "Tune 1")
        hole.tap()
        waitForValue(hole, containing: "Tune 2")
        element("packet_carrot", in: app).tap()
        waitForValue(element("packet_carrot", in: app), containing: "planted")
        XCTAssertFalse(app.buttons["closePaywall"].exists)
        XCTAssertFalse(element("yearWheel", in: app).exists)
    }

    @MainActor
    func testSwipesPullAndHarvest() {
        let app = launch(["-demoData", "-emptyStage", "-skipOnboarding", "-forceFree", "-screen", "morning"])
        let beet: XCUIElement = element("packet_beet", in: app)
        XCTAssertTrue(beet.waitForExistence(timeout: 60))
        waitForStage(app)
        beet.tap()
        element("packet_corn", in: app).tap()
        let hole: XCUIElement = element("hole_5", in: app)
        waitForValue(hole, containing: "Tune 1")
        hole.swipeDown()
        waitForValue(hole, containing: "in the soil")
        hole.swipeUp()
        let gone = XCTNSPredicateExpectation(predicate: NSPredicate(format: "label CONTAINS 'Empty'"), object: hole)
        XCTAssertEqual(XCTWaiter().wait(for: [gone], timeout: 10), .completed)
    }

    @MainActor
    func testSaveAMixAndPlayItAgain() {
        let app = launch(["-demoData", "-skipOnboarding", "-forcePro", "-screen", "morning"])
        let save: XCUIElement = app.buttons["saveMix"]
        XCTAssertTrue(save.waitForExistence(timeout: 60))
        waitForStage(app)
        waitForValue(element("packet_beet", in: app), containing: "planted")
        save.tap()
        let confirm: XCUIElement = app.buttons["confirmSave"]
        XCTAssertTrue(confirm.waitForExistence(timeout: 5))
        confirm.tap()
        app.buttons["leaveStage"].tap()
        app.buttons["tab_mixes"].firstMatch.tap()
        let play: XCUIElement = app.buttons["playMix"].firstMatch
        XCTAssertTrue(play.waitForExistence(timeout: 10))
        play.tap()
        XCTAssertTrue(app.buttons["saveMix"].waitForExistence(timeout: 20))
    }

    @MainActor
    func testTheGreenhouseIsLockedForFreePlayers() {
        let app = launch(["-demoData", "-noPass", "-skipOnboarding", "-forceFree", "-screen", "gardens"])
        let card: XCUIElement = element("garden_greenhouse", in: app)
        XCTAssertTrue(card.waitForExistence(timeout: 20))
        card.tap()
        XCTAssertTrue(app.buttons["earnGreenhouse"].waitForExistence(timeout: 5))
        app.buttons["seePro"].tap()
        // An adult sees the paywall at once, above the sheet, and can close it at once.
        let close: XCUIElement = app.buttons["closePaywall"]
        XCTAssertTrue(close.waitForExistence(timeout: 5))
        close.tap()
        XCTAssertTrue(app.buttons["earnGreenhouse"].waitForExistence(timeout: 5))
    }

    /// Children meet the sum before the paywall. A wrong answer brings a new one.
    @MainActor
    func testAChildNeedsAGrownUp() {
        let app = launch(["-demoData", "-noPass", "-skipOnboarding", "-asChild", "-forceFree", "-screen", "gardens"])
        let card: XCUIElement = element("garden_greenhouse", in: app)
        XCTAssertTrue(card.waitForExistence(timeout: 20))
        card.tap()
        XCTAssertTrue(app.buttons["seePro"].waitForExistence(timeout: 5))
        app.buttons["seePro"].tap()
        let field: XCUIElement = app.textFields["sumAnswer"]
        XCTAssertTrue(field.waitForExistence(timeout: 5))
        XCTAssertFalse(app.buttons["closePaywall"].exists)
        field.tap()
        field.typeText("1")
        app.buttons["checkContinue"].tap()
        XCTAssertFalse(app.buttons["closePaywall"].exists)
        let numbers: [Int] = app.staticTexts["sum"].label.split(whereSeparator: { !$0.isNumber }).compactMap { Int($0) }
        XCTAssertEqual(numbers.count, 2, app.staticTexts["sum"].label)
        field.tap()
        field.typeText(String(numbers.reduce(1, *)))
        app.buttons["checkContinue"].tap()
        XCTAssertTrue(app.buttons["closePaywall"].waitForExistence(timeout: 5))
    }

    /// Nothing leaves the app without a grown-up, a song file neither.
    @MainActor
    func testAChildNeedsAGrownUpToShare() {
        let app = launch(["-demoData", "-skipOnboarding", "-asChild", "-forcePro", "-screen", "mixes"])
        let menu: XCUIElement = element("mixMenu", in: app)
        XCTAssertTrue(menu.waitForExistence(timeout: 20))
        menu.tap()
        app.buttons["Make a song file"].firstMatch.tap()
        let make: XCUIElement = app.buttons["makeSong"]
        XCTAssertTrue(make.waitForExistence(timeout: 5))
        make.tap()
        let share: XCUIElement = app.buttons["shareSong"]
        XCTAssertTrue(share.waitForExistence(timeout: 60))
        share.tap()
        XCTAssertTrue(app.textFields["sumAnswer"].waitForExistence(timeout: 5))
    }

    /// The age question comes with the first visit to the home screen and does not go on without an answer.
    @MainActor
    func testTheAgeQuestion() {
        let app = launch(["-demoData", "-forceFree", "-screen", "gardens"])
        let next: XCUIElement = app.buttons["ageContinue"]
        XCTAssertTrue(next.waitForExistence(timeout: 20))
        XCTAssertFalse(next.isEnabled)
        app.pickerWheels.firstMatch.adjust(toPickerWheelValue: "1987")
        XCTAssertTrue(next.isEnabled)
        next.tap()
        XCTAssertTrue(element("garden_morning", in: app).waitForExistence(timeout: 5))
    }

    @MainActor
    func testDiaryPages() {
        let app = launch(["-demoData", "-skipOnboarding", "-forceFree", "-screen", "diary"])
        XCTAssertTrue(app.staticTexts["diaryCount"].waitForExistence(timeout: 20))
        XCTAssertTrue(app.staticTexts["diaryCount"].label.contains("4"))
        app.buttons["page_morning_3"].tap()
        XCTAssertTrue(app.staticTexts["comboText"].waitForExistence(timeout: 5))
    }
}
