import Foundation

/// One of Editroom's own English phrases in the app's language (zh-Hans.lproj › Localizable.strings), or the
/// phrase itself if it has no translation. For text kept as a String and shown later: `Text("…")` and the like
/// look their words up by themselves. The code goes on comparing and saving the English, so nothing that
/// depends on it (projects, settings, what AI apps are told) changes with the language.
func L(_ english: String) -> String {
    english.isEmpty ? "" : Bundle.main.localizedString(forKey: english, value: english, table: nil)
}

/// The language to ask an AI to write in, when the app isn't in English.
var appLanguageName: String? {
    guard let code = Bundle.main.preferredLocalizations.first, code.hasPrefix("zh") else { return nil }
    return "Simplified Chinese"
}
