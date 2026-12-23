import AVFoundation

/// How Beetbox behaves next to other apps and the silent switch. Chosen in the settings.
struct SoundBehaviour: Equatable, Sendable {
    /// Off: Beetbox plays although the phone is set to silent, like a music app.
    var followsSilentSwitch = false
    /// On: music of another app goes on underneath.
    var mixesWithOthers = false

    var category: AVAudioSession.Category {
        if followsSilentSwitch { return mixesWithOthers ? .ambient : .soloAmbient }
        return .playback
    }

    var options: AVAudioSession.CategoryOptions { !followsSilentSwitch && mixesWithOthers ? [.mixWithOthers] : [] }
}

enum AudioSessionControl {
    /// Chooses the category before the engine asks for the format of the output. The music of other apps goes on.
    static func chooseCategory(_ behaviour: SoundBehaviour) throws {
        let session = AVAudioSession.sharedInstance()
        try session.setCategory(behaviour.category, mode: .default, options: behaviour.options)
        // Short buffers let volume changes follow the beat closely. iOS may choose another length.
        try? session.setPreferredIOBufferDuration(0.0116)
    }

    static func activate(_ behaviour: SoundBehaviour) throws {
        try chooseCategory(behaviour)
        try AVAudioSession.sharedInstance().setActive(true)
    }

    /// Gives the speaker back, so a paused podcast can go on.
    static func deactivate() {
        try? AVAudioSession.sharedInstance().setActive(false, options: [.notifyOthersOnDeactivation])
    }

    static var bufferDuration: Double { max(0.002, AVAudioSession.sharedInstance().ioBufferDuration) }
    static var latency: Double { AVAudioSession.sharedInstance().outputLatency + bufferDuration }
}
