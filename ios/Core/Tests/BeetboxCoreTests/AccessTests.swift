import XCTest
@testable import BeetboxCore

final class AccessTests: XCTestCase {
    private let now = Date(timeIntervalSince1970: 1_798_000_000)
    private var calendar: Calendar {
        var calendar = Calendar(identifier: .gregorian)
        calendar.timeZone = TimeZone(identifier: "Europe/Riga") ?? .gmt
        return calendar
    }

    func testGardens() {
        let free = Access(isPro: false, passEnds: nil, extraMixes: 0)
        XCTAssertTrue(free.canEnter(.morning, now: now))
        XCTAssertTrue(free.canEnter(.night, now: now))
        XCTAssertFalse(free.canEnter(.greenhouse, now: now))
        XCTAssertEqual(free.roles(in: .night).count, 5)
        XCTAssertEqual(free.roles(in: .greenhouse).count, 8)
        let pro = Access(isPro: true, passEnds: nil, extraMixes: 0)
        XCTAssertTrue(pro.canEnter(.greenhouse, now: now))
        XCTAssertEqual(pro.roles(in: .night).count, 8)
    }

    func testTheGreenhousePassLastsOneDay() {
        let ends: Date = now.addingTimeInterval(Access.passDuration)
        let visitor = Access(isPro: false, passEnds: ends, extraMixes: 0)
        XCTAssertTrue(visitor.canEnter(.greenhouse, now: now))
        XCTAssertTrue(visitor.canEnter(.greenhouse, now: ends.addingTimeInterval(-1)))
        XCTAssertFalse(visitor.canEnter(.greenhouse, now: ends))
        XCTAssertFalse(visitor.canEnter(.greenhouse, now: now.addingTimeInterval(-3600)), "the clock was turned back")
    }

    func testMixSlots() {
        XCTAssertTrue(Access(isPro: false, passEnds: nil, extraMixes: 0).canSaveMix(existing: 2))
        XCTAssertFalse(Access(isPro: false, passEnds: nil, extraMixes: 0).canSaveMix(existing: 3))
        XCTAssertTrue(Access(isPro: false, passEnds: nil, extraMixes: 2).canSaveMix(existing: 4))
        XCTAssertFalse(Access(isPro: false, passEnds: nil, extraMixes: 0).canSaveMix(existing: 40), "after Pro has ended")
        XCTAssertTrue(Access(isPro: true, passEnds: nil, extraMixes: 0).canSaveMix(existing: 40))
        XCTAssertEqual(Access(isPro: false, passEnds: nil, extraMixes: 1).freeSpots(existing: 9), 0)
    }

    /// In doubt the younger age counts: somebody may have their birthday tomorrow.
    func testAgeBrackets() {
        let year: Int = calendar.component(.year, from: now)
        func bracket(_ age: Int) -> AgeBracket { AgeBracket(birthYear: year - age, now: now, calendar: calendar) }
        XCTAssertEqual(bracket(0), .underSixteen)
        XCTAssertEqual(bracket(8), .underSixteen)
        XCTAssertEqual(bracket(16), .underSixteen)
        XCTAssertEqual(bracket(17), .sixteenOrOlder)
        XCTAssertEqual(bracket(60), .sixteenOrOlder)
        XCTAssertEqual(bracket(-5), .underSixteen)
        let years: [Int] = AgeBracket.years(now: now, calendar: calendar)
        XCTAssertEqual(years.first, year)
        XCTAssertEqual(years.count, 111)
    }

    func testGrownUpCheck() {
        for seed in 0 ..< 300 {
            let check = GrownUpCheck(seed: UInt64(seed))
            XCTAssertTrue((72 ... 171).contains(check.answer))
            XCTAssertTrue(check.accepts(" \(check.answer) "))
            XCTAssertFalse(check.accepts("\(check.answer + 1)"))
            XCTAssertFalse(check.accepts(""))
        }
    }

    func testAnAdNeedsThreeMinutesOfMusic() {
        var session = PlaySession()
        session.setPlaying(true, at: 100)
        XCTAssertFalse(session.allowsAd(at: 279))
        XCTAssertTrue(session.allowsAd(at: 280))
        session.setPlaying(false, at: 150)
        XCTAssertFalse(session.allowsAd(at: 9_999), "a paused stage does not count")
        session.setPlaying(true, at: 10_000)
        session.setPlaying(true, at: 10_060)
        XCTAssertEqual(session.total(at: 10_100), 150)
    }
}
