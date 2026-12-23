import BeetboxCore
import SwiftUI

/// What a vegetable does in this frame. Filled from the clock, the loop track and the bed.
struct Performer {
    var pose: Pose = .still
    var eyes: EyeState = .open
    /// Second and third face of the pea.
    var otherEyes: (EyeState, EyeState) = (.open, .open)
    var mouth: MouthShape = .smile
    var openness: Double = 0
    var energy: Double = 0
    var glow: Double = 0
    /// Hits of the four lanes.
    var hits: (Double, Double, Double, Double) = (0, 0, 0, 0)
    var beat: Double = 0
    /// 0 to 1 during a show and after the drop: arms go up.
    var cheer: Double = 0
    /// Faces of one vegetable sing on their own lanes.
    var facesFollowLanes = false
    /// 0 = grey and quiet, 1 = full colour. Used while another one sings alone.
    var presence: Double = 1

    func hit(_ lane: Int) -> Double {
        switch lane {
        case 0: return hits.0
        case 1: return hits.1
        case 2: return hits.2
        default: return hits.3
        }
    }
}

/// Draws one vegetable from its cached pictures. No pictures are made and nothing is looked up by name here.
struct CharacterPainter {
    let art: CharacterArt
    /// One transform per part, reused from frame to frame.
    private var transforms: [CGAffineTransform]

    init(art: CharacterArt) {
        self.art = art
        transforms = Array(repeating: .identity, count: art.parts.count)
    }

    /// - Parameter context: already moved so that one unit is one point of the vegetable's own canvas.
    mutating func draw(_ performer: Performer, in context: GraphicsContext) {
        let body: CGAffineTransform = Self.body(performer.pose, pivot: art.pivot)
        for index in art.hierarchy {
            let part: CharacterArt.Part = art.parts[index]
            let parent: CGAffineTransform = part.parent < 0 ? body : transforms[part.parent]
            transforms[index] = Self.local(part, performer: performer).concatenating(parent)
        }
        for item in art.order {
            switch item {
            case .part(let index): drawPart(index, performer: performer, in: context)
            case .face(let index): drawFace(index, performer: performer, in: context)
            }
        }
    }

    private func drawPart(_ index: Int, performer: Performer, in context: GraphicsContext) {
        let part: CharacterArt.Part = art.parts[index]
        var layer: GraphicsContext = context
        switch part.movement {
        case .glow: layer.opacity = performer.glow
        case .lit(let lane): layer.opacity = performer.hit(lane)
        default: break
        }
        if layer.opacity < 0.01 { return }
        layer.blendMode = part.blend
        layer.concatenate(transforms[index])
        layer.draw(part.picture.image, in: part.picture.frame)
    }

    private func drawFace(_ index: Int, performer: Performer, in context: GraphicsContext) {
        let face: CharacterArt.Face = art.faces[index]
        var layer: GraphicsContext = context
        layer.concatenate(face.parent < 0 ? Self.body(performer.pose, pivot: art.pivot) : transforms[face.parent])
        let eyes: EyeState = index == 0 ? performer.eyes : index == 1 ? performer.otherEyes.0 : performer.otherEyes.1
        if let picture = face.eyes(eyes) { layer.draw(picture.image, in: picture.frame) }
        // A head that has nothing to do right now closes its mouth.
        let isResting: Bool = performer.facesFollowLanes && performer.hit(index) < 0.12
        guard let mouth = face.mouth(isResting ? .smile : performer.mouth) else { return }
        let size: Double = isResting || performer.mouth == .smile || performer.mouth == .m ? 1 : 0.86 + 0.28 * performer.openness
        let frame: CGRect = mouth.frame
        // Opens downwards from the upper lip.
        let grown = CGRect(x: frame.midX - frame.width * (0.5 + size / 2) / 2, y: frame.minY, width: frame.width * (0.5 + size / 2), height: frame.height * size)
        layer.draw(mouth.image, in: grown)
    }

    // MARK: Transforms

    /// Squash and lean about the soil line, then up into the air.
    static func body(_ pose: Pose, pivot: CGPoint) -> CGAffineTransform {
        CGAffineTransform(translationX: -pivot.x, y: -pivot.y)
            .concatenating(CGAffineTransform(scaleX: pose.scaleX, y: pose.scaleY))
            .concatenating(CGAffineTransform(rotationAngle: pose.lean * .pi / 180))
            .concatenating(CGAffineTransform(translationX: pivot.x, y: pivot.y - pose.lift))
    }

    private static func turn(_ degrees: Double, about pivot: CGPoint) -> CGAffineTransform {
        CGAffineTransform(translationX: -pivot.x, y: -pivot.y)
            .concatenating(CGAffineTransform(rotationAngle: degrees * .pi / 180))
            .concatenating(CGAffineTransform(translationX: pivot.x, y: pivot.y))
    }

    private static func local(_ part: CharacterArt.Part, performer: Performer) -> CGAffineTransform {
        switch part.movement {
        case .sway: return turn(performer.pose.trail * part.amount / 6, about: part.pivot)
        case .strike(let lane, let side):
            // The right hand also plays the small hits.
            let hit: Double = lane == 1 ? max(performer.hits.1, performer.hits.2 * 0.6) : performer.hits.0
            return turn(side * part.amount * hit, about: part.pivot)
        case .pluck: return turn(part.amount * (performer.hits.0 - performer.hits.1), about: part.pivot)
        case .bob(let lane):
            let wave: Double = 0.5 - 0.5 * cos(2 * .pi * performer.beat)
            let height: Double = lane.map { performer.hit($0) } ?? wave * performer.energy
            return CGAffineTransform(translationX: 0, y: -part.amount * height)
        case .nod: return turn(part.amount * performer.energy * sin(.pi * performer.beat), about: part.pivot)
        case .open(let side): return turn(side * part.amount * max(performer.energy, performer.cheer * 1.6), about: part.pivot)
        case .wave(let side):
            let swing: Double = sin(2 * .pi * performer.beat) * max(performer.energy, performer.cheer * 1.8)
            return turn(side * part.amount * swing, about: part.pivot)
        case .hug(let side): return turn(side * part.amount * sin(.pi * performer.beat / 4), about: part.pivot)
        case .pump(let side):
            // Left and right take turns.
            let beat: Double = 0.5 + 0.5 * cos(.pi * performer.beat + (side > 0 ? .pi : 0))
            return turn(side * part.amount * beat * performer.energy, about: part.pivot)
        case .lit, .glow, .none: return .identity
        }
    }
}
