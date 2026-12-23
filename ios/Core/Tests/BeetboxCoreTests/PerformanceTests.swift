import XCTest
@testable import BeetboxCore

final class PerformanceTests: XCTestCase {
    private let gardens: [Transport] = [.morning, Transport(loopFrames: 504_000, sampleRate: 44_100), Transport(loopFrames: 423_360, sampleRate: 44_100)]

    func testSongsAreComplete() {
        for transport in gardens {
            let fade = FadeWindow(transport: transport)
            for seed in 0 ..< 60 {
                let mix: Mix = SurpriseMix.make(garden: .morning, allowed: Set(Role.allCases), seed: UInt64(seed))
                let song: Performance = SongArranger.song(for: mix, secondsPerBeat: transport.secondsPerBeat)
                let seconds: Double = transport.seconds(beats: song.beats)
                XCTAssertTrue((25 ... 66).contains(seconds), "\(seconds) seconds with \(mix.roles.count) singers")
                XCTAssertEqual(song.waterRuns.count, 1)
                let water: Double = song.waterRuns[0].start
                XCTAssertEqual(water.truncatingRemainder(dividingBy: 16), 0)
                var cursor = 0
                let plan: MixPlan = song.plan(at: water, cursor: &cursor)
                for slot in mix.slots.compactMap({ $0 }) {
                    XCTAssertEqual(plan.gain(role: slot.role, voice: slot.voice, at: water, fade: fade), 1, "\(slot.role) is in before the watering")
                }
                XCTAssertEqual(song.master(at: song.end), 0)
                XCTAssertEqual(song.master(at: song.start + 1), 1)
            }
        }
    }

    func testARecordingRemembersEveryChange() {
        var stage: Stage = .playing(.morning, [(.beet, 0)])
        _ = stage.settle(at: 7)
        var take = Performance(garden: .morning, start: 8, plan: stage.plan)
        stage.plant(.corn, now: 9)
        take.note(stage.plan, at: 9)
        take.note(stage.plan, at: 10)
        XCTAssertEqual(take.moments.count, 2, "the same plan twice is one moment")
        stage.water(now: 13)
        take.note(stage.plan, at: 13)
        take.finish(at: 40)
        XCTAssertEqual(take.beats, 32)
        XCTAssertEqual(take.waterRuns, [WaterRun(start: 16)])
        let fade = FadeWindow(transport: .morning)
        var cursor = 0
        XCTAssertEqual(take.plan(at: 8.5, cursor: &cursor).gain(role: .corn, voice: 0, at: 8.5, fade: fade), 0)
        XCTAssertEqual(take.plan(at: 12, cursor: &cursor).gain(role: .corn, voice: 0, at: 12, fade: fade), 1)
        XCTAssertEqual(cursor, 1)
    }

    func testAWateringThatWasCancelledIsNotHeard() {
        var stage: Stage = .playing(.morning, [(.beet, 0)])
        var take = Performance(garden: .morning, start: 0, plan: stage.plan)
        stage.water(now: 1)
        take.note(stage.plan, at: 1)
        stage.stopWater()
        take.note(stage.plan, at: 2)
        take.finish(at: 32)
        XCTAssertEqual(take.waterRuns, [])
    }

    func testTakesEndOnABar() {
        for transport in gardens {
            for length in TakeLength.allCases {
                let end: Double = length.end(from: 12, secondsPerBeat: transport.secondsPerBeat)
                XCTAssertEqual((end - 12).truncatingRemainder(dividingBy: 4), 0)
                XCTAssertEqual(transport.seconds(beats: end - 12), Double(length.rawValue), accuracy: 1.5)
            }
        }
    }
}
