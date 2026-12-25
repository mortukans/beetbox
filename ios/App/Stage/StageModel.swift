import BeetboxCore
import Foundation
import Observation
import UIKit

/// One open garden: takes what fingers do, keeps the bed, feeds the audio engine and tells the picture what has happened.
/// The rules are in `BeetboxCore.Stage`; this class adds the clock, sounds, haptics and what has to be remembered.
@MainActor
@Observable
final class StageModel {
    enum Phase: Equatable { case loading, ready, failed }

    let garden: GardenID
    private(set) var phase: Phase = .loading
    /// Copy of the bed for the views. Changes only when something visible changes, never with the clock.
    private(set) var bed: [Plant?] = Array(repeating: nil, count: Bed.holeCount)
    private(set) var solo: Role?
    private(set) var show: ComboShow?
    private(set) var isWatering = false
    private(set) var status: BandEngine.Status = .idle
    /// The band before the last surprise, load or clear.
    private(set) var undoMix: Mix?
    /// A combination that was found for the first time. The view shows its page and sets this to nil.
    var newPage: Combo.ID?
    /// Vegetables this person may plant.
    var allowed: Set<Role>
    var take: TakeState = .idle
    var takeResult: TakeResult?
    var takeProblem: TakeProblem?

    @ObservationIgnored let scene: SceneState
    @ObservationIgnored let settings: AppSettings
    @ObservationIgnored let engine: BandEngine
    @ObservationIgnored let haptics: Haptics
    @ObservationIgnored let recorder = ScreenRecorder()
    @ObservationIgnored var performance: Performance?
    @ObservationIgnored private(set) var stage: Stage
    @ObservationIgnored private(set) var tracks: [[LoopTrack]] = []
    /// The decoded loops, owned by the engine. A song of this garden uses them, so they are never in memory twice.
    @ObservationIgnored private(set) weak var audio: GardenAudio?
    @ObservationIgnored private(set) var transport = Transport(loopFrames: 378_000, sampleRate: 44_100)
    @ObservationIgnored private var session = PlaySession()
    @ObservationIgnored private var clockTask: Task<Void, Never>?
    @ObservationIgnored private var undoTask: Task<Void, Never>?
    /// Below zero, so the very first loop line is beat 0 and still lies ahead.
    @ObservationIgnored private var lastBeat = -1.0
    @ObservationIgnored private var isOpen = false
    @ObservationIgnored private var sproutNumber = 0

    init(garden: GardenID, allowed: Set<Role>, settings: AppSettings, engine: BandEngine, haptics: Haptics) {
        self.garden = garden
        self.allowed = allowed
        self.settings = settings
        self.engine = engine
        self.haptics = haptics
        stage = Stage(garden: garden, timing: StageTiming(lead: 0.14))
        scene = SceneState(garden: garden)
    }

    // MARK: Life

    /// Loads sound and pictures. Safe to call again when the screen appears a second time.
    func open() async {
        guard !isOpen else { return }
        isOpen = true
        phase = .loading
        haptics.isOn = settings.haptics
        engine.onStatus = { [weak self] status in self?.statusChanged(status) }
        // Sounds and pictures at the same time. The garden is visible even when its sounds are not.
        let garden: GardenID = self.garden
        let sounds = Task { try await GardenAudio.load(garden) }
        await scene.loadPictures()
        do {
            if LaunchOptions.failSound { throw GardenAudioError.missing("test") }
            let audio: GardenAudio = try await sounds.value
            // The person may have gone back in the meantime.
            guard isOpen else { return }
            self.audio = audio
            transport = audio.transport
            tracks = audio.tracks
            stage.timing = StageTiming(transport: audio.transport)
            engine.open(audio, behaviour: settings.soundBehaviour)
            for hole in 0 ..< Bed.holeCount where stage.holes[hole] != nil { updatePan(hole) }
            phase = .ready
            startClock()
            // "Try again" after a failed engine: the vegetables are still in the bed and want to sing.
            if !stage.isEmpty { engine.start(at: Transport.restartBase(after: renderedBeat), plan: stage.plan) }
        } catch {
            isOpen = false
            phase = .failed
        }
    }

    /// Ends the music and frees the memory of the garden. `then` runs when it is really quiet, with true when
    /// this visit was long enough for a full-screen ad.
    func close(then: @escaping @MainActor (Bool) -> Void) {
        let mayShowAd: Bool = session.allowsAd(at: BandClock.now())
        rememberBand()
        if take.isActive { cancelTake() }
        isOpen = false
        clockTask?.cancel()
        clockTask = nil
        session.setPlaying(false, at: BandClock.now())
        engine.close { then(mayShowAd) }
    }

