import BeetboxCore
import StoreKit
import SwiftUI

/// One garden, full screen. The picture fills everything, the controls lie on top and step aside for a recording.
struct StageView: View {
    static let space = "stage"

    enum Panel: String, Identifiable {
        case save, record
        var id: String { rawValue }
    }

    let model: StageModel

    @Environment(AppServices.self) private var app
    @Environment(Store.self) private var store
    @Environment(\.accessibilityReduceMotion) private var reduceMotion
    @Environment(\.requestReview) private var requestReview
    @Environment(\.scenePhase) private var scenePhase
    @State private var flying: FlyingSeed?
    @State private var menuHole: Int?
    @State private var menuTask: Task<Void, Never>?
    @State private var panel: Panel?

    init(model: StageModel) { self.model = model }

    var body: some View {
        @Bindable var model = model
        GeometryReader { proxy in
            let size = CGSize(
                width: proxy.size.width + proxy.safeAreaInsets.leading + proxy.safeAreaInsets.trailing,
                height: proxy.size.height + proxy.safeAreaInsets.top + proxy.safeAreaInsets.bottom
            )
            ZStack {
                StageCanvas(model: model, calm: reduceMotion, isLively: model.status == .playing, isPaused: isPaused)
                touches(in: size)
                overlays(in: size)
                StageControls(
                    model: model, flying: $flying, insets: proxy.safeAreaInsets, panel: $panel,
                    drop: { role, point in drop(role, at: point, in: size) }, leave: leave
                )
                if let flying { SeedInHand(seed: flying) }
            }
            // The gardens have their own light. Buttons and cards on them look the same in dark mode.
            .environment(\.colorScheme, .light)
            .frame(width: size.width, height: size.height)
            .coordinateSpace(.named(Self.space))
            .ignoresSafeArea()
        }
        .background(Theme.night.ignoresSafeArea())
        // Dark text on a night sky cannot be read, and a garden needs no clock.
        .statusBarHidden(true)
        .persistentSystemOverlays(model.take.isActive ? .hidden : .automatic)
        .task { await arrive() }
        .onShake { if panel == nil && !app.isGateOpen && model.takeResult == nil { model.surprise() } }
        .onAppear { if model.settings.tilt && !reduceMotion { model.scene.tilt.start() } }
        .onDisappear { model.scene.tilt.stop() }
        .sheet(item: $panel) { panel in
            switch panel {
            case .save: SaveMixSheet(model: model)
            case .record: RecordSheet(model: model)
            }
        }
        .sheet(item: $model.takeResult, onDismiss: resultClosed) { result in TakeResultSheet(result: result, stage: model) }
        .alert(item: $model.takeProblem) { problem in alert(for: problem) }
    }

    /// Nobody looks: still loading, behind a cover or not in front.
    private var isPaused: Bool {
        model.phase == .loading || scenePhase != .active || app.isGateOpen || model.takeResult != nil
    }

    private func arrive() async {
        await model.open()
        if model.phase == .ready, let mix = app.takePendingMix() { model.load(mix) }
        #if DEBUG
        if LaunchOptions.demoData, !LaunchOptions.emptyStage, model.stage.isEmpty, let band = DemoData.mix(for: model.garden) { model.load(band) }
        #endif
    }

    /// Only when the sheet is really gone, not when the paywall covers it for a moment.
    private func resultClosed() {
        // Closed while an ad was still loading: the band comes back when the ad is over.
        if !app.isEarning { model.setActive(true) }
        if app.settings.ageBracket == .sixteenOrOlder && ReviewPrompter().recordWinAndShouldAsk(threshold: 2) { requestReview() }
    }

    private func leave() {
        closeMenu()
        app.leaveStage()
    }

    // MARK: Bed

    private func touches(in size: CGSize) -> some View {
        let frame = StageFrame(size: size)
        return ZStack {
            ForEach(Array(model.scene.spots.enumerated()), id: \.offset) { hole, spot in
                let rect: CGRect = frame.touchRect(of: spot)
                HoleTouch(model: model, hole: hole) { openMenu(hole) }
                    .frame(width: rect.width, height: rect.height)
                    .position(x: rect.midX, y: rect.midY)
            }
        }
        .allowsHitTesting(model.phase == .ready && model.take != .finishing)
        .id(model.phase)
    }

