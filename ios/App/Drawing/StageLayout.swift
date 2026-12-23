import SwiftUI

/// `stage.json`: where the layers of the scene and the seven holes are, in points on the reference screen.
struct StageFile: Decodable {
    struct Layer: Decodable {
        let id: String
        let image: String
        let frame: [Double]
        let parallax: Double?
    }

    struct Hole: Decodable {
        let index: Int
        let x: Double
        let y: Double
        let scale: Double
        let clipY: Double
    }

    struct Garden: Decodable {
        let layers: [Layer]
        let holes: [Hole]
        let hole: Pit
    }

    /// The pit behind a vegetable and the lip of soil in front of it, around the centre of the hole, for scale 1.
    struct Pit: Decodable {
        let back: Picture
        let front: Picture
    }

    struct Picture: Decodable {
        let image: String
        let frame: [Double]
    }

    let gardens: [String: Garden]

    static let shared: StageFile? = Bundle.main.decoded("stage")
}

/// A hole in reference points.
struct HoleSpot: Equatable {
    let center: CGPoint
    let scale: Double
    /// Nothing of the vegetable is visible below this line.
    let clipY: Double
}

/// Maps the reference screen of 402 x 874 points to the real one. The width always fits, the bottom edge stays at the bottom.
struct StageFrame: Equatable {
    static let reference = CGSize(width: 402, height: 874)

    let size: CGSize
    let scale: Double
    /// Distance by which the picture is moved down on tall phones, or up on short ones.
    let offsetY: Double

    init(size: CGSize) {
        self.size = size
        scale = max(0.1, size.width / Self.reference.width)
        offsetY = size.height - Self.reference.height * scale
    }

    func point(_ p: CGPoint) -> CGPoint { CGPoint(x: p.x * scale, y: p.y * scale + offsetY) }
    func rect(_ r: CGRect) -> CGRect { CGRect(x: r.minX * scale, y: r.minY * scale + offsetY, width: r.width * scale, height: r.height * scale) }

    /// Touch area of a vegetable: as wide as it looks, from the soil up to its leaves.
    func touchRect(of spot: HoleSpot) -> CGRect {
        let foot: CGPoint = point(spot.center)
        let width: Double = 104 * spot.scale * scale
        let height: Double = 176 * spot.scale * scale
        return CGRect(x: foot.x - width / 2, y: foot.y - height + 22 * scale, width: width, height: height)
    }
}
