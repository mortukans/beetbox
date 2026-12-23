import BeetboxCore
import SwiftUI

/// Everything the drawing code remembers between frames: pictures, springs, bursts. It is deliberately not observable,
/// the timeline draws anyway and nothing here may cause a view update.
@MainActor
final class SceneState {
    /// Memory of one hole.
    private struct HoleMemory {
        var role: Role?
        /// 0 = up, 1 = hidden in the soil.
        var sink = 0.0
        var sinkSpeed = 0.0
        /// Wall clock of the last seed, touch and tear.
        var plantedAt = 0.0
        var plantedBeat: Double?
        var pokedAt = -10.0
        var lastBreathAt = 0.0
        /// 0 = quiet because another one sings alone.
        var presence = 1.0
        var level = 0.0
        /// The finger is on it: how far it is dragged.
        var drag = CGSize.zero
    }

    /// A harvested vegetable on its way out of the picture.
    private struct Flight {
        let role: Role
        let hole: Int
        let start: Double
    }

    /// Seconds a seed falls.
    private static let seedFall = 0.25

    let garden: GardenID
    let tilt = TiltReader()
    private(set) var pictures = ScenePictures.empty
    private(set) var isReady = false

    private var painters: [CharacterPainter?] = Array(repeating: nil, count: Role.allCases.count)
    private var memory: [HoleMemory] = Array(repeating: HoleMemory(), count: Bed.holeCount)
    private var flights: [Flight] = []
    private var bursts: [Burst] = []
    private var burstNumber: UInt64 = 0
    private var lastFrame = 0.0
    private(set) var wateringSince = -100.0
    private var smoother = BeatSmoother()

    init(garden: GardenID) {
        self.garden = garden
    }

    var spots: [HoleSpot] { pictures.spots }

    // MARK: Pictures

    /// Decodes the pictures of the garden away from the main thread.
    func loadPictures() async {
        guard !isReady else { return }
        let garden: GardenID = self.garden
        let loaded: ScenePictures = await Task.detached(priority: .userInitiated) { ScenePictures(garden: garden) }.value
        pictures = loaded
        painters = loaded.characters.map { (art: CharacterArt?) -> CharacterPainter? in art.map { CharacterPainter(art: $0) } }
        isReady = true
    }

    /// -1 left, 1 right, kept gentle so nothing sounds one-sided on headphones.
    func pan(of hole: Int) -> Float {
        guard spots.indices.contains(hole) else { return 0 }
        return Float((spots[hole].center.x / StageFrame.reference.width - 0.5) * 0.7)
    }

    // MARK: Things that happened

    func planted(_ hole: Int) {
        memory[hole] = HoleMemory()
        memory[hole].plantedAt = BandClock.now()
        memory[hole].presence = 1
        // Crumbs fly when the seed lands.
        burst(.soil, hole: hole, delay: Self.seedFall)
    }

    func poke(_ hole: Int) { memory[hole].pokedAt = BandClock.now() }
    func drag(_ hole: Int, by size: CGSize) { memory[hole].drag = size }
    func wateringStarted() { wateringSince = BandClock.now() }

    func harvested(_ hole: Int, role: Role) {
        flights.append(Flight(role: role, hole: hole, start: BandClock.now()))
        burst(.leaves, hole: hole)
        burst(.soil, hole: hole)
    }

    /// Starts a small cloud of particles above a hole.
    func burst(_ kind: Burst.Kind, hole: Int, delay: Double = 0) {
        guard spots.indices.contains(hole) else { return }
        let spot: HoleSpot = spots[hole]
        let role: Role? = memory[hole].role
        let height: Double
        switch kind {
        case .soil: height = 4
        case .splash: height = 150
        case .notes, .steam: height = 165
        case .tears: height = 92
        case .leaves, .sparks: height = 80
        }
        burstNumber &+= 1
        let tint: Color = role.map { pictures.glowColors[$0.index] } ?? Theme.corn
        bursts.append(Burst(
            kind: kind, origin: CGPoint(x: spot.center.x, y: spot.center.y - height * spot.scale), start: BandClock.now() + delay,
            seed: burstNumber &* 7919, scale: spot.scale, tint: tint
        ))
        if bursts.count > 40 { bursts.removeFirst(bursts.count - 40) }
    }

    // MARK: Drawing

    /// Draws the vegetables, the holes and everything that flies. `context` is in reference points.
    func draw(_ model: StageModel, calm: Bool, in context: GraphicsContext) {
        guard isReady else { return }
        let now: Double = BandClock.now()
        let step: Double = min(0.05, max(0, now - lastFrame))
        lastFrame = now
        let beat: Double? = model.audibleBeat.map { smoother.smooth($0) }
        for hole in spots.indices {
            drawHole(hole, model: model, beat: beat, now: now, step: step, calm: calm, in: context)
        }
        for flight in flights { draw(flight, now: now, in: context) }
        flights.removeAll { now - $0.start > 0.9 }
        for burst in bursts { ParticlePainter.draw(burst, pictures: pictures.particles, now: now, in: context) }
        bursts.removeAll { now - $0.start > $0.lifetime }
    }

