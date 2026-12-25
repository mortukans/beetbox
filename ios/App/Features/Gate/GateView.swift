import BeetboxCore
import SwiftUI

/// Everything that needs an age or a grown-up goes through this one cover: age question, then the check for children, then
/// what was asked for. The steps change inside the cover, because closing one cover and opening the next can fail silently.
struct GateView: View {
    enum Step: Equatable { case age, grownUp, paywall, working }

    let gate: Gate
    let close: () -> Void
    /// True while a dark picture lies behind the status bar.
    let picture: (Bool) -> Void

    @Environment(AppServices.self) private var app
    @Environment(\.openURL) private var openURL
    @State private var step: Step = .working
    @State private var didStart = false
    @State private var notice: Notice?

    init(gate: Gate, close: @escaping () -> Void, picture: @escaping (Bool) -> Void) {
        self.gate = gate
        self.close = close
        self.picture = picture
    }

    var body: some View {
        ZStack {
            Theme.canvas.ignoresSafeArea()
            switch step {
            case .age:
                AgeQuestionView { bracket in
                    app.settings.ageBracket = bracket
                    proceed(after: .age)
                }
            case .grownUp:
                GrownUpCheckView(passed: { proceed(after: .grownUp) }, cancelled: close)
            case .paywall: PaywallView(close: close)
            case .working:
                ProgressView().controlSize(.large)
                // Apple may take very long to answer. Nobody has to wait for it here.
                VStack {
                    HStack {
                        Spacer()
                        RoundButton(icon: "close", label: "Close", action: close).accessibilityIdentifier("closeRestore")
                    }
                    Spacer()
                }
                .padding(.horizontal, 20)
                .padding(.top, 5)
            }
        }
        .animation(.easeInOut(duration: 0.25), value: step)
        .onChange(of: step) { _, step in picture(step == .paywall) }
        .onAppear {
            guard !didStart else { return }
            didStart = true
            begin()
        }
        .noticeAlert($notice, onClose: close)
    }

    private func begin() {
        if gate.purpose == .changeAge {
            // A child cannot simply become older. The way back to the question leads past a grown-up.
            step = app.isChild ? .grownUp : .age
        } else if app.settings.ageBracket == nil {
            step = .age
        } else {
            proceed(after: .age)
        }
    }

    private func proceed(after finished: Step) {
        switch (gate.purpose, finished) {
        case (.age, _): close()
        case (.changeAge, .grownUp): step = .age
        case (.changeAge, _): close()
        case (_, .age) where app.isChild: step = .grownUp
        default: fulfil()
        }
    }

    private func fulfil() {
        switch gate.purpose {
        case .paywall: step = .paywall
        case .grownUp:
            app.gatePassed()
            close()
        case .link(let url):
            openURL(url)
            close()
        case .restore:
            step = .working
            Task {
                let found: Bool = await app.store.restore()
                let result: Notice = found ? .restored : .nothingToRestore
                notice = result
            }
        case .age, .changeAge: close()
        }
    }
}

/// A short message with one button.
struct Notice: Identifiable {
    let id = UUID()
    let title: LocalizedStringKey
    let message: String

    static var restored: Notice {
        Notice(title: "Beetbox Pro is active again", message: String(localized: "All gardens are open and the ads are gone."))
    }

    static var nothingToRestore: Notice {
        Notice(title: "Nothing to restore", message: String(localized: "There is no Beetbox Pro purchase on this Apple account."))
    }
}

extension View {
    func noticeAlert(_ notice: Binding<Notice?>, onClose: @escaping () -> Void = {}) -> some View {
        alert(item: notice) { item in
            Alert(title: Text(item.title), message: Text(verbatim: item.message), dismissButton: .default(Text("OK"), action: onClose))
        }
    }
}
