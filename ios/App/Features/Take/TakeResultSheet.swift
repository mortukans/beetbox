import AVKit
import BeetboxCore
import SwiftUI

/// The finished recording: look at it, share the film, make a song file, keep the mix.
struct TakeResultSheet: View {
    let result: TakeResult
    let stage: StageModel

    @Environment(\.dismiss) private var dismiss
    @State private var player: AVPlayer?

    init(result: TakeResult, stage: StageModel) {
        self.result = result
        self.stage = stage
    }

    var body: some View {
        ScrollView {
            VStack(spacing: 16) {
                HStack {
                    Text(result.film == nil ? "Your song" : "Your film")
                        .font(Theme.display(26, .bold, relativeTo: .title))
                        .foregroundStyle(Theme.ink)
                        .accessibilityAddTraits(.isHeader)
                    Spacer()
                    RoundButton(icon: "close", label: "Close") { dismiss() }.accessibilityIdentifier("closeResult")
                }
                preview
                if let film = result.film {
                    ShareButton(file: film, title: "Share the film", kind: .beet).accessibilityIdentifier("shareFilm")
                }
                SongButton(name: result.garden.title, performance: result.performance, mix: stage.stage.mix, audio: stage.audio)
            }
            .padding(Theme.margin)
        }
        .flatSheet()
        .onAppear {
            stage.setActive(false)
            guard player == nil, let film = result.film else { return }
            player = AVPlayer(url: film)
        }
        .onDisappear { player?.pause() }
    }

    @ViewBuilder
    private var preview: some View {
        if let player {
            VideoPlayer(player: player)
                .aspectRatio(402.0 / 874.0, contentMode: .fit)
                .frame(maxHeight: 420)
                .clipShape(RoundedRectangle(cornerRadius: Theme.cardRadius, style: .continuous))
        } else {
            VStack(spacing: 10) {
                Image("garden_card_\(result.garden.rawValue)").resizable().scaledToFill().frame(height: 180).clipped()
                    .clipShape(RoundedRectangle(cornerRadius: Theme.cardRadius, style: .continuous))
                    .accessibilityHidden(true)
                Text(verbatim: Duration.seconds(result.seconds.rounded()).formatted(.time(pattern: .minuteSecond)))
                    .font(Theme.display(18, .medium, relativeTo: .headline))
                    .foregroundStyle(Theme.inkSoft)
            }
        }
    }
}

/// Sends a file out of the app. Children need a grown-up for that, like for links.
struct ShareButton: View {
    let file: URL
    let title: LocalizedStringKey
    let kind: ClayButtonStyle.Kind

    @Environment(AppServices.self) private var app

    init(file: URL, title: LocalizedStringKey, kind: ClayButtonStyle.Kind) {
        self.file = file
        self.title = title
        self.kind = kind
    }

    var body: some View {
        Group {
            if app.settings.ageBracket == .sixteenOrOlder {
                ShareLink(item: file) { ButtonLabel(title: title, icon: "share") }
            } else {
                Button { app.afterCheck { showShareSheet() } } label: { ButtonLabel(title: title, icon: "share") }
            }
        }
        .buttonStyle(ClayButtonStyle(kind: kind))
    }

    private func showShareSheet() {
        let sheet = UIActivityViewController(activityItems: [file], applicationActivities: nil)
        Ads.topController()?.present(sheet, animated: true)
    }
}
