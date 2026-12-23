import BeetboxCore
import SwiftUI
import UIKit

/// `rig.json` as written by the designer. See design/assets/CONTRACT.md.
struct RigFile: Decodable {
    struct Board: Decodable {
        let w: Double
        let h: Double
        let pxPerPt: Double
    }

    struct Vegetable: Decodable {
        let glow: String
        let bodyPivot: [Double]
        let gardens: [String: Outfit]

        enum CodingKeys: String, CodingKey {
            case glow, gardens
            case bodyPivot = "body_pivot"
        }
    }

    struct Outfit: Decodable {
        let layers: [Layer]
        let faces: [Face]
    }

    struct Layer: Decodable {
        let id: String
        let image: String
        let z: Double
        let pivot: [Double]
        /// Nil for a layer that turned out empty.
        let frame: [Double]?
        let parent: String?
        let motion: String?
        let amp: Double?
        let blend: String?
    }

    struct Face: Decodable {
        let id: String
        let parent: String?
        let z: Double
        let eyes: [String: Picture]
        let mouth: [String: Picture]
    }

    struct Picture: Decodable {
        let image: String
        let frame: [Double]?
    }

    let canvas: Board
    let groundY: Double
    let characters: [String: Vegetable]

    static let shared: RigFile? = Bundle.main.decoded("rig")
}

extension Bundle {
    /// Decodes a JSON file of the bundle, nil when it is missing or damaged.
    func decoded<T: Decodable>(_ name: String) -> T? {
        guard let url = self.url(forResource: name, withExtension: "json"), let data = try? Data(contentsOf: url) else { return nil }
        return try? JSONDecoder().decode(T.self, from: data)
    }
}

extension CGRect {
    init(rig values: [Double]?) {
        guard let values, values.count == 4 else {
            self = .zero
            return
        }
        self = CGRect(x: values[0], y: values[1], width: values[2], height: values[3])
    }
}

extension CGPoint {
    init(rig values: [Double]) {
        self = values.count == 2 ? CGPoint(x: values[0], y: values[1]) : .zero
    }
}

/// A picture that is already decoded, with its place on the canvas of the vegetable.
struct ArtPicture {
    let image: Image
    let frame: CGRect

    /// Decodes at once, so the first frame that shows it does not stall.
    init?(_ name: String, frame: CGRect) {
        guard frame.width > 0, let source = UIImage(named: name) else { return nil }
        let ready: UIImage = source.preparingForDisplay() ?? source
        image = Image(uiImage: ready)
        self.frame = frame
    }
}

/// One vegetable in the clothes of one garden, prepared for drawing: pictures in memory, parents as indexes, everything sorted.
/// Drawing it needs no lookups by name.
final class CharacterArt {
    enum Movement {
        /// Leaves and hair, late behind the body.
        case sway
        /// Drumstick: down on a hit, slowly up again.
        case strike(lane: Int, side: Double)
        /// Hand on a string.
        case pluck
        /// Up and down, a head of the pea on its own hits.
        case bob(lane: Int?)
        case nod
        /// Peel and arms that open with the loudness.
        case open(side: Double)
        /// Arms: a quick wave, a slow hug, fists on the beat.
        case wave(side: Double)
        case hug(side: Double)
        case pump(side: Double)
        /// Shines on the hits of one lane.
        case lit(lane: Int)
        /// Shines with the loudness.
        case glow
        case none
    }

    struct Part {
        let picture: ArtPicture
        let pivot: CGPoint
        /// Index of the part it is attached to, -1 for the body as a whole.
        let parent: Int
        let movement: Movement
        let amount: Double
        let blend: GraphicsContext.BlendMode
    }

    struct Face {
        let parent: Int
        let open: ArtPicture?
        let half: ArtPicture?
        let closed: ArtPicture?
        let happy: ArtPicture?
        let smile: ArtPicture?
        let mouthA: ArtPicture?
        let mouthO: ArtPicture?
        let mouthM: ArtPicture?

        func eyes(_ state: EyeState) -> ArtPicture? {
            switch state {
            case .open: return open
            case .half: return half ?? open
            case .closed: return closed ?? half
            case .happy: return happy ?? closed
            }
        }

        func mouth(_ shape: MouthShape) -> ArtPicture? {
            switch shape {
            case .smile: return smile ?? mouthM
            case .m: return mouthM ?? smile
            case .a: return mouthA ?? mouthO
            case .o: return mouthO ?? mouthA
            }
        }
    }

