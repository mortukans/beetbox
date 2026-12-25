import AVFoundation
import BeetboxCore
import XCTest
@testable import Beetbox

/// The live band with the real engine: everything iOS can do to it in the middle of a song.
/// The messages of iOS are posted by the test, so this proves our answer to them, not how a phone sends them.
@MainActor
final class BandTests: XCTestCase {
    private var model: StageModel!

    override func setUp() async throws { model = try await openGarden(.morning) }

    override func tearDown() async throws {
        await close(model)
        model = nil
    }

    // MARK: Trouble

    func testACallStopsTheBandAndItsEndBringsItBack() async throws {
        try await playSome()
        let before: Double = model.renderedBeat
        interrupt(.began)
        try await wait("waiting") { self.model.status == .interrupted }
        XCTAssertNil(model.audibleBeat, "nothing moves to a beat that nobody hears")
        interrupt(.ended, options: .shouldResume)
        try await playsAgain(after: before)
    }

    func testAnInterruptionWithoutResumeWaitsForTheButton() async throws {
        try await playSome()
        let before: Double = model.renderedBeat
        interrupt(.began)
        try await wait("waiting") { self.model.status == .interrupted }
        interrupt(.ended)
        try await Task.sleep(for: .milliseconds(600))
        XCTAssertEqual(model.status, .interrupted)
        model.playAgain()
        try await playsAgain(after: before)
    }

    /// The call covers the app, ends while Beetbox is in the background, and the person comes back.
    func testACallWithTheAppInTheBackground() async throws {
        try await playSome()
        let before: Double = model.renderedBeat
        interrupt(.began)
        model.setActive(false, inBackground: true)
        interrupt(.ended, options: .shouldResume)
        try await Task.sleep(for: .milliseconds(600))
        XCTAssertNotEqual(model.status, .playing, "never plays in the background")
        model.setActive(true)
        try await playsAgain(after: before)
    }

    func testUnpluggedHeadphonesWaitForATap() async throws {
        try await playSome()
        let before: Double = model.renderedBeat
        changeRoute(.oldDeviceUnavailable)
        try await wait("waiting") { self.model.status == .interrupted }
        // Leaving the app and coming back must not start the speaker either.
        model.setActive(false, inBackground: true)
        model.setActive(true)
        try await Task.sleep(for: .milliseconds(600))
        XCTAssertEqual(model.status, .interrupted)
        model.playAgain()
        try await playsAgain(after: before)
    }

    func testNewHeadphonesDoNotStopTheBand() async throws {
        try await playSome()
        changeRoute(.newDeviceAvailable)
        try await Task.sleep(for: .milliseconds(500))
        XCTAssertEqual(model.status, .playing)
        XCTAssertNotNil(model.audibleBeat)
    }

    func testACrashOfTheAudioSystemIsSurvived() async throws {
        try await playSome()
        let before: Double = model.renderedBeat
        NotificationCenter.default.post(name: AVAudioSession.mediaServicesWereResetNotification, object: AVAudioSession.sharedInstance())
        // The band never says that it stopped, only its clock is empty until the new engine runs.
        try await wait("the old engine is gone") { self.model.audibleBeat == nil }
        try await playsAgain(after: before)
    }

    func testBackgroundAndReturn() async throws {
        try await playSome()
        let bed: Mix = model.stage.mix
        for _ in 0 ..< 5 {
            let before: Double = model.renderedBeat
            model.setActive(false, inBackground: true)
            try await wait("quiet") { self.model.status == .suspended }
            model.setActive(true)
            try await playsAgain(after: before)
        }
        XCTAssertEqual(model.stage.mix, bed)
        XCTAssertNotNil(model.settings.lastBands[GardenID.morning.rawValue], "the band is remembered when the app goes away")
    }

