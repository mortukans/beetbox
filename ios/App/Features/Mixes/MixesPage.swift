import BeetboxCore
import SwiftUI

/// Saved bands. The only list in the app, and one of two places with a banner.
struct MixesPage: View {
    let goToGardens: () -> Void

    @Environment(AppServices.self) private var app
    @State private var renaming: MixItem?
    @State private var deleting: MixItem?
    @State private var sharing: MixItem?
    @State private var showsUnlock = false
    @State private var waiting: MixItem?
    @State private var newName = ""

    init(goToGardens: @escaping () -> Void) { self.goToGardens = goToGardens }

    var body: some View {
        VStack(spacing: 0) {
            ScrollView {
                VStack(spacing: 18) {
                    PageTitle(title: "My mixes")
                    if app.library.items.isEmpty {
                        MessageView(
                            picture: "empty_mixes", title: "No mixes yet", message: "Plant a band you like and save it with the basket button.",
                            button: "Go to the gardens", action: goToGardens
                        )
                        .padding(.top, 30)
                    } else {
                        ForEach(app.library.items) { item in row(item) }
                        if let spots = app.access.freeSpots(existing: app.library.items.count) {
                            Text("\(spots) free spots left").font(.footnote).foregroundStyle(Theme.inkSoft)
                        }
                    }
                }
                .padding(.horizontal, Theme.margin)
                .readableWidth()
                .padding(.top, 5)
                .padding(.bottom, 14)
            }
            // The list ends 24 points above an ad.
            if !app.library.items.isEmpty { AdBanner() }
        }
        .sheet(item: $sharing) { item in ShareMixSheet(item: item) }
        .sheet(isPresented: $showsUnlock) {
            UnlockSheet { if let waiting { app.enter(waiting.mix.garden, with: waiting.mix) } }
        }
        .alert("Rename this mix", isPresented: isShown($renaming), presenting: renaming) { item in
            TextField("Name", text: $newName)
            Button("Save") { app.library.rename(item.id, to: newName) }
            Button("Cancel", role: .cancel) {}
        }
        .confirmationDialog("Delete this mix?", isPresented: isShown($deleting), titleVisibility: .visible, presenting: deleting) { item in
            Button("Delete", role: .destructive) { app.library.delete(item.id) }
            Button("Cancel", role: .cancel) {}
        } message: { item in
            Text("“\(item.name)” cannot be brought back.")
        }
    }

    private func row(_ item: MixItem) -> some View {
        MixRow(
            item: item, isLocked: !app.access.canEnter(item.mix.garden, now: Date()), play: { play(item) },
            rename: {
                newName = item.name
                renaming = item
            },
            share: { sharing = item }, delete: { deleting = item }
        )
    }

    private func play(_ item: MixItem) {
        if app.enter(item.mix.garden, with: item.mix) { return }
        waiting = item
        showsUnlock = true
    }

    private func isShown(_ item: Binding<MixItem?>) -> Binding<Bool> {
        Binding(get: { item.wrappedValue != nil }, set: { if !$0 { item.wrappedValue = nil } })
    }
}

private struct MixRow: View {
    let item: MixItem
    let isLocked: Bool
    let play: () -> Void
    let rename: () -> Void
    let share: () -> Void
    let delete: () -> Void

    var body: some View {
        HStack(spacing: 14) {
            Button(action: play) {
                HStack(spacing: 14) {
                    Image("garden_card_\(item.mix.garden.rawValue)")
                        .resizable()
                        .scaledToFill()
                        .frame(width: 72, height: 72)
                        .overlay {
                            RoundIcon(icon: isLocked ? "lock" : "play", size: 36, fill: Theme.cream, color: Theme.soil)
                        }
                        .clipShape(RoundedRectangle(cornerRadius: 18, style: .continuous))
                    VStack(alignment: .leading, spacing: 4) {
                        Text(verbatim: item.name)
                            .font(Theme.display(18, .semibold, relativeTo: .headline))
                            .foregroundStyle(Theme.ink)
                            .lineLimit(1)
                            .minimumScaleFactor(0.7)
                        MixFaces(mix: item.mix)
                        Text(verbatim: item.createdAt.formatted(date: .abbreviated, time: .omitted)).font(.caption).foregroundStyle(Theme.inkSoft)
                    }
                    Spacer(minLength: 0)
                }
                .contentShape(Rectangle())
            }
            .buttonStyle(PressStyle())
            .accessibilityIdentifier("playMix")
            Menu {
                Button(action: rename) { Text("Rename") }
                Button(action: share) { Text("Make a song file") }
                Button(role: .destructive, action: delete) { Text("Delete") }
            } label: {
                Image(systemName: "ellipsis").font(.title.weight(.bold)).foregroundStyle(Theme.inkSoft).frame(width: 44, height: 44)
            }
            .accessibilityLabel(Text("More for \(item.name)"))
            .accessibilityIdentifier("mixMenu")
        }
        .padding(12)
        .card()
    }
}

/// A saved mix as a song.
struct ShareMixSheet: View {
    let item: MixItem

    var body: some View {
        ScrollView { content }
            .scrollBounceBehavior(.basedOnSize)
            .presentationDetents([.height(330), .large])
            .presentationDragIndicator(.visible)
            .flatSheet()
    }

    private var content: some View {
        VStack(spacing: 16) {
            Text(verbatim: item.name)
                .font(Theme.display(26, .bold, relativeTo: .title))
                .foregroundStyle(Theme.ink)
                .accessibilityAddTraits(.isHeader)
            MixFaces(mix: item.mix, size: 40)
            Text("The vegetables come in one by one, get watered and say goodbye. About a minute of music.")
                .font(.callout)
                .foregroundStyle(Theme.inkSoft)
                .fixedSize(horizontal: false, vertical: true)
            SongButton(name: item.name, performance: nil, mix: item.mix)
        }
        .multilineTextAlignment(.center)
        .padding(.horizontal, Theme.margin)
        .readableWidth()
        .padding(.top, 30)
        .padding(.bottom, 12)
    }
}
