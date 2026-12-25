import BeetboxCore
import SwiftUI

/// Length and kind of a recording, then go.
struct RecordSheet: View {
    let model: StageModel

    @Environment(\.dismiss) private var dismiss

    var body: some View {
        @Bindable var settings = model.settings
        ScrollView {
            choices(length: $settings.takeLength)
        }
        .scrollBounceBehavior(.basedOnSize)
        .presentationDetents([.height(411), .large])
        .presentationDragIndicator(.visible)
        .flatSheet()
    }

    private func choices(length selected: Binding<TakeLength>) -> some View {
        VStack(spacing: 18) {
            Text("Record the band")
                .font(Theme.display(26, .bold, relativeTo: .title))
                .foregroundStyle(Theme.ink)
                .accessibilityAddTraits(.isHeader)
            Text("It starts on the next bar. Keep playing, everything you do is part of it.")
                .font(.callout)
                .foregroundStyle(Theme.inkSoft)
                .fixedSize(horizontal: false, vertical: true)
            HStack(spacing: 10) {
                ForEach(TakeLength.allCases) { length in
                    LengthButton(length: length, isOn: selected.wrappedValue == length) { selected.wrappedValue = length }
                }
            }
            Button { begin(withFilm: true) } label: { ButtonLabel(title: "Record a film", icon: "video") }
                .buttonStyle(ClayButtonStyle())
                .accessibilityIdentifier("recordFilm")
            Button { begin(withFilm: false) } label: { ButtonLabel(title: "Only the sound", icon: "audio") }
                .buttonStyle(ClayButtonStyle(kind: .plain))
                .accessibilityIdentifier("recordSound")
        }
        .multilineTextAlignment(.center)
        .padding(.horizontal, Theme.margin)
        .padding(.top, 30)
        .padding(.bottom, 12)
    }

    private func begin(withFilm: Bool) {
        dismiss()
        Task {
            // The sheet should not be in the film.
            try? await Task.sleep(for: .milliseconds(450))
            await model.startTake(withFilm: withFilm)
        }
    }
}

private struct LengthButton: View {
    let length: TakeLength
    let isOn: Bool
    let action: () -> Void

    var body: some View {
        Button(action: action) {
            Text("\(length.rawValue) s")
                .font(Theme.display(20, .semibold, relativeTo: .title3))
                .foregroundStyle(isOn ? Theme.onBeet : Theme.ink)
                .frame(maxWidth: .infinity, minHeight: 54)
                .background(isOn ? Theme.beet : Theme.surface, in: RoundedRectangle(cornerRadius: 18, style: .continuous))
        }
        .buttonStyle(PressStyle())
        .accessibilityLabel(Text("\(length.rawValue) seconds"))
        .accessibilityAddTraits(isOn ? .isSelected : [])
    }
}

/// What is left on screen while recording: a ring with the time, and the small mark in the free version.
struct TakeBar: View {
    let model: StageModel
    let showsMark: Bool

    var body: some View {
        HStack(alignment: .top) {
            if showsMark {
                Image("beetbox_mark").resizable().scaledToFit().frame(height: 34).opacity(0.92)
                    .accessibilityHidden(true)
            }
            Spacer(minLength: 0)
            Button { model.finishTake(early: true) } label: {
                TimelineView(.periodic(from: .now, by: 0.1)) { timeline in
                    ring(at: timeline.date)
                }
            }
            .buttonStyle(PressStyle())
            .disabled(model.take == .finishing || model.take == .preparing)
            .accessibilityLabel(Text("Stop recording"))
            .accessibilityIdentifier("stopTake")
        }
        .padding(.horizontal, 16)
    }

    private func ring(at date: Date) -> some View {
        let progress = model.takeProgress
        return ZStack {
            Circle().fill(Theme.soil.opacity(0.55))
            Circle().stroke(Theme.cream.opacity(0.35), lineWidth: 4).padding(4)
            Circle()
                .trim(from: 0, to: progress.part)
                .stroke(Theme.corn, style: StrokeStyle(lineWidth: 4, lineCap: .round))
                .rotationEffect(.degrees(-90))
                .padding(4)
            Text(verbatim: "\(progress.secondsLeft)")
                .font(Theme.display(17, .bold, relativeTo: .headline))
                .foregroundStyle(Theme.cream)
                .monospacedDigit()
        }
        .frame(width: 52, height: 52)
        .contentShape(Circle())
    }
}
