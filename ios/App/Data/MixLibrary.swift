import BeetboxCore
import Foundation
import Observation
import SwiftData

/// A saved band in the database. The mix itself is the short text code of BeetboxCore.
@Model
final class SavedMix {
    var id: UUID = UUID()
    var name: String = ""
    var code: String = ""
    var createdAt: Date = Date.distantPast

    init(id: UUID = UUID(), name: String, code: String, createdAt: Date) {
        self.id = id
        self.name = name
        self.code = code
        self.createdAt = createdAt
    }
}

/// What the screens see of a saved mix. A copy, so a deleted database object is never on screen.
struct MixItem: Identifiable, Equatable, Hashable {
    let id: UUID
    let name: String
    let mix: Mix
    let createdAt: Date
}

/// The only place that touches the database.
@MainActor
@Observable
final class MixLibrary {
    private(set) var items: [MixItem] = []
    /// Set when something could not be written. The root view shows it on top of everything.
    var saveFailed = false
    /// The database could not be opened. Mixes live in memory until the next start.
    let isTemporary: Bool

    static let longestName = 40

    @ObservationIgnored private let context: ModelContext

    init(inMemory: Bool = false) {
        let schema = Schema([SavedMix.self])
        let memory = ModelConfiguration(schema: schema, isStoredInMemoryOnly: true)
        if !inMemory, let container = try? ModelContainer(for: schema, configurations: [ModelConfiguration(schema: schema)]) {
            context = ModelContext(container)
            isTemporary = false
        } else {
            do {
                context = ModelContext(try ModelContainer(for: schema, configurations: [memory]))
            } catch {
                fatalError("SwiftData cannot even open a database in memory: \(error)")
            }
            isTemporary = !inMemory
        }
        context.autosaveEnabled = false
        reload()
    }

    private func reload() {
        let sorted = FetchDescriptor<SavedMix>(sortBy: [SortDescriptor(\.createdAt, order: .reverse)])
        let saved: [SavedMix] = (try? context.fetch(sorted)) ?? []
        items = saved.compactMap { (entry: SavedMix) -> MixItem? in
            guard let mix = Mix(code: entry.code) else { return nil }
            return MixItem(id: entry.id, name: entry.name, mix: mix, createdAt: entry.createdAt)
        }
    }

    @discardableResult
    func add(_ mix: Mix, name: String, now: Date = Date()) -> MixItem? {
        let entry = SavedMix(name: Self.clean(name), code: mix.code, createdAt: now)
        context.insert(entry)
        guard commit() else { return nil }
        return items.first { $0.id == entry.id }
    }

    func rename(_ id: UUID, to name: String) {
        guard let entry = find(id), !Self.clean(name).isEmpty else { return }
        entry.name = Self.clean(name)
        _ = commit()
    }

    func delete(_ id: UUID) {
        guard let entry = find(id) else { return }
        context.delete(entry)
        _ = commit()
    }

    func item(_ id: UUID) -> MixItem? { items.first { $0.id == id } }

    static func clean(_ name: String) -> String {
        String(name.replacingOccurrences(of: "\n", with: " ").trimmingCharacters(in: .whitespaces).prefix(longestName))
    }

    private func find(_ id: UUID) -> SavedMix? {
        let all: [SavedMix] = (try? context.fetch(FetchDescriptor<SavedMix>())) ?? []
        return all.first { $0.id == id }
    }

    private func commit() -> Bool {
        do {
            try context.save()
            reload()
            return true
        } catch {
            context.rollback()
            reload()
            saveFailed = true
            return false
        }
    }
}
