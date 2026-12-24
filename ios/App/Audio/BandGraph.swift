import AudioToolbox
import AVFoundation
import BeetboxCore

/// The nodes of one garden and how they are wired. The stage and the offline export use the same graph, so a shared file sounds like the stage.
///
///     24 loop players -> 8 vegetable mixers -> band -> high-pass -> echo -> sum -> limiter -> main mixer -> output
///     2 pairs of watering players --------------------------------------------> sum
///     3 players for short garden sounds -------------------------------------> sum
///
/// A vegetable stands in one hole at most, so its mixer is the mixer of that hole and nothing has to be rewired while music plays.
/// All 24 players always run. What is heard is decided by volumes only, that is why nothing can ever get out of step.
final class BandGraph {
    let engine: AVAudioEngine
    let audio: GardenAudio

    private var players: [[AVAudioPlayerNode]] = []
    private var strips: [AVAudioMixerNode] = []
    private let band = AVAudioMixerNode()
    private let filter = AVAudioUnitEQ(numberOfBands: 1)
    private let echo = AVAudioUnitDelay()
    private let sum = AVAudioMixerNode()
    private let limiter: AVAudioUnitEffect
    /// Two pairs, used in turn. A cancelled watering is only silenced, because a stopped player would lose the common time line.
    private let buildPlayers = [AVAudioPlayerNode(), AVAudioPlayerNode()]
    private let dropPlayers = [AVAudioPlayerNode(), AVAudioPlayerNode()]
    private var pair = 0
    private var garden: [AVAudioPlayerNode] = []
    private var nextGardenPlayer = 0

    /// Last values that were sent, to leave the nodes alone when nothing changes.
    private var sentVoices: [Float]
    private var sentGates: [Float]
    private var sentEffect: BandEffect?
    private var scheduledRun: WaterRun?
    /// Build-up and drop sounds of `scheduledRun` that are not on the time line yet.
    private var buildPending = false
    private var dropPending = false
    /// How long before it is due a watering sound goes on the time line. A buffer that waits on a silenced player is still
    /// heard for a moment when it starts (the mixer glides to the volume only once the player renders), so a cancelled
    /// watering must not have anything waiting.
    private static let scheduleLead = 1.0

    /// Peaks may reach -1 dB: room for the conversion to compressed formats.
    static let ceiling: Float = 0.891

    init(engine: AVAudioEngine, audio: GardenAudio) throws {
        self.engine = engine
        self.audio = audio
        sentVoices = Array(repeating: -1, count: Role.allCases.count * Bed.voicesPerRole)
        sentGates = Array(repeating: -1, count: Role.allCases.count)
        limiter = AVAudioUnitEffect(audioComponentDescription: AudioComponentDescription(
            componentType: kAudioUnitType_Effect, componentSubType: kAudioUnitSubType_PeakLimiter,
            componentManufacturer: kAudioUnitManufacturer_Apple, componentFlags: 0, componentFlagsMask: 0
        ))
        guard let stereo = AVAudioFormat(standardFormatWithSampleRate: audio.transport.sampleRate, channels: 2) else {
            throw GardenAudioError.unreadable("format")
        }
        attachNodes()
        connectNodes(stereo)
        tuneEffects()
    }

    private func attachNodes() {
        for node in [band, filter, echo, sum, limiter] as [AVAudioNode] { engine.attach(node) }
        for player in buildPlayers + dropPlayers { engine.attach(player) }
        for role in Role.allCases {
            let strip = AVAudioMixerNode()
            engine.attach(strip)
            strips.append(strip)
            let voices: [AVAudioPlayerNode] = audio.loops[role.index].map { _ in AVAudioPlayerNode() }
            voices.forEach { engine.attach($0) }
            players.append(voices)
        }
        for _ in 0 ..< 3 {
            let player = AVAudioPlayerNode()
            engine.attach(player)
            garden.append(player)
        }
    }

    private func connectNodes(_ stereo: AVAudioFormat) {
        for role in Role.allCases {
            for (player, buffer) in zip(players[role.index], audio.loops[role.index]) {
                engine.connect(player, to: strips[role.index], format: buffer.format)
            }
            engine.connect(strips[role.index], to: band, format: stereo)
        }
        engine.connect(band, to: filter, format: stereo)
        engine.connect(filter, to: echo, format: stereo)
        engine.connect(echo, to: sum, format: stereo)
        for player in buildPlayers { engine.connect(player, to: sum, format: audio.build.format) }
        for player in dropPlayers { engine.connect(player, to: sum, format: audio.drop.format) }
        for player in garden { engine.connect(player, to: sum, format: stereo) }
        engine.connect(sum, to: limiter, format: stereo)
        engine.connect(limiter, to: engine.mainMixerNode, format: stereo)
    }

    private func tuneEffects() {
        let highPass: AVAudioUnitEQFilterParameters = filter.bands[0]
        highPass.filterType = .highPass
        highPass.frequency = Float(BandEffect.dry.highPass)
        highPass.bypass = false
        echo.delayTime = audio.transport.secondsPerBeat * 0.75
        echo.feedback = 38
        echo.lowPassCutoff = 5_000
        echo.wetDryMix = 0
        setLimiter(kLimiterParam_AttackTime, 0.005)
        setLimiter(kLimiterParam_DecayTime, 0.060)
        setLimiter(kLimiterParam_PreGain, Float(audio.preGainDB))
        engine.mainMixerNode.outputVolume = Self.ceiling
    }