    private func drawHole(_ hole: Int, model: StageModel, beat: Double?, now: Double, step: Double, calm: Bool, in context: GraphicsContext) {
        let spot: HoleSpot = spots[hole]
        var place: GraphicsContext = context
        place.translateBy(x: spot.center.x, y: spot.center.y)
        place.scaleBy(x: spot.scale, y: spot.scale)
        if let holeBack = pictures.holeBack { place.draw(holeBack.image, in: holeBack.frame) }
        if let plant = model.stage.holes[hole], !plant.isLeaving {
            memory[hole].role = plant.role
            var above: GraphicsContext = context
            above.clip(to: Path(CGRect(x: -200, y: -800, width: 900, height: 800 + spot.clipY)))
            above.translateBy(x: spot.center.x, y: spot.center.y)
            above.scaleBy(x: spot.scale, y: spot.scale)
            draw(plant, hole: hole, model: model, beat: beat, now: now, step: step, calm: calm, in: above)
        } else {
            memory[hole].role = nil
        }
        if let holeFront = pictures.holeFront { place.draw(holeFront.image, in: holeFront.frame) }
    }

    private func draw(
        _ plant: Plant, hole: Int, model: StageModel, beat: Double?, now: Double, step: Double, calm: Bool, in context: GraphicsContext
    ) {
        let position: Double = beat ?? plant.entersAt - 1
        // Until its bar comes there is only a sprout. A vegetable of a paused band is already grown.
        let hasEntered: Bool = beat == nil ? plant.entersAt <= model.renderedBeat : position >= plant.entersAt
        guard hasEntered else {
            drawSprout(plant, hole: hole, beat: beat, now: now, in: context)
            return
        }
        settleSprings(plant, hole: hole, model: model, step: step)
        var performer: Performer = makePerformer(for: plant, hole: hole, model: model, beat: beat, now: now)
        if calm { performer.pose = Motion.calm(performer.pose) }
        breathe(plant.role, hole: hole, performer: performer, now: now, calm: calm)

        let size: Double = beat == nil ? 1 : Motion.pop(beatsSinceEntry: position - plant.entersAt)
        guard size > 0.01 else { return }
        let state: HoleMemory = memory[hole]
        var layer: GraphicsContext = context
        layer.translateBy(x: state.drag.width / spots[hole].scale, y: state.drag.height / spots[hole].scale + state.sink * 150)
        layer.scaleBy(x: size, y: size)
        // The canvas of the vegetable stands with its soil line on the hole.
        layer.translateBy(x: -80, y: -196)
        paint(plant.role, performer, opacity: 0.38 + 0.62 * state.presence, in: layer)
    }

    private func drawSprout(_ plant: Plant, hole: Int, beat: Double?, now: Double, in context: GraphicsContext) {
        if memory[hole].plantedBeat == nil { memory[hole].plantedBeat = beat }
        let from: Double = memory[hole].plantedBeat ?? plant.entersAt - 4
        let progress: Double = beat.map { plant.entersAt > from ? ($0 - from) / (plant.entersAt - from) : 1 } ?? 0.2
        let sprout = Motion.sprout(progress: progress)
        // First the seed falls in, then something green looks out.
        let age: Double = now - memory[hole].plantedAt
        let fall: Double = Self.seedFall
        if age < fall {
            guard let seed = pictures.seeds[plant.role.index] else { return }
            let part: Double = age / fall
            var falling: GraphicsContext = context
            falling.translateBy(x: 0, y: -150 * (1 - part * part))
            falling.rotate(by: .degrees(140 * part))
            falling.draw(seed.image, in: seed.frame)
            return
        }
        guard pictures.sprouts.count == 3 else { return }
        let picture: ArtPicture = pictures.sprouts[sprout.picture - 1]
        // Trembles harder the closer the bar comes.
        let tremble: Double = sin(now * 38) * 3.2 * max(0, progress - 0.55)
        let grow: Double = min(1, (age - fall) * 6) * sprout.scale
        var layer: GraphicsContext = context
        layer.rotate(by: .degrees(tremble + 2.5 * sin(now * 5)))
        layer.scaleBy(x: grow, y: grow)
        layer.translateBy(x: -80, y: -196)
        layer.draw(picture.image, in: picture.frame)
    }

    /// Springs that follow the finger's orders at once, while the sound waits for its beat.
    private func settleSprings(_ plant: Plant, hole: Int, model: StageModel, step: Double) {
        let target: Double = plant.isPulled ? 1 : 0
        memory[hole].sinkSpeed += ((target - memory[hole].sink) * 210 - memory[hole].sinkSpeed * 21) * step
        memory[hole].sink += memory[hole].sinkSpeed * step
        let isQuiet: Bool = model.stage.solo != nil && model.stage.solo != plant.role
        memory[hole].presence += ((isQuiet ? 0 : 1) - memory[hole].presence) * min(1, step * 9)
    }

