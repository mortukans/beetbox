import BeetboxCore
import SwiftUI

/// A multiplication with a number field. Three wrong answers close it.
struct GrownUpCheckView: View {
    let passed: () -> Void
    let cancelled: () -> Void

    @State private var check = GrownUpCheck(seed: UInt64.random(in: 0 ... UInt64.max))
    @State private var text = ""
    @State private var mistakes = 0
    @FocusState private var isTyping: Bool

    init(passed: @escaping () -> Void, cancelled: @escaping () -> Void) {
        self.passed = passed
        self.cancelled = cancelled
    }

    var body: some View {
        VStack(spacing: 16) {
            HStack {
                Spacer()
                RoundButton(icon: "close", label: "Close", action: cancelled).accessibilityIdentifier("closeCheck")
            }
            Color.clear.frame(height: 7)
            Icon("grownup", size: 56).foregroundStyle(Theme.beet)
            Text("Ask a grown-up")
                .font(Theme.display(28, .bold, relativeTo: .largeTitle))
                .foregroundStyle(Theme.ink)
                .fixedSize(horizontal: false, vertical: true)
                .accessibilityAddTraits(.isHeader)
            Text("This part is for grown-ups. Solve the sum to go on.").font(.callout).foregroundStyle(Theme.inkSoft)
                .fixedSize(horizontal: false, vertical: true)
            sum.padding(.bottom, 10)
            Button { verify() } label: { Text("Continue") }
                .buttonStyle(ClayButtonStyle())
                .disabled(text.isEmpty)
                .accessibilityIdentifier("checkContinue")
            Text("Not quite. Here is another one.").font(.footnote).foregroundStyle(Theme.beet).opacity(mistakes > 0 ? 1 : 0)
                .accessibilityHidden(mistakes == 0)
            Spacer(minLength: 0)
        }
        .multilineTextAlignment(.center)
        .padding(.horizontal, Theme.margin)
        .readableWidth()
        .padding(.top, 5)
        .padding(.bottom, 12)
        .fillsOrScrolls()
        .onAppear { isTyping = true }
    }

    private var sum: some View {
        HStack(spacing: 12) {
            Text(verbatim: "\(check.left) × \(check.right) =")
                .font(Theme.display(34, .bold, relativeTo: .largeTitle))
                .foregroundStyle(Theme.ink)
                .accessibilityIdentifier("sum")
            TextField("Answer", text: $text, prompt: Text(verbatim: "?"))
                .font(Theme.display(34, .bold, relativeTo: .largeTitle))
                .foregroundStyle(Theme.ink)
                .keyboardType(.numberPad)
                .multilineTextAlignment(.center)
                .focused($isTyping)
                .frame(width: 120, height: 64)
                .background(Theme.sunken, in: RoundedRectangle(cornerRadius: 18, style: .continuous))
                .accessibilityIdentifier("sumAnswer")
        }
        .minimumScaleFactor(0.6)
    }

    private func verify() {
        if check.accepts(text) {
            passed()
            return
        }
        mistakes += 1
        text = ""
        check = GrownUpCheck(seed: UInt64.random(in: 0 ... UInt64.max))
        if mistakes >= 3 { cancelled() }
    }
}
