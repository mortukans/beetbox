import AVFoundation
import BeetboxCore

/// Plays the band. Everything here happens on one serial queue; the screen talks to it with plans and reads the clock.
///
/// Rules that keep it in step:
/// * All players of the garden start once, at one common host time, and loop for ever. Nothing is started or stopped with the music.
/// * The beat is read from the render position of one player. The timer below only asks, it never counts.
/// * What is heard follows from `MixPlan` and the beat. After any trouble the players start again at a new loop line and the plan still fits.
final class BandEngine: @unchecked Sendable {
    enum Status: Equatable, Sendable {
        /// No garden, or nobody sings.
        case idle
        case playing
        /// Stopped by the app itself: background, an ad, an export.
        case suspended
        /// Stopped by iOS or because headphones were unplugged. Waits for the person or the end of the call.
        case interrupted
        case failed
    }

    let clock = BandClock()

    /// Called on the main queue.
    var onStatus: (@MainActor (Status) -> Void)?

    private let queue = DispatchQueue(label: "com.beetbox.band", qos: .userInteractive)
    private var engine: AVAudioEngine?
    private var graph: BandGraph?
    private var audio: GardenAudio?
    private var transport: Transport?
    private var fade = FadeWindow(start: 0.08, end: 0.02)
    private var plan = MixPlan()
    private var pans: [Role: Float] = [:]
    private var behaviour = SoundBehaviour()
    private var timer: DispatchSourceTimer?
    private var status: Status = .idle
    /// True from the first seed until the band is stopped, whatever happens in between.
    private var wantsMusic = false
    private var isSuspended = false
    /// Headphones were pulled out. Only a tap brings the band back, not a return to the app.
    private var waitsForTap = false
    /// The hardware has changed, so the nodes are wired again before the next start.
    private var needsRebuild = false
    /// Asking the session takes time, so the answers are kept for a second.
    private var bufferDuration = 0.0116
    private var latency = 0.02
    private var sessionReadAt = 0.0
    private var lastBeat = 0.0
    private var lastReadingAt = 0.0
    private var restartNumber = 0
    private var observers: [NSObjectProtocol] = []

    init() {
        observeSession()
    }

    deinit {
        observers.forEach { NotificationCenter.default.removeObserver($0) }
        timer?.cancel()
        graph?.stopAll()
        engine?.stop()
    }

    // MARK: Orders from the screen

    /// Takes over a loaded garden and lets go of the last one.
    func open(_ audio: GardenAudio, behaviour: SoundBehaviour) {
        queue.async { [self] in
            tearDown()
            self.audio = audio
            self.behaviour = behaviour
            transport = audio.transport
            fade = FadeWindow(transport: audio.transport)
            plan = MixPlan()
            lastBeat = 0
            wantsMusic = false
            isSuspended = false
            waitsForTap = false
            try? AudioSessionControl.chooseCategory(behaviour)
            if buildGraph() { set(.idle) }
        }
    }

    /// Starts the band on beat `base`, which has to be a whole number of loops. Used for the first seed, so it is heard at once.
    func start(at base: Double, plan: MixPlan) {
        queue.async { [self] in
            self.plan = plan
            wantsMusic = true
            waitsForTap = false
            lastBeat = base
            guard !isSuspended else { return }
            run(from: base)
        }
    }

    func update(_ plan: MixPlan) {
        queue.async { [self] in self.plan = plan }
    }

    func setPan(_ pan: Float, of role: Role) {
        queue.async { [self] in
            pans[role] = pan
            graph?.setPan(pan, of: role)
        }
    }

    /// Everybody is gone: the players stop and the phone may rest.
    func stopBand() {
        queue.async { [self] in
            wantsMusic = false
            halt(to: .idle)
        }
    }

    /// Background or a full-screen ad. `resume` brings the band back on a new loop line.
    /// - Parameter releasesSession: true in the background. iOS would take the session away from the sleeping app anyway and
    ///   report that as an interruption after the return, when the band already plays again.
    func suspend(releasesSession: Bool) {
        queue.async { [self] in
            isSuspended = true
            if wantsMusic && status == .playing { halt(to: .suspended) }
            if releasesSession { AudioSessionControl.deactivate() }
        }
    }

    /// - Parameter byTap: true when the person pressed play. That also ends the pause after unplugged headphones.
    func resume(byTap: Bool) {
        queue.async { [self] in
            isSuspended = false
            if byTap { waitsForTap = false }
            guard wantsMusic, !waitsForTap, status != .playing else { return }
            run(from: Transport.restartBase(after: lastBeat))
        }
    }

    /// Closes the garden and frees its memory. `then` runs on the main queue when the sound is off, for example to show an ad.
    func close(then: (@MainActor () -> Void)? = nil) {
        queue.async { [self] in
            wantsMusic = false
            halt(to: .idle)
            tearDown()
            AudioSessionControl.deactivate()
            if let then { DispatchQueue.main.async { MainActor.assumeIsolated { then() } } }
        }
    }

