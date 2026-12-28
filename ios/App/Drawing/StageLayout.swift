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

/// Maps the reference screen of 402 x 874 points to the real one. On phones the width always fits and the bottom edge stays at the bottom.
/// On wide screens (iPad) at least the lower `keptHeight` points stay visible, so the whole bed fits; the picture is then centred
/// and the strips beside it are filled by a stretched copy of the scene (see `SceneState.drawAll`).
struct StageFrame: Equatable {
    static let reference = CGSize(width: 402, height: 874)
    /// Reference points from the bottom up that are always on screen: the bed, both rows of vegetables and a bit of sky.
    static let keptHeight = 660.0
    /// The scene pictures reach this far beyond the reference screen on both sides.
    static let bleed = 24.0

    let size: CGSize
    let scale: Double
    /// Distance by which the picture is moved right when it is narrower than the screen.
    let offsetX: Double
    /// Distance by which the picture is moved down on tall phones, or up on short ones.
    let offsetY: Double

    init(size: CGSize) {
        self.size = size
        let width = Double(size.width), height = Double(size.height)
        let fitted: Double = min(width / Double(Self.reference.width), height / Self.keptHeight)
        scale = max(0.1, fitted)
        offsetX = max(0, (width - Double(Self.reference.width) * fitted) / 2)
        offsetY = height - Double(Self.reference.height) * scale
    }

    /// Left and right parts of the screen that the scene pictures do not reach. Empty on phones.
    var uncoveredStrips: [CGRect] {
        let left: Double = offsetX - Self.bleed * scale
        guard left > 0 else { return [] }
        let right: Double = offsetX + (Double(Self.reference.width) + Self.bleed) * scale
        let width = Double(size.width), height = Double(size.height)
        return [CGRect(x: 0, y: 0, width: left + 1, height: height), CGRect(x: right - 1, y: 0, width: width - right + 1, height: height)]
    }

    func point(_ p: CGPoint) -> CGPoint { CGPoint(x: p.x * scale + offsetX, y: p.y * scale + offsetY) }
    func rect(_ r: CGRect) -> CGRect { CGRect(x: r.minX * scale + offsetX, y: r.minY * scale + offsetY, width: r.width * scale, height: r.height * scale) }

    /// Touch area of a vegetable: as wide as it looks, from the soil up to its leaves.
    func touchRect(of spot: HoleSpot) -> CGRect {
        let foot: CGPoint = point(spot.center)
        let width: Double = 104 * spot.scale * scale
        let height: Double = 176 * spot.scale * scale
        return CGRect(x: foot.x - width / 2, y: foot.y - height + 22 * scale, width: width, height: height)
    }
}
