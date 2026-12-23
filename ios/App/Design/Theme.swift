import SwiftUI

/// Colours by meaning, from the asset catalog, and the type of the app.
enum Theme {
    static let canvas = Color("canvas")
    static let surface = Color("surface")
    static let sunken = Color("sunken")
    static let line = Color("line")
    static let ink = Color("ink")
    static let inkSoft = Color("inkSoft")
    static let beet = Color("beet")
    static let beetShade = Color("beetShade")
    static let onBeet = Color("onBeet")
    static let link = Color("link")
    static let leaf = Color("leaf")
    static let sprout = Color("sprout")
    static let corn = Color("corn")
    static let carrot = Color("carrot")
    static let soil = Color("soil")
    static let night = Color("night")
    static let dusk = Color("dusk")
    static let cream = Color("cream")

    static let margin: CGFloat = 20
    static let cardRadius: CGFloat = 24

    enum Weight: String {
        case medium = "DynaPuff-Medium"
        case semibold = "DynaPuff-SemiBold"
        case bold = "DynaPuff-Bold"
    }

    /// Titles, buttons, names. Grows with the text size of the phone.
    static func display(_ size: CGFloat, _ weight: Weight = .semibold, relativeTo style: Font.TextStyle = .title3) -> Font {
        .custom(weight.rawValue, size: size, relativeTo: style)
    }
}

/// A template icon of the app's own set.
struct Icon: View {
    let name: String
    var size: CGFloat = 24

    init(_ name: String, size: CGFloat = 24) {
        self.name = name
        self.size = size
    }

    var body: some View {
        Image(name).renderingMode(.template).resizable().scaledToFit().frame(width: size, height: size).accessibilityHidden(true)
    }
}
