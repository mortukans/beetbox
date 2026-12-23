import XCTest
@testable import BeetboxCore

final class MotionTests: XCTestCase {
    private struct File: Decodable {
        let poses: [[Double]]
        let pops: [[Double]]
        let lids: [[Double]]
    }

    func testPosesMatchTheReference() throws {
        let file: File = try Fixture.load("motion")
        for row in file.poses {
            let pose: Pose = Motion.singing(
                Role.allCases[Int(row[0])], hole: Int(row[1]), beat: row[2], energy: row[3], flow: row[4], dance: row[5]
            )
            let values: [Double] = [pose.lift, pose.scaleX, pose.scaleY, pose.lean, pose.trail]
            for (value, wanted) in zip(values, row[6...]) { XCTAssertEqual(value, wanted, accuracy: 1e-4, "\(row)") }
        }
        for row in file.pops { XCTAssertEqual(Motion.pop(beatsSinceEntry: row[0]), row[1], accuracy: 1e-5) }
        for row in file.lids {
            let wanted: EyeState = row[3] == 0 ? .open : row[3] == 1 ? .half : .closed
            // A tiny step inside, because 0.18 and 0.045 are not exact in binary.
            let time: Double = row[2]
            let near: [EyeState] = [-1e-7, 0, 1e-7].map { Motion.lids(Role.allCases[Int(row[0])], face: Int(row[1]), seconds: time + $0) }
            XCTAssertTrue(near.contains(wanted), "\(row)")
        }
    }

    func testPosesHaveNoJumpsAndNoWildValues() {
        let run = WaterRun(start: 4)
        for role in Role.allCases {
            var last: Pose?
            for step in 0 ... 16 * 240 {
                let beat = Double(step) / 240
                let own: Pose = Motion.singing(role, hole: 3, beat: beat, energy: 0.8, flow: 0.6)
                XCTAssertGreaterThanOrEqual(own.lift, 0)
                XCTAssertTrue((0.8 ... 1.25).contains(own.scaleY), "\(role) \(own)")
                if let last { XCTAssertLessThan(abs(own.lift - last.lift), 1, "\(role) at \(beat)") }
                last = own
                let watered: Pose = Motion.watered(own, run: run, beat: beat, hole: 3)
                XCTAssertGreaterThan(watered.scaleY, 0.55)
            }
        }
    }

    func testCalmModeOnlyPulses() {
        let calm: Pose = Motion.calm(Pose(lift: 20, scaleX: 1.1, scaleY: 0.9, lean: 8, trail: 5))
        XCTAssertEqual(calm.lift, 0)
        XCTAssertEqual(calm.lean, 0)
        XCTAssertEqual(calm.scaleY, 0.965, accuracy: 1e-9)
    }

    func testSproutsGrow() {
        XCTAssertEqual(Motion.sprout(progress: 0).picture, 1)
        XCTAssertEqual(Motion.sprout(progress: 0.5).picture, 2)
        XCTAssertEqual(Motion.sprout(progress: 1).picture, 3)
        XCTAssertEqual(Motion.sprout(progress: 1).scale, 1, accuracy: 1e-9)
    }

    private struct TrackCase: Decodable {
        let role: String
        let secondsPerBeat: Double
        let loop: LoopCatalog.Loop
        let shapes: [Int]
        let open: [Double]
        let lanes: [[Double]]
        let flow: [Double]
    }

    func testMouthsAndHitsMatchTheReference() throws {
        let cases: [TrackCase] = try Fixture.load("tracks")
        for item in cases {
            let role: Role = try XCTUnwrap(Role(rawValue: item.role))
            let track = LoopTrack(loop: item.loop, role: role, secondsPerBeat: item.secondsPerBeat)
            for step in 0 ..< LoopTrack.stepCount {
                let beat: Double = (Double(step) + 0.5) / Double(LoopTrack.stepsPerBeat)
                XCTAssertEqual(Int(track.mouth(at: beat).rawValue), item.shapes[step], "\(role) step \(step)")
                XCTAssertEqual(track.openness(at: beat + 32), item.open[step], accuracy: 1e-5)
                if step % 7 == 0 {
                    for lane in 0 ..< LoopTrack.laneCount {
                        XCTAssertEqual(track.hit(lane: lane, at: beat), item.lanes[lane][step / 7], accuracy: 1e-4)
                    }
                }
            }
            for (index, flow) in item.flow.enumerated() {
                XCTAssertEqual(track.flow(at: Double(index) / 4), flow, accuracy: 1e-4)
                XCTAssertEqual(track.energy(at: Double(index) / 4), item.loop.energy64[index], accuracy: 1e-5)
            }
        }
    }

    func testAnEmptyTrackSmiles() {
        let track = LoopTrack()
        XCTAssertEqual(track.mouth(at: 3), .smile)
        XCTAssertEqual(track.energy(at: 15.99), 0)
    }
}
