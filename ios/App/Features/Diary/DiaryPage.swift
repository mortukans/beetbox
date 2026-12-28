import BeetboxCore
import SwiftUI

/// Nine pressed leaves. A page fills when its combination was found.
struct DiaryPage: View {
    private struct Selection: Identifiable {
        let combo: Combo
        var id: String { combo.id }
    }

    @Environment(AppServices.self) private var app
    @State private var selection: Selection?

    private let columns: [GridItem] = Array(repeating: GridItem(.flexible(), spacing: 12), count: 3)

    var body: some View {
        VStack(spacing: 0) {
            ScrollView {
                VStack(alignment: .leading, spacing: 14) {
                    PageTitle(title: "Garden diary").padding(.bottom, -6)
                    Text("\(found) of 9 pages found").font(.callout).foregroundStyle(Theme.inkSoft).accessibilityIdentifier("diaryCount")
                    ForEach(GardenID.allCases) { garden in section(garden) }
                }
                .padding(.horizontal, Theme.margin)
                .readableWidth()
                .padding(.top, 5)
                .padding(.bottom, 14)
            }
            AdBanner()
        }
        .sheet(item: $selection) { item in ComboSheet(combo: item.combo, foundAt: app.settings.foundCombos[item.id]) }
    }

    private var found: Int { Combo.all.filter { app.settings.foundCombos[$0.id] != nil }.count }

    private func section(_ garden: GardenID) -> some View {
        VStack(alignment: .leading, spacing: 10) {
            Text(verbatim: garden.title)
                .font(Theme.display(20, .semibold, relativeTo: .title3))
                .foregroundStyle(Theme.ink)
                .accessibilityAddTraits(.isHeader)
            LazyVGrid(columns: columns, spacing: 12) {
                ForEach(Combo.combos(in: garden)) { combo in
                    DiaryLeaf(combo: combo, isFound: app.settings.foundCombos[combo.id] != nil) { selection = Selection(combo: combo) }
                }
            }
        }
    }
}

private struct DiaryLeaf: View {
    let combo: Combo
    let isFound: Bool
    let action: () -> Void

    var body: some View {
        Button(action: action) {
            VStack(spacing: 6) {
                Image(isFound ? "diary_\(combo.id)" : "diary_unknown")
                    .resizable()
                    .scaledToFit()
                    .shadow(color: Theme.soil.opacity(0.22), radius: 3, y: 2)
                Text(verbatim: isFound ? ComboText(combo.id).name : "?")
                    .font(Theme.display(14, .medium, relativeTo: .footnote))
                    .foregroundStyle(isFound ? Theme.ink : Theme.inkSoft)
                    .lineLimit(2)
                    .multilineTextAlignment(.center)
                    .minimumScaleFactor(0.7)
                    .dynamicTypeSize(...DynamicTypeSize.accessibility2)
            }
            .contentShape(Rectangle())
        }
        .buttonStyle(PressStyle())
        .accessibilityLabel(isFound ? Text(verbatim: ComboText(combo.id).name) : Text("Page not found yet"))
        .accessibilityIdentifier("page_\(combo.id)")
    }
}

/// A riddle, or the solution once it was found.
struct ComboSheet: View {
    let combo: Combo
    let foundAt: Date?

    @Environment(AppServices.self) private var app
    @Environment(\.dismiss) private var dismiss

    var body: some View {
        let text = ComboText(combo.id)
        ScrollView {
            VStack(spacing: 14) {
                Image(foundAt == nil ? "diary_unknown" : "diary_\(combo.id)").resizable().scaledToFit().frame(height: 210).accessibilityHidden(true)
                Text(verbatim: foundAt == nil ? combo.garden.title : text.name)
                    .font(Theme.display(26, .bold, relativeTo: .title))
                    .foregroundStyle(Theme.ink)
                    .accessibilityAddTraits(.isHeader)
                Text(verbatim: foundAt == nil ? text.riddle : combo.recipe)
                    .font(.body)
                    .foregroundStyle(Theme.ink)
                    .fixedSize(horizontal: false, vertical: true)
                    .accessibilityIdentifier("comboText")
                if let foundAt {
                    Text("Found on \(foundAt.formatted(date: .long, time: .omitted))").font(.footnote).foregroundStyle(Theme.inkSoft)
                }
                if canOpen {
                    Button { open() } label: { Text(foundAt == nil ? "Go and look" : "Hear it again") }.buttonStyle(ClayButtonStyle()).padding(.top, 4)
                }
            }
            .multilineTextAlignment(.center)
            .padding(.horizontal, 28)
            .padding(.top, 30)
            .padding(.bottom, 16)
        }
        .scrollBounceBehavior(.basedOnSize)
        .presentationDetents([.height(440), .large])
        .presentationDragIndicator(.visible)
        .flatSheet()
    }

    private var canOpen: Bool { app.access.canEnter(combo.garden, now: Date()) }

    private func open() {
        dismiss()
        Task {
            try? await Task.sleep(for: .milliseconds(450))
            app.enter(combo.garden, with: foundAt == nil ? nil : combo.exampleMix)
        }
    }
}
