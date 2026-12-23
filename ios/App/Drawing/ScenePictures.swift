import BeetboxCore
import SwiftUI

/// One layer of the scene, for example the sky or the planks in front.
struct StageLayerArt {
    let picture: ArtPicture
    /// Points of movement when the phone is tilted all the way.
    let parallax: Double
    let isInFront: Bool
}

/// All pictures of one garden, decoded. Made on a background thread and handed over as a whole.
struct ScenePictures: @unchecked Sendable {
    var spots: [HoleSpot] = []
    var layers: [StageLayerArt] = []
    var holeBack: ArtPicture?
    var holeFront: ArtPicture?
    var sprouts: [ArtPicture] = []
    var can: ArtPicture?
    /// Falls into the hole when a packet was tapped, in the order of `Role.allCases`.
    var seeds: [ArtPicture?] = Array(repeating: nil, count: Role.allCases.count)
    var particles = ParticlePictures()
    /// In the order of `Role.allCases`.
    var characters: [CharacterArt?] = Array(repeating: nil, count: Role.allCases.count)
    var glowColors: [Color] = Array(repeating: .white, count: Role.allCases.count)

    static let empty = ScenePictures()

    private init() {}

    init(garden: GardenID) {
        particles = ParticlePictures(loading: true)
        if let stage = StageFile.shared?.gardens[garden.rawValue] {
            spots = stage.holes.sorted { $0.index < $1.index }.map { hole in
                HoleSpot(center: CGPoint(x: hole.x, y: hole.y), scale: hole.scale, clipY: hole.clipY)
            }
            layers = stage.layers.compactMap { layer in
                ArtPicture(layer.image, frame: CGRect(rig: layer.frame)).map { picture in
                    StageLayerArt(picture: picture, parallax: layer.parallax ?? 0, isInFront: layer.id == "front")
                }
            }
            holeBack = ArtPicture(stage.hole.back.image, frame: CGRect(rig: stage.hole.back.frame))
            holeFront = ArtPicture(stage.hole.front.image, frame: CGRect(rig: stage.hole.front.frame))
        }
        sprouts = ["sprout_1", "sprout_2", "sprout_3"].compactMap { ArtPicture($0, frame: CGRect(x: 0, y: 0, width: 160, height: 220)) }
        seeds = Role.allCases.map { ArtPicture("seed_\($0.rawValue)", frame: CGRect(x: -14, y: -14, width: 28, height: 28)) }
        can = ArtPicture("watering_can", frame: CGRect(x: -75, y: -62.5, width: 150, height: 125))
        guard let rig = RigFile.shared else { return }
        for role in Role.allCases {
            characters[role.index] = CharacterArt(role: role, garden: garden, rig: rig)
            if let glow = rig.characters[role.rawValue]?.glow { glowColors[role.index] = Color(hex: glow) }
        }
    }
}

extension Color {
    /// "#B0184F"
    init(hex: String) {
        let digits: String = hex.trimmingCharacters(in: CharacterSet(charactersIn: "#"))
        let value: UInt64 = UInt64(digits, radix: 16) ?? 0xFFFFFF
        self.init(
            .sRGB, red: Double((value >> 16) & 0xFF) / 255, green: Double((value >> 8) & 0xFF) / 255, blue: Double(value & 0xFF) / 255, opacity: 1
        )
    }
}
