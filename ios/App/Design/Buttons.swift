import SwiftUI

/// Big clay button: a block of colour that is pressed into its own edge.
struct ClayButtonStyle: ButtonStyle {
    enum Kind { case beet, leaf, plain }

    @Environment(\.isEnabled) private var isEnabled
    var kind: Kind = .beet

    private var fill: Color {
        switch kind {
        case .beet: return Theme.beet
        case .leaf: return Theme.sprout
        case .plain: return Theme.surface
        }
    }

    private var edge: Color {
        switch kind {
        case .beet: return Theme.beetShade
        case .leaf: return Theme.leaf
        case .plain: return Theme.line
        }
    }

    private var text: Color {
        switch kind {
        case .beet: return Theme.onBeet
        case .leaf: return Theme.soil
        case .plain: return Theme.ink
        }
    }

    func makeBody(configuration: Configuration) -> some View {
        let isDown: Bool = configuration.isPressed
        return configuration.label
            .font(Theme.display(19, .semibold, relativeTo: .headline))
            .foregroundStyle(text)
            .multilineTextAlignment(.center)
            .padding(.horizontal, 18)
            .padding(.vertical, 8)
            .frame(maxWidth: .infinity, minHeight: 56)
            .background(fill, in: RoundedRectangle(cornerRadius: 22, style: .continuous))
            .offset(y: isDown ? 4 : 0)
            .background(RoundedRectangle(cornerRadius: 22, style: .continuous).fill(edge).offset(y: 5))
            .padding(.bottom, 5)
            // Fades as one piece, otherwise the edge shines through the face of the button.
            .compositingGroup()
            .opacity(isEnabled ? 1 : 0.45)
            .contentShape(Rectangle())
            .animation(.easeOut(duration: 0.1), value: isDown)
    }
}

/// Text only.
struct QuietButtonStyle: ButtonStyle {
    func makeBody(configuration: Configuration) -> some View {
        configuration.label
            .font(.subheadline.weight(.semibold))
            .foregroundStyle(Theme.link)
            .padding(.horizontal, 12)
            .frame(minHeight: 44)
            .contentShape(Rectangle())
            .opacity(configuration.isPressed ? 0.6 : 1)
    }
}

/// Icon and text side by side, for the big buttons.
struct ButtonLabel: View {
    let title: LocalizedStringKey
    var icon: String?

    var body: some View {
        HStack(spacing: 9) {
            if let icon { Icon(icon, size: 24) }
            Text(title)
        }
    }
}

/// Round 44 pt button.
struct RoundButton: View {
    let icon: String
    let label: LocalizedStringKey
    var size: CGFloat = 44
    var fill: Color = Theme.surface
    var color: Color = Theme.ink
    let action: () -> Void

    var body: some View {
        Button(action: action) { RoundIcon(icon: icon, size: size, fill: fill, color: color) }
            .buttonStyle(PressStyle())
            .accessibilityLabel(Text(label))
    }
}

/// The look of `RoundButton`, also for menus.
struct RoundIcon: View {
    let icon: String
    var size: CGFloat = 44
    var fill: Color = Theme.surface
    var color: Color = Theme.ink

    var body: some View {
        Icon(icon, size: size * 0.52)
            .foregroundStyle(color)
            .frame(width: size, height: size)
            .background(fill, in: Circle())
            .contentShape(Circle())
    }
}

/// Gets a little smaller while pressed.
struct PressStyle: ButtonStyle {
    func makeBody(configuration: Configuration) -> some View {
        configuration.label
            .scaleEffect(configuration.isPressed ? 0.92 : 1)
            .animation(.spring(response: 0.2, dampingFraction: 0.6), value: configuration.isPressed)
    }
}
