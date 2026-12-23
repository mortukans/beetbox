import Foundation

/// One vegetable in the bed.
public struct Plant: Equatable, Sendable {
    /// A switch to another loop that waits for its bar.
    public struct Change: Equatable, Sendable {
        public let from: Int
        public let at: Double
    }

    public let role: Role
    /// Loop 0 to 2 that is playing or about to play.
    public internal(set) var voice: Int
    /// Beat on which it starts to sing.
    public let entersAt: Double
    public internal(set) var change: Change?
    /// True while it hides in the soil.
    public internal(set) var isPulled = false
    /// Beat of the last pull or wake.
    public internal(set) var pulledAt: Double
    /// Beat on which a harvested vegetable is gone.
    public internal(set) var leavesAt: Double?

    /// The loop that is heard at a beat. Mouth and movement follow this one, not the one that was just chosen.
    public func soundingVoice(at beat: Double) -> Int {
        guard let change, beat < change.at else { return voice }
        return change.from
    }

    public var isLeaving: Bool { leavesAt != nil }
}

/// What a tap on a seed did.
public enum PlantResult: Equatable, Sendable {
    case planted(hole: Int)
    case alreadyThere(hole: Int)
    case bedIsFull
}

/// Things that happened since the last look, for haptics, particles and the diary.
public enum StageEvent: Equatable, Sendable {
    case entered(hole: Int, role: Role)
    case left(hole: Int, role: Role)
    case changed(hole: Int, voice: Int)
    case dropped
    case comboStarted(Combo.ID)
    case comboEnded(Combo.ID)
}

/// How long before a grid line a tap must come to still catch it, in beats.
public struct StageTiming: Equatable, Sendable {
    public static let leadSeconds = 0.075
    public let lead: Double

    public init(lead: Double) { self.lead = lead }
    public init(transport: Transport) { lead = transport.beats(seconds: Self.leadSeconds) }
}

/// The garden bed: who stands where, who sings, and the plan for the audio engine.
/// Every change takes the current beat and decides by itself on which beat it becomes audible.
public struct Stage: Equatable, Sendable {
    public let garden: GardenID
    public private(set) var holes: [Plant?]
    public private(set) var solo: Role?
    public private(set) var plan = MixPlan()
    public private(set) var show: ComboShow?
    public var timing: StageTiming

    private var tracker = ComboTracker()
    private var lastSettled = -Double.greatestFiniteMagnitude

    public init(garden: GardenID, timing: StageTiming) {
        self.garden = garden
        self.timing = timing
        holes = Array(repeating: nil, count: Bed.holeCount)
    }

    // MARK: Questions

    /// Plants that stay, without the ones that were just harvested.
    public var band: [Plant] { holes.compactMap { $0 }.filter { !$0.isLeaving } }
    public var isEmpty: Bool { band.isEmpty }
    public var isFull: Bool { band.count >= Bed.holeCount }

    public func hole(of role: Role) -> Int? { holes.firstIndex { $0?.role == role && $0?.isLeaving == false } }

    /// True when nobody is heard and nobody is about to be heard.
    public func isSilent(at beat: Double) -> Bool {
        holes.allSatisfy { plant in
            guard let plant else { return true }
            guard let leavesAt = plant.leavesAt else { return false }
            return beat >= leavesAt
        }
    }

    /// Is this vegetable heard at that beat? Pulled, silenced by a solo, not yet started: no.
    public func isSounding(_ plant: Plant, at beat: Double) -> Bool {
        if beat < plant.entersAt { return false }
        if let leavesAt = plant.leavesAt, beat >= leavesAt { return false }
        // A pull that waits for its beat has not happened yet.
        let isDown: Bool = beat >= plant.pulledAt ? plant.isPulled : !plant.isPulled && plant.pulledAt > plant.entersAt
        if isDown { return false }
        return solo == nil || solo == plant.role
    }

    /// The bed as it can be saved.
    public var mix: Mix {
        let slots: [Mix.Slot?] = holes.map { (plant: Plant?) -> Mix.Slot? in
            guard let plant, !plant.isLeaving else { return nil }
            return Mix.Slot(role: plant.role, voice: plant.voice, isPulled: plant.isPulled)
        }
        return Mix(garden: garden, slots: slots)
    }

    // MARK: Changes