    @ViewBuilder
    private func overlays(in size: CGSize) -> some View {
        let frame = StageFrame(size: size)
        if menuHole != nil {
            // A tap anywhere else closes the menu.
            Color.clear.contentShape(Rectangle()).onTapGesture { closeMenu() }.accessibilityHidden(true)
        }
        if let hole = menuHole, model.scene.spots.indices.contains(hole), !model.take.isActive {
            let top: CGPoint = frame.point(CGPoint(x: 0, y: model.scene.spots[hole].center.y - 178 * model.scene.spots[hole].scale))
            HoleMenu(model: model, hole: hole, close: closeMenu)
                .position(x: size.width / 2, y: max(top.y, 150))
                .transition(.scale(scale: 0.8).combined(with: .opacity))
        }
        if let flying, let hole = nearestFreeHole(to: flying.location, in: size) {
            let spot: HoleSpot = model.scene.spots[hole]
            Ellipse()
                .strokeBorder(Theme.sprout, style: StrokeStyle(lineWidth: 3, dash: [7, 6]))
                .frame(width: 92 * spot.scale * frame.scale, height: 34 * spot.scale * frame.scale)
                .position(frame.point(spot.center))
                .allowsHitTesting(false)
        }
    }

    private func nearestFreeHole(to point: CGPoint, in size: CGSize) -> Int? {
        let frame = StageFrame(size: size)
        var best: (hole: Int, distance: CGFloat)?
        for (hole, spot) in model.scene.spots.enumerated() {
            if let plant = model.bed[hole], !plant.isLeaving { continue }
            // Aim at the middle of the future vegetable, not at its feet.
            let target: CGPoint = frame.point(CGPoint(x: spot.center.x, y: spot.center.y - 40 * spot.scale))
            let distance: CGFloat = hypot(target.x - point.x, target.y - point.y)
            if distance < (best?.distance ?? 105 * frame.scale) { best = (hole: hole, distance: distance) }
        }
        return best?.hole
    }

    private func drop(_ role: Role, at point: CGPoint, in size: CGSize) {
        if let hole = nearestFreeHole(to: point, in: size) { model.plant(role, in: hole) }
    }

    private func openMenu(_ hole: Int) {
        // Only the garden belongs into a film. Holding still sings alone.
        guard !model.take.isActive else { return }
        withAnimation(.spring(response: 0.3, dampingFraction: 0.75)) { menuHole = hole }
        menuTask?.cancel()
        menuTask = Task {
            try? await Task.sleep(for: .seconds(LaunchOptions.demoData ? 60 : 8))
            if !Task.isCancelled { closeMenu() }
        }
    }

    private func closeMenu() {
        menuTask?.cancel()
        withAnimation(.easeOut(duration: 0.15)) { menuHole = nil }
    }

    private func alert(for problem: TakeProblem) -> Alert {
        switch problem {
        case .refused, .unavailable:
            return Alert(
                title: Text("No film this time"),
                message: problem == .refused
                    ? Text("Beetbox may not record the screen. You can still record the sound.")
                    : Text("Screen recording is not available right now. You can still record the sound."),
                primaryButton: .default(Text("Record the sound")) { Task { await model.startTake(withFilm: false) } },
                secondaryButton: .cancel(Text("Not now"))
            )
        case .filmLost:
            return Alert(
                title: Text("The film was lost"), message: Text("iOS could not save the picture. The sound is still here."),
                dismissButton: .default(Text("OK"))
            )
        }
    }
}

/// The seed under the finger.
private struct SeedInHand: View {
    let seed: FlyingSeed

    var body: some View {
        Image("seed_\(seed.role.rawValue)")
            .resizable()
            .scaledToFit()
            .frame(width: 44, height: 44)
            .shadow(color: Theme.soil.opacity(0.4), radius: 6, y: 5)
            .position(x: seed.location.x, y: seed.location.y - 34)
            .allowsHitTesting(false)
            .accessibilityHidden(true)
    }
}