    private func makePerformer(for plant: Plant, hole: Int, model: StageModel, beat: Double?, now: Double) -> Performer {
        var result = Performer()
        result.presence = memory[hole].presence
        let isPoked: Bool = now - memory[hole].pokedAt < 0.45
        guard let beat, model.stage.isSounding(plant, at: beat), model.tracks.count == Role.allCases.count else {
            result.pose = Motion.resting(plant.role, seconds: now)
            result.eyes = beat == nil ? .half : plant.isPulled ? .closed : Motion.lids(plant.role, seconds: now)
            result.otherEyes = (result.eyes, result.eyes)
            result.pose = poked(result.pose, hole: hole, now: now)
            memory[hole].level *= 0.9
            result.glow = memory[hole].level
            return result
        }
        let track: LoopTrack = model.tracks[plant.role.index][plant.soundingVoice(at: beat)]
        let energy: Double = track.energy(at: beat)
        let dance: Double = model.stage.show?.glow(at: beat) ?? 0
        let run: WaterRun? = model.stage.plan.water
        let shine: Double = run?.shine(at: beat) ?? 0
        result.beat = beat
        result.energy = energy
        result.pose = Motion.singing(plant.role, hole: hole, beat: beat, energy: energy, flow: track.flow(at: beat), dance: dance)
        if let run { result.pose = Motion.watered(result.pose, run: run, beat: beat, hole: hole) }
        result.pose = poked(result.pose, hole: hole, now: now)
        result.mouth = track.mouth(at: beat)
        result.openness = track.openness(at: beat)
        result.hits = (track.hit(lane: 0, at: beat), track.hit(lane: 1, at: beat), track.hit(lane: 2, at: beat), track.hit(lane: 3, at: beat))
        result.facesFollowLanes = plant.role == .pea
        result.cheer = max(dance, shine)
        let isHappy: Bool = dance > 0.3 || shine > 0.5 || isPoked
        result.eyes = Motion.eyes(plant.role, seconds: now, energy: energy, isHappy: isHappy)
        if plant.role == .pea {
            result.otherEyes = (
                Motion.eyes(.pea, face: 1, seconds: now, energy: energy, isHappy: isHappy),
                Motion.eyes(.pea, face: 2, seconds: now, energy: energy, isHappy: isHappy)
            )
        }
        memory[hole].level += (max(energy * 0.75, dance, shine) - memory[hole].level) * 0.3
        result.glow = min(1, memory[hole].level)
        return result
    }

    /// A tap makes it hop and wiggle at once, before the music answers on the bar.
    private func poked(_ pose: Pose, hole: Int, now: Double) -> Pose {
        let age: Double = now - memory[hole].pokedAt
        guard age >= 0, age < 0.5 else { return pose }
        let force: Double = exp(-age * 7)
        var result: Pose = pose
        result.scaleY *= 1 - 0.16 * force * cos(age * 26)
        result.scaleX *= 1 + 0.12 * force * cos(age * 26)
        result.lean += 7 * force * sin(age * 30)
        return result
    }

    /// The onion cries on its high notes, the chili steams, everybody lets a note go now and then.
    private func breathe(_ role: Role, hole: Int, performer: Performer, now: Double, calm: Bool) {
        let isSteaming: Bool = role == .chili && performer.hits.3 > 0.5
        guard !calm, performer.energy > 0.8 || isSteaming, now - memory[hole].lastBreathAt > 1.6 else { return }
        memory[hole].lastBreathAt = now
        switch role {
        case .onion: burst(.tears, hole: hole)
        case .chili: burst(isSteaming ? .steam : .notes, hole: hole)
        default: if ParticlePainter.chance(burstNumber, hole, 3) > 0.55 { burst(.notes, hole: hole) }
        }
    }

    /// Up, a turn, gone.
    private func draw(_ flight: Flight, now: Double, in context: GraphicsContext) {
        let age: Double = now - flight.start
        guard age < 0.8, spots.indices.contains(flight.hole) else { return }
        let spot: HoleSpot = spots[flight.hole]
        let part: Double = age / 0.8
        var layer: GraphicsContext = context
        layer.translateBy(x: spot.center.x + 40 * part * (flight.hole % 2 == 0 ? -1 : 1), y: spot.center.y - 330 * part * (1.6 - part))
        layer.scaleBy(x: spot.scale * (1 - 0.35 * part), y: spot.scale * (1 - 0.35 * part))
        layer.translateBy(x: 0, y: -80)
        layer.rotate(by: .degrees(200 * part * (flight.hole % 2 == 0 ? -1 : 1)))
        layer.translateBy(x: -80, y: -116)
        var performer = Performer()
        performer.eyes = .happy
        performer.otherEyes = (.happy, .happy)
        performer.mouth = .a
        performer.openness = 0.8
        paint(flight.role, performer, opacity: min(1, (1 - part) * 3), in: layer)
    }

    /// A faded vegetable is drawn as a whole first. Otherwise its own body would shine through its face.
    private func paint(_ role: Role, _ performer: Performer, opacity: Double, in context: GraphicsContext) {
        guard opacity < 0.99 else {
            painters[role.index]?.draw(performer, in: context)
            return
        }
        var faded: GraphicsContext = context
        faded.opacity = opacity
        faded.drawLayer { inner in
            painters[role.index]?.draw(performer, in: inner)
        }
    }
}