    /// Foreground, background and everything full-screen on top of the stage.
    func setActive(_ isActive: Bool, inBackground: Bool = false) {
        if isActive {
            engine.resume(byTap: false)
        } else {
            rememberBand()
            if take.isActive { finishTake(early: true) }
            engine.suspend(releasesSession: inBackground)
        }
    }

    /// The play button after an interruption.
    func playAgain() { engine.resume(byTap: true) }

    private func statusChanged(_ value: BandEngine.Status) {
        status = value
        session.setPlaying(value == .playing, at: BandClock.now())
        // There is no background audio: when the phone locks itself, the band and a running film would stop.
        UIApplication.shared.isIdleTimerDisabled = value == .playing
        if value == .interrupted && take.isActive { finishTake(early: true) }
        if value == .failed {
            // "Try again" loads everything once more.
            isOpen = false
            phase = .failed
        }
    }

    private func rememberBand() {
        if !stage.isEmpty { settings.lastBands[garden.rawValue] = stage.mix.code }
    }

    /// The band of the last visit, when the bed is empty.
    var lastBand: Mix? {
        guard let code = settings.lastBands[garden.rawValue], let mix = Mix(code: code)?.limited(to: allowed), !mix.isEmpty else { return nil }
        return mix
    }

    // MARK: Clock

    /// Beat that is being rendered, the right one for planning.
    var renderedBeat: Double {
        guard let reading = engine.clock.current else { return lastBeat }
        return max(lastBeat, reading.renderedBeat(at: BandClock.now()))
    }

    /// Beat that is heard at this moment, for the picture. Nil while the band rests.
    var audibleBeat: Double? {
        guard let reading = engine.clock.current else { return nil }
        // What is drawn now is seen about one frame later.
        return reading.audibleBeat(at: BandClock.now() + 0.016)
    }

    private func startClock() {
        clockTask?.cancel()
        clockTask = Task { [weak self] in
            while !Task.isCancelled {
                self?.tick()
                try? await Task.sleep(for: .milliseconds(15))
            }
        }
    }

    private func tick() {
        guard let reading = engine.clock.current else { return }
        let now: Double = BandClock.now()
        // Never before the last start: planning always looks forward.
        lastBeat = max(lastBeat, reading.renderedBeat(at: now))
        let heard: Double = reading.audibleBeat(at: now)
        let events: [StageEvent] = stage.settle(at: heard)
        if !events.isEmpty {
            events.forEach { handle($0, beat: heard) }
            publish()
        }
        let watering: Bool = stage.plan.water.map { heard < $0.drop + WaterRun.shineBeats } ?? false
        if watering != isWatering { isWatering = watering }
        takeTick(heard: heard)
        // A recording keeps its clock: without it the take would never reach its end.
        if status == .playing && !take.isActive && stage.isSilent(at: heard) {
            stage.stopWater()
            engine.stopBand()
        }
    }

    private func handle(_ event: StageEvent, beat: Double) {
        switch event {
        case .entered(let hole, _):
            haptics.pop()
            scene.burst(.soil, hole: hole)
        case .left, .comboEnded: break
        case .changed(let hole, _): scene.burst(.notes, hole: hole)
        case .dropped:
            haptics.drop()
            for hole in 0 ..< Bed.holeCount where stage.holes[hole] != nil { scene.burst(.splash, hole: hole) }
        case .comboStarted(let id):
            haptics.success()
            sound("combo_\(garden.rawValue)", volume: 0.9)
            if settings.remember(combo: id, now: Date()) { newPage = id }
        }
    }

    /// Sends the plan to the engine and the bed to the views.
    private func publish() {
        engine.update(stage.plan)
        performance?.note(stage.plan, at: renderedBeat)
        if bed != stage.holes { bed = stage.holes }
        if solo != stage.solo { solo = stage.solo }
        if show != stage.show { show = stage.show }
    }

    private func sound(_ name: String, volume: Float = 0.55) {
        if settings.gardenSounds { engine.playSound(name, volume: volume) }
    }

    private func updatePan(_ hole: Int) {
        guard let role = stage.holes[hole]?.role else { return }
        engine.setPan(scene.pan(of: hole), of: role)
    }

