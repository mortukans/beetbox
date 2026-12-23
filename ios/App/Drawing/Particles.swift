import BeetboxCore
import SwiftUI

/// Small things that fly: soil, notes, leaves, drops, sparks. A burst is only its kind, place and time. Where every piece is
/// follows from the age of the burst, so nothing has to be stored or moved between frames.
struct Burst {
    enum Kind { case soil, notes, leaves, splash, tears, steam, sparks }

    let kind: Kind
    let origin: CGPoint
    let start: Double
    let seed: UInt64
    let scale: Double
    let tint: Color

    var lifetime: Double {
        switch kind {
        case .soil: return 0.8
        case .notes: return 1.7
        case .leaves: return 1.3
        case .splash: return 0.9
        case .tears: return 1.0
        case .steam: return 1.2
        case .sparks: return 1.4
        }
    }

    var count: Int {
        switch kind {
        case .soil: return 9
        case .notes: return 4
        case .leaves: return 7
        case .splash: return 10
        case .tears: return 2
        case .steam: return 3
        case .sparks: return 12
        }
    }
}

/// Pictures of the pieces, loaded once per garden.
struct ParticlePictures {
    private let sets: [[ArtPicture]]
    let firefly: ArtPicture?
    let ray: ArtPicture?
    let drop: ArtPicture?

    /// - Parameter loading: false gives an empty set, for the moment before the garden is ready.
    init(loading: Bool = false) {
        guard loading else {
            sets = Array(repeating: [], count: 7)
            firefly = nil
            ray = nil
            drop = nil
            return
        }
        func pictures(_ names: [String]) -> [ArtPicture] { names.compactMap { ArtPicture($0, frame: CGRect(x: -12, y: -12, width: 24, height: 24)) } }
        let soil: [ArtPicture] = pictures(["fx_soil_1", "fx_soil_2", "fx_soil_3"])
        let notes: [ArtPicture] = pictures(["fx_note_1", "fx_note_2", "fx_note_3", "fx_note_4"])
        let leaves: [ArtPicture] = pictures(["fx_leaf_1", "fx_leaf_2", "fx_leaf_3"])
        let drops: [ArtPicture] = pictures(["fx_drop"])
        sets = [soil, notes, leaves, drops, pictures(["fx_tear"]), pictures(["fx_steam"]), pictures(["fx_spark"])]
        firefly = pictures(["fx_firefly"]).first
        ray = pictures(["fx_ray"]).first
        drop = drops.first
    }

    func pictures(for kind: Burst.Kind) -> [ArtPicture] {
        switch kind {
        case .soil: return sets[0]
        case .notes: return sets[1]
        case .leaves: return sets[2]
        case .splash: return sets[3]
        case .tears: return sets[4]
        case .steam: return sets[5]
        case .sparks: return sets[6]
        }
    }
}

enum ParticlePainter {
    /// The same "random" number for the same piece in every frame, 0 to 1.
    static func chance(_ seed: UInt64, _ index: Int, _ salt: Int) -> Double {
        var z: UInt64 = seed &+ UInt64(index * 7 + salt + 1) &* 0x9E37_79B9_7F4A_7C15
        z = (z ^ (z >> 30)) &* 0xBF58_476D_1CE4_E5B9
        z = (z ^ (z >> 27)) &* 0x94D0_49BB_1331_11EB
        return Double((z ^ (z >> 31)) >> 11) / 9_007_199_254_740_992
    }

    static func draw(_ burst: Burst, pictures: ParticlePictures, now: Double, in context: GraphicsContext) {
        let age: Double = now - burst.start
        guard age >= 0, age < burst.lifetime else { return }
        let set: [ArtPicture] = pictures.pictures(for: burst.kind)
        guard !set.isEmpty else { return }
        for index in 0 ..< burst.count {
            let piece: Piece = Self.piece(of: burst, index: index, age: age)
            guard piece.opacity > 0.01 else { continue }
            var layer: GraphicsContext = context
            layer.opacity = piece.opacity
            layer.translateBy(x: burst.origin.x + piece.x * burst.scale, y: burst.origin.y + piece.y * burst.scale)
            layer.rotate(by: .degrees(piece.angle))
            layer.scaleBy(x: piece.size * burst.scale, y: piece.size * burst.scale)
            if burst.kind == .notes || burst.kind == .sparks { layer.addFilter(.colorMultiply(burst.tint)) }
            let picture: ArtPicture = set[index % set.count]
            layer.draw(picture.image, in: picture.frame)
        }
    }

    private struct Piece {
        var x: Double
        var y: Double
        var angle: Double
        var size: Double
        var opacity: Double
    }

    private static func piece(of burst: Burst, index: Int, age: Double) -> Piece {
        let a: Double = chance(burst.seed, index, 0)
        let b: Double = chance(burst.seed, index, 1)
        let c: Double = chance(burst.seed, index, 2)
        let part: Double = age / burst.lifetime
        let fade: Double = min(1, (1 - part) * 2.5)
        switch burst.kind {
        case .soil, .splash, .leaves:
            // Thrown up, pulled down.
            let isLeaf: Bool = burst.kind == .leaves
            let speed: Double = (isLeaf ? 120 : 170) * (0.6 + 0.6 * b)
            let gravity: Double = isLeaf ? 190 : 520
            let side: Double = (a - 0.5) * (isLeaf ? 170 : 200)
            let drift: Double = isLeaf ? 12 * sin(age * 7 + c * 6) : 0
            return Piece(
                x: side * age + drift, y: -speed * age + gravity * age * age / 2, angle: (c - 0.5) * 720 * age + a * 90, size: 0.55 + 0.6 * c, opacity: fade
            )
        case .notes:
            let delay: Double = Double(index) * 0.13
            let t: Double = max(0, age - delay)
            let grow: Double = min(1, t * 6)
            return Piece(
                x: (a - 0.5) * 80 + 14 * sin(t * 4 + b * 6), y: -20 - 85 * t, angle: 14 * sin(t * 5 + c * 6), size: (0.7 + 0.4 * b) * grow, opacity: t > 0 ? fade : 0
            )
        case .tears:
            let side: Double = index == 0 ? -1 : 1
            return Piece(x: side * (13 + 34 * age), y: -30 * age + 240 * age * age / 2, angle: side * -20, size: 0.6 + 0.3 * a, opacity: fade)
        case .steam:
            let delay: Double = Double(index) * 0.12
            let t: Double = max(0, age - delay)
            return Piece(x: (a - 0.5) * 34 + 6 * sin(t * 5), y: -62 * t, angle: 30 * (b - 0.5), size: 0.5 + 0.9 * t, opacity: t > 0 ? 0.75 * fade : 0)
        case .sparks:
            let direction: Double = 2 * .pi * (Double(index) + a * 0.7) / Double(burst.count)
            let way: Double = (50 + 60 * b) * (1 - pow(1 - part, 3))
            return Piece(x: cos(direction) * way, y: sin(direction) * way, angle: 180 * part, size: (0.5 + 0.6 * c) * (1 - 0.5 * part), opacity: fade)
        }
    }
}
