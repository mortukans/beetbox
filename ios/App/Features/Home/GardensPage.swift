import BeetboxCore
import SwiftUI

/// Three beds on three terraces.
struct GardensPage: View {
    @Environment(AppServices.self) private var app
    @Environment(Store.self) private var store
    @State private var showsUnlock = false

    var body: some View {
        ScrollView {
            VStack(spacing: 18) {
                PageTitle(title: "Where to today?")
                ForEach(GardenID.allCases) { garden in
                    // The time is read again every minute, so an ended visit closes the door by itself.
                    TimelineView(.everyMinute) { timeline in
                        GardenCard(garden: garden, status: status(of: garden, now: max(timeline.date, Date()))) { open(garden) }
                    }
                }
            }
            .padding(.horizontal, Theme.margin)
            .readableWidth()
            .padding(.top, 5)
            .padding(.bottom, 14)
        }
        .sheet(isPresented: $showsUnlock) {
            UnlockSheet { enter(.greenhouse) }
        }
    }

    private func open(_ garden: GardenID) {
        if app.access.canEnter(garden, now: Date()) { enter(garden) } else { showsUnlock = true }
    }

    private func enter(_ garden: GardenID) { app.enter(garden) }

    private func status(of garden: GardenID, now: Date) -> GardenCard.Status {
        let access: Access = app.access
        if !access.canEnter(garden, now: now) { return .locked }
        if access.isPro { return .open }
        switch garden {
        case .morning: return .open
        case .night: return .part(Access.freeNightRoles.count)
        case .greenhouse:
            guard let end = access.passEnds else { return .open }
            return .until(end)
        }
    }
}

struct GardenCard: View {
    enum Status: Equatable {
        case open
        case part(Int)
        case until(Date)
        case locked
    }

    let garden: GardenID
    let status: Status
    let action: () -> Void

    var body: some View {
        Button(action: action) {
            Image("garden_card_\(garden.rawValue)")
                .resizable()
                .aspectRatio(362.0 / 200.0, contentMode: .fill)
                .frame(maxWidth: .infinity)
                .overlay { shade }
                .overlay(alignment: .bottomLeading) { words }
                .overlay(alignment: .topTrailing) { badge.padding(12) }
                .clipShape(RoundedRectangle(cornerRadius: 28, style: .continuous))
                .contentShape(Rectangle())
        }
        .buttonStyle(PressStyle())
        // The card keeps its height, so its words may only grow as far as they fit.
        .minimumScaleFactor(0.7)
        .dynamicTypeSize(...DynamicTypeSize.accessibility1)
        .accessibilityElement(children: .combine)
        .accessibilityAddTraits(.isButton)
        .accessibilityIdentifier("garden_\(garden.rawValue)")
    }

    /// Dark behind the words in the corner at the bottom left, nothing over the faces on the right.
    private var shade: some View {
        LinearGradient(
            stops: [
                Gradient.Stop(color: Theme.soil.opacity(0.86), location: 0.06), Gradient.Stop(color: Theme.soil.opacity(0.5), location: 0.34),
                Gradient.Stop(color: Theme.soil.opacity(0), location: 0.58)
            ],
            startPoint: UnitPoint(x: -0.03, y: 0.88), endPoint: UnitPoint(x: 1.03, y: 0.12)
        )
    }

    private var words: some View {
        VStack(alignment: .leading, spacing: 1) {
            Text(verbatim: garden.title).font(Theme.display(25, .bold, relativeTo: .title2))
            Text(verbatim: garden.mood).font(.subheadline.weight(.medium))
        }
        .foregroundStyle(Theme.cream)
        .padding(16)
    }

    @ViewBuilder
    private var badge: some View {
        switch status {
        case .open: EmptyView()
        case .part(let count): GardenBadge(icon: "unlock", text: "\(count) of 8 free")
        case .until(let end): GardenBadge(icon: "unlock", text: "Open until \(end.formatted(date: .omitted, time: .shortened))")
        case .locked: GardenBadge(icon: "lock", text: "Locked")
        }
    }
}

private struct GardenBadge: View {
    let icon: String
    let text: LocalizedStringKey

    var body: some View {
        HStack(spacing: 6) {
            Icon(icon, size: 16)
            Text(text).font(.footnote.weight(.bold))
        }
        .foregroundStyle(Theme.soil)
        .padding(.horizontal, 12)
        .frame(minHeight: 32)
        .background(Theme.cream, in: Capsule())
    }
}

/// Two ways into the Greenhouse: one ad for a day, or Pro.
struct UnlockSheet: View {
    let entered: () -> Void

    @Environment(AppServices.self) private var app
    @Environment(Store.self) private var store
    @Environment(\.dismiss) private var dismiss
    @State private var isBusy = false
    @State private var notice: Notice?

    init(entered: @escaping () -> Void) { self.entered = entered }

    var body: some View {
        ScrollView {
            VStack(spacing: 16) {
                Image("garden_card_greenhouse").resizable().scaledToFill().frame(height: 170).clipped()
                    .clipShape(RoundedRectangle(cornerRadius: Theme.cardRadius, style: .continuous))
                    .accessibilityHidden(true)
                Text("Visit the Greenhouse")
                    .font(Theme.display(26, .bold, relativeTo: .title))
                    .foregroundStyle(Theme.ink)
                    .accessibilityAddTraits(.isHeader)
                Text("Watch one ad and the door stays open for 24 hours. With Pro it is always open.")
                    .font(.callout)
                    .foregroundStyle(Theme.inkSoft)
                    .fixedSize(horizontal: false, vertical: true)
                Button { earn() } label: {
                    if isBusy { ProgressView() } else { ButtonLabel(title: "Watch an ad for 24 hours", icon: "ad") }
                }
                .buttonStyle(ClayButtonStyle(kind: .leaf))
                .disabled(isBusy)
                .accessibilityIdentifier("earnGreenhouse")
                Button { app.open(.paywall) } label: { ButtonLabel(title: "See Pro", icon: "star") }
                    .buttonStyle(ClayButtonStyle(kind: .plain))
                    .accessibilityIdentifier("seePro")
            }
            .multilineTextAlignment(.center)
            .padding(.horizontal, Theme.margin)
            .readableWidth()
            .padding(.top, 30)
            .padding(.bottom, 16)
        }
        .scrollBounceBehavior(.basedOnSize)
        .presentationDetents([.height(505), .large])
        .presentationDragIndicator(.visible)
        .flatSheet()
        .interactiveDismissDisabled(isBusy)
        .noticeAlert($notice)
        .onChange(of: store.isPro) { _, isPro in
            guard isPro else { return }
            Task {
                // First the paywall above has to be gone, two closing covers at once confuse UIKit.
                while app.isGateOpen { try? await Task.sleep(for: .milliseconds(100)) }
                goIn()
            }
        }
    }

    private func earn() {
        isBusy = true
        Task {
            let outcome: RewardOutcome = await app.earn(.greenhouse)
            isBusy = false
            switch outcome {
            case .earned: goIn()
            case .closedEarly: break
            case .noAd: notice = .noAd
            }
        }
    }

    private func goIn() {
        dismiss()
        Task {
            // The sheet is gone before the garden opens.
            try? await Task.sleep(for: .milliseconds(450))
            entered()
        }
    }
}
