import Foundation

/// How one vegetable stands at one moment. Units: points on the 160 x 220 canvas, degrees, factors.
public struct Pose: Equatable, Sendable {
    /// Height above the soil, never negative.
    public var lift: Double
    public var scaleX: Double
    public var scaleY: Double
    /// Lean to the right in degrees.
    public var lean: Double
    /// Extra lean of leaves and hair, behind the body.
    public var trail: Double

    public init(lift: Double = 0, scaleX: Double = 1, scaleY: Double = 1, lean: Double = 0, trail: Double = 0) {
        self.lift = lift
        self.scaleX = scaleX
        self.scaleY = scaleY
        self.lean = lean
        self.trail = trail
    }

    public static let still = Pose()

    func mixed(with other: Pose, amount: Double) -> Pose {
        Pose(
            lift: lift + (other.lift - lift) * amount, scaleX: scaleX + (other.scaleX - scaleX) * amount,
            scaleY: scaleY + (other.scaleY - scaleY) * amount, lean: lean + (other.lean - lean) * amount,
            trail: trail + (other.trail - trail) * amount
        )
    }
}

/// Which eye picture is shown.
public enum EyeState: Equatable, Sendable { case open, half, closed, happy }

/// Movement as pure functions of the beat. Every curve repeats after four bars and has no jumps, so the picture loops like the sound.
public enum Motion {
    /// Body language of a vegetable.
    struct Personality {
        /// Beats from one landing to the next, where in the beat it lands, height in points.
        let hop: Double
        let landing: Double
        let height: Double
        /// How deep it squashes when it lands.
        let squash: Double
        /// Beats of one swing to both sides and its angle.
        let sway: Double
        let angle: Double
        /// How much it grows with loudness.
        let stretch: Double
        /// Beats that the leaves are late.
        let lag: Double
    }

    static func personality(of role: Role) -> Personality {
        switch role {
        case .beet: return Personality(hop: 1, landing: 0, height: 13, squash: 0.13, sway: 4, angle: 3.0, stretch: 0.05, lag: 0.12)
        case .pea: return Personality(hop: 0.5, landing: 0, height: 6, squash: 0.06, sway: 2, angle: 4.5, stretch: 0.04, lag: 0.08)
        case .carrot: return Personality(hop: 2, landing: 0, height: 12, squash: 0.11, sway: 4, angle: 7.0, stretch: 0.06, lag: 0.20)
        case .onion: return Personality(hop: 2, landing: 0, height: 5, squash: 0.05, sway: 8, angle: 4.0, stretch: 0.14, lag: 0.25)
        case .corn: return Personality(hop: 0.5, landing: 0, height: 5, squash: 0.05, sway: 1, angle: 3.4, stretch: 0.05, lag: 0.10)
        case .aubergine: return Personality(hop: 4, landing: 0, height: 5, squash: 0.06, sway: 8, angle: 7.5, stretch: 0.09, lag: 0.30)
        case .chili: return Personality(hop: 1, landing: 0, height: 11, squash: 0.10, sway: 2, angle: 8.0, stretch: 0.08, lag: 0.10)
        case .mushroom: return Personality(hop: 1, landing: 0.5, height: 9, squash: 0.09, sway: 4, angle: 5.5, stretch: 0.05, lag: 0.16)
        }
    }

    private static func fraction(_ x: Double) -> Double { x - x.rounded(.down) }

    /// Pose while singing.
    /// - Parameters:
    ///   - energy: loudness of the loop right now, 0 to 1. Stretches the body.
    ///   - flow: loudness around this beat, 0 to 1. Sets how far it hops and sways, so a single note never makes it jerk.
    ///   - dance: 0 = own style, 1 = the common dance of a combo show.
    public static func singing(_ role: Role, hole: Int, beat: Double, energy: Double, flow: Double, dance: Double = 0) -> Pose {
        let own: Pose = pose(personality(of: role), beat: beat, energy: energy, flow: flow)
        guard dance > 0 else { return own }
        // Neighbours swing against each other, two jumps per bar are higher.
        let side: Double = hole % 2 == 0 ? 1 : -1
        let common = Personality(hop: 1, landing: 0, height: 20, squash: 0.12, sway: 2, angle: 10 * side, stretch: 0.03, lag: 0.12)
        return own.mixed(with: pose(common, beat: beat, energy: 1, flow: 1), amount: min(1, dance))
    }

