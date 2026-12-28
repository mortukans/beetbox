import BeetboxCore
import SwiftUI

/// Asked once, neutral on purpose: no hint which answer changes what, no preselected year that would pass by itself.
struct AgeQuestionView: View {
    let answered: (AgeBracket) -> Void

    @State private var year: Int = 0

    private let years: [Int] = AgeBracket.years(now: Date(), calendar: Calendar(identifier: .gregorian))

    var body: some View {
        VStack(spacing: 16) {
            Spacer(minLength: 12).frame(maxHeight: 133)
            Text("When were you born?")
                .font(Theme.display(30, .bold, relativeTo: .largeTitle))
                .foregroundStyle(Theme.ink)
                .fixedSize(horizontal: false, vertical: true)
                .accessibilityAddTraits(.isHeader)
            Text("Turn the wheel to your year. Beetbox remembers only an age group, not the year.")
                .font(.callout)
                .foregroundStyle(Theme.inkSoft)
                .fixedSize(horizontal: false, vertical: true)
            wheel
            Spacer(minLength: 12)
            Button { answer() } label: { Text("Continue") }
                .buttonStyle(ClayButtonStyle())
                .disabled(year == 0)
                .accessibilityIdentifier("ageContinue")
        }
        .multilineTextAlignment(.center)
        .padding(.horizontal, Theme.margin)
        .readableWidth()
        .padding(.bottom, 16)
        .fillsOrScrolls()
    }

    private var wheel: some View {
        Picker("Year of birth", selection: $year) {
            // Nothing is chosen at the start, so nobody can just tap through.
            Text(verbatim: "– – – –").font(Theme.display(24, .semibold)).tag(0)
            ForEach(years, id: \.self) { year in
                Text(verbatim: String(year)).font(Theme.display(24, .semibold)).tag(year)
            }
        }
        .pickerStyle(.wheel)
        .frame(height: 210)
        // The rows of the system wheel do not grow, larger years would lie on top of each other.
        .dynamicTypeSize(...DynamicTypeSize.xxLarge)
        // The band of the design. The system lays its own light grey one on top.
        .background { RoundedRectangle(cornerRadius: 10, style: .continuous).fill(Theme.sunken.opacity(0.7)).frame(height: 34).padding(.horizontal, 9) }
        .card()
        .accessibilityIdentifier("yearWheel")
    }

    private func answer() {
        guard year > 0 else { return }
        answered(AgeBracket(birthYear: year, now: Date(), calendar: Calendar(identifier: .gregorian)))
    }
}
