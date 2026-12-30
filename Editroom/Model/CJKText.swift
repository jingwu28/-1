import Foundation

/// Chinese and Japanese are written without spaces between words, end sentences with marks of their own, and
/// take twice the room of a Latin letter. What captions, transcripts and search need to know about that.
/// Text with none of it comes out exactly as splitting and joining on spaces would.
enum CJKText {
    /// A Han character or kana. (Korean isn't here: it puts spaces between its words.)
    static func isIdeograph(_ c: Character) -> Bool {
        guard let v = c.unicodeScalars.first?.value else { return false }
        switch v {
        case 0x3005, 0x3007, 0x3040...0x30FF, 0x31F0...0x31FF, 0x3400...0x4DBF, 0x4E00...0x9FFF,
             0xF900...0xFAFF, 0xFF66...0xFF9D, 0x20000...0x3134F: return true
        default: return false
        }
    }

    /// Full-width punctuation: 。，、！？：；（）「」《》 and the like.
    static func isMark(_ c: Character) -> Bool {
        guard let v = c.unicodeScalars.first?.value else { return false }
        switch v {
        case 0x3001...0x3003, 0x3008...0x3011, 0x3014...0x301F, 0xFF01...0xFF0F, 0xFF1A...0xFF20,
             0xFF3B...0xFF40, 0xFF5B...0xFF65: return true
        default: return false
        }
    }

    static func hasIdeographs(_ s: String) -> Bool { s.contains(where: isIdeograph) }

    /// Whether a space goes between two words: never between Chinese words or beside full-width punctuation,
    /// nor between a number and what it counts (30秒), but around a Latin word (用 Claude 剪).
    static func spaced(_ a: String, _ b: String) -> Bool {
        guard let x = a.last, let y = b.first else { return false }
        if isMark(x) || isMark(y) { return false }
        switch (isIdeograph(x), isIdeograph(y)) {
        case (true, true): return false
        case (true, false): return y.isLetter
        case (false, true): return x.isLetter
        case (false, false): return true
        }
    }

    static func join(_ words: [String]) -> String {
        var out = ""
        for (i, w) in words.enumerated() {
            if i > 0, spaced(words[i - 1], w) { out += " " }
            out += w
        }
        return out
    }

    private static let closers: Set<Character> = ["”", "’", "」", "』", "）", "》", "】", "\"", ")"]

    /// Whether a sentence ends with this word.
    static func endsSentence(_ word: String) -> Bool {
        if word.hasSuffix(".") || word.hasSuffix("?") || word.hasSuffix("!") { return true }
        var s = Substring(word)
        while let c = s.last, closers.contains(c) { s.removeLast() }
        return s.last.map { "。？！｡".contains($0) } ?? false
    }

    /// Whether there's a comma's pause after this word.
    static func pauses(_ word: String) -> Bool { word.last.map { ",，、；：".contains($0) } ?? false }

    /// Nothing but punctuation: it belongs to the word before it.
    static func isPunctuation(_ s: String) -> Bool { !s.isEmpty && !s.contains { $0.isLetter || $0.isNumber } }

    /// The room text takes, in Latin letters: a Chinese character takes two.
    static func width(_ s: String) -> Int { s.reduce(0) { $0 + (isIdeograph($1) || isMark($1) ? 2 : 1) } }

    /// Typed text in the pieces it can be lit up by, one after another: words between spaces, and each Chinese
    /// character (with the punctuation after it). Latin words written against Chinese stay with it, as typed.
    static func units(_ text: String) -> [String] {
        var out: [String] = []
        for piece in text.split(whereSeparator: \.isWhitespace) {
            guard piece.contains(where: isIdeograph) else { out.append(String(piece)); continue }
            var unit = ""
            for c in piece {
                if isIdeograph(c), let last = unit.last, unit.contains(where: isIdeograph), isIdeograph(last) || isMark(last) {
                    // An opening mark goes with what it opens: 我说「好」 is 我 说 「好」.
                    if "「『（《【〈".contains(last) {
                        unit.removeLast()
                        if !unit.isEmpty { out.append(unit) }
                        unit = String(last)
                    } else {
                        out.append(unit)
                        unit = ""
                    }
                }
                unit.append(c)
            }
            if !unit.isEmpty { out.append(unit) }
        }
        return out
    }

    /// Retyped text, in the words it was heard in where it still fits them (as long, and spaced the same: a
    /// character put right), so each keeps its own time. Otherwise in units.
    static func words(_ text: String, like heard: [String]) -> [String] {
        guard hasIdeographs(text) else { return text.split(whereSeparator: \.isWhitespace).map(String.init) }
        let tight = Array(text.filter { !$0.isWhitespace })
        if heard.count > 1, tight.count == heard.reduce(0, { $0 + $1.count }) {
            var cut: [String] = [], at = 0
            for w in heard { cut.append(String(tight[at..<(at + w.count)])); at += w.count }
            if join(cut) == text.split(whereSeparator: \.isWhitespace).joined(separator: " ") { return cut }
        }
        return units(text)
    }
}
