import XCTest
@testable import BeetboxCore

final class MixTests: XCTestCase {
    private struct Case: Decodable {
        let garden: String
        let free: Bool
        let seed: UInt64
        let code: String
    }

    func testSurpriseMixesMatchTheReferenceAndAreAlwaysABand() throws {
        let cases: [Case] = try Fixture.load("surprise")
        for item in cases {
            let garden: GardenID = try XCTUnwrap(GardenID(rawValue: item.garden))
            let allowed: Set<Role> = item.free ? Access.freeNightRoles : Set(Role.allCases)
            let mix: Mix = SurpriseMix.make(garden: garden, allowed: allowed, seed: item.seed)
            XCTAssertEqual(mix.code, item.code)
            XCTAssertEqual(Set(mix.roles.map(\.duty)).count, 3)
            XCTAssertTrue(allowed.isSuperset(of: mix.roles))
            let next: Mix = SurpriseMix.make(garden: garden, allowed: allowed, seed: item.seed, avoiding: mix)
            XCTAssertNotEqual(next, mix)
        }
    }

    func testCodesGoBothWays() throws {
        for seed in 0 ..< 200 {
            let mix: Mix = SurpriseMix.make(garden: .greenhouse, allowed: Set(Role.allCases), seed: UInt64(seed))
            XCTAssertEqual(Mix(code: mix.code), mix)
        }
        let pulled: Mix = try XCTUnwrap(Mix(code: "B1n:a0x.-.-.b2.-.-.h1"))
        XCTAssertEqual(pulled.slots[0], Mix.Slot(role: .beet, voice: 0, isPulled: true))
        XCTAssertEqual(pulled.slots[6]?.role, .mushroom)
    }

    func testDamagedCodesAreRefused() {
        let bad: [String] = ["", "B1m", "B2m:-.-.-.-.-.-.-", "B1q:-.-.-.-.-.-.-", "B1m:-.-.-.-.-.-", "B1m:a3.-.-.-.-.-.-", "B1m:i0.-.-.-.-.-.-",
                             "B1m:a0.a1.-.-.-.-.-", "B1m:a0y.-.-.-.-.-.-", "B1m:a.-.-.-.-.-.-", "B1m:é0.-.-.-.-.-.-", "B1m:-.-.-.-.-.-.-.-", "B1m:-:-"]
        for code in bad { XCTAssertNil(Mix(code: code), code) }
    }

    func testLockedVegetablesDropOut() throws {
        let mix: Mix = try XCTUnwrap(Mix(code: "B1n:a0.-.g1.-.-.-.h1"))
        XCTAssertEqual(mix.limited(to: Access.freeNightRoles).code, "B1n:a0.-.-.-.-.-.-")
    }

    private struct ComboCase: Decodable {
        let garden: String
        let singers: [[Int]]
        let found: [String]
    }

    func testCombinationsMatchTheReference() throws {
        let cases: [ComboCase] = try Fixture.load("combos")
        for item in cases {
            let garden: GardenID = try XCTUnwrap(GardenID(rawValue: item.garden))
            let singers: [ComboTracker.Singer] = item.singers.map { ComboTracker.Singer(role: Role.allCases[$0[0]], voice: $0[1]) }
            XCTAssertEqual(Combo.combos(in: garden).filter { $0.matches(singers) }.map(\.id), item.found, "\(item.singers)")
        }
    }

    func testNineCombinationsAndTwoOfThemFreeInNightSoil() {
        XCTAssertEqual(Combo.all.count, 9)
        XCTAssertEqual(Set(Combo.all.map(\.id)).count, 9)
        let free: [Combo] = Combo.combos(in: .night).filter { combo in combo.parts.allSatisfy { Access.freeNightRoles.contains($0.role) } }
        XCTAssertEqual(free.map(\.id), ["night_1", "night_2"])
    }
}
