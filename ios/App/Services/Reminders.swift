import Foundation
import UIKit
import UserNotifications

/// Two quiet local reminders after some days away, nothing more until the next visit. No server, no push.
/// Permission is asked once, after the first saved mix, never at the first start.
@MainActor
final class Reminders {
    private let center = UNUserNotificationCenter.current()
    private static let ids = ["reminder.first", "reminder.second"]
    /// Days after leaving, at a friendly hour (after school, not at night).
    private static let days = [3, 7]
    private static let hour = 17, minute = 30

    /// The person is here: whatever was waiting is taken back.
    func cameBack() {
        center.removePendingNotificationRequests(withIdentifiers: Self.ids)
        center.removeDeliveredNotifications(withIdentifiers: Self.ids)
    }

    /// Leaving the app: at most two reminders, 3 and 7 days later. When the person comes back, both are gone again.
    func leaving(isOn: Bool) async {
        cameBack()
        guard isOn, !LaunchOptions.demoData, await isAllowed() else { return }
        let texts: [(String, String)] = [
            (String(localized: "Your band misses you"), String(localized: "The beet is still keeping time. Come and plant something new.")),
            (String(localized: "The garden is quiet"), String(localized: "One seed is enough to bring the band back.")),
        ]
        let calendar = Calendar.current
        for (index, id) in Self.ids.enumerated() {
            guard let day = calendar.date(byAdding: .day, value: Self.days[index], to: Date()) else { continue }
            var when: DateComponents = calendar.dateComponents([.year, .month, .day], from: day)
            when.hour = Self.hour
            when.minute = Self.minute
            let content = UNMutableNotificationContent()
            content.title = texts[index].0
            content.body = texts[index].1
            content.sound = .default
            let request = UNNotificationRequest(identifier: id, content: content, trigger: UNCalendarNotificationTrigger(dateMatching: when, repeats: false))
            try? await center.add(request)
        }
    }

    /// Asks iOS once. Later calls do nothing, the answer stays with iOS.
    func askOnce() async {
        guard !LaunchOptions.noReminders, !LaunchOptions.demoData else { return }
        guard await center.notificationSettings().authorizationStatus == .notDetermined else { return }
        _ = try? await center.requestAuthorization(options: [.alert, .sound])
    }

    /// The switch in Settings was turned on: ask if never asked, or open the iPhone settings when the answer was no.
    /// Returns whether reminders can appear now.
    func switchedOn() async -> Bool {
        switch await center.notificationSettings().authorizationStatus {
        case .notDetermined:
            await askOnce()
            return await isAllowed()
        case .denied:
            if let url = URL(string: UIApplication.openNotificationSettingsURLString) { await UIApplication.shared.open(url) }
            return false
        default:
            return true
        }
    }

    func switchedOff() { cameBack() }

    private func isAllowed() async -> Bool {
        let status: UNAuthorizationStatus = await center.notificationSettings().authorizationStatus
        return status == .authorized || status == .provisional
    }
}