    /// "Try again" after a dead engine: the planted band sings again.
    func testTryAgainBringsTheBandBack() async throws {
        try await playSome()
        let bed: Mix = model.stage.mix
        model.engine.onStatus?(.failed)
        XCTAssertEqual(model.phase, .failed)
        await model.open()
        XCTAssertEqual(model.phase, .ready)
        try await wait("the band sings") { self.model.status == .playing && self.model.audibleBeat != nil }
        XCTAssertEqual(model.stage.mix, bed)
    }

    // MARK: Screen and recording

    func testTheScreenStaysOnOnlyWhileTheBandPlays() async throws {
        XCTAssertFalse(UIApplication.shared.isIdleTimerDisabled)
        try await playSome()
        XCTAssertTrue(UIApplication.shared.isIdleTimerDisabled)
        model.clear()
        try await wait("everybody is gone") { self.model.status == .idle }
        XCTAssertFalse(UIApplication.shared.isIdleTimerDisabled)
    }

    /// Harvesting everybody during a recording must not leave it running for ever.
    func testARecordingEndsAlsoWithAnEmptyBed() async throws {
        try await playSome()
        model.settings.takeLength = .short
        await model.startTake(withFilm: false)
        try await wait("recording", seconds: 10) { if case .running = self.model.take { return true } else { return false } }
        model.nextLoop(5)
        model.clear()
        try await wait("the end of the take", seconds: 45) { self.model.takeResult != nil }
        XCTAssertEqual(model.take, .idle)
        XCTAssertEqual(try XCTUnwrap(model.takeResult).seconds, 30, accuracy: 1.5)
        try await wait("quiet") { self.model.status == .idle }
    }

    func testACallEndsARecordingButKeepsIt() async throws {
        try await playSome()
        await model.startTake(withFilm: false)
        try await wait("recording", seconds: 10) { if case .running = self.model.take { return true } else { return false } }
        try await Task.sleep(for: .seconds(3))
        interrupt(.began)
        try await wait("the short piece") { self.model.takeResult != nil }
        XCTAssertLessThan(try XCTUnwrap(model.takeResult).seconds, 12)
    }

    // MARK: Long sessions

    /// The beat follows the clock of the phone and the loops never slip.
    func testTheBeatKeepsTimeForAMinute() async throws {
        try await playSome()
        let start: ClockReading = try XCTUnwrap(model.engine.clock.current)
        try await Task.sleep(for: .seconds(60))
        let end: ClockReading = try XCTUnwrap(model.engine.clock.current)
        let heard: Double = (end.beat - start.beat) * end.secondsPerBeat
        XCTAssertEqual(heard, end.hostSeconds - start.hostSeconds, accuracy: 0.05)
        XCTAssertEqual(model.status, .playing)
    }

    func testChangingTunesQuicklyLeavesOneVoicePerVegetable() async throws {
        try await playSome()
        for index in 0 ..< 200 {
            model.nextLoop(5)
            if index % 9 == 0 { model.togglePulled(5) }
            if index % 13 == 0 { model.setSolo(index % 2 == 0 ? 5 : nil) }
            try await Task.sleep(for: .milliseconds(50))
        }
        model.setSolo(nil)
        try await Task.sleep(for: .seconds(4))
        let fade = FadeWindow(transport: model.transport)
        for role in Role.allCases {
            let open: Double = (0 ..< Bed.voicesPerRole).map { model.stage.plan.voiceGain(role: role, voice: $0, at: model.renderedBeat, fade: fade) }.reduce(0, +)
            XCTAssertEqual(open, model.stage.hole(of: role) == nil ? 0 : 1, accuracy: 0.001, "\(role)")
        }
        XCTAssertEqual(model.status, .playing)
    }

    func testTwentyGardensLeaveNoMemoryBehind() async throws {
        await close(model)
        var sizes: [Double] = []
        for round in 0 ..< 20 {
            let next: StageModel = try await openGarden(GardenID.allCases[round % 3])
            next.plant(.beet)
            try await wait("playing") { next.status == .playing }
            await close(next)
            try await Task.sleep(for: .milliseconds(300))
            sizes.append(Self.megabytes())
        }
        print("DIAG memory after each garden, MB:", sizes.map { Int($0) })
        let early: Double = try XCTUnwrap(sizes[3 ..< 6].max())
        let late: Double = try XCTUnwrap(sizes[17 ..< 20].max())
        XCTAssertLessThan(late, early + 60)
        model = try await openGarden(.morning)
    }

