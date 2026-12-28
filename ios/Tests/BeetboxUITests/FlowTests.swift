import StoreKitTest
import XCTest

/// Walks the main paths without ads. Sound runs in the simulator, so the band really has to start and keep time.
final class FlowTests: XCTestCase {
    override func setUp() { continueAfterFailure = false }

    /// Waits until the garden has loaded its pictures and sounds. Slow simulators need far longer than a phone.
    @MainActor
    private func waitForStage(_ app: XCUIApplication, timeout: TimeInterval = 300) {
        let loading: XCUIElement = app.descendants(matching: .any)["stageLoading"].firstMatch
        let gone = XCTNSPredicateExpectation(predicate: NSPredicate(format: "exists == false"), object: loading)
        _ = XCTWaiter().wait(for: [gone], timeout: timeout)
    }

    @MainActor
    private func launch(_ arguments: [String]) -> XCUIApplication {
        let app = XCUIApplication()
        app.launchArguments = ["-noAds", "-noReminders"] + arguments
        app.launch()
        return app
    }

    @MainActor
    private func element(_ id: String, in app: XCUIApplication) -> XCUIElement { app.descendants(matching: .any)[id].firstMatch }

    @MainActor
    private func waitForValue(_ element: XCUIElement, containing text: String, timeout: TimeInterval = 60) {
        let expected = XCTNSPredicateExpectation(predicate: NSPredicate(format: "value CONTAINS %@", text), object: element)
        XCTAssertEqual(XCTWaiter().wait(for: [expected], timeout: timeout), .completed, "\(element.label): \(String(describing: element.value))")
    }

    /// From a fresh install to the first singing vegetable: one tap, no question, no paywall.
    @MainActor
    func testFirstSeed() {
        let app = launch(["-demoData", "-emptyStage", "-forceFree"])
        let beet: XCUIElement = element("packet_beet", in: app)
        XCTAssertTrue(beet.waitForExistence(timeout: 180))
        waitForStage(app)
        XCTAssertTrue(element("hint", in: app).waitForExistence(timeout: 30))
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
        XCTAssertTrue(beet.waitForExistence(timeout: 180))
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
        XCTAssertTrue(save.waitForExistence(timeout: 180))
        waitForStage(app)
        waitForValue(element("packet_beet", in: app), containing: "planted")
        save.tap()
        let confirm: XCUIElement = app.buttons["confirmSave"]
        XCTAssertTrue(confirm.waitForExistence(timeout: 30))
        confirm.tap()
        app.buttons["leaveStage"].tap()
        app.buttons["tab_mixes"].firstMatch.tap()
        let play: XCUIElement = app.buttons["playMix"].firstMatch
        XCTAssertTrue(play.waitForExistence(timeout: 30))
        play.tap()
        XCTAssertTrue(app.buttons["saveMix"].waitForExistence(timeout: 90))
    }

    @MainActor
    func testTheGreenhouseIsLockedForFreePlayers() {
        let app = launch(["-demoData", "-noPass", "-skipOnboarding", "-forceFree", "-screen", "gardens"])
        let card: XCUIElement = element("garden_greenhouse", in: app)
        XCTAssertTrue(card.waitForExistence(timeout: 90))
        card.tap()
        XCTAssertTrue(app.buttons["earnGreenhouse"].waitForExistence(timeout: 30))
        app.buttons["seePro"].tap()
        // An adult sees the paywall at once, above the sheet, and can close it at once.
        let close: XCUIElement = app.buttons["closePaywall"]
        XCTAssertTrue(close.waitForExistence(timeout: 30))
        close.tap()
        XCTAssertTrue(app.buttons["earnGreenhouse"].waitForExistence(timeout: 30))
    }

    /// Children meet the sum before the paywall. A wrong answer brings a new one.
    @MainActor
    func testAChildNeedsAGrownUp() {
        let app = launch(["-demoData", "-noPass", "-skipOnboarding", "-asChild", "-forceFree", "-screen", "gardens"])
        let card: XCUIElement = element("garden_greenhouse", in: app)
        XCTAssertTrue(card.waitForExistence(timeout: 90))
        card.tap()
        XCTAssertTrue(app.buttons["seePro"].waitForExistence(timeout: 30))
        app.buttons["seePro"].tap()
        let field: XCUIElement = app.textFields["sumAnswer"]
        XCTAssertTrue(field.waitForExistence(timeout: 30))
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
        XCTAssertTrue(app.buttons["closePaywall"].waitForExistence(timeout: 30))
    }