    /// A short sound of the garden. Silent while the band is not running, because it should not wake the audio system.
    func playSound(_ name: String, volume: Float = 0.8) {
        queue.async { [self] in
            guard status == .playing, engine?.isRunning == true, let buffer = audio?.sounds[name] else { return }
            graph?.playGardenSound(buffer, volume: volume)
        }
    }

    // MARK: Building

    @discardableResult
    private func buildGraph() -> Bool {
        guard let audio else { return false }
        let engine = AVAudioEngine()
        do {
            let graph = try BandGraph(engine: engine, audio: audio)
            for (role, pan) in pans { graph.setPan(pan, of: role) }
            engine.prepare()
            self.engine = engine
            self.graph = graph
            needsRebuild = false
            return true
        } catch {
            set(.failed)
            return false
        }
    }

    /// False when the output runs at another sample rate than the one the nodes were wired for. No notification comes while the engine rests.
    private var fitsHardware: Bool {
        guard let engine else { return false }
        let actual: Double = engine.outputNode.outputFormat(forBus: 0).sampleRate
        return actual <= 0 || engine.mainMixerNode.outputFormat(forBus: 0).sampleRate == actual
    }

    private func tearDown() {
        stopTimer()
        clock.publish(nil)
        graph?.stopAll()
        engine?.stop()
        engine?.reset()
        graph = nil
        engine = nil
        audio = nil
    }

    // MARK: Running

    private func run(from base: Double) {
        restartNumber += 1
        guard let audio else { return }
        var transport: Transport = audio.transport
        transport.baseBeat = base
        self.transport = transport
        do {
            // The session comes first: only then the format of the output is certain.
            try AudioSessionControl.activate(behaviour)
        } catch {
            // Usually a phone call that has not ended yet.
            wait(for: .interrupted)
            return
        }
        if graph == nil || needsRebuild || !fitsHardware {
            graph?.stopAll()
            engine?.stop()
            guard buildGraph() else { return }
        }
        guard let engine, let graph else { return }
        do {
            if !engine.isRunning { try engine.start() }
        } catch {
            wait(for: .interrupted)
            return
        }
        readSession(at: BandClock.now())
        clock.publish(nil)
        graph.setMaster(1)
        graph.apply(plan, beat: base, transport: transport, fade: fade)
        // Far enough away for 28 players to get ready, close enough to feel immediate.
        let start: UInt64 = mach_absolute_time() + AVAudioTime.hostTime(forSeconds: 0.14)
        graph.startLoops(at: AVAudioTime(hostTime: start))
        // `startLoops` forgets the watering that `apply` may have planned, the first tick plans it again on the new time line.
        lastBeat = base
        lastReadingAt = BandClock.now()
        clock.publish(ClockReading(
            hostSeconds: AVAudioTime.seconds(forHostTime: start), beat: base, secondsPerBeat: transport.secondsPerBeat, latency: latency
        ))
        startTimer()
        set(.playing)
    }

    /// Stops the players after a very short fade.
    private func halt(to next: Status) {
        stopTimer()
        clock.publish(nil)
        if let graph, let engine, engine.isRunning {
            graph.setMaster(0)
            // Two render cycles of silence. The queue has nothing else to do.
            Thread.sleep(forTimeInterval: min(0.05, 2.5 * bufferDuration))
            graph.stopLoops()
            engine.pause()
        }
        set(next)
    }

    private func wait(for next: Status) {
        stopTimer()
        clock.publish(nil)
        graph?.stopLoops()
        engine?.pause()
        set(next)
    }

    private func set(_ value: Status) {
        guard value != status else { return }
        status = value
        let report: (@MainActor (Status) -> Void)? = onStatus
        DispatchQueue.main.async { MainActor.assumeIsolated { report?(value) } }
    }

    private func readSession(at now: Double) {
        sessionReadAt = now
        bufferDuration = AudioSessionControl.bufferDuration
        latency = AudioSessionControl.latency
    }

    private func startTimer() {
        stopTimer()
        let timer: DispatchSourceTimer = DispatchSource.makeTimerSource(queue: queue)
        timer.schedule(deadline: .now(), repeating: .milliseconds(8), leeway: .milliseconds(1))
        timer.setEventHandler { [weak self] in self?.tick() }
        timer.resume()
        self.timer = timer
    }

    private func stopTimer() {
        timer?.cancel()
        timer = nil
    }

    private func tick() {
        guard let graph, let transport, status == .playing else { return }
        let now: Double = BandClock.now()
        guard let reading = readClock(graph: graph, transport: transport, now: now) else {
            // Before the common start there is no position yet. Later it means that the engine stopped without telling anybody.
            if now - lastReadingAt > 1 {
                needsRebuild = true
                restartSoon()
            }
            return
        }
        lastReadingAt = now
        lastBeat = reading.renderedBeat(at: now)
        if now - sessionReadAt > 1 { readSession(at: now) }
        // `reading.beat` is the start of the last rendered buffer. What is set now is used for the next one, and the mixer
        // glides to the new value until its end. So the right moment to ask the plan for is two buffers further on.
        let ahead: Double = transport.beats(seconds: 2 * bufferDuration)
        graph.apply(plan, beat: reading.beat + ahead, transport: transport, fade: fade)
    }

