import AppKit

let W: CGFloat = 640, H: CGFloat = 440
let out = CommandLine.arguments[1]

func render(scale: CGFloat) -> NSBitmapImageRep {
    let rep = NSBitmapImageRep(bitmapDataPlanes: nil, pixelsWide: Int(W * scale), pixelsHigh: Int(H * scale),
                               bitsPerSample: 8, samplesPerPixel: 4, hasAlpha: true, isPlanar: false,
                               colorSpaceName: .deviceRGB, bytesPerRow: 0, bitsPerPixel: 0)!
    rep.size = NSSize(width: W, height: H)
    NSGraphicsContext.saveGraphicsState()
    NSGraphicsContext.current = NSGraphicsContext(bitmapImageRep: rep)

    NSGradient(starting: NSColor(srgbRed: 0.97, green: 0.98, blue: 1.0, alpha: 1),
               ending: NSColor(srgbRed: 0.90, green: 0.93, blue: 0.98, alpha: 1))!
        .draw(in: NSRect(x: 0, y: 0, width: W, height: H), angle: 90)

    func text(_ s: String, _ size: CGFloat, _ weight: NSFont.Weight, _ color: NSColor, x: CGFloat, y: CGFloat, center: Bool = false) {
        let p = NSMutableParagraphStyle(); p.alignment = center ? .center : .left
        let a: [NSAttributedString.Key: Any] = [.font: NSFont.systemFont(ofSize: size, weight: weight),
                                                .foregroundColor: color, .paragraphStyle: p]
        let r = center ? NSRect(x: 0, y: y, width: W, height: size * 1.5) : NSRect(x: x, y: y, width: W - x - 20, height: size * 1.5)
        (s as NSString).draw(in: r, withAttributes: a)
    }
    let ink = NSColor(srgbRed: 0.11, green: 0.16, blue: 0.27, alpha: 1)
    let blue = NSColor(srgbRed: 0.11, green: 0.40, blue: 0.85, alpha: 1)
    let grey = NSColor(srgbRed: 0.42, green: 0.47, blue: 0.56, alpha: 1)

    text("VietDict", 34, .bold, ink, x: 0, y: H - 70, center: true)
    text("Từ điển Anh–Việt · Việt–Anh cho macOS", 15, .regular, grey, x: 0, y: H - 98, center: true)

    let arrow = NSBezierPath()
    arrow.move(to: NSPoint(x: 400, y: H - 205)); arrow.line(to: NSPoint(x: 262, y: H - 205))
    arrow.move(to: NSPoint(x: 276, y: H - 196)); arrow.line(to: NSPoint(x: 262, y: H - 205)); arrow.line(to: NSPoint(x: 276, y: H - 214))
    arrow.lineWidth = 3; arrow.lineCapStyle = .round; arrow.lineJoinStyle = .round
    blue.setStroke(); arrow.stroke()
    text("Nhấp đúp để cài đặt", 17, .semibold, ink, x: 412, y: H - 206)
    text("Double-click to install", 13, .regular, grey, x: 412, y: H - 226)

    NSColor(srgbRed: 0.80, green: 0.84, blue: 0.91, alpha: 1).setFill()
    NSRect(x: 40, y: 150, width: W - 80, height: 1).fill()
    text("Bị chặn? System Settings › Privacy & Security › Open Anyway", 12, .medium, grey, x: 0, y: 14, center: true)

    NSGraphicsContext.restoreGraphicsState()
    return rep
}

let tiff = NSImage(size: NSSize(width: W, height: H))
tiff.addRepresentation(render(scale: 1)); tiff.addRepresentation(render(scale: 2))
try! tiff.tiffRepresentation(using: .lzw, factor: 0)!.write(to: URL(fileURLWithPath: out))