    /// Nothing leaves the app without a grown-up, a song file neither.
    @MainActor
    func testAChildNeedsAGrownUpToShare() {
        let app = launch(["-demoData", "-skipOnboarding", "-asChild", "-forcePro", "-screen", "mixes"])
        let menu: XCUIElement = element("mixMenu", in: app)
        XCTAssertTrue(menu.waitForExistence(timeout: 90))
        menu.tap()
        app.buttons["Make a song file"].firstMatch.tap()
        let make: XCUIElement = app.buttons["makeSong"]
        XCTAssertTrue(make.waitForExistence(timeout: 30))
        make.tap()
        let share: XCUIElement = app.buttons["shareSong"]
        XCTAssertTrue(share.waitForExistence(timeout: 180))
        share.tap()
        XCTAssertTrue(app.textFields["sumAnswer"].waitForExistence(timeout: 30))
    }

    /// The age question comes with the first visit to the home screen and does not go on without an answer.
    @MainActor
    func testTheAgeQuestion() {
        let app = launch(["-demoData", "-forceFree", "-screen", "gardens"])
        let next: XCUIElement = app.buttons["ageContinue"]
        XCTAssertTrue(next.waitForExistence(timeout: 90))
        XCTAssertFalse(next.isEnabled)
        app.pickerWheels.firstMatch.adjust(toPickerWheelValue: "1987")
        XCTAssertTrue(next.isEnabled)
        next.tap()
        XCTAssertTrue(element("garden_morning", in: app).waitForExistence(timeout: 30))
    }

    @MainActor
    func testDiaryPages() {
        let app = launch(["-demoData", "-skipOnboarding", "-forceFree", "-screen", "diary"])
        XCTAssertTrue(app.staticTexts["diaryCount"].waitForExistence(timeout: 90))
        XCTAssertTrue(app.staticTexts["diaryCount"].label.contains("4"))
        app.buttons["page_morning_3"].tap()
        XCTAssertTrue(app.staticTexts["comboText"].waitForExistence(timeout: 30))
    }

    /// "Keep playing, everything you do is part of it": the vegetables answer while the recording runs.
    @MainActor
    func testVegetablesAnswerDuringARecording() {
        let app = launch(["-demoData", "-emptyStage", "-skipOnboarding", "-forceFree", "-screen", "morning"])
        let beet: XCUIElement = element("packet_beet", in: app)
        XCTAssertTrue(beet.waitForExistence(timeout: 180))
        waitForStage(app)
        beet.tap()
        let hole: XCUIElement = element("hole_5", in: app)
        waitForValue(hole, containing: "Tune 1")
        app.buttons["record"].tap()
        XCTAssertTrue(app.buttons["recordSound"].waitForExistence(timeout: 30))
        app.buttons["recordSound"].tap()
        let stop: XCUIElement = app.buttons["stopTake"]
        XCTAssertTrue(stop.waitForExistence(timeout: 30))
        hole.tap()
        waitForValue(hole, containing: "Tune 2")
        Thread.sleep(forTimeInterval: 4)
        stop.tap()
        XCTAssertTrue(app.buttons["closeResult"].waitForExistence(timeout: 15))
        app.buttons["closeResult"].tap()
        XCTAssertTrue(app.buttons["record"].waitForExistence(timeout: 30))
    }

    /// Two trips to the home screen of the phone: the band is there again and nobody is missing.
    @MainActor
    func testTheBandComesBackFromTheBackground() {
        let app = launch(["-demoData", "-skipOnboarding", "-forcePro", "-screen", "morning"])
        let record: XCUIElement = app.buttons["record"]
        XCTAssertTrue(record.waitForExistence(timeout: 180))
        waitForStage(app)
        for pause in [2.0, 40.0] {
            XCTAssertEqual(XCTWaiter().wait(for: [XCTNSPredicateExpectation(predicate: NSPredicate(format: "enabled == true"), object: record)], timeout: 60), .completed)
            XCUIDevice.shared.press(.home)
            Thread.sleep(forTimeInterval: pause)
            app.activate()
        }
        XCTAssertEqual(XCTWaiter().wait(for: [XCTNSPredicateExpectation(predicate: NSPredicate(format: "enabled == true"), object: record)], timeout: 60), .completed)
        XCTAssertFalse(app.buttons["stageMessageButton"].exists)
        waitForValue(element("packet_beet", in: app), containing: "planted")
    }

