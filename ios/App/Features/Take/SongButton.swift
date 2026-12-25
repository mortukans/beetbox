import BeetboxCore
import SwiftUI

/// Makes a sound file and shares it. Part of Pro; one song can be earned with an ad.
/// The file is only made when somebody asks for it, and the credit is only spent when it is there.
struct SongButton: View {
    enum Work: Equatable {
        case idle
        case rendering(Double)
        case ready(URL)
    }

    let name: String
    /// The recorded piece, or nil to arrange the mix.
    let performance: Performance?
    let mix: Mix
    /// Sounds that are already in memory, for a recording of the open garden.
    let audio: GardenAudio?

    @Environment(AppServices.self) private var app
    @Environment(Store.self) private var store
    @State private var work: Work = .idle
    @State private var asksForAd = false
    @State private var isEarning = false
    @State private var notice: Notice?
    @State private var task: Task<Void, Never>?

    init(name: String, performance: Performance?, mix: Mix, audio: GardenAudio? = nil) {
        self.name = name
        self.performance = performance
        self.mix = mix
        self.audio = audio
    }

    private var isAllowed: Bool { store.isPro || app.settings.songCredits > 0 }

    var body: some View {
        content
            .confirmationDialog("Song files are part of Pro", isPresented: $asksForAd, titleVisibility: .visible) {
                Button("Watch an ad for one song") { earn() }
                Button("See Pro") { app.open(.paywall) }
                Button("Cancel", role: .cancel) {}
            }
            .noticeAlert($notice)
            .interactiveDismissDisabled(isEarning)
            .onDisappear { task?.cancel() }
    }

    @ViewBuilder
    private var content: some View {
        switch work {
        case .idle:
            Button { if isAllowed { render() } else { asksForAd = true } } label: {
                if isEarning { ProgressView() } else { ButtonLabel(title: "Make a song file", icon: isAllowed ? "audio" : "lock") }
            }
            .buttonStyle(ClayButtonStyle(kind: .plain))
            .disabled(isEarning)
            .accessibilityIdentifier("makeSong")
        case .rendering(let part):
            HStack(spacing: 14) {
                ProgressView(value: part).tint(Theme.beet)
                Text(verbatim: part.formatted(.percent.precision(.fractionLength(0)))).font(.callout.monospacedDigit()).foregroundStyle(Theme.inkSoft)
            }
            .padding(.horizontal, 18)
            .frame(minHeight: 56)
            .card(radius: 22)
            .accessibilityElement(children: .combine)
        case .ready(let url):
            ShareButton(file: url, title: "Share the song", kind: .leaf).accessibilityIdentifier("shareSong")
        }
    }

    private func earn() {
        isEarning = true
        Task {
            let outcome: RewardOutcome = await app.earn(.song)
            isEarning = false
            switch outcome {
            case .earned: render()
            case .closedEarly: break
            case .noAd: notice = .noAd
            }
        }
    }

    private func render() {
        guard task == nil else { return }
        work = .rendering(0)
        task = Task {
            defer { task = nil }
            do {
                let sounds: GardenAudio
                if let audio { sounds = audio } else { sounds = try await GardenAudio.load(mix.garden) }
                let piece: Performance = performance ?? SongArranger.song(for: mix, secondsPerBeat: sounds.transport.secondsPerBeat)
                let url: URL = try await SongExporter.export(piece, audio: sounds, name: name) { part in
                    Task { @MainActor in
                        if case .rendering = work { work = .rendering(part) }
                    }
                }
                if !store.isPro { app.settings.songCredits = max(0, app.settings.songCredits - 1) }
                work = .ready(url)
            } catch {
                work = .idle
                if !(error is CancellationError) {
                    notice = Notice(title: "The song could not be made", message: String(localized: "Free some space on your iPhone and try again."))
                }
            }
        }
    }
}

extension Notice {
    static var noAd: Notice {
        Notice(title: "No ad available right now", message: String(localized: "Check your connection and try again in a minute."))
    }
}
