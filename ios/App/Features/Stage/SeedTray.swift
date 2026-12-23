import BeetboxCore
import SwiftUI

/// A seed on its way from the tray to a hole.
struct FlyingSeed: Equatable {
    let role: Role
    var location: CGPoint
}

/// Eight seed packets. Tap = the next free hole, drag = the hole under the finger.
struct SeedTray: View {
    let model: StageModel
    @Binding var flying: FlyingSeed?
    /// Called when the finger lets go of a seed, in the coordinates of the stage.
    let drop: (Role, CGPoint) -> Void
    let askForLocked: () -> Void

    var body: some View {
        HStack(spacing: 2) {
            ForEach(Role.allCases) { role in
                SeedPacket(
                    role: role, state: state(of: role), isFlying: flying?.role == role, isHinted: isHinted(role),
                    tap: { tap(role) }, move: { point in flying = FlyingSeed(role: role, location: point) },
                    end: { point in
                        flying = nil
                        if let point { drop(role, point) }
                    }
                )
            }
        }
    }

    private func state(of role: Role) -> SeedPacket.PacketState {
        if !model.allowed.contains(role) { return .locked }
        return model.bed.contains { $0?.role == role && $0?.isLeaving == false } ? .planted : .free
    }

    /// The first two seeds of the guided start.
    private func isHinted(_ role: Role) -> Bool {
        (model.settings.guideStep == 0 && role == .beet) || (model.settings.guideStep == 2 && role == .carrot)
    }

    private func tap(_ role: Role) {
        if model.allowed.contains(role) { model.plant(role) } else { askForLocked() }
    }
}

struct SeedPacket: View {
    enum PacketState { case free, planted, locked }

    let role: Role
    let state: PacketState
    let isFlying: Bool
    let isHinted: Bool
    let tap: () -> Void
    let move: (CGPoint) -> Void
    /// Nil when the touch was taken away.
    let end: (CGPoint?) -> Void

    @State private var isDragging = false
    @GestureState private var isTouching = false
    @Environment(\.accessibilityReduceMotion) private var reduceMotion

    init(
        role: Role, state: PacketState, isFlying: Bool, isHinted: Bool, tap: @escaping () -> Void, move: @escaping (CGPoint) -> Void,
        end: @escaping (CGPoint?) -> Void
    ) {
        self.role = role
        self.state = state
        self.isFlying = isFlying
        self.isHinted = isHinted
        self.tap = tap
        self.move = move
        self.end = end
    }

    var body: some View {
        Image("packet_\(role.rawValue)")
            .resizable()
            .scaledToFit()
            // Eight in a row are a little narrower on the smallest phones.
            .frame(maxWidth: 46, maxHeight: 62)
            .opacity(state == .free ? 1 : 0.45)
            .overlay(alignment: .bottomTrailing) { badge }
            .overlay {
                if isHinted { RoundedRectangle(cornerRadius: 12, style: .continuous).strokeBorder(Theme.sprout, lineWidth: 3).padding(-5) }
            }
            .offset(y: isFlying ? -8 : state == .planted ? 6 : 0)
            .modifier(Beckoning(isOn: isHinted && !reduceMotion))
            .animation(.spring(response: 0.3, dampingFraction: 0.6), value: state)
            .contentShape(Rectangle())
            .gesture(touch)
            .onChange(of: isTouching) { _, isDown in
                guard !isDown, isDragging else { return }
                isDragging = false
                end(nil)
            }
            .accessibilityElement()
            .accessibilityLabel(Text(verbatim: role.title + ", " + role.part))
            .accessibilityValue(state == .free ? Text(verbatim: "") : state == .planted ? Text("planted") : Text("locked"))
            .accessibilityHint(state == .free ? Text("Plants it in the next free hole.") : Text(verbatim: ""))
            .accessibilityAddTraits(.isButton)
            .accessibilityAction { tap() }
            .accessibilityIdentifier("packet_\(role.rawValue)")
    }

    @ViewBuilder
    private var badge: some View {
        if state != .free {
            Icon(state == .planted ? "done" : "lock", size: 14)
                .foregroundStyle(Theme.cream)
                .frame(width: 22, height: 22)
                .background(state == .planted ? Theme.leaf : Theme.soil, in: Circle())
                .offset(x: 3, y: 3)
        }
    }

    private var touch: some Gesture {
        DragGesture(minimumDistance: 0, coordinateSpace: .named(StageView.space))
            .updating($isTouching) { _, state, _ in state = true }
            .onChanged { value in
                guard state == .free, isDragging || hypot(value.translation.width, value.translation.height) > 14 else { return }
                isDragging = true
                move(value.location)
            }
            .onEnded { value in
                if isDragging {
                    isDragging = false
                    end(value.location)
                } else if hypot(value.translation.width, value.translation.height) < 20 {
                    tap()
                }
            }
    }
}

/// Grows and shrinks for ever, to say "take me".
struct Beckoning: ViewModifier {
    let isOn: Bool

    @ViewBuilder
    func body(content: Content) -> some View {
        if isOn {
            content.phaseAnimator([1.0, 1.12]) { view, size in
                view.scaleEffect(size)
            } animation: { _ in
                .easeInOut(duration: 0.55)
            }
        } else {
            content
        }
    }
}
