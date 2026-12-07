// Look up sample words in the installed VietDict dictionaries and fail if any entry is missing or won't render.
// Usage: swift scripts/check_installed.swift
import CoreServices
import Foundation

typealias CopyAvail = @convention(c) () -> Unmanaged<CFSet>
typealias GetName = @convention(c) (AnyObject) -> Unmanaged<CFString>?
typealias CopyRecords = @convention(c) (AnyObject, CFString, UnsafeRawPointer?, Int) -> Unmanaged<CFArray>?
typealias CopyData = @convention(c) (AnyObject, Int) -> Unmanaged<CFString>?

let lib = dlopen("/System/Library/Frameworks/CoreServices.framework/Frameworks/DictionaryServices.framework/DictionaryServices", RTLD_NOW)
let available = unsafeBitCast(dlsym(lib, "DCSCopyAvailableDictionaries"), to: CopyAvail.self)
let nameOf = unsafeBitCast(dlsym(lib, "DCSDictionaryGetName"), to: GetName.self)
let records = unsafeBitCast(dlsym(lib, "DCSCopyRecordsForSearchString"), to: CopyRecords.self)
let html = unsafeBitCast(dlsym(lib, "DCSRecordCopyData"), to: CopyData.self)

let samples: [String: [String]] = [
    "VietDict Anh-Việt": ["hello", "extra", "concrete", "running", "organised", "favours"],
    "VietDict Việt-Anh": ["hoá học", "hóa học", "thủy tinh", "dien thoai", "nhà"],
    "VietDict Bổ sung": ["podcast", "podcasts", "wifi", "overthinking", "work from home"],
]

let mustContain: [String: [String: String]] = [
    "VietDict Anh-Việt": ["extra": "class=\"pb", "concrete": "<details"],
    "VietDict Việt-Anh": ["nhà": "class=\"xl\"", "hoá học": "class=\"pb"],
    "VietDict Bổ sung": ["podcast": "class=\"pb"],
]

var failures = 0
var seen = Set<String>()
for dict in available().takeRetainedValue() as NSSet {
    let name = nameOf(dict as AnyObject)?.takeUnretainedValue() as String? ?? ""
    guard let words = samples[name] else { continue }
    seen.insert(name)
    for word in words {
        let found = records(dict as AnyObject, word as CFString, nil, 0)?.takeRetainedValue() as? [AnyObject] ?? []
        let body = found.first.flatMap { html($0, 0)?.takeRetainedValue() as String? } ?? ""
        let need = mustContain[name]?[word]
        let ok = body.contains("<d:entry") && (need == nil || body.contains(need!))
        if !ok { failures += 1 }
        print("\(ok ? "ok  " : "FAIL") \(name): \(word)\(found.isEmpty ? " (not found)" : ok ? "" : need.map { " (missing \($0))" } ?? " (blank page)")")
    }
}
for name in samples.keys where !seen.contains(name) {
    failures += 1
    print("FAIL \(name) is not installed")
}
exit(failures == 0 ? 0 : 1)
