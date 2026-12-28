import BeetboxCore
import SwiftUI

/// Gives the band a name and keeps it. When the free spots are full, the name stays and the ways out are shown.
struct SaveMixSheet: View {
    let model: StageModel

    @Environment(AppServices.self) private var app
    @Environment(Store.self) private var store
    @Environment(\.dismiss) private var dismiss
    @State private var name = ""
    @State private var mix: Mix?
    @State private var isBusy = false
    @State private var notice: Notice?
    @FocusState private var isTyping: Bool

    init(model: StageModel) { self.model = model }

    private var hasSpot: Bool { app.access.canSaveMix(existing: app.library.items.count) }

    var body: some View {
        ScrollView {
            VStack(spacing: 16) {
                Text("Save this mix")
                    .font(Theme.display(26, .bold, relativeTo: .title))
                    .foregroundStyle(Theme.ink)
                    .accessibilityAddTraits(.isHeader)
                if let mix { MixFaces(mix: mix, size: 40) }
                TextField("Name", text: $name)
                    .font(Theme.display(20, .semibold, relativeTo: .title3))
                    .foregroundStyle(Theme.ink)
                    .focused($isTyping)
                    .submitLabel(.done)
                    .onSubmit { if hasSpot { save() } }
                    .padding(.horizontal, 18)
                    .frame(minHeight: 56)
                    .background(Theme.sunken, in: RoundedRectangle(cornerRadius: 18, style: .continuous))
                    .accessibilityIdentifier("mixName")
                if hasSpot { saveButton } else { fullBox }
            }
            .multilineTextAlignment(.center)
            .padding(.horizontal, Theme.margin)
            .padding(.top, 30)
            .padding(.bottom, 16)
        }
        .scrollBounceBehavior(.basedOnSize)
        .presentationDetents([.height(hasSpot ? 366 : 420), .large])
        .presentationDragIndicator(.visible)
        .flatSheet()
        .interactiveDismissDisabled(isBusy)
        .noticeAlert($notice)
        .onAppear {
            guard mix == nil else { return }
            // The band of this moment, whatever happens on the stage behind the sheet.
            mix = model.stage.mix
            name = String(localized: "\(model.garden.title) \(app.library.items.count + 1)")
        }
    }

    private var saveButton: some View {
        VStack(spacing: 8) {
            Button { save() } label: { Text("Save") }
                .buttonStyle(ClayButtonStyle())
                .disabled(MixLibrary.clean(name).isEmpty)
                .accessibilityIdentifier("confirmSave")
            if let spots = app.access.freeSpots(existing: app.library.items.count) {
                Text("\(spots) free spots left").font(.footnote).foregroundStyle(Theme.inkSoft)
            }
        }
    }

    private var fullBox: some View {
        VStack(spacing: 12) {
            Text("All free spots are taken. Watch an ad for one more, or keep as many as you like with Pro.")
                .font(.callout)
                .foregroundStyle(Theme.inkSoft)
                .fixedSize(horizontal: false, vertical: true)
            Button { earn() } label: {
                if isBusy { ProgressView() } else { ButtonLabel(title: "Watch an ad for one spot", icon: "ad") }
            }
            .buttonStyle(ClayButtonStyle(kind: .leaf))
            .disabled(isBusy)
            .accessibilityIdentifier("earnSpot")
            Button { app.open(.paywall) } label: { ButtonLabel(title: "See Pro", icon: "star") }
                .buttonStyle(ClayButtonStyle(kind: .plain))
        }
    }

    private func save() {
        guard let mix, !MixLibrary.clean(name).isEmpty else { return }
        isTyping = false
        guard app.library.add(mix, name: name) != nil else { return }
        app.haptics.success()
        dismiss()
        // After the first saved mix there is something to come back for: iOS asks once whether reminders may appear.
        if app.settings.reminders {
            let reminders: Reminders = app.reminders
            Task {
                try? await Task.sleep(for: .milliseconds(700))
                await reminders.askOnce()
            }
        }
    }

    private func earn() {
        isTyping = false
        isBusy = true
        Task {
            let outcome: RewardOutcome = await app.earn(.mixSlot)
            isBusy = false
            if outcome == .noAd { notice = .noAd }
        }
    }
}

/// The band as a row of small seeds.
struct MixFaces: View {
    let mix: Mix
    var size: CGFloat = 26

    var body: some View {
        HStack(spacing: -size * 0.18) {
            ForEach(mix.roles) { role in
                Image("seed_\(role.rawValue)").resizable().scaledToFit().frame(width: size, height: size)
            }
        }
        .accessibilityElement()
        .accessibilityLabel(Text(verbatim: mix.roles.map(\.title).formatted(.list(type: .and))))
    }
}
