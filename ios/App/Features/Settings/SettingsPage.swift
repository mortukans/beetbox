import BeetboxCore
import StoreKit
import SwiftUI

struct SettingsPage: View {
    @Environment(AppServices.self) private var app
    @Environment(Store.self) private var store
    @Environment(Ads.self) private var ads
    @Environment(\.openURL) private var openURL
    @State private var managesSubscription = false

    var body: some View {
        ScrollView {
            VStack(alignment: .leading, spacing: 18) {
                PageTitle(title: "Settings")
                if store.isPro { proActive } else if app.mayAdvertisePro { proOffer }
                sound
                feeling
                about
                Text("Beetbox \(version)").font(.footnote).foregroundStyle(Theme.inkSoft).padding(.horizontal, 4).padding(.bottom, 20)
            }
            .padding(.horizontal, Theme.margin)
            .readableWidth()
            .padding(.top, 5)
            .padding(.bottom, 14)
        }
        .manageSubscriptionsSheet(isPresented: $managesSubscription)
        .onChange(of: app.settings.haptics) { _, isOn in app.haptics.isOn = isOn }
    }

    // MARK: Pro

    private var proOffer: some View {
        Button { app.open(.paywall) } label: {
            ProCard(title: "Beetbox Pro", text: "All gardens, all mixes, no ads", showsArrow: true)
        }
        .buttonStyle(PressStyle())
        .accessibilityIdentifier("proCard")
    }

    private var proActive: some View {
        let isLifetime: Bool = store.activeProductID == AppConfig.ProductID.lifetime
        return Button { if !isLifetime { app.afterCheck { managesSubscription = true } } } label: {
            ProCard(title: "Beetbox Pro is active", text: "Thank you for watering a small app", showsArrow: !isLifetime)
        }
        .buttonStyle(PressStyle())
        .disabled(isLifetime)
        .accessibilityIdentifier("proCard")
    }

    // MARK: Groups

    private var sound: some View {
        @Bindable var settings = app.settings
        return SettingsGroup(title: "Sound") {
            SettingsSwitch(icon: "mute", title: "Follow the silent switch", isOn: $settings.followsSilentSwitch)
            SettingsSwitch(icon: "audio", title: "Play along with other apps", isOn: $settings.mixesWithOthers)
            SettingsSwitch(icon: "volume", title: "Garden sounds", isOn: $settings.gardenSounds, isLast: true)
        }
    }

    private var feeling: some View {
        @Bindable var settings = app.settings
        return SettingsGroup(title: "Feel") {
            SettingsSwitch(icon: "shake", title: "Vibration", isOn: $settings.haptics)
            SettingsSwitch(icon: "garden", title: "Move the garden when tilted", isOn: $settings.tilt)
            SettingsSwitch(icon: "bell", title: "Reminders", isOn: reminders, isLast: true)
                .accessibilityIdentifier("remindersSwitch")
        }
    }

    /// Turning it on asks iOS (or opens the iPhone settings after an earlier no). Turning it off takes back what is waiting.
    private var reminders: Binding<Bool> {
        Binding(
            get: { app.settings.reminders },
            set: { isOn in
                app.settings.reminders = isOn
                if isOn { Task { _ = await app.reminders.switchedOn() } } else { app.reminders.switchedOff() }
            }
        )
    }

    private var about: some View {
        SettingsGroup(title: "About") {
            if ads.privacyOptionsRequired {
                line(icon: "privacy", title: "Ad choices") { app.afterCheck { Task { await ads.presentPrivacyOptions() } } }
            }
            if app.settings.ageBracket != nil { line(icon: "grownup", title: "Change the age answer") { app.open(.changeAge) } }
            line(icon: "privacy", title: "Privacy policy") { app.openLink(AppConfig.privacyURL, with: openURL) }
            line(icon: "terms", title: "Terms") { app.openLink(AppConfig.termsURL, with: openURL) }
            line(icon: "restore", title: "Restore purchases") { app.open(.restore) }
            if let mail = Self.mailURL { line(icon: "mail", title: "Help and contact") { app.openLink(mail, with: openURL) } }
            if let review = Self.reviewURL { line(icon: "star", title: "Rate Beetbox", isLast: true) { app.openLink(review, with: openURL) } }
        }
    }

    private func line(icon: String, title: LocalizedStringKey, isLast: Bool = false, action: @escaping () -> Void) -> some View {
        Button(action: action) { SettingsLine(icon: icon, title: title, isLast: isLast) }.buttonStyle(.plain)
    }

    // MARK: Values

