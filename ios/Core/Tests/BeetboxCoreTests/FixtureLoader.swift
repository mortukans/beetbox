import Foundation
import XCTest
@testable import BeetboxCore

/// Reads the JSON files that `reference/make_fixtures.py` writes.
enum Fixture {
    static func load<T: Decodable>(_ name: String, as type: T.Type = T.self) throws -> T {
        let url: URL = try XCTUnwrap(Bundle.module.url(forResource: name, withExtension: "json", subdirectory: "Fixtures"))
        return try JSONDecoder().decode(T.self, from: Data(contentsOf: url))
    }
}

extension Transport {
    static let morning = Transport(loopFrames: 378_000, sampleRate: 44_100)
}

extension Stage {
    /// A bed with some vegetables that all start on beat 0.
    static func playing(_ garden: GardenID, _ parts: [(Role, Int)]) -> Stage {
        var stage = Stage(garden: garden, timing: StageTiming(transport: .morning))
        for (role, voice) in parts { stage.plant(role, voice: voice, now: 0, start: 0) }
        return stage
    }
}