    private static func pose(_ style: Personality, beat: Double, energy: Double, flow: Double) -> Pose {
        let drive: Double = 0.35 + 0.65 * min(max(flow, 0), 1)
        let p: Double = fraction(beat / style.hop - style.landing)
        let lift: Double = 4 * p * (1 - p) * style.height * drive
        // Narrow bump around the landing: 1 at the landing, 0 in the air.
        let landing: Double = pow(0.5 + 0.5 * cos(2 * .pi * p), 3)
        let tall: Double = 1 - style.squash * drive * landing + style.stretch * min(max(energy, 0), 1)
        let lean: Double = style.angle * drive * sin(2 * .pi * beat / style.sway)
        let late: Double = style.angle * drive * sin(2 * .pi * (beat - style.lag) / style.sway)
        // Leaves whip a little when the body lands.
        let whip: Double = 5 * style.squash * 10 * drive * landing * (style.angle < 0 ? -1 : 1) * 0.35
        return Pose(lift: lift, scaleX: 1 / tall.squareRoot(), scaleY: tall, lean: lean, trail: (late - lean) * 1.6 + whip)
    }

    /// Pose while waiting or silent: slow breathing by the wall clock.
    public static func resting(_ role: Role, seconds: Double) -> Pose {
        let phase: Double = Double(role.index) * 0.37
        let breath: Double = sin(2 * .pi * (seconds / 3.4 + phase))
        let sway: Double = sin(2 * .pi * (seconds / 5.6 + phase))
        return Pose(scaleX: 1 - 0.010 * breath, scaleY: 1 + 0.016 * breath, lean: 1.2 * sway, trail: 1.0 * breath)
    }

    /// Everybody ducks while the band is watered and jumps on the drop.
    public static func watered(_ pose: Pose, run: WaterRun, beat: Double, hole: Int) -> Pose {
        var result: Pose = pose
        let tension: Double = run.tension(at: beat)
        if tension > 0 {
            let shiver: Double = sin(2 * .pi * beat * 4 + Double(hole)) * 1.6 * tension
            result.scaleY *= 1 - 0.20 * tension
            result.scaleX *= 1 + 0.10 * tension
            result.lift *= 1 - tension
            result.lean = result.lean * (1 - tension) + shiver
        }
        let since: Double = beat - run.drop - Double(hole) * 0.04
        if since > 0 && since < 1.5 {
            let p: Double = since / 1.5
            result.lift += 4 * p * (1 - p) * 46
            result.scaleY *= 1 + 0.12 * sin(.pi * p)
        }
        return result
    }

    /// Size while popping out of the soil: 0 at the entry, a springy overshoot, then exactly 1.
    public static func pop(beatsSinceEntry t: Double) -> Double {
        if t <= 0 { return 0 }
        if t >= 2 { return 1 }
        let spring: Double = 1 - exp(-4.2 * t) * cos(2 * .pi * 1.05 * t)
        // The last quarter blends into 1, so nothing jumps at the end.
        let settle: Double = min(1, max(0, (t - 1.5) / 0.5))
        return spring + (1 - spring) * settle
    }

    /// Which of the three sprout pictures stands in the hole while a seed waits, and how big it is.
    public static func sprout(progress: Double) -> (picture: Int, scale: Double) {
        let p: Double = min(max(progress, 0), 1)
        let picture = min(3, 1 + Int(p * 3))
        let within: Double = min(1, p * 3 - Double(picture - 1))
        return (picture, 0.82 + 0.18 * (1 - pow(1 - within, 3)))
    }

    /// Movement for people who prefer less of it: no jumps, no leaning, just a small pulse.
    public static func calm(_ pose: Pose) -> Pose {
        Pose(lift: 0, scaleX: 1 + (pose.scaleX - 1) * 0.35, scaleY: 1 + (pose.scaleY - 1) * 0.35, lean: 0, trail: 0)
    }

    // MARK: Eyes

    /// Lids of a vegetable by the wall clock: a blink every 2.4 to 5 seconds, a different rhythm for each.
    public static func lids(_ role: Role, face: Int = 0, seconds: Double) -> EyeState {
        let window = 5.0
        let shifted: Double = max(0, seconds) + Double(role.index) * 1.7 + Double(face) * 0.63
        let number = UInt64((shifted / window).rounded(.down))
        var random = SplitMix64(seed: number &* 31 &+ UInt64(role.index * 3 + face))
        let first: Double = 0.2 + 1.9 * Double(random.below(1000)) / 1000
        let isDouble: Bool = random.below(3) == 0
        let time: Double = shifted - Double(number) * window
        let earlier: EyeState = blink(time - first)
        return earlier == .open ? blink(time - first - (isDouble ? 0.28 : 2.5)) : earlier
    }

    private static func blink(_ t: Double) -> EyeState {
        guard t >= 0, t < 0.18 else { return .open }
        return t < 0.045 || t > 0.135 ? .half : .closed
    }

    /// Eyes while singing. The onion shuts them on loud notes, the aubergine is always a bit sleepy.
    public static func eyes(_ role: Role, face: Int = 0, seconds: Double, energy: Double, isHappy: Bool) -> EyeState {
        if isHappy { return .happy }
        let blink: EyeState = lids(role, face: face, seconds: seconds)
        switch role {
        case .onion: return energy > 0.72 ? .closed : blink
        case .aubergine: return blink == .open ? .half : blink
        default: return blink
        }
    }
}
