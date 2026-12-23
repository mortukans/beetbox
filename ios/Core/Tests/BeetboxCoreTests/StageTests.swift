import XCTest
@testable import BeetboxCore

final class StageTests: XCTestCase {
    private struct Run: Decodable {
        let garden: String
        let loopFrames: Int
        let steps: [Step]
    }

    private struct Step: Decodable {
        let now: Double
        let op: String
        let role: String?
        let hole: Int?
        let start: Double?
        let code: String
        let samples: [[Double]]
    }

    /// Twelve random evenings in the garden. Every loop has the same volume as in the reference, also in the middle of a fade.
    func testVolumesMatchTheReference() throws {
        let runs: [Run] = try Fixture.load("stage")
        for (number, run) in runs.enumerated() {
            let transport = Transport(loopFrames: run.loopFrames, sampleRate: 44_100)
            let fade = FadeWindow(transport: transport)
            var stage = Stage(garden: try XCTUnwrap(GardenID(rawValue: run.garden)), timing: StageTiming(transport: transport))
            for step in run.steps {
                _ = stage.settle(at: step.now)
                try apply(step, to: &stage)
                XCTAssertEqual(stage.mix.code, step.code, "run \(number) at \(step.now) \(step.op)")
                for sample in step.samples {
                    if sample[1] < 0 {
                        XCTAssertEqual(total(stage.plan, at: sample[0], fade: fade), sample[3], accuracy: 1e-3, "run \(number) at \(sample[0])")
                    } else {
                        let role: Role = try XCTUnwrap(Role.at(Int(sample[1])))
                        let gain: Double = stage.plan.gain(role: role, voice: Int(sample[2]), at: sample[0], fade: fade)
                        XCTAssertEqual(gain, sample[3], accuracy: 1e-4, "run \(number), \(role) at \(sample[0]) after \(step.op)")
                    }
                }
            }
        }
    }

    private func apply(_ step: Step, to stage: inout Stage) throws {
        switch step.op {
        case "plant":
            let role: Role = try XCTUnwrap(Role(rawValue: step.role ?? ""))
            stage.plant(role, in: step.hole, now: step.now, start: step.start)
        case "next": stage.nextVoice(hole: try XCTUnwrap(step.hole), now: step.now)
        case "pull": stage.togglePulled(hole: try XCTUnwrap(step.hole), now: step.now)
        case "harvest": stage.harvest(hole: try XCTUnwrap(step.hole), now: step.now)
        case "solo":
            let hole: Int = try XCTUnwrap(step.hole)
            stage.setSolo(stage.holes[hole]?.role, now: step.now)
        case "unsolo": stage.setSolo(nil, now: step.now)
        default: XCTFail(step.op)
        }
    }

    private func total(_ plan: MixPlan, at beat: Double, fade: FadeWindow) -> Double {
        var sum = 0.0
        for role in Role.allCases {
            for voice in 0 ..< Bed.voicesPerRole { sum += plan.gain(role: role, voice: voice, at: beat, fade: fade) }
        }
        return sum
    }

    func testASeedWaitsForTheBarAndSaysWhenItEnters() {
        var stage: Stage = .playing(.morning, [(.beet, 0)])
        XCTAssertEqual(stage.settle(at: 0), [.entered(hole: 5, role: .beet)])
        XCTAssertEqual(stage.plant(.carrot, in: 2, now: 1), .planted(hole: 2))
        XCTAssertEqual(stage.holes[2]?.entersAt, 4)
        XCTAssertEqual(stage.settle(at: 3.9), [])
        XCTAssertEqual(stage.settle(at: 4.01), [.entered(hole: 2, role: .carrot)])
        XCTAssertEqual(stage.plant(.carrot, in: 0, now: 5), .alreadyThere(hole: 2))
    }

    func testSevenVegetablesFillTheBed() {
        var stage = Stage(garden: .morning, timing: StageTiming(lead: 0.1))
        for role in Role.allCases.prefix(7) {
            guard case .planted = stage.plant(role, now: 0) else { return XCTFail("\(role) found no hole") }
        }
        XCTAssertTrue(stage.isFull)
        XCTAssertEqual(stage.plant(.mushroom, now: 0), .bedIsFull)
        XCTAssertEqual(stage.holes.compactMap { $0?.role }.count, 7)
        // A harvested hole is free at once, also before the vegetable has left.
        stage.harvest(hole: 3, now: 5)
        XCTAssertEqual(stage.plant(.mushroom, now: 5), .planted(hole: 3))
    }

    func testQuickTapsEndAtTheLastLoop() {
        var stage: Stage = .playing(.morning, [(.beet, 0)])
        _ = stage.settle(at: 1)
        stage.nextVoice(hole: 5, now: 1)
        stage.nextVoice(hole: 5, now: 1.1)
        XCTAssertEqual(stage.holes[5]?.soundingVoice(at: 3.9), 0)
        XCTAssertEqual(stage.holes[5]?.soundingVoice(at: 4), 2)
        XCTAssertEqual(stage.settle(at: 4.02), [.changed(hole: 5, voice: 2)])
        // A third tap comes back to the loop that is still playing: nothing to wait for.
        stage.nextVoice(hole: 5, now: 5)
        stage.setVoice(2, hole: 5, now: 5.1)
        XCTAssertNil(stage.holes[5]?.change)
    }