    /// Runs a change of the bed. When nobody was singing, the band starts from the top, so the first note comes at once.
    private func change(_ edit: (inout Stage, Double, Double?) -> Void) {
        let now: Double = renderedBeat
        if stage.isSilent(at: now) && !take.isActive {
            let base: Double = Transport.restartBase(after: now)
            edit(&stage, now, base)
            for hole in 0 ..< Bed.holeCount { updatePan(hole) }
            if !stage.isEmpty { engine.start(at: base, plan: stage.plan) }
        } else {
            edit(&stage, now, nil)
            for hole in 0 ..< Bed.holeCount { updatePan(hole) }
        }
        publish()
    }

    // MARK: What fingers do

    /// Puts a seed into a hole, or into the next free one.
    @discardableResult
    func plant(_ role: Role, in hole: Int? = nil) -> PlantResult? {
        guard phase == .ready, allowed.contains(role) else { return nil }
        if status == .interrupted { playAgain() }
        var result: PlantResult = .bedIsFull
        change { stage, now, start in result = stage.plant(role, in: hole, now: now, start: start) }
        switch result {
        case .planted(let hole):
            scene.planted(hole)
            haptics.plant()
            sproutNumber = sproutNumber % 3 + 1
            sound("sprout_\(sproutNumber)")
            if settings.guideStep == 0 { settings.guideStep = 1 } else if settings.guideStep == 2 { settings.guideStep = 3 }
        case .alreadyThere(let hole): scene.poke(hole)
        case .bedIsFull: haptics.tick()
        }
        return result
    }

    func nextLoop(_ hole: Int) {
        guard stage.nextVoice(hole: hole, now: renderedBeat) != nil else { return }
        scene.poke(hole)
        haptics.tick()
        sound("next")
        if settings.guideStep == 1 { settings.guideStep = 2 }
        publish()
    }

    func togglePulled(_ hole: Int) {
        guard let isPulled = stage.togglePulled(hole: hole, now: renderedBeat) else { return }
        haptics.plant()
        scene.burst(.soil, hole: hole)
        sound(isPulled ? "pull" : "unpull")
        publish()
    }

    func harvest(_ hole: Int) {
        guard let role = stage.harvest(hole: hole, now: renderedBeat) else { return }
        haptics.plant()
        scene.harvested(hole, role: role)
        sound("harvest")
        publish()
    }

    func setSolo(_ hole: Int?) {
        let role: Role? = hole.flatMap { stage.holes[$0] }.map(\.role)
        guard role != stage.solo else { return }
        stage.setSolo(role, now: renderedBeat)
        haptics.tick()
        if role != nil { sound("solo") }
        publish()
    }

    func water() {
        guard stage.water(now: renderedBeat) else { return }
        haptics.plant()
        sound("water", volume: 0.8)
        scene.wateringStarted()
        isWatering = true
        publish()
    }

    /// Shake, or the button for it.
    func surprise() {
        guard phase == .ready, !take.isActive else { return }
        load(SurpriseMix.make(garden: garden, allowed: allowed, seed: UInt64.random(in: 0 ... UInt64.max), avoiding: stage.mix))
        settings.guideStep = 3
    }

    /// Replaces the band. The old one can be brought back for a while.
    func load(_ mix: Mix) {
        guard phase == .ready, mix.garden == garden else { return }
        if status == .interrupted { playAgain() }
        rememberForUndo()
        let playable: Mix = mix.limited(to: allowed)
        change { stage, now, start in stage.load(playable, now: now, start: start) }
        for hole in 0 ..< Bed.holeCount where stage.holes[hole] != nil { scene.planted(hole) }
        haptics.plant()
        sound("sprout_1")
    }

    func clear() {
        guard !stage.isEmpty else { return }
        rememberForUndo()
        for (hole, plant) in stage.holes.enumerated() {
            if let plant, !plant.isLeaving { scene.harvested(hole, role: plant.role) }
        }
        stage.clear(now: renderedBeat)
        sound("harvest")
        haptics.plant()
        publish()
    }

    func undo() {
        guard let mix = undoMix else { return }
        load(mix)
        undoMix = nil
    }

    private func rememberForUndo() {
        undoTask?.cancel()
        undoMix = stage.isEmpty ? nil : stage.mix
        undoTask = Task { [weak self] in
            try? await Task.sleep(for: .seconds(7))
            if !Task.isCancelled { self?.undoMix = nil }
        }
    }
}
