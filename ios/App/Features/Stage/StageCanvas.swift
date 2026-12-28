import BeetboxCore
import SwiftUI

/// The moving picture: scene, vegetables, particles. Redrawn with every frame from the clock of the audio engine.
/// It reads the model without observing it, so no state change ever builds this view again.
struct StageCanvas: View {
    let model: StageModel
    let calm: Bool
    /// True while the band plays. A resting garden only breathes, half the frames are enough for that.
    let isLively: Bool
    let isPaused: Bool

    var body: some View {
        TimelineView(.animation(minimumInterval: isLively ? 1.0 / 60.0 : 1.0 / 30.0, paused: isPaused)) { timeline in
            Canvas(opaque: true, colorMode: .nonLinear, rendersAsynchronously: false) { context, size in
                // Reading the date ties the drawing to the timeline.
                _ = timeline.date
                model.scene.drawAll(model, calm: calm, size: size, in: context)
            }
        }
        .accessibilityHidden(true)
    }
}

extension SceneState {
    /// Sky to foreground in one go.
    func drawAll(_ model: StageModel, calm: Bool, size: CGSize, in context: GraphicsContext) {
        let frame = StageFrame(size: size)
        let strips: [CGRect] = frame.uncoveredStrips
        if !strips.isEmpty {
            // Wide screens: the scene stretched to the full width fills the strips beside the real picture. No vegetables there.
            var wide: GraphicsContext = context
            wide.clip(to: Path { path in strips.forEach { path.addRect($0) } })
            let stretch: Double = size.width / (StageFrame.reference.width + 2 * StageFrame.bleed)
            wide.translateBy(x: StageFrame.bleed * stretch, y: frame.offsetY)
            wide.scaleBy(x: stretch, y: frame.scale)
            for layer in pictures.layers { drawLayer(layer, calm: true, in: wide) }
        }
        var scene: GraphicsContext = context
        scene.translateBy(x: frame.offsetX, y: frame.offsetY)
        scene.scaleBy(x: frame.scale, y: frame.scale)
        for layer in pictures.layers where !layer.isInFront { drawLayer(layer, calm: calm, in: scene) }
        let beat: Double? = model.audibleBeat
        let glow: Double = beat.map { (now: Double) -> Double in
            max(model.stage.show?.glow(at: now) ?? 0, model.stage.plan.water?.shine(at: now) ?? 0)
        } ?? 0
        if glow > 0.01 { drawRays(glow, calm: calm, in: scene) }
        drawAir(garden, calm: calm, glow: glow, in: scene)
        draw(model, calm: calm, in: scene)
        for layer in pictures.layers where layer.isInFront { drawLayer(layer, calm: calm, in: scene) }
        drawWatering(in: scene)
    }

    private func drawLayer(_ layer: StageLayerArt, calm: Bool, in context: GraphicsContext) {
        let shiftX: Double = calm ? 0 : tilt.x * layer.parallax
        let shiftY: Double = calm ? 0 : tilt.y * layer.parallax * 0.5
        context.draw(layer.picture.image, in: layer.picture.frame.offsetBy(dx: shiftX, dy: shiftY))
    }

    /// Soft beams behind the band during a show and after the drop. They turn slowly and never flash.
    private func drawRays(_ glow: Double, calm: Bool, in context: GraphicsContext) {
        let center = CGPoint(x: 201, y: 520)
        let color: Color = garden == .morning ? Theme.corn : garden == .night ? Theme.sprout : Theme.dusk
        var light: GraphicsContext = context
        light.blendMode = .plusLighter
        light.opacity = 0.55 * glow
        light.fill(
            Path(ellipseIn: CGRect(x: center.x - 330, y: center.y - 330, width: 660, height: 660)),
            with: .radialGradient(Gradient(colors: [color.opacity(0.75), color.opacity(0)]), center: center, startRadius: 20, endRadius: 330)
        )
        guard let ray = pictures.particles.ray, !calm else { return }
        let turn: Double = BandClock.now() * 9
        for index in 0 ..< 10 {
            var beam: GraphicsContext = light
            beam.opacity = 0.30 * glow
            beam.translateBy(x: center.x, y: center.y)
            beam.rotate(by: .degrees(turn + Double(index) * 36))
            beam.draw(ray.image, in: CGRect(x: -39, y: -440, width: 78, height: 430))
        }
    }

    /// What floats in the air of each garden: pollen, fireflies, glowing dust.
    private func drawAir(_ garden: GardenID, calm: Bool, glow: Double, in context: GraphicsContext) {
        guard let picture = pictures.particles.firefly else { return }
        let now: Double = calm ? 0 : BandClock.now()
        let count: Int = garden == .night ? 18 : 10
        var light: GraphicsContext = context
        light.blendMode = .plusLighter
        for index in 0 ..< count {
            let a: Double = ParticlePainter.chance(11, index, 0)
            let b: Double = ParticlePainter.chance(11, index, 1)
            let c: Double = ParticlePainter.chance(11, index, 2)
            let x: Double = 402 * a + 34 * sin(now * (0.18 + 0.2 * b) + c * 6)
            let y: Double = 210 + 380 * b + 26 * sin(now * (0.25 + 0.2 * a) + b * 6)
            let twinkle: Double = 0.5 + 0.5 * sin(now * (0.7 + c) + a * 6)
            let strength: Double = garden == .night ? 0.9 : 0.4
            var fly: GraphicsContext = light
            fly.opacity = min(1, twinkle * strength + 0.5 * glow)
            let size: Double = (garden == .night ? 13 : 8) * (0.7 + 0.6 * c)
            fly.draw(picture.image, in: CGRect(x: x - size / 2, y: y - size / 2, width: size, height: size))
        }
    }

    /// The can glides over the bed and pours.
    private func drawWatering(in context: GraphicsContext) {
        let age: Double = BandClock.now() - wateringSince
        guard age >= 0, age < 2.2, let can = pictures.can else { return }
        let part: Double = age / 2.2
        let x: Double = -90 + 520 * part
        let y: Double = 262 - 26 * sin(.pi * part)
        let pour: Double = min(1, max(0, min(age, 2.2 - age) * 3))
        if let drop = pictures.particles.drop {
            for index in 0 ..< 16 {
                let fall: Double = (age * 1.9 + ParticlePainter.chance(5, index, 0)).truncatingRemainder(dividingBy: 1)
                var rain: GraphicsContext = context
                rain.opacity = pour * (1 - fall * 0.6)
                let spread: Double = (ParticlePainter.chance(5, index, 1) - 0.5) * 46
                rain.draw(drop.image, in: CGRect(x: x + 66 + spread * (0.4 + fall), y: y + 24 + 190 * fall, width: 12, height: 12))
            }
        }
        var layer: GraphicsContext = context
        layer.translateBy(x: x, y: y)
        layer.rotate(by: .degrees(28 * pour))
        layer.draw(can.image, in: can.frame)
    }
}
