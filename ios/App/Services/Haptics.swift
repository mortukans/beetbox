import UIKit

/// Small knocks for the fingers. The generators are kept, so a tap on the beat is not late.
@MainActor
final class Haptics {
    var isOn = true
    private let soft = UIImpactFeedbackGenerator(style: .soft)
    private let firm = UIImpactFeedbackGenerator(style: .medium)
    private let heavy = UIImpactFeedbackGenerator(style: .heavy)
    private let choice = UISelectionFeedbackGenerator()
    private let result = UINotificationFeedbackGenerator()

    /// Seed into the soil, vegetable into the soil.
    func plant() { if isOn { firm.impactOccurred(intensity: 0.8) } }
    /// Somebody pops out on the beat.
    func pop() { if isOn { soft.impactOccurred(intensity: 1) } }
    /// Next loop, wheel, small switches.
    func tick() { if isOn { choice.selectionChanged() } }
    /// The drop after watering.
    func drop() { if isOn { heavy.impactOccurred(intensity: 1) } }
    /// A new page in the diary, a saved mix.
    func success() { if isOn { result.notificationOccurred(.success) } }
}
