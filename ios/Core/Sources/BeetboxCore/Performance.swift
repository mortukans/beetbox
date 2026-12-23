import Foundation

/// A piece of music as data: which plan was in force from which beat. Made by recording the stage or by arranging a saved mix.
/// The offline export plays it back exactly.
public struct Performance: Equatable, Sendable {
    public struct Moment: Equatable, Sendable {
        /// Beat from which the plan was known to the engine.
        public let beat: Double
        public let plan: MixPlan
    }

    public let garden: GardenID
    public let start: Double
    public private(set) var end: Double
    public private(set) var moments: [Moment]

    public init(garden: GardenID, start: Double, plan: MixPlan) {
        self.garden = garden
        self.start = start
        end = start
        moments = [Moment(beat: start, plan: plan)]
    }

    public var beats: Double { end - start }

    /// Notes a change. Several changes at the same beat keep only the last one.
    public mutating func note(_ plan: MixPlan, at beat: Double) {
        let time: Double = max(beat, moments.last?.beat ?? start)
        if moments.last?.plan == plan { return }
        if moments.last?.beat == time { moments.removeLast() }
        moments.append(Moment(beat: time, plan: plan))
        end = max(end, time)
    }

    public mutating func finish(at beat: Double) { end = max(beat, start + 1) }

    /// The plan in force at a beat. `cursor` remembers the place, because the export asks in rising order thousands of times.
    public func plan(at beat: Double, cursor: inout Int) -> MixPlan {
        cursor = min(max(cursor, 0), moments.count - 1)
        while cursor + 1 < moments.count && moments[cursor + 1].beat <= beat { cursor += 1 }
        return moments[cursor].plan
    }

    /// Every watering that is heard in this piece, each one once.
    public var waterRuns: [WaterRun] {
        var runs: [WaterRun] = []
        for moment in moments {
            if let run = moment.plan.water, !runs.contains(run) { runs.append(run) }
        }
        // A run that was cancelled or replaced before it began was never heard.
        return runs.filter { run in
            var cursor = 0
            return plan(at: run.start, cursor: &cursor).water == run
        }
    }

    /// Volume of the whole piece: a very short fade in, and out over the last bar.
    public func master(at beat: Double) -> Double {
        let fadeIn: Double = min(1, max(0, (beat - start) / 0.05))
        let fadeOut: Double = min(1, max(0, (end - beat) / Double(Bed.beatsPerBar)))
        return fadeIn * fadeOut * fadeOut * (3 - 2 * fadeOut)
    }
}

/// Turns a saved mix into a small song: the band comes in one by one, is watered, drops and says goodbye.
public enum SongArranger {
    /// Longest piece in seconds.
    public static let longest = 64.0

    /// Order in which the vegetables come in: the bass and the drums carry the rest.
    static let entranceOrder: [Role] = [.beet, .carrot, .pea, .aubergine, .corn, .mushroom, .chili, .onion]

    public static func song(for mix: Mix, secondsPerBeat: Double) -> Performance {
        let singers: [Mix.Slot] = entranceOrder.compactMap { mix.slot(of: $0) }.filter { !$0.isPulled }
        let bar = Double(Bed.beatsPerBar)
        let limit: Double = (longest / secondsPerBeat / bar).rounded(.down)
        // Build-up of four bars, eight bars with everybody, and a last bar to fade.
        let rest = 13.0
        let gaps = Double(max(0, singers.count - 1))
        let step: Double = gaps * 2 + 2 + rest <= limit ? 2 : 1
        var plan = MixPlan()
        for (index, slot) in singers.enumerated() {
            let beat: Double = Double(index) * step * bar
            plan.choose(voice: slot.voice, of: slot.role, at: beat)
            plan.setGate(true, of: slot.role, at: beat)
        }
        // The watering starts on a loop line, so the build-up sound and the chords fit.
        let ready: Double = gaps * step * bar + 2 * bar
        let water: Double = (ready / Double(Bed.beatsPerLoop)).rounded(.up) * Double(Bed.beatsPerLoop)
        plan.setWater(WaterRun(start: water))
        var song = Performance(garden: mix.garden, start: 0, plan: plan)
        song.finish(at: water + WaterRun.buildBeats + 8 * bar + bar)
        return song
    }
}

/// How long a recording runs.
public enum TakeLength: Int, CaseIterable, Codable, Sendable, Identifiable {
    case short = 30, medium = 45, long = 60

    public var id: Int { rawValue }

    /// Beat on which the take ends: on a bar line, never shorter than promised by more than half a bar.
    public func end(from start: Double, secondsPerBeat: Double) -> Double {
        let bars: Double = (Double(rawValue) / secondsPerBeat / Double(Bed.beatsPerBar)).rounded()
        return start + bars * Double(Bed.beatsPerBar)
    }
}