    /// The musical position from the number of frames the clock player has rendered.
    private func readClock(graph: BandGraph, transport: Transport, now: Double) -> ClockReading? {
        let player: AVAudioPlayerNode = graph.clockPlayer
        guard let nodeTime = player.lastRenderTime, nodeTime.isSampleTimeValid, nodeTime.isHostTimeValid,
              let playerTime = player.playerTime(forNodeTime: nodeTime), playerTime.sampleTime >= 0, playerTime.sampleRate > 0 else { return nil }
        let frames: Double = Double(playerTime.sampleTime) / playerTime.sampleRate * transport.sampleRate
        let reading = ClockReading(
            hostSeconds: AVAudioTime.seconds(forHostTime: nodeTime.hostTime), beat: transport.beat(atFrame: frames),
            secondsPerBeat: transport.secondsPerBeat, latency: latency
        )
        // A position that has not moved for a long time belongs to an engine that stands still.
        guard now - reading.hostSeconds < 1 else { return nil }
        clock.publish(reading)
        return reading
    }

    // MARK: Trouble

    /// Several notifications often arrive together, for example when AirPods connect. Only the last one restarts the band.
    private func restartSoon() {
        guard wantsMusic, !isSuspended else { return }
        stopTimer()
        clock.publish(nil)
        restartNumber += 1
        let number: Int = restartNumber
        queue.asyncAfter(deadline: .now() + 0.25) { [weak self] in
            guard let self, number == self.restartNumber, self.wantsMusic, !self.isSuspended, self.status != .interrupted else { return }
            self.run(from: Transport.restartBase(after: self.lastBeat))
        }
    }

    private func observeSession() {
        let center = NotificationCenter.default
        let session = AVAudioSession.sharedInstance()
        observe(center, AVAudioSession.interruptionNotification, session) { [weak self] note in self?.interruption(note) }
        observe(center, AVAudioSession.routeChangeNotification, session) { [weak self] note in self?.routeChange(note) }
        observe(center, AVAudioSession.mediaServicesWereResetNotification, nil) { [weak self] _ in self?.mediaServicesReset() }
        observe(center, .AVAudioEngineConfigurationChange, nil) { [weak self] note in self?.configurationChange(note) }
    }

    private func observe(_ center: NotificationCenter, _ name: Notification.Name, _ object: Any?, _ action: @escaping (Notification) -> Void) {
        let token: NSObjectProtocol = center.addObserver(forName: name, object: object, queue: nil) { [weak self] note in
            // Never touch the engine on the thread of the notification, that can lock up.
            self?.queue.async { action(note) }
        }
        observers.append(token)
    }

    private func interruption(_ note: Notification) {
        guard let raw = note.userInfo?[AVAudioSessionInterruptionTypeKey] as? UInt, let type = AVAudioSession.InterruptionType(rawValue: raw) else { return }
        switch type {
        case .began:
            // A late report that iOS had put the sleeping app aside. The band already plays again.
            if note.userInfo?[AVAudioSessionInterruptionReasonKey] as? UInt == AVAudioSession.InterruptionReason.appWasSuspended.rawValue { return }
            guard wantsMusic, status == .playing else { return }
            restartNumber += 1
            wait(for: .interrupted)
        case .ended:
            let options = AVAudioSession.InterruptionOptions(rawValue: note.userInfo?[AVAudioSessionInterruptionOptionKey] as? UInt ?? 0)
            guard wantsMusic, !isSuspended, !waitsForTap, status == .interrupted, options.contains(.shouldResume) else { return }
            run(from: Transport.restartBase(after: lastBeat))
        @unknown default: break
        }
    }

    private func routeChange(_ note: Notification) {
        guard let raw = note.userInfo?[AVAudioSessionRouteChangeReasonKey] as? UInt,
              let reason = AVAudioSession.RouteChangeReason(rawValue: raw), reason == .oldDeviceUnavailable else { return }
        // Headphones out: nobody wants the band to go on through the speaker of a bus seat. The stage shows a play button.
        // Since iOS 17 an interruption may come first, then the band has stopped already.
        guard wantsMusic, status == .playing || status == .interrupted else { return }
        restartNumber += 1
        waitsForTap = true
        if status == .playing { halt(to: .interrupted) }
    }

    /// The output has another sample rate or number of channels now, and the engine has stopped itself.
    private func configurationChange(_ note: Notification) {
        guard let changed = note.object as? AVAudioEngine, changed === engine else { return }
        needsRebuild = true
        if status == .playing { restartSoon() }
    }

    /// The audio system of the phone crashed. Every audio object is dead, only the decoded buffers live on.
    private func mediaServicesReset() {
        guard audio != nil else { return }
        stopTimer()
        clock.publish(nil)
        graph = nil
        engine = nil
        guard buildGraph(), wantsMusic, !isSuspended, !waitsForTap else { return }
        run(from: Transport.restartBase(after: lastBeat))
    }
}
