import CoreMotion
import SwiftUI
import UIKit

/// Tilt of the phone for the depth of the garden, smoothed and between -1 and 1. Read by the drawing code, never observed.
@MainActor
final class TiltReader {
    private(set) var x: Double = 0
    private(set) var y: Double = 0
    private let manager = CMMotionManager()
    private var restingPitch: Double?

    func start() {
        guard manager.isDeviceMotionAvailable, !manager.isDeviceMotionActive else { return }
        manager.deviceMotionUpdateInterval = 1.0 / 30
        manager.startDeviceMotionUpdates(to: .main) { [weak self] motion, _ in
            guard let gravity = motion?.gravity else { return }
            let side: Double = gravity.x
            let front: Double = gravity.z
            MainActor.assumeIsolated { self?.take(side: side, front: front) }
        }
    }

    func stop() {
        manager.stopDeviceMotionUpdates()
        x = 0
        y = 0
        restingPitch = nil
    }

    private func take(side: Double, front: Double) {
        // How the phone is usually held slowly becomes the middle.
        let rest: Double = (restingPitch ?? front) * 0.99 + front * 0.01
        restingPitch = rest
        x += (min(max(side * 1.6, -1), 1) - x) * 0.12
        y += (min(max((front - rest) * 2, -1), 1) - y) * 0.12
    }
}

extension Notification.Name {
    static let phoneWasShaken = Notification.Name("beetbox.phoneWasShaken")
}

/// The window is the last one to hear about a shake, whatever has the focus.
extension UIWindow {
    override open func motionEnded(_ motion: UIEvent.EventSubtype, with event: UIEvent?) {
        super.motionEnded(motion, with: event)
        if motion == .motionShake { NotificationCenter.default.post(name: .phoneWasShaken, object: nil) }
    }
}

extension View {
    /// Runs an action when the phone is shaken while this view is on screen.
    func onShake(_ action: @escaping () -> Void) -> some View {
        onReceive(NotificationCenter.default.publisher(for: .phoneWasShaken)) { _ in action() }
    }
}
