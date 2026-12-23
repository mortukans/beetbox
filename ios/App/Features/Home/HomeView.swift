import BeetboxCore
import SwiftUI

/// Home between two visits to the stage: gardens, mixes, diary, settings.
struct HomeView: View {
    enum Tab: String, CaseIterable, Identifiable {
        case gardens, mixes, diary, settings
        var id: String { rawValue }

        var icon: String { self == .gardens ? "garden" : rawValue }

        var title: LocalizedStringKey {
            switch self {
            case .gardens: return "Gardens"
            case .mixes: return "My mixes"
            case .diary: return "Diary"
            case .settings: return "Settings"
            }
        }
    }

    @Environment(AppServices.self) private var app
    @State private var tab: Tab
    @State private var didAsk = false

    init(tab: Tab = .gardens) { _tab = State(initialValue: tab) }

    var body: some View {
        VStack(spacing: 0) {
            Group {
                switch tab {
                case .gardens: GardensPage()
                case .mixes: MixesPage(goToGardens: { tab = .gardens })
                case .diary: DiaryPage()
                case .settings: SettingsPage()
                }
            }
            .frame(maxWidth: .infinity, maxHeight: .infinity)
            HomeBar(tab: $tab)
        }
        .background(Theme.canvas.ignoresSafeArea())
        .onAppear(perform: prepareAds)
    }

    /// The music is off here, so this is the place for the age question and, after it, for consent and the first ads.
    private func prepareAds() {
        guard !didAsk else { return }
        didAsk = true
        Task {
            try? await Task.sleep(for: .milliseconds(600))
            // Somebody may already be in a garden again. The next visit asks.
            guard app.stage == nil else { return }
            if app.settings.ageBracket == nil { app.open(.age) } else { await app.startAds() }
        }
    }
}

private struct HomeBar: View {
    @Binding var tab: HomeView.Tab

    var body: some View {
        HStack(spacing: 0) {
            ForEach(HomeView.Tab.allCases) { item in
                Button { tab = item } label: {
                    VStack(spacing: 3) {
                        Icon(item.icon, size: 26)
                        Text(item.title).font(.caption2.weight(.semibold)).lineLimit(1).minimumScaleFactor(0.8)
                    }
                    .foregroundStyle(tab == item ? Theme.link : Theme.inkSoft)
                    .frame(maxWidth: .infinity, minHeight: 54)
                    .contentShape(Rectangle())
                }
                .buttonStyle(PressStyle())
                .accessibilityAddTraits(tab == item ? .isSelected : [])
                .accessibilityIdentifier("tab_\(item.rawValue)")
            }
        }
        .padding(.top, 6)
        .background(Theme.surface.ignoresSafeArea(edges: .bottom))
        .dynamicTypeSize(...DynamicTypeSize.accessibility1)
    }
}