    private var version: String { Bundle.main.infoDictionary?["CFBundleShortVersionString"] as? String ?? "1.0" }

    /// Nil until the real App Store id is set in AppConfig.
    private static let reviewURL: URL? = AppConfig.appStoreID.contains { $0 != "0" }
        ? URL(string: "https://apps.apple.com/app/id\(AppConfig.appStoreID)?action=write-review") : nil

    private static let mailURL: URL? = {
        var address = URLComponents()
        address.scheme = "mailto"
        address.path = AppConfig.supportEmail
        address.queryItems = [URLQueryItem(name: "subject", value: "Beetbox")]
        return address.url
    }()
}

private struct ProCard: View {
    let title: LocalizedStringKey
    let text: LocalizedStringKey
    let showsArrow: Bool

    var body: some View {
        HStack(spacing: 14) {
            Image("seed_beet").resizable().scaledToFit().frame(width: 48, height: 48).accessibilityHidden(true)
            VStack(alignment: .leading, spacing: 1) {
                Text(title).font(Theme.display(20, .bold, relativeTo: .title3))
                Text(text).font(.footnote.weight(.medium))
            }
            Spacer(minLength: 0)
            if showsArrow { Icon("chevron", size: 18) }
        }
        .foregroundStyle(Theme.soil)
        .multilineTextAlignment(.leading)
        .dynamicTypeSize(...DynamicTypeSize.accessibility1)
        .padding(.horizontal, 16)
        .frame(minHeight: 84)
        .background(Theme.corn, in: RoundedRectangle(cornerRadius: Theme.cardRadius, style: .continuous))
        .contentShape(Rectangle())
    }
}

/// Title and a card with lines in it.
struct SettingsGroup<Content: View>: View {
    let title: LocalizedStringKey
    @ViewBuilder let content: () -> Content

    var body: some View {
        VStack(alignment: .leading, spacing: 8) {
            Text(title)
                .font(Theme.display(16, .semibold, relativeTo: .subheadline))
                .foregroundStyle(Theme.inkSoft)
                .padding(.leading, 4)
                .accessibilityAddTraits(.isHeader)
            VStack(spacing: 0) { content() }.card()
        }
    }
}

struct SettingsLine: View {
    let icon: String
    let title: LocalizedStringKey
    var isLast = false

    var body: some View {
        HStack(spacing: 12) {
            Icon(icon, size: 24).foregroundStyle(Theme.link)
            Text(title).font(.callout.weight(.medium)).foregroundStyle(Theme.ink).multilineTextAlignment(.leading)
            Spacer(minLength: 8)
            Icon("chevron", size: 16).foregroundStyle(Theme.link)
        }
        .padding(.horizontal, 16)
        .frame(minHeight: 52)
        .overlay(alignment: .bottom) { if !isLast { Theme.line.frame(height: 1).padding(.leading, 52) } }
        .contentShape(Rectangle())
    }
}

struct SettingsSwitch: View {
    let icon: String
    let title: LocalizedStringKey
    @Binding var isOn: Bool
    var isLast = false

    var body: some View {
        Toggle(isOn: $isOn) {
            HStack(spacing: 12) {
                Icon(icon, size: 24).foregroundStyle(Theme.link)
                Text(title).font(.callout.weight(.medium)).foregroundStyle(Theme.ink)
            }
        }
        .toggleStyle(ClayToggleStyle())
        .padding(.horizontal, 16)
        .frame(minHeight: 52)
        .overlay(alignment: .bottom) { if !isLast { Theme.line.frame(height: 1).padding(.leading, 52) } }
    }
}

/// The system switch cannot colour its off track. Same size and motion, tan when off as in the design.
struct ClayToggleStyle: ToggleStyle {
    func makeBody(configuration: Configuration) -> some View {
        HStack {
            configuration.label
            Spacer(minLength: 12)
            Capsule()
                .fill(configuration.isOn ? Theme.leaf : Theme.line)
                .frame(width: 51, height: 31)
                .overlay(alignment: configuration.isOn ? .trailing : .leading) {
                    Circle().fill(.white).shadow(color: .black.opacity(0.15), radius: 2, y: 1).padding(2)
                }
                .animation(.snappy(duration: 0.2), value: configuration.isOn)
        }
        .contentShape(Rectangle())
        .onTapGesture { configuration.isOn.toggle() }
        // VoiceOver meets the system switch, which says "on" and "off" in every language.
        .accessibilityRepresentation { Toggle(isOn: configuration.$isOn) { configuration.label }.toggleStyle(.switch) }
    }
}
