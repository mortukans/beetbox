import StoreKit
import SwiftUI

/// Pro in one honest screen: close button from the first second, live prices, the renewal rule in plain words, nothing preselected in the dark.
struct PaywallView: View {
    enum Plan: Hashable { case yearly, monthly, lifetime }

    let close: () -> Void

    @Environment(\.horizontalSizeClass) private var sizeClass
    @Environment(\.openURL) private var openURL
    @Environment(Store.self) private var store
    @State private var plan: Plan = .yearly
    @State private var isBuying = false
    @State private var isRestoring = false
    @State private var notice: Notice?

    /// iPhone SE: a lower picture and tighter lines, so the buy button and the renewal rule are seen without scrolling.
    private let isShort: Bool = UIScreen.main.bounds.height < 700

    init(close: @escaping () -> Void) { self.close = close }

    var body: some View {
        // The close button is outside of the scroll view, so it always keeps clear of the status bar.
        ZStack(alignment: .topTrailing) {
            ScrollView {
                VStack(spacing: 0) {
                    Image("paywall_band")
                        .resizable()
                        .scaledToFill()
                        .frame(height: isShort ? 118 : sizeClass == .regular ? 420 : 244)  // iPad: a taller band, or the vegetables are cut off
                        .frame(maxWidth: .infinity)
                        .clipped()
                        .overlay(alignment: .bottom) {
                            LinearGradient(colors: [Theme.canvas.opacity(0), Theme.canvas], startPoint: .top, endPoint: .bottom).frame(height: 60)
                        }
                        .accessibilityHidden(true)
                    VStack(alignment: .leading, spacing: isShort ? 8 : 14) {
                        Text("The whole garden")
                            .font(Theme.display(32, .bold, relativeTo: .largeTitle))
                            .foregroundStyle(Theme.ink)
                            .accessibilityAddTraits(.isHeader)
                        benefits
                        plans
                        purchase
                    }
                    .padding(.horizontal, Theme.margin)
                    .readableWidth()
                    .padding(.bottom, 16)
                }
            }
            .ignoresSafeArea(edges: .top)
            RoundButton(icon: "close", label: "Close", action: close)
                .padding(.trailing, 16)
                .padding(.top, 6)
                .accessibilityIdentifier("closePaywall")
        }
        .background(Theme.canvas.ignoresSafeArea())
        // Always: prices and the right to a free trial may have changed since the start of the app.
        .task { await store.loadProducts() }
        .onChange(of: store.isPro) { _, isPro in
            if isPro { close() }
        }
        .noticeAlert($notice)
    }

    private var benefits: some View {
        VStack(alignment: .leading, spacing: isShort ? 4 : 10) {
            BenefitRow(icon: "garden", text: "Greenhouse and all of Night Soil")
            BenefitRow(icon: "mixes", text: "As many mixes as you like")
            BenefitRow(icon: "audio", text: "Every mix as a song file")
            BenefitRow(icon: "video", text: "Films without the Beetbox mark")
            BenefitRow(icon: "ad", text: "No ads")
        }
    }

    // MARK: Plans

    @ViewBuilder
    private var plans: some View {
        if store.products.isEmpty {
            VStack(spacing: 10) {
                if store.isLoading {
                    ProgressView()
                } else {
                    Text("The prices did not load. Check your connection.").font(.callout).foregroundStyle(Theme.inkSoft)
                    Button("Try again") { Task { await store.loadProducts() } }.buttonStyle(QuietButtonStyle())
                }
            }
            .frame(maxWidth: .infinity, minHeight: 140)
            .card()
        } else {
            VStack(spacing: isShort ? 9 : 12) {
                if let product = store.yearly {
                    PlanRow(title: "Yearly", price: "\(product.displayPrice) per year", note: yearlyNote, isOn: plan == .yearly) { plan = .yearly }
                }
                if let product = store.monthly {
                    PlanRow(title: "Monthly", price: "\(product.displayPrice) per month", note: nil, isOn: plan == .monthly) { plan = .monthly }
                }
                if let product = store.lifetime {
                    PlanRow(title: "Lifetime", price: "\(product.displayPrice) once", note: nil, isOn: plan == .lifetime) { plan = .lifetime }
                }
            }
        }
    }

    private var yearlyNote: LocalizedStringKey? {
        if let days = store.trialDays { return "\(days) days free first" }
        if let monthly = store.yearlyPerMonthText { return "That is \(monthly) a month" }
        return nil
    }

    private var selected: Product? {
        switch plan {
        case .yearly: return store.yearly
        case .monthly: return store.monthly
        case .lifetime: return store.lifetime
        }
    }