    /// Puts a seed into a hole, or into the next free one. It starts to sing on the next bar, or on `start` when the band
    /// has just been started for it.
    @discardableResult
    public mutating func plant(_ role: Role, in wanted: Int? = nil, voice: Int = 0, now: Double, start: Double? = nil) -> PlantResult {
        if let hole = self.hole(of: role) { return .alreadyThere(hole: hole) }
        guard let hole = freeHole(wanted) else { return .bedIsFull }
        // The same vegetable may still be on its way out of another hole.
        for index in holes.indices where holes[index]?.role == role { holes[index] = nil }
        let beat: Double = start ?? Transport.boundary(after: now, quantum: .bar, lead: timing.lead)
        holes[hole] = Plant(role: role, voice: min(max(voice, 0), Bed.voicesPerRole - 1), entersAt: beat, pulledAt: beat)
        plan.choose(voice: voice, of: role, at: beat)
        if solo != nil { endSolo(at: beat) }
        openGate(of: role, at: beat)
        return .planted(hole: hole)
    }

    private func freeHole(_ wanted: Int?) -> Int? {
        func isFree(_ index: Int) -> Bool { holes[index] == nil || holes[index]?.isLeaving == true }
        if let wanted, holes.indices.contains(wanted), isFree(wanted) { return wanted }
        return Bed.fillOrder.first(where: isFree)
    }

    /// Goes to the next loop on the next bar. Several quick taps end up at the last one chosen.
    @discardableResult
    public mutating func nextVoice(hole: Int, now: Double) -> Int? {
        guard let voice = resident(hole)?.voice else { return nil }
        return setVoice((voice + 1) % Bed.voicesPerRole, hole: hole, now: now)
    }

    @discardableResult
    public mutating func setVoice(_ voice: Int, hole: Int, now: Double) -> Int? {
        guard var plant = resident(hole), (0 ..< Bed.voicesPerRole).contains(voice) else { return nil }
        let heard: Int = plant.soundingVoice(at: now)
        let bar: Double = Transport.boundary(after: now, quantum: .bar, lead: timing.lead)
        let beat: Double = max(plant.entersAt, bar)
        plant.voice = voice
        // Nobody has heard the old loop yet when the vegetable is still waiting to come in.
        plant.change = now < plant.entersAt || heard == voice ? nil : Plant.Change(from: heard, at: beat)
        holes[hole] = plant
        plan.choose(voice: voice, of: plant.role, at: now < plant.entersAt ? plant.entersAt : beat)
        return voice
    }

    /// Pulls a vegetable into the soil, or wakes it up again, on the next beat.
    @discardableResult
    public mutating func togglePulled(hole: Int, now: Double) -> Bool? {
        guard var plant = resident(hole) else { return nil }
        let beat: Double = max(plant.entersAt, Transport.boundary(after: now, quantum: .beat, lead: timing.lead))
        // A second swipe before the beat takes the first one back, as if nothing had happened.
        let takesBack: Bool = plant.pulledAt > plant.entersAt && now < plant.pulledAt
        plant.isPulled.toggle()
        plant.pulledAt = takesBack ? now : beat
        holes[hole] = plant
        if plant.isPulled && solo == plant.role { endSolo(at: beat) }
        openGate(of: plant.role, at: beat)
        return plant.isPulled
    }

    /// Takes a vegetable out of the bed on the next beat.
    @discardableResult
    public mutating func harvest(hole: Int, now: Double) -> Role? {
        guard var plant = resident(hole) else { return nil }
        let beat: Double = Transport.boundary(after: now, quantum: .beat, lead: timing.lead)
        plan.setGate(false, of: plant.role, at: beat)
        if solo == plant.role { endSolo(at: beat) }
        // `endSolo` opens the gates of everybody who stays, this one has to stay closed.
        plan.setGate(false, of: plant.role, at: beat)
        plant.leavesAt = beat
        holes[hole] = plant
        return plant.role
    }

    /// Lets one vegetable sing alone, or everybody again with nil.
    public mutating func setSolo(_ role: Role?, now: Double) {
        guard role != solo else { return }
        if let role, self.hole(of: role) == nil { return }
        solo = role
        if let role, let hole = self.hole(of: role), var plant = holes[hole], plant.isPulled {
            // A soloed vegetable comes out of the soil.
            plant.isPulled = false
            plant.pulledAt = Transport.boundary(after: now, quantum: .beat, lead: timing.lead)
            holes[hole] = plant
        }
        updateGates(at: Transport.boundary(after: now, quantum: .beat, lead: timing.lead))
    }

    private mutating func endSolo(at beat: Double) {
        solo = nil
        updateGates(at: beat)
    }