    enum Item {
        case part(Int)
        case face(Int)
    }

    let role: Role
    let pivot: CGPoint
    let parts: [Part]
    let faces: [Face]
    /// Back to front.
    let order: [Item]
    /// Parents always come before their children in here.
    let hierarchy: [Int]

    init?(role: Role, garden: GardenID, rig: RigFile) {
        guard let character = rig.characters[role.rawValue], let outfit = character.gardens[garden.rawValue] else { return nil }
        self.role = role
        pivot = CGPoint(rig: character.bodyPivot)
        let layers: [RigFile.Layer] = outfit.layers.filter { $0.frame != nil }.sorted { $0.z < $1.z }
        var parts: [Part] = []
        for layer in layers {
            guard let picture = ArtPicture(layer.image, frame: CGRect(rig: layer.frame)) else { return nil }
            let parent: Int = layers.firstIndex { $0.id == layer.parent && $0.id != layer.id } ?? -1
            parts.append(Part(
                picture: picture, pivot: CGPoint(rig: layer.pivot), parent: parent, movement: CharacterArt.movement(of: layer, role: role),
                amount: layer.amp ?? 0, blend: layer.blend == "add" ? .plusLighter : layer.blend == "screen" ? .screen : .normal
            ))
        }
        self.parts = parts
        faces = outfit.faces.map { face in
            func eye(_ name: String) -> ArtPicture? { face.eyes[name].flatMap { ArtPicture($0.image, frame: CGRect(rig: $0.frame)) } }
            func mouth(_ name: String) -> ArtPicture? { face.mouth[name].flatMap { ArtPicture($0.image, frame: CGRect(rig: $0.frame)) } }
            return Face(
                parent: layers.firstIndex { $0.id == face.parent } ?? -1, open: eye("open"), half: eye("half"), closed: eye("closed"),
                happy: eye("happy"), smile: mouth("smile"), mouthA: mouth("a"), mouthO: mouth("o"), mouthM: mouth("m")
            )
        }
        order = CharacterArt.sorted(layers: layers, faces: outfit.faces)
        hierarchy = CharacterArt.parentsFirst(parts)
    }

    private static func sorted(layers: [RigFile.Layer], faces: [RigFile.Face]) -> [Item] {
        var items: [(z: Double, item: Item)] = []
        for (index, layer) in layers.enumerated() { items.append((z: layer.z, item: .part(index))) }
        for (index, face) in faces.enumerated() { items.append((z: face.z + 0.5, item: .face(index))) }
        return items.sorted { $0.z < $1.z }.map { $0.item }
    }

    private static func parentsFirst(_ parts: [Part]) -> [Int] {
        func depth(_ index: Int) -> Int {
            var steps = 0
            var current: Int = parts[index].parent
            while current >= 0 && steps < parts.count {
                steps += 1
                current = parts[current].parent
            }
            return steps
        }
        return parts.indices.sorted { depth($0) < depth($1) }
    }

    /// The rig says which part turns and how far. What drives it depends on the vegetable: drummers follow their hits,
    /// singers open up with the loudness, the sleepy one hugs itself.
    private static func movement(of layer: RigFile.Layer, role: Role) -> Movement {
        /// `head_2` -> 1, `lit_4` -> 3
        let number: Int? = layer.id.split(separator: "_").last.flatMap { Int($0) }.map { min(max($0 - 1, 0), LoopTrack.laneCount - 1) }
        let motion: String = layer.motion ?? ""
        switch motion {
        case "glow": return .glow
        case "sway": return .sway
        case "bob": return .bob(lane: number)
        case "nod": return .nod
        case "lit": return .lit(lane: number ?? 0)
        case "drum_l", "drum_r":
            // Positive amounts turn the left part clockwise and the right part the other way.
            let isLeft: Bool = motion == "drum_l"
            let side: Double = isLeft ? 1 : -1
            switch role {
            case .carrot: return .pluck
            case .onion: return .open(side: side)
            case .corn: return .wave(side: side)
            case .aubergine: return .hug(side: side)
            case .chili: return .pump(side: side)
            case .beet, .pea, .mushroom: return .strike(lane: isLeft ? 0 : 1, side: side)
            }
        default: return .none
        }
    }
}
