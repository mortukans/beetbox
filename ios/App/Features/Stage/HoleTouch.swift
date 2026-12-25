import BeetboxCore
import SwiftUI

/// Invisible touch area of one vegetable, and its voice for VoiceOver.
/// One gesture decides everything, so tap, hold and swipe never compete:
/// tap = next tune, hold = sings alone while held and opens the menu, swipe down = into the soil, swipe up = harvest.
struct HoleTouch: View {
    let model: StageModel
    let hole: Int
    let openMenu: () -> Void

    @State private var isHolding = false
    @State private var holdTask: Task<Void, Never>?
    @GestureState private var isTouching = false

    private static let holdDelay: Duration = .milliseconds(380)
    private static let swipeLength: CGFloat = 46

    init(model: StageModel, hole: Int, openMenu: @escaping () -> Void) {
        self.model = model
        self.hole = hole
        self.openMenu = openMenu
    }

    private var plant: Plant? {
        guard let plant = model.bed[hole], !plant.isLeaving else { return nil }
        return plant
    }

    var body: some View {
        Color.clear
            .contentShape(Rectangle())
            .gesture(touch, including: plant == nil ? .none : .all)
            .onChange(of: isTouching) { _, isDown in
                // Also runs when iOS takes the touch away, for example for the control centre.
                if !isDown { release() }
            }
            .accessibilityElement()
            .accessibilityLabel(Text(verbatim: label))
            .accessibilityValue(Text(verbatim: value))
            .accessibilityHint(plant == nil ? Text("Plant a seed from the packets below.") : Text("Double tap for the next tune."))
            .accessibilityAddTraits(plant == nil ? [] : .isButton)
            .accessibilityAction { model.nextLoop(hole) }
            .accessibilityActions { if plant != nil { actions } }
            .accessibilityIdentifier("hole_\(hole)")
    }

    @ViewBuilder
    private var actions: some View {
        Button("Next tune") { model.nextLoop(hole) }
        Button(isAlone ? "Everybody sings" : "Sing alone") { model.setSolo(isAlone ? nil : hole) }
        Button(plant?.isPulled == true ? "Wake up" : "Pull into the soil") { model.togglePulled(hole) }
        Button("Harvest") { model.harvest(hole) }
    }

    private var isAlone: Bool { model.solo != nil && model.solo == plant?.role }

    private var label: String {
        guard let plant else { return String(localized: "Empty hole \(hole + 1)") }
        return String(localized: "\(plant.role.title), \(plant.role.part)")
    }

    private var value: String {
        guard let plant else { return "" }
        var parts: [String] = [String(localized: "Tune \(plant.voice + 1) of 3")]
        if plant.isPulled { parts.append(String(localized: "in the soil")) }
        if isAlone { parts.append(String(localized: "sings alone")) }
        return parts.joined(separator: ", ")
    }

    // MARK: Gesture

    private var touch: some Gesture {
        DragGesture(minimumDistance: 0)
            .updating($isTouching) { _, state, _ in state = true }
            .onChanged(follow)
            .onEnded(finish)
    }

    private func follow(_ value: DragGesture.Value) {
        let way: CGSize = value.translation
        if holdTask == nil && !isHolding {
            holdTask = Task {
                try? await Task.sleep(for: Self.holdDelay)
                guard !Task.isCancelled else { return }
                isHolding = true
                model.setSolo(hole)
            }
        }
        guard !isHolding, abs(way.height) > 10 || abs(way.width) > 10 else { return }
        holdTask?.cancel()
        // It follows the finger like something rooted: easily at first, then less and less.
        let pull: Double = way.height / (1 + abs(way.height) / 110)
        model.scene.drag(hole, by: CGSize(width: way.width * 0.12, height: pull))
    }

    private func finish(_ value: DragGesture.Value) {
        let way: CGSize = value.translation
        if isHolding {
            openMenu()
        } else if abs(way.height) < 12 && abs(way.width) < 12 {
            model.nextLoop(hole)
        } else if abs(way.height) > abs(way.width) {
            // A flick counts like a long pull.
            let reach: CGFloat = abs(way.height) > 20 ? value.predictedEndTranslation.height : way.height
            if reach < -Self.swipeLength { model.harvest(hole) } else if reach > Self.swipeLength { model.togglePulled(hole) }
        }
        release()
    }

    private func release() {
        holdTask?.cancel()
        holdTask = nil
        model.scene.drag(hole, by: .zero)
        if isHolding {
            isHolding = false
            model.setSolo(nil)
        }
    }
}

/// Four buttons around a vegetable after holding it. The same things as the gestures, for everybody who prefers buttons.
struct HoleMenu: View {
    let model: StageModel
    let hole: Int
    let close: () -> Void

    var body: some View {
        if let plant = model.bed[hole], !plant.isLeaving {
            let isAlone: Bool = model.solo == plant.role
            HStack(spacing: 6) {
                MenuAction(icon: "next", title: "Next tune") { model.nextLoop(hole) }
                MenuAction(icon: "solo", title: isAlone ? "All" : "Alone", isOn: isAlone) { model.setSolo(isAlone ? nil : hole) }
                MenuAction(icon: "mute", title: plant.isPulled ? "Wake" : "Hide", isOn: plant.isPulled) { model.togglePulled(hole) }
                MenuAction(icon: "harvest", title: "Harvest") {
                    model.harvest(hole)
                    close()
                }
            }
            .padding(8)
            .background(Theme.surface, in: RoundedRectangle(cornerRadius: 26, style: .continuous))
            // One shadow for the whole shape, not one more for every word on it.
            .compositingGroup()
            .shadow(color: Theme.soil.opacity(0.35), radius: 14, y: 6)
        }
    }
}

private struct MenuAction: View {
    let icon: String
    let title: LocalizedStringKey
    var isOn = false
    let action: () -> Void

    var body: some View {
        Button(action: action) {
            VStack(spacing: 3) {
                RoundIcon(icon: icon, fill: isOn ? Theme.beet : Theme.sunken, color: isOn ? Theme.onBeet : Theme.ink)
                Text(title).font(.caption2.weight(.semibold)).foregroundStyle(Theme.ink).lineLimit(1).minimumScaleFactor(0.7)
            }
            .frame(width: 62)
        }
        .buttonStyle(PressStyle())
    }
}