    func testAdsAreNotKeptLongerThanGoogleDoes() {
        let now = Date()
        XCTAssertFalse(Ads.isTooOld(now.addingTimeInterval(-50 * 60), now: now))
        XCTAssertTrue(Ads.isTooOld(now.addingTimeInterval(-60 * 60), now: now))
        XCTAssertTrue(Ads.isTooOld(.distantPast, now: now))
    }

    // MARK: Helpers

    private func openGarden(_ garden: GardenID) async throws -> StageModel {
        let drawer: UserDefaults = try XCTUnwrap(UserDefaults(suiteName: "test.band"))
        drawer.removePersistentDomain(forName: "test.band")
        let settings = AppSettings(defaults: drawer)
        let result = StageModel(garden: garden, allowed: Set(Role.allCases), settings: settings, engine: BandEngine(), haptics: Haptics())
        await result.open()
        XCTAssertEqual(result.phase, .ready)
        return result
    }

    private func close(_ model: StageModel) async {
        await withCheckedContinuation { (continuation: CheckedContinuation<Void, Never>) in
            model.close { _ in continuation.resume() }
        }
    }

    private func playSome() async throws {
        model.plant(.beet, in: 5)
        model.plant(.carrot)
        model.plant(.corn)
        try await wait("the band sings") { self.model.status == .playing && (self.model.audibleBeat ?? -1) > 2 }
    }

    /// Plays, on a later beat than before, and the beat moves on.
    private func playsAgain(after before: Double) async throws {
        try await wait("the band is back") { self.model.status == .playing && (self.model.audibleBeat ?? -1) > before }
        let beat: Double = try XCTUnwrap(model.audibleBeat)
        try await Task.sleep(for: .milliseconds(700))
        XCTAssertGreaterThan(try XCTUnwrap(model.audibleBeat), beat + 0.5)
        XCTAssertFalse(model.stage.isEmpty)
    }

    private func wait(_ what: String, seconds: Double = 20, until isTrue: () -> Bool) async throws {
        let end: Double = BandClock.now() + seconds
        while !isTrue() {
            if BandClock.now() > end {
                XCTFail("waited in vain for: \(what); status \(model.status), take \(model.take)")
                throw CancellationError()
            }
            try await Task.sleep(for: .milliseconds(20))
        }
    }

    private func interrupt(_ type: AVAudioSession.InterruptionType, options: AVAudioSession.InterruptionOptions = []) {
        var info: [AnyHashable: Any] = [AVAudioSessionInterruptionTypeKey: type.rawValue]
        if type == .ended { info[AVAudioSessionInterruptionOptionKey] = options.rawValue }
        NotificationCenter.default.post(name: AVAudioSession.interruptionNotification, object: AVAudioSession.sharedInstance(), userInfo: info)
    }

    private func changeRoute(_ reason: AVAudioSession.RouteChangeReason) {
        NotificationCenter.default.post(
            name: AVAudioSession.routeChangeNotification, object: AVAudioSession.sharedInstance(),
            userInfo: [AVAudioSessionRouteChangeReasonKey: reason.rawValue]
        )
    }

    private static func megabytes() -> Double {
        var info = task_vm_info_data_t()
        var count = mach_msg_type_number_t(MemoryLayout<task_vm_info_data_t>.size / MemoryLayout<natural_t>.size)
        let result: kern_return_t = withUnsafeMutablePointer(to: &info) { pointer in
            pointer.withMemoryRebound(to: integer_t.self, capacity: Int(count)) { task_info(mach_task_self_, task_flavor_t(TASK_VM_INFO), $0, &count) }
        }
        return result == KERN_SUCCESS ? Double(info.phys_footprint) / 1_048_576 : 0
    }
}
