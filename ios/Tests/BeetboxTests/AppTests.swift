import BeetboxCore
import SwiftUI
import XCTest
@testable import Beetbox

final class AppTests: XCTestCase {
    @MainActor
    private func drawer(_ name: String = #function) throws -> UserDefaults {
        let drawer: UserDefaults = try XCTUnwrap(UserDefaults(suiteName: "test.\(name)"))
        drawer.removePersistentDomain(forName: "test.\(name)")
        return drawer
    }

    @MainActor
    func testSettingsSurviveARestart() throws {
        let defaults: UserDefaults = try drawer()
        let first = AppSettings(defaults: defaults)
        XCTAssertNil(first.ageBracket)
        XCTAssertTrue(first.isGuiding)
        XCTAssertTrue(first.gardenSounds)
        first.ageBracket = .underSixteen
        first.guideStep = 3
        first.gardenSounds = false
        first.takeLength = .long
        first.extraMixes = 2
        first.lastGarden = .night
        XCTAssertTrue(first.remember(combo: "morning_1", now: Date()))
        XCTAssertFalse(first.remember(combo: "morning_1", now: Date()), "a page is new only once")
        let second = AppSettings(defaults: defaults)
        XCTAssertEqual(second.ageBracket, .underSixteen)
        XCTAssertFalse(second.isGuiding)
        XCTAssertFalse(second.gardenSounds)
        XCTAssertEqual(second.takeLength, .long)
        XCTAssertEqual(second.extraMixes, 2)
        XCTAssertEqual(second.lastGarden, .night)
        XCTAssertEqual(second.foundCombos.count, 1)
    }

    /// Only the bracket may be stored, never the year.
    @MainActor
    func testTheYearOfBirthIsNotStored() throws {
        let defaults: UserDefaults = try drawer()
        let settings = AppSettings(defaults: defaults)
        settings.ageBracket = AgeBracket(birthYear: 1987, now: Date(), calendar: Calendar(identifier: .gregorian))
        let everything = String(describing: defaults.persistentDomain(forName: "test.testTheYearOfBirthIsNotStored()") ?? [:])
        XCTAssertFalse(everything.contains("1987"))
        XCTAssertTrue(everything.contains("sixteenOrOlder"))
    }

    @MainActor
    func testMixesAreSavedRenamedAndDeleted() throws {
        let library = MixLibrary(inMemory: true)
        let mix: Mix = try XCTUnwrap(Mix(code: "B1m:a0.-.c2.-.-.-.h1x"))
        let item: MixItem = try XCTUnwrap(library.add(mix, name: "  Two\nlines  "))
        XCTAssertEqual(item.name, "Two lines")
        XCTAssertEqual(item.mix, mix)
        library.rename(item.id, to: "Breakfast")
        XCTAssertEqual(library.items.first?.name, "Breakfast")
        library.rename(item.id, to: "   ")
        XCTAssertEqual(library.items.first?.name, "Breakfast", "a mix always has a name")
        library.delete(item.id)
        XCTAssertTrue(library.items.isEmpty)
    }

    func testFileNames() {
        XCTAssertEqual(FileName.clean("A/B: C?"), "A B  C")
        XCTAssertEqual(FileName.clean("  "), "Beetbox")
        XCTAssertEqual(FileName.clean("..."), "Beetbox")
        XCTAssertEqual(FileName.clean(String(repeating: "x", count: 200)).count, 48)
    }

    func testSoundBehaviour() {
        XCTAssertEqual(SoundBehaviour().category, .playback)
        XCTAssertEqual(SoundBehaviour(followsSilentSwitch: true).category, .soloAmbient)
        XCTAssertEqual(SoundBehaviour(followsSilentSwitch: true, mixesWithOthers: true).category, .ambient)
        XCTAssertEqual(SoundBehaviour(mixesWithOthers: true).options, [.mixWithOthers])
        XCTAssertEqual(SoundBehaviour().options, [])
    }

    func testClockReadings() {
        let reading = ClockReading(hostSeconds: 100, beat: 32, secondsPerBeat: 0.5, latency: 0.2)
        XCTAssertEqual(reading.renderedBeat(at: 101), 34, accuracy: 1e-9)
        XCTAssertEqual(reading.audibleBeat(at: 101), 33.6, accuracy: 1e-9)
    }

    func testAdsStayWithinTheirRules() {
        let now = Date()
        var policy = AdPolicy(installDate: now.addingTimeInterval(-3 * 86_400), launches: 5, actionsSinceLast: 2, lastShown: nil, shownToday: 0)
        XCTAssertTrue(policy.allowsInterstitial(now: now, isPro: false))
        XCTAssertFalse(policy.allowsInterstitial(now: now, isPro: true))
        policy.lastShown = now.addingTimeInterval(-60)
        XCTAssertFalse(policy.allowsInterstitial(now: now, isPro: false))
        policy.lastShown = nil
        policy.shownToday = AppConfig.AdRules.maxInterstitialsPerDay
        XCTAssertFalse(policy.allowsInterstitial(now: now, isPro: false))
    }
}

/// The designer's files and the asset catalog belong together.
final class PictureTests: XCTestCase {
    func testEveryVegetableIsCompleteInEveryGarden() throws {
        let rig: RigFile = try XCTUnwrap(RigFile.shared)
        for garden in GardenID.allCases {
            let pictures = ScenePictures(garden: garden)
            XCTAssertEqual(pictures.spots.count, Bed.holeCount)
            XCTAssertEqual(pictures.sprouts.count, 3)
            XCTAssertNotNil(pictures.holeBack)
            XCTAssertNotNil(pictures.holeFront)
            XCTAssertNotNil(pictures.can)
            for role in Role.allCases {
                let art: CharacterArt = try XCTUnwrap(CharacterArt(role: role, garden: garden, rig: rig), "\(garden) \(role)")
                XCTAssertFalse(art.faces.isEmpty)
                for face in art.faces {
                    XCTAssertNotNil(face.open, "\(role)")
                    XCTAssertNotNil(face.closed, "\(role)")
                    XCTAssertNotNil(face.mouthA, "\(role)")
                    XCTAssertNotNil(face.smile, "\(role)")
                }
                XCTAssertEqual(Set(art.hierarchy).count, art.parts.count)
            }
        }
    }

    func testPagesAndPacketsExist() {
        for combo in Combo.all { XCTAssertNotNil(UIImage(named: "diary_\(combo.id)"), combo.id) }
        for role in Role.allCases {
            XCTAssertNotNil(UIImage(named: "packet_\(role.rawValue)"))
            XCTAssertNotNil(UIImage(named: "seed_\(role.rawValue)"))
        }
        for garden in GardenID.allCases { XCTAssertNotNil(UIImage(named: "garden_card_\(garden.rawValue)")) }
    }

    /// All seven touch areas are on the screen and at least 44 points wide on the smallest and the largest phone.
    func testHolesFitEveryPhone() {
        let spots: [HoleSpot] = ScenePictures(garden: .morning).spots
        for size in [CGSize(width: 375, height: 667), CGSize(width: 402, height: 874), CGSize(width: 440, height: 956)] {
            let frame = StageFrame(size: size)
            for spot in spots {
                let rect: CGRect = frame.touchRect(of: spot)
                XCTAssertGreaterThanOrEqual(rect.width, 44)
                XCTAssertGreaterThanOrEqual(rect.minX, -12)
                XCTAssertLessThanOrEqual(rect.maxX, size.width + 12)
                XCTAssertGreaterThan(rect.minY, 40)
            }
        }
    }
}
