import BeetboxCore
import SwiftUI

/// Buttons, seed tray, hints and messages on the stage.
struct StageControls: View {
    let model: StageModel
    @Binding var flying: FlyingSeed?
    let insets: EdgeInsets
    @Binding var panel: StageView.Panel?
    let drop: (Role, CGPoint) -> Void
    let leave: () -> Void

    @Environment(AppServices.self) private var app
    @Environment(Store.self) private var store

    var body: some View {
        VStack(spacing: 0) {
            if model.take.isActive { TakeBar(model: model, showsMark: !store.isPro) } else { topBar }
            messages.padding(.top, 10)
            Spacer(minLength: 0)
            if !model.take.isActive { bottom }
        }
        .padding(.top, max(insets.top, 10) + 4)
        .padding(.bottom, max(insets.bottom, 12))
        .animation(.easeInOut(duration: 0.3), value: model.take.isActive)
        .animation(.spring(response: 0.4, dampingFraction: 0.8), value: model.newPage)
        .animation(.easeInOut(duration: 0.25), value: model.undoMix)
        .animation(.easeInOut(duration: 0.25), value: model.status)
    }

    // MARK: Top

    private var topBar: some View {
        HStack(spacing: 10) {
            RoundButton(icon: "garden", label: "All gardens", action: leave).accessibilityIdentifier("leaveStage")
            Spacer(minLength: 0)
            Text(verbatim: model.garden.title)
                .font(Theme.display(20, .bold, relativeTo: .title3))
                .foregroundStyle(Theme.cream)
                .lineLimit(1)
                .minimumScaleFactor(0.7)
                .dynamicTypeSize(...DynamicTypeSize.accessibility1)
                .padding(.horizontal, 16)
                .padding(.vertical, 4)
                .background(Theme.soil.opacity(0.62), in: RoundedRectangle(cornerRadius: 18, style: .continuous))
                .accessibilityAddTraits(.isHeader)
            Spacer(minLength: 0)
            RoundButton(icon: "record", label: "Record", fill: Theme.beet, color: Theme.onBeet) { panel = .record }
                .disabled(model.status != .playing)
                .opacity(model.status == .playing ? 1 : 0.5)
                .accessibilityIdentifier("record")
        }
        .padding(.horizontal, 16)
    }

    // MARK: Middle

    @ViewBuilder
    private var messages: some View {
        if model.phase == .failed {
            StageMessage(title: "This garden stayed quiet", text: "The sounds could not be opened.", button: "Try again") {
                Task { await model.open() }
            }
        } else if model.phase == .loading {
            ProgressView().tint(Theme.cream).controlSize(.large).padding(.top, 60).accessibilityIdentifier("stageLoading")
        } else if model.status == .interrupted {
            StageMessage(title: "The band is waiting", text: "Something else needed the speaker.", button: "Play") { model.playAgain() }
        } else if let page = model.newPage, !model.take.isActive {
            FoundCard(id: page) { model.newPage = nil }
        } else if !model.take.isActive {
            hint
        }
    }

    @ViewBuilder
    private var hint: some View {
        if model.undoMix != nil {
            Button { model.undo() } label: { Text("Bring the old band back") }
                .buttonStyle(ChipButtonStyle())
                .accessibilityIdentifier("undo")
        } else if model.settings.guideStep == 0 {
            HintBubble(text: "Tap a seed packet")
        } else if model.settings.guideStep == 1 {
            HintBubble(text: "Now tap the vegetable for another tune")
        } else if model.settings.guideStep == 2 {
            HintBubble(text: "Every seed fits. Plant one more")
        } else if isEmpty {
            if model.lastBand != nil {
                Button { if let band = model.lastBand { model.load(band) } } label: { Text("Bring back the last band") }.buttonStyle(ChipButtonStyle())
            } else {
                HintBubble(text: "Tap a seed packet")
            }
        }
    }

    // MARK: Bottom

    private var isEmpty: Bool { model.bed.allSatisfy { $0 == nil } }

