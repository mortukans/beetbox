// swift-tools-version: 5.9
import PackageDescription

let package = Package(
    name: "BeetboxCore",
    platforms: [.iOS(.v17), .macOS(.v14)],
    products: [
        .library(name: "BeetboxCore", targets: ["BeetboxCore"])
    ],
    targets: [
        .target(name: "BeetboxCore"),
        .testTarget(
            name: "BeetboxCoreTests",
            dependencies: ["BeetboxCore"],
            resources: [.copy("Fixtures")]
        )
    ]
)