    private var buttonTitle: LocalizedStringKey {
        guard let product = selected else { return "Continue" }
        switch plan {
        case .yearly:
            if let days = store.trialDays { return "Start \(days) days free" }
            return "Subscribe for \(product.displayPrice) per year"
        case .monthly: return "Subscribe for \(product.displayPrice) per month"
        case .lifetime: return "Buy once for \(product.displayPrice)"
        }
    }

    private var smallPrint: LocalizedStringKey {
        guard let product = selected else { return "Prices come from the App Store." }
        switch plan {
        case .yearly:
            if let days = store.trialDays {
                return "Free for \(days) days, then \(product.displayPrice) per year. Renews until cancelled. Cancel any time in your Apple account."
            }
            return "\(product.displayPrice) per year. Renews until cancelled. Cancel any time in your Apple account."
        case .monthly: return "\(product.displayPrice) per month. Renews until cancelled. Cancel any time in your Apple account."
        case .lifetime: return "One payment of \(product.displayPrice). No subscription, nothing renews."
        }
    }

    private var purchase: some View {
        VStack(spacing: 4) {
            Button { buy() } label: {
                if isBuying { ProgressView().tint(Theme.onBeet) } else { Text(buttonTitle) }
            }
            .buttonStyle(ClayButtonStyle())
            .disabled(isBuying || selected == nil)
            .accessibilityIdentifier("buy")
            Text(smallPrint)
                .font(.footnote)
                .foregroundStyle(Theme.ink)
                .multilineTextAlignment(.center)
                .fixedSize(horizontal: false, vertical: true)
            HStack(spacing: 10) {
                Button { restore() } label: { if isRestoring { ProgressView() } else { Text("Restore") } }
                    .disabled(isRestoring)
                Button("Terms") { openURL(AppConfig.termsURL) }
                Button("Privacy") { openURL(AppConfig.privacyURL) }
            }
            .buttonStyle(QuietButtonStyle())
            .lineLimit(1)
            .minimumScaleFactor(0.7)
        }
        .frame(maxWidth: .infinity)
    }

    // MARK: Actions

    private func buy() {
        guard let product = selected else { return }
        isBuying = true
        Task {
            let outcome: Store.PurchaseOutcome = await store.purchase(product)
            isBuying = false
            switch outcome {
            case .success, .cancelled: break
            case .pending:
                notice = Notice(title: "Waiting for approval", message: String(localized: "Pro unlocks as soon as the purchase is approved."))
            case .failed(let reason): notice = Notice(title: "The purchase did not go through", message: reason)
            }
        }
    }

    private func restore() {
        isRestoring = true
        Task {
            defer { isRestoring = false }
            guard await !store.restore() else { return }
            notice = .nothingToRestore
        }
    }
}

private struct BenefitRow: View {
    let icon: String
    let text: LocalizedStringKey

    var body: some View {
        HStack(spacing: 14) {
            Icon(icon, size: 24).foregroundStyle(Theme.leaf)
            Text(text).font(.callout.weight(.medium)).foregroundStyle(Theme.ink)
        }
        .accessibilityElement(children: .combine)
    }
}

private struct PlanRow: View {
    let title: LocalizedStringKey
    let price: LocalizedStringKey
    let note: LocalizedStringKey?
    let isOn: Bool
    let action: () -> Void

    var body: some View {
        Button(action: action) {
            HStack(spacing: 12) {
                Circle()
                    .strokeBorder(isOn ? Theme.beet : Theme.line, lineWidth: isOn ? 7 : 2)
                    .frame(width: 24, height: 24)
                VStack(alignment: .leading, spacing: 2) {
                    Text(title).font(Theme.display(17, .semibold, relativeTo: .headline)).foregroundStyle(Theme.ink)
                    if let note { Text(note).font(.footnote).foregroundStyle(Theme.inkSoft) }
                }
                Spacer(minLength: 8)
                Text(price)
                    .font(.callout.weight(.semibold))
                    .foregroundStyle(Theme.ink)
                    .multilineTextAlignment(.trailing)
            }
            .padding(.horizontal, 16)
            .padding(.vertical, 10)
            .frame(minHeight: 60)
            .card(radius: 20)
            .overlay {
                RoundedRectangle(cornerRadius: 20, style: .continuous).strokeBorder(isOn ? Theme.beet : .clear, lineWidth: 2.5)
            }
            .contentShape(Rectangle())
        }
        .buttonStyle(.plain)
        .accessibilityAddTraits(isOn ? .isSelected : [])
    }
}