    private var bottom: some View {
        VStack(spacing: 5) {
            HStack(spacing: 14) {
                RoundButton(icon: "shake", label: "Surprise mix", size: 50) { model.surprise() }.accessibilityIdentifier("surprise")
                RoundButton(icon: "water", label: "Water the band", size: 60, fill: Theme.sprout, color: Theme.soil) { model.water() }
                    .disabled(model.isWatering || model.status != .playing)
                    .opacity(model.isWatering || model.status != .playing ? 0.55 : 1)
                    .accessibilityIdentifier("water")
                RoundButton(icon: "mixes", label: "Save this mix", size: 50) { panel = .save }
                    .disabled(isEmpty)
                    .opacity(isEmpty ? 0.55 : 1)
                    .accessibilityIdentifier("saveMix")
                RoundButton(icon: "trash", label: "Empty the bed", size: 50) { model.clear() }
                    .disabled(isEmpty)
                    .opacity(isEmpty ? 0.55 : 1)
                    .accessibilityIdentifier("clear")
            }
            SeedTray(model: model, flying: $flying, drop: drop, askForLocked: { app.open(.paywall) })
                .padding(.horizontal, 6)
                .padding(.top, 7)
                .padding(.bottom, 9)
                // One dark tray behind all packets, so the faded ones do not drown in the grass.
                .background(Theme.soil.opacity(0.6), in: RoundedRectangle(cornerRadius: 18, style: .continuous))
                .padding(.bottom, -9)
        }
        .disabled(model.phase != .ready)
        .opacity(model.phase == .ready ? 1 : 0.5)
    }
}

/// One line of help in a soft bubble.
struct HintBubble: View {
    let text: LocalizedStringKey

    var body: some View {
        Text(text)
            .font(Theme.display(16, .medium, relativeTo: .callout))
            .foregroundStyle(Theme.soil)
            .multilineTextAlignment(.center)
            .padding(.horizontal, 18)
            .padding(.vertical, 11)
            .background(Theme.cream, in: Capsule())
            // One shadow for the whole shape, not one more for every word on it.
            .compositingGroup()
            .shadow(color: Theme.soil.opacity(0.3), radius: 8, y: 4)
            .padding(.horizontal, 30)
            .transition(.scale(scale: 0.9).combined(with: .opacity))
            .accessibilityIdentifier("hint")
    }
}

struct ChipButtonStyle: ButtonStyle {
    func makeBody(configuration: Configuration) -> some View {
        configuration.label
            .font(Theme.display(16, .semibold, relativeTo: .callout))
            .foregroundStyle(Theme.soil)
            .padding(.horizontal, 20)
            .frame(minHeight: 46)
            .background(Theme.cream, in: Capsule())
            // One shadow for the whole shape, not one more for every word on it.
            .compositingGroup()
            .shadow(color: Theme.soil.opacity(0.3), radius: 8, y: 4)
            .scaleEffect(configuration.isPressed ? 0.95 : 1)
            .contentShape(Capsule())
    }
}

struct StageMessage: View {
    let title: LocalizedStringKey
    let text: LocalizedStringKey
    let button: LocalizedStringKey
    let action: () -> Void

    var body: some View {
        VStack(spacing: 8) {
            Text(title).font(Theme.display(20, .bold, relativeTo: .title3)).foregroundStyle(Theme.ink)
            Text(text).font(.callout).foregroundStyle(Theme.inkSoft)
            Button(button, action: action).buttonStyle(ClayButtonStyle()).padding(.top, 6).accessibilityIdentifier("stageMessageButton")
        }
        .multilineTextAlignment(.center)
        .padding(20)
        .frame(maxWidth: 310)
        .card()
        .transition(.scale(scale: 0.9).combined(with: .opacity))
    }
}

/// "New page in your diary" after a find.
struct FoundCard: View {
    let id: Combo.ID
    let close: () -> Void

    var body: some View {
        Button(action: close) {
            HStack(spacing: 14) {
                Image("diary_\(id)").resizable().scaledToFit().frame(width: 58, height: 74)
                VStack(alignment: .leading, spacing: 2) {
                    Text("New page in your diary").font(.footnote.weight(.semibold)).foregroundStyle(Theme.link)
                    Text(verbatim: ComboText(id).name).font(Theme.display(21, .bold, relativeTo: .title3)).foregroundStyle(Theme.ink)
                }
                Spacer(minLength: 0)
            }
            .padding(12)
            .frame(maxWidth: 362)
            .card()
            .padding(.horizontal, 20)
        }
        .buttonStyle(PressStyle())
        .transition(.move(edge: .top).combined(with: .opacity))
        .accessibilityIdentifier("foundCard")
        .task {
            try? await Task.sleep(for: .seconds(6))
            if !Task.isCancelled { close() }
        }
    }
}