    /// The real database, with the app killed in between: save, find again, rename, delete.
    @MainActor
    func testAMixSurvivesTheEndOfTheApp() {
        var app = launch(["-skipOnboarding", "-forcePro", "-screen", "morning"])
        let beet: XCUIElement = element("packet_beet", in: app)
        XCTAssertTrue(beet.waitForExistence(timeout: 180))
        waitForStage(app)
        beet.tap()
        waitForValue(beet, containing: "planted")
        app.buttons["saveMix"].tap()
        XCTAssertTrue(app.buttons["confirmSave"].waitForExistence(timeout: 30))
        app.buttons["confirmSave"].tap()
        XCTAssertTrue(app.buttons["confirmSave"].waitForNonExistence(timeout: 10))
        app.terminate()
        app = launch(["-skipOnboarding", "-forcePro", "-screen", "mixes"])
        XCTAssertTrue(app.buttons["playMix"].firstMatch.waitForExistence(timeout: 90))
        element("mixMenu", in: app).tap()
        app.buttons["Rename"].firstMatch.tap()
        let field: XCUIElement = app.alerts.textFields.firstMatch
        XCTAssertTrue(field.waitForExistence(timeout: 30))
        field.typeText(" zebra")
        app.alerts.buttons["Save"].tap()
        // Seen on screen means written: the list is read back from the database after saving.
        let renamed = XCTNSPredicateExpectation(predicate: NSPredicate(format: "label CONTAINS 'zebra'"), object: app.buttons["playMix"].firstMatch)
        XCTAssertEqual(XCTWaiter().wait(for: [renamed], timeout: 60), .completed)
        app.terminate()
        app = launch(["-skipOnboarding", "-forcePro", "-screen", "mixes"])
        let row: XCUIElement = app.buttons["playMix"].firstMatch
        XCTAssertTrue(row.waitForExistence(timeout: 90))
        XCTAssertTrue(row.label.contains("zebra"), row.label)
        let before: Int = app.buttons.matching(identifier: "playMix").count
        element("mixMenu", in: app).tap()
        app.buttons["Delete"].firstMatch.tap()
        let sure: XCUIElement = app.sheets.buttons["Delete"].exists ? app.sheets.buttons["Delete"] : app.buttons["Delete"].firstMatch
        XCTAssertTrue(sure.waitForExistence(timeout: 30))
        sure.tap()
        let fewer = NSPredicate { _, _ in app.buttons.matching(identifier: "playMix").count == before - 1 }
        XCTAssertEqual(XCTWaiter().wait(for: [XCTNSPredicateExpectation(predicate: fewer, object: nil)], timeout: 10), .completed)
    }

    /// Yearly Pro bought on the paywall, then the subscription runs out while the app sleeps.
    @MainActor
    func testProIsBoughtAndEnds() throws {
        let session = try SKTestSession(configurationFileNamed: "Products")
        session.resetToDefaultState()
        session.disableDialogs = true
        session.clearTransactions()
        defer { session.clearTransactions() }
        let app = launch(["-demoData", "-skipOnboarding", "-screen", "settings"])
        let card: XCUIElement = element("proCard", in: app)
        XCTAssertTrue(card.waitForExistence(timeout: 90))
        XCTAssertFalse(card.label.contains("active"), card.label)
        card.tap()
        let buy: XCUIElement = app.buttons["buy"]
        XCTAssertTrue(buy.waitForExistence(timeout: 30))
        XCTAssertEqual(XCTWaiter().wait(for: [XCTNSPredicateExpectation(predicate: NSPredicate(format: "enabled == true"), object: buy)], timeout: 20), .completed)
        buy.tap()
        let active = NSPredicate(format: "label CONTAINS 'active'")
        XCTAssertTrue(app.buttons["closePaywall"].waitForNonExistence(timeout: 20))
        XCTAssertEqual(XCTWaiter().wait(for: [XCTNSPredicateExpectation(predicate: active, object: card)], timeout: 20), .completed)
        XCUIDevice.shared.press(.home)
        try session.expireSubscription(productIdentifier: "com.beetbox.app.pro.yearly")
        Thread.sleep(forTimeInterval: 2)
        app.activate()
        let ended = NSPredicate(format: "NOT (label CONTAINS 'active')")
        XCTAssertEqual(XCTWaiter().wait(for: [XCTNSPredicateExpectation(predicate: ended, object: card)], timeout: 20), .completed, card.label)
    }

    /// Lifetime from another phone is found by Restore, and a refund takes it away again.
    @MainActor
    func testLifetimeAndRefund() async throws {
        let session = try SKTestSession(configurationFileNamed: "Products")
        session.resetToDefaultState()
        session.disableDialogs = true
        session.clearTransactions()
        defer { session.clearTransactions() }
        let transaction = try await session.buyProduct(identifier: "com.beetbox.app.pro.lifetime")
        let app = launch(["-demoData", "-skipOnboarding", "-screen", "settings"])
        let card: XCUIElement = element("proCard", in: app)
        XCTAssertTrue(card.waitForExistence(timeout: 90))
        XCTAssertEqual(XCTWaiter().wait(for: [XCTNSPredicateExpectation(predicate: NSPredicate(format: "label CONTAINS 'active'"), object: card)], timeout: 20), .completed)
        try session.refundTransaction(identifier: UInt(transaction.id))
        XCTAssertEqual(XCTWaiter().wait(for: [XCTNSPredicateExpectation(predicate: NSPredicate(format: "NOT (label CONTAINS 'active')"), object: card)], timeout: 20), .completed)
    }
}