    /// Generic, because the header constants come over as different integer types depending on the SDK.
    private func setLimiter<Parameter: BinaryInteger>(_ parameter: Parameter, _ value: Float) {
        AudioUnitSetParameter(limiter.audioUnit, AudioUnitParameterID(parameter), kAudioUnitScope_Global, 0, value, 0)
    }

    // MARK: Playing

    /// Player whose position is the clock of everything.
    var clockPlayer: AVAudioPlayerNode { players[0][0] }

    /// Starts all loops from their first sample at one common moment. Nil means with the next rendered frame, for the export.
    func startLoops(at time: AVAudioTime?) {
        scheduledRun = nil
        let everyone: [AVAudioPlayerNode] = players.flatMap { $0 } + buildPlayers + dropPlayers
        everyone.forEach { $0.stop() }
        for role in Role.allCases {
            for (player, buffer) in zip(players[role.index], audio.loops[role.index]) {
                player.scheduleBuffer(buffer, at: nil, options: [.loops], completionHandler: nil)
            }
        }
        // The first buffers are ready before the common start, not after it.
        everyone.forEach { $0.prepare(withFrameCount: 4_096) }
        everyone.forEach { $0.play(at: time) }
    }

    func stopLoops() {
        for player in players.flatMap({ $0 }) + buildPlayers + dropPlayers { player.stop() }
        scheduledRun = nil
    }

    /// Also the short sounds. Before the engine goes away.
    func stopAll() {
        stopLoops()
        garden.forEach { $0.stop() }
    }

    /// Sets every volume and effect to its value at `beat`. Called about a hundred times per second.
    func apply(_ plan: MixPlan, beat: Double, transport: Transport, fade: FadeWindow) {
        for role in Role.allCases {
            let gate = Float(plan.gateGain(role: role, at: beat, fade: fade))
            if gate != sentGates[role.index] {
                sentGates[role.index] = gate
                strips[role.index].outputVolume = gate
            }
            for voice in 0 ..< Bed.voicesPerRole {
                let index: Int = role.index * Bed.voicesPerRole + voice
                let gain = Float(plan.voiceGain(role: role, voice: voice, at: beat, fade: fade))
                if gain != sentVoices[index] {
                    sentVoices[index] = gain
                    players[role.index][voice].volume = gain
                }
            }
        }
        apply(plan.water?.effect(at: beat, fade: fade) ?? .dry)
        if let run = plan.water {
            schedule(run, beat: beat, transport: transport)
        } else if scheduledRun != nil {
            // Over, or cancelled because the bed was emptied: then neither the rest of the build-up nor the drop may be heard.
            scheduledRun = nil
            silenceWater()
        }
    }

    private func silenceWater() {
        buildPlayers[pair].volume = 0
        dropPlayers[pair].volume = 0
    }

    private func apply(_ effect: BandEffect) {
        guard effect != sentEffect else { return }
        sentEffect = effect
        // A mixer goes up to 1. The lift after the drop comes from the filter unit.
        band.outputVolume = Float(min(1, effect.gain))
        filter.globalGain = effect.gain > 1 ? Float(20 * log10(effect.gain)) : 0
        filter.bands[0].frequency = Float(effect.highPass)
        echo.wetDryMix = Float(effect.echo * 100)
    }

    /// Puts the build-up and the drop on the exact sample, each shortly before it is due. Their players started together with
    /// the loops, so their time line is the same.
    private func schedule(_ run: WaterRun, beat: Double, transport: Transport) {
        if run != scheduledRun {
            if scheduledRun != nil { silenceWater() }
            scheduledRun = run
            buildPending = false
            dropPending = false
            // Too late for both, for example after an interruption: only the filter still moves.
            guard run.drop >= beat else { return }
            pair = 1 - pair
            buildPlayers[pair].volume = 1
            dropPlayers[pair].volume = 1
            // In the middle of a build-up its sound stays away, the drop still comes.
            buildPending = run.start >= beat
            dropPending = true
        }
        let rate: Double = transport.sampleRate
        if buildPending, beat >= run.start - Self.scheduleLead {
            buildPending = false
            if run.start >= beat {
                let build = AVAudioTime(sampleTime: AVAudioFramePosition(transport.frame(atBeat: run.start).rounded()), atRate: rate)
                buildPlayers[pair].scheduleBuffer(audio.build, at: build, options: [], completionHandler: nil)
            }
        }
        if dropPending, beat >= run.drop - Self.scheduleLead {
            dropPending = false
            if run.drop >= beat {
                let drop = AVAudioTime(sampleTime: AVAudioFramePosition(transport.frame(atBeat: run.drop).rounded()), atRate: rate)
                dropPlayers[pair].scheduleBuffer(audio.drop, at: drop, options: [], completionHandler: nil)
            }
        }
    }

    /// Volume of everything, 0 to 1.
    func setMaster(_ level: Float) { engine.mainMixerNode.outputVolume = Self.ceiling * level }

    /// Places a vegetable between the speakers, -1 to 1.
    func setPan(_ pan: Float, of role: Role) { strips[role.index].pan = pan }

    /// Plays a short sound at once. Three may overlap.
    func playGardenSound(_ buffer: AVAudioPCMBuffer, volume: Float) {
        let player: AVAudioPlayerNode = garden[nextGardenPlayer]
        nextGardenPlayer = (nextGardenPlayer + 1) % garden.count
        player.volume = volume
        player.scheduleBuffer(buffer, at: nil, options: [.interrupts], completionHandler: nil)
        player.play()
    }
}
