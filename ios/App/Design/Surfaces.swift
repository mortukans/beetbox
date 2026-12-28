import SwiftUI

extension View {
    /// Card with a soft edge below, like a slab of clay.
    func card(radius: CGFloat = Theme.cardRadius) -> some View {
        background(
            RoundedRectangle(cornerRadius: radius, style: .continuous)
                .fill(Theme.surface)
                .background(RoundedRectangle(cornerRadius: radius, style: .continuous).fill(Theme.line).offset(y: 4))
        )
    }

    /// Fills the screen as designed, and scrolls when a small phone or large text needs more room.
    func fillsOrScrolls() -> some View {
        GeometryReader { proxy in
            ScrollView { self.frame(maxWidth: .infinity, minHeight: proxy.size.height) }.scrollBounceBehavior(.basedOnSize)
        }
    }

    /// Opaque sheet in the page colour. The system default may be glass, depending on the iOS version and the SDK.
    func flatSheet() -> some View {
        presentationBackground(Theme.canvas).presentationCornerRadius(32)
    }
}

/// Title at the top of a page of the home screen.
struct PageTitle: View {
    let title: LocalizedStringKey

    var body: some View {
        Text(title)
            .font(Theme.display(32, .bold, relativeTo: .largeTitle))
            .foregroundStyle(Theme.ink)
            .frame(maxWidth: .infinity, alignment: .leading)
            .accessibilityAddTraits(.isHeader)
    }
}

/// Picture, title, text and one button: empty and error states.
struct MessageView: View {
    let picture: String
    let title: LocalizedStringKey
    let message: LocalizedStringKey
    let button: LocalizedStringKey
    let action: () -> Void

    var body: some View {
        VStack(spacing: 14) {
            Image(picture).resizable().scaledToFit().frame(maxWidth: 280, maxHeight: 240).accessibilityHidden(true)
            Text(title).font(Theme.display(24, .bold, relativeTo: .title2)).foregroundStyle(Theme.ink).accessibilityAddTraits(.isHeader)
            Text(message).font(.callout).foregroundStyle(Theme.inkSoft).fixedSize(horizontal: false, vertical: true)
            Button(button, action: action).buttonStyle(ClayButtonStyle()).padding(.top, 8).frame(maxWidth: 300)
        }
        .multilineTextAlignment(.center)
        .padding(.horizontal, 24)
        .frame(maxWidth: .infinity)
    }
}

extension View {
    /// Keeps lists and forms at phone width on iPad, centred. No effect on phones.
    func readableWidth(_ width: CGFloat = 640) -> some View {
        frame(maxWidth: width).frame(maxWidth: .infinity)
    }
}
