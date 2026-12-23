import XCTest
@testable import BeetboxCore

final class TransportTests: XCTestCase {
    private struct File: Decodable {
        let boundaries: [[Double]]
        let restarts: [[Double]]
    }

    func testBoundariesMatchTheReference() throws {
        let file: File = try Fixture.load("transport")
        for row in file.boundaries {
            let quantum: Quantum = row[1] == 1 ? .beat : row[1] == 4 ? .bar : .loop
            XCTAssertEqual(Transport.boundary(after: row[0], quantum: quantum, lead: row[2]), row[3], accuracy: 1e-9, "\(row)")
        }
        for row in file.restarts { XCTAssertEqual(Transport.restartBase(after: row[0]), row[1], accuracy: 1e-9) }
    }

    func testTheBeatComesFromTheLoopLengthAndNeverDrifts() {
        let transport: Transport = .morning
        XCTAssertEqual(transport.framesPerBeat, 23_625)
        // Two hours of music later the downbeat is still exactly on the first frame of a loop.
        let laps = 840
        XCTAssertEqual(transport.beat(atFrame: Double(laps * 378_000)), Double(laps * 16), accuracy: 1e-9)
        XCTAssertEqual(transport.frame(atBeat: 16), 378_000, accuracy: 1e-9)
        let later = Transport(loopFrames: 378_000, sampleRate: 44_100, baseBeat: 48)
        XCTAssertEqual(later.beat(atFrame: 23_625), 49, accuracy: 1e-9)
        XCTAssertEqual(later.frame(atBeat: 49), 23_625, accuracy: 1e-6)
    }

    func testSmootherHidesNoiseButNotJumps() {
        var smoother = BeatSmoother()
        XCTAssertEqual(smoother.smooth(10), 10)
        XCTAssertEqual(smoother.smooth(9.99), 10)
        XCTAssertEqual(smoother.smooth(10.01), 10.01)
        XCTAssertEqual(smoother.smooth(4), 4)
        smoother.reset()
        XCTAssertEqual(smoother.smooth(3.9), 3.9)
    }
}