    private mutating func updateGates(at beat: Double) {
        for plant in band { openGate(of: plant.role, at: max(beat, plant.entersAt)) }
    }

    private mutating func openGate(of role: Role, at beat: Double) {
        guard let hole = self.hole(of: role), let plant = holes[hole] else { return }
        plan.setGate(!plant.isPulled && (solo == nil || solo == role), of: role, at: beat)
    }

    /// Starts the watering effect on the next bar. Nothing happens while one is running or the bed is empty.
    @discardableResult
    public mutating func water(now: Double) -> Bool {
        if isEmpty { return false }
        if let run = plan.water, now < run.end { return false }
        plan.setWater(WaterRun(start: Transport.boundary(after: now, quantum: .bar, lead: timing.lead)))
        return true
    }

    public mutating func stopWater() { plan.setWater(nil) }

    /// Replaces the whole band by a saved or surprise mix on the next bar, or on `start`.
    public mutating func load(_ mix: Mix, now: Double, start: Double? = nil) {
        let beat: Double = start ?? Transport.boundary(after: now, quantum: .bar, lead: timing.lead)
        solo = nil
        let playing: [Role: Plant] = Dictionary(band.map { ($0.role, $0) }, uniquingKeysWith: { first, _ in first })
        for role in Role.allCases where mix.slot(of: role) == nil { plan.setGate(false, of: role, at: beat) }
        var next: [Plant?] = Array(repeating: nil, count: Bed.holeCount)
        for (index, slot) in mix.slots.enumerated() where index < Bed.holeCount {
            guard let slot else { continue }
            var plant = Plant(role: slot.role, voice: slot.voice, entersAt: beat, pulledAt: beat)
            if let old = playing[slot.role], old.entersAt <= now {
                // Already on stage: it stays there and only changes its tune.
                plant = Plant(role: slot.role, voice: slot.voice, entersAt: old.entersAt, pulledAt: old.pulledAt)
                let heard: Int = old.soundingVoice(at: now)
                plant.change = heard == slot.voice ? nil : Plant.Change(from: heard, at: beat)
                if old.isPulled != slot.isPulled { plant.pulledAt = beat }
            }
            plant.isPulled = slot.isPulled
            next[index] = plant
            plan.choose(voice: slot.voice, of: slot.role, at: beat)
            plan.setGate(!slot.isPulled, of: slot.role, at: beat)
        }
        holes = next
    }

    /// Everybody out, on the next beat.
    public mutating func clear(now: Double) {
        solo = nil
        for hole in holes.indices { harvest(hole: hole, now: now) }
        plan.setWater(nil)
    }

    /// The vegetable in a hole, unless it was harvested.
    private func resident(_ hole: Int) -> Plant? {
        guard holes.indices.contains(hole), let plant = holes[hole], !plant.isLeaving else { return nil }
        return plant
    }

    // MARK: Time

    /// Call often with the current beat. Finishes what is due and reports it.
    public mutating func settle(at beat: Double) -> [StageEvent] {
        var events: [StageEvent] = []
        let before: Double = lastSettled
        lastSettled = beat
        for index in holes.indices {
            guard var plant = holes[index] else { continue }
            if let leavesAt = plant.leavesAt, beat >= leavesAt {
                holes[index] = nil
                events.append(.left(hole: index, role: plant.role))
                continue
            }
            if before < plant.entersAt && beat >= plant.entersAt { events.append(.entered(hole: index, role: plant.role)) }
            if let change = plant.change, beat >= change.at {
                plant.change = nil
                holes[index] = plant
                events.append(.changed(hole: index, voice: plant.voice))
            }
        }
        if let run = plan.water, before < run.drop, beat >= run.drop { events.append(.dropped) }
        plan.forget(before: beat - 1)
        events += settleCombos(at: beat)
        return events
    }

    private mutating func settleCombos(at beat: Double) -> [StageEvent] {
        var events: [StageEvent] = []
        if let running = show, beat >= running.end {
            show = nil
            events.append(.comboEnded(running.combo))
        }
        let sounding: [ComboTracker.Singer] = band.filter { isSounding($0, at: beat) }.map { (plant: Plant) -> ComboTracker.Singer in
            ComboTracker.Singer(role: plant.role, voice: plant.soundingVoice(at: beat))
        }
        if let found = tracker.update(garden: garden, singers: sounding, beat: beat, isShowRunning: show != nil) {
            show = found
            events.append(.comboStarted(found.combo))
        }
        return events
    }
}