    func testPullTwiceBeforeTheBeatChangesNothing() {
        var stage: Stage = .playing(.morning, [(.beet, 0), (.corn, 0)])
        _ = stage.settle(at: 2)
        XCTAssertEqual(stage.togglePulled(hole: 5, now: 2.2), true)
        XCTAssertTrue(stage.isSounding(stage.holes[5]!, at: 2.9))
        XCTAssertFalse(stage.isSounding(stage.holes[5]!, at: 3))
        XCTAssertEqual(stage.togglePulled(hole: 5, now: 2.4), false)
        XCTAssertTrue(stage.isSounding(stage.holes[5]!, at: 2.5))
        let fade = FadeWindow(transport: .morning)
        XCTAssertEqual(stage.plan.gain(role: .beet, voice: 0, at: 3, fade: fade), 1)
    }

    func testSoloSilencesTheOthersAndEndsWithItsSinger() {
        var stage: Stage = .playing(.night, [(.beet, 0), (.corn, 1)])
        let fade = FadeWindow(transport: .morning)
        stage.setSolo(.corn, now: 1.5)
        XCTAssertEqual(stage.plan.gain(role: .beet, voice: 0, at: 2, fade: fade), 0)
        XCTAssertEqual(stage.plan.gain(role: .corn, voice: 1, at: 2, fade: fade), 1)
        let corn: Int = stage.hole(of: .corn) ?? -1
        stage.harvest(hole: corn, now: 4.5)
        XCTAssertNil(stage.solo)
        XCTAssertEqual(stage.plan.gain(role: .beet, voice: 0, at: 5, fade: fade), 1)
        XCTAssertEqual(stage.plan.gain(role: .corn, voice: 1, at: 5, fade: fade), 0)
    }

    func testLoadingAMixKeepsWhoIsAlreadyThere() throws {
        var stage: Stage = .playing(.morning, [(.beet, 0), (.corn, 1)])
        _ = stage.settle(at: 6)
        let mix: Mix = try XCTUnwrap(Mix(code: "B1m:a2.-.c0.-.-.-.h1x"))
        stage.load(mix, now: 6)
        XCTAssertEqual(stage.mix, mix)
        XCTAssertEqual(stage.holes[0]?.entersAt, 0, "the beet stays on stage")
        XCTAssertEqual(stage.holes[2]?.entersAt, 8)
        let fade = FadeWindow(transport: .morning)
        XCTAssertEqual(stage.plan.gain(role: .beet, voice: 0, at: 7.5, fade: fade), 1)
        XCTAssertEqual(stage.plan.gain(role: .beet, voice: 2, at: 8, fade: fade), 1)
        XCTAssertEqual(stage.plan.gain(role: .corn, voice: 1, at: 8, fade: fade), 0)
        XCTAssertEqual(stage.plan.gain(role: .mushroom, voice: 1, at: 8, fade: fade), 0)
    }

    func testWateringRunsOnceAndDrops() {
        var stage: Stage = .playing(.morning, [(.beet, 0)])
        XCTAssertTrue(stage.water(now: 1))
        XCTAssertFalse(stage.water(now: 9), "one can at a time")
        XCTAssertFalse(stage.settle(at: 19.9).contains(.dropped))
        XCTAssertTrue(stage.settle(at: 20.01).contains(.dropped))
        _ = stage.settle(at: 38)
        XCTAssertNil(stage.plan.water)
        XCTAssertTrue(stage.water(now: 38))
        var empty = Stage(garden: .night, timing: StageTiming(lead: 0.1))
        XCTAssertFalse(empty.water(now: 0))
    }

    func testWaterEffectMatchesTheReference() throws {
        let rows: [[Double]] = try Fixture.load("water")
        let run = WaterRun(start: 8)
        for row in rows {
            let effect: BandEffect = run.effect(at: row[0], fade: FadeWindow(transport: .morning))
            XCTAssertEqual(effect.highPass, row[1], accuracy: 1e-2, "\(row)")
            XCTAssertEqual(effect.echo, row[2], accuracy: 1e-5, "\(row)")
            XCTAssertEqual(effect.gain, row[3], accuracy: 1e-5, "\(row)")
        }
    }

    func testClearLeavesSilence() {
        var stage: Stage = .playing(.morning, [(.beet, 0), (.corn, 1), (.onion, 2)])
        stage.clear(now: 3.5)
        XCTAssertTrue(stage.isEmpty)
        XCTAssertFalse(stage.isSilent(at: 3.6))
        XCTAssertTrue(stage.isSilent(at: 4))
        XCTAssertEqual(stage.settle(at: 4).count, 3)
        XCTAssertTrue(stage.holes.allSatisfy { $0 == nil })
    }

    func testAShowStartsAfterOneBarAndOnlyOnce() {
        var stage: Stage = .playing(.morning, [(.beet, 1), (.carrot, 0), (.corn, 2)])
        XCTAssertFalse(stage.settle(at: 0).contains(.comboStarted("morning_1")))
        XCTAssertFalse(stage.settle(at: 3.95).contains(.comboStarted("morning_1")))
        XCTAssertTrue(stage.settle(at: 4.01).contains(.comboStarted("morning_1")))
        XCTAssertEqual(stage.show?.start, 4)
        XCTAssertFalse(stage.settle(at: 12).contains(.comboStarted("morning_1")))
        XCTAssertTrue(stage.settle(at: 20.01).contains(.comboEnded("morning_1")))
        XCTAssertFalse(stage.settle(at: 40).contains(.comboStarted("morning_1")), "still standing, no second show")
        stage.harvest(hole: stage.hole(of: .corn) ?? 0, now: 40.5)
        _ = stage.settle(at: 42)
        stage.plant(.corn, now: 42)
        _ = stage.settle(at: 44.01)
        XCTAssertTrue(stage.settle(at: 48.01).contains(.comboStarted("morning_1")))
    }
}
