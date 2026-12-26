import Foundation
import ImageIO
for p in CommandLine.arguments.dropFirst() {
  let u = URL(fileURLWithPath: p)
  guard let s = CGImageSourceCreateWithURL(u as CFURL, nil),
        let d = CGImageSourceCopyPropertiesAtIndex(s, 0, nil) as? [String: Any] else { print(p, "UNREADABLE"); continue }
  let ok = CGImageSourceCreateImageAtIndex(s, 0, nil) != nil
  let e = d["{Exif}"] as? [String: Any] ?? [:]
  print(u.lastPathComponent, "decodes:", ok, "| exif date:", e["DateTimeOriginal"] ?? "-", e["OffsetTimeOriginal"] ?? "", "| gps:", d["{GPS}"] ?? "-", "| iptc:", d["{IPTC}"] ?? "-")
}
