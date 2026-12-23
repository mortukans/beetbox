import Foundation

/// One use of the watering can: four bars of build-up with one beat of silence at the end, then the drop.
/// The build and drop sounds of the garden are exactly one loop long each and start at `start` and `drop`.
public struct WaterRun: Equatable, Sendable {
    public static let buildBeats = 16.0
    /// Silence of the band right before the drop. The build sound holds its breath in the same beat.
    public static let breathBeats = 1.0
    /// How long the drop shines, for lights and for the volume lift.
    public static let shineBeats = 8.0
    /// Length of the drop sound. The can works again after that.
    public static let dropBeats = 16.0
    static let openCutoff = 20.0
    static let highestCutoff = 500.0

    /// First beat of the build-up, always a bar line.
    public let start: Double

    public init(start: Double) { self.start = start }

    public var drop: Double { start + Self.buildBeats }
    public var end: Double { drop + Self.dropBeats }

    public enum Phase: Equatable, Sendable { case waiting, building, breath, dropped, over }

    public func phase(at beat: Double) -> Phase {
        if beat < start { return .waiting }
        if beat < drop - Self.breathBeats { return .building }
        if beat < drop { return .breath }
        return beat < end ? .dropped : .over
    }

    /// 0 at the first beat of the build-up, 1 at the drop, 0 before and after.
    public func tension(at beat: Double) -> Double {
        guard beat >= start, beat < drop else { return 0 }
        return (beat - start) / Self.buildBeats
    }

    /// 1 at the drop, falling to 0 while it shines.
    public func shine(at beat: Double) -> Double {
        guard beat >= drop else { return 0 }
        return max(0, 1 - (beat - drop) / Self.shineBeats)
    }

    /// Settings of the effect chain at a beat. `fade` keeps the silence free of clicks.
    public func effect(at beat: Double, fade: FadeWindow) -> BandEffect {
        guard beat < drop else {
            // The filter jumps open during the silence, so nobody hears it move.
            return BandEffect(highPass: Self.openCutoff, echo: 0, gain: beat < end ? 1 + 0.10 * shine(at: beat) : 1)
        }
        let tension: Double = self.tension(at: beat)
        let cutoff: Double = Self.openCutoff * pow(Self.highestCutoff / Self.openCutoff, tension)
        let silence: Double = fade.progress(at: beat, change: drop - Self.breathBeats)
        let back: Double = fade.progress(at: beat, change: drop)
        let level: Double = (1 - 0.12 * tension) * (1 - silence)
        return BandEffect(
            highPass: back > 0 ? Self.openCutoff : cutoff,
            echo: 0.22 * tension * tension * (1 - back),
            gain: level + (1.10 - level) * back
        )
    }
}

/// Values for the effect chain that all vegetables run through.
public struct BandEffect: Equatable, Sendable {
    /// Corner of the high-pass filter in hertz. 20 means open.
    public let highPass: Double
    /// Share of the echo, 0 to 1.
    public let echo: Double
    /// Volume of the band in front of the filter.
    public let gain: Double

    public static let dry = BandEffect(highPass: 20, echo: 0, gain: 1)
}
