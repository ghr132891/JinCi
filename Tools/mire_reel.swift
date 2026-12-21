// Build on macOS with xcrun swiftc. Input is a sequence of real UE frames.
import AVFoundation
import CoreGraphics
import CoreVideo
import Foundation
import ImageIO
import CoreImage
import CoreText

// Optional paired review. Keep every source pixel and put the captions
// above both views, outside the game frames and any captured HUD.
let paired = CommandLine.arguments.count > 5
if paired {
    precondition(CommandLine.arguments.count == 9 && CommandLine.arguments[5] == "--compare",
                 "Use --compare beforeDirectory beforeLabel afterLabel")
}
let tileWidth = 1280, tileHeight = 800
let width = paired ? tileWidth * 2 : tileWidth, height = paired ? tileHeight + 80 : tileHeight
let count = CommandLine.arguments.count > 4 ? Int(CommandLine.arguments[4])! : 360
let fps: Int32 = 30
let directory = URL(fileURLWithPath: CommandLine.arguments[1], isDirectory: true)
let output = URL(fileURLWithPath: CommandLine.arguments[2])
let prefix = CommandLine.arguments.count > 3 ? CommandLine.arguments[3] : "Mire"
let bowls = prefix == "Pool" && count == 210
let pondReturn = prefix == "Nizong" && count == 300 // 90 + 90 + 120 frames
let crossings = prefix == "Shequ" && count == 660 // five 90-frame takes + 210 continuous
precondition(count > 0 && (count % 90 == 0 || bowls || pondReturn || crossings),
             "Expected 90-frame shots, 210 frames for Pool or 300 for Nizong or 660 for Shequ")
precondition(!FileManager.default.fileExists(atPath: output.path), "Choose a new output path")
let writer = try AVAssetWriter(outputURL: output, fileType: .mp4)
let settings: [String: Any] = [
    AVVideoCodecKey: AVVideoCodecType.h264, AVVideoWidthKey: width, AVVideoHeightKey: height,
    AVVideoCompressionPropertiesKey: [AVVideoAverageBitRateKey: paired ? 22000000 : 10000000,
        AVVideoExpectedSourceFrameRateKey: Int(fps), AVVideoMaxKeyFrameIntervalKey: Int(fps)]
]
let track = AVAssetWriterInput(mediaType: .video, outputSettings: settings)
let pixels = AVAssetWriterInputPixelBufferAdaptor(assetWriterInput: track, sourcePixelBufferAttributes: [
    kCVPixelBufferPixelFormatTypeKey as String: kCVPixelFormatType_32BGRA,
    kCVPixelBufferWidthKey as String: width, kCVPixelBufferHeightKey as String: height,
    kCVPixelBufferCGImageCompatibilityKey as String: true,
    kCVPixelBufferCGBitmapContextCompatibilityKey as String: true
])
writer.add(track)
precondition(writer.startWriting(), String(describing: writer.error))
writer.startSession(atSourceTime: .zero)
let color = CGColorSpaceCreateDeviceRGB()
func caption(_ value: String, in ctx: CGContext, x: Int, accent: Bool) {
    let font = CTFontCreateWithName("PingFangSC-Medium" as CFString, 34, nil)
    let ink = accent ? CGColor(red: 0.67, green: 0.91, blue: 0.82, alpha: 1) :
                       CGColor(red: 0.92, green: 0.90, blue: 0.84, alpha: 1)
    let text = NSAttributedString(string: value, attributes: [
        NSAttributedString.Key(kCTFontAttributeName as String): font,
        NSAttributedString.Key(kCTForegroundColorAttributeName as String): ink
    ])
    let line = CTLineCreateWithAttributedString(text)
    ctx.textMatrix = .identity
    ctx.textPosition = CGPoint(x: x + 36, y: tileHeight + 27)
    CTLineDraw(line,ctx)
}
func sourceFrame(_ dir: URL, _ i: Int) -> CGImage {
    let url = dir.appendingPathComponent(prefix + String(format: bowls ? "_%03d.png" : "_%04d.png", i))
    let src = CGImageSourceCreateWithURL(url as CFURL, nil)!
    let image = CGImageSourceCreateImageAtIndex(src, 0, nil)!
    precondition(image.width == tileWidth && image.height == tileHeight, url.lastPathComponent)
    return image
}
func time(_ i: Int) -> CMTime { CMTime(value: Int64(i), timescale: fps) }
for i in 0..<count {
    autoreleasepool {
        let image = sourceFrame(directory,i)
        let deadline = Date().addingTimeInterval(30)
        while !track.isReadyForMoreMediaData {
            precondition(writer.status == .writing && Date() < deadline, String(describing: writer.error))
            Thread.sleep(forTimeInterval: 0.002)
        }
        var frame: CVPixelBuffer?
        precondition(CVPixelBufferPoolCreatePixelBuffer(nil, pixels.pixelBufferPool!, &frame) == kCVReturnSuccess)
        let buffer = frame!
        precondition(CVPixelBufferLockBaseAddress(buffer, []) == kCVReturnSuccess)
        let ctx = CGContext(data: CVPixelBufferGetBaseAddress(buffer), width: width, height: height,
            bitsPerComponent: 8, bytesPerRow: CVPixelBufferGetBytesPerRow(buffer), space: color,
            bitmapInfo: CGBitmapInfo.byteOrder32Little.rawValue | CGImageAlphaInfo.premultipliedFirst.rawValue)!
        let tile = CGRect(x: 0, y: 0, width: tileWidth, height: tileHeight)
        if paired {
            let before = URL(fileURLWithPath: CommandLine.arguments[6], isDirectory: true)
            ctx.draw(sourceFrame(before,i), in: tile)
            ctx.setFillColor(red: 0.055, green: 0.085, blue: 0.095, alpha: 1)
            ctx.fill(CGRect(x: 0, y: tileHeight, width: width, height: height - tileHeight))
            caption(CommandLine.arguments[7], in: ctx, x: 0, accent: false)
            caption(CommandLine.arguments[8], in: ctx, x: tileWidth, accent: true)
        }
        ctx.draw(image, in: paired ? tile.offsetBy(dx: tile.width, dy: 0) : tile)
        ctx.flush()
        CVPixelBufferUnlockBaseAddress(buffer, [])
        precondition(pixels.append(buffer, withPresentationTime: time(i)), String(describing: writer.error))
    }
}
writer.endSession(atSourceTime: time(count))
track.markAsFinished()
let done = DispatchSemaphore(value: 0)
writer.finishWriting { done.signal() }
precondition(done.wait(timeout: .now() + 60) == .success && writer.status == .completed, String(describing: writer.error))

// Check the encoded stream and save a decoded preview for each camera.
let movie = AVURLAsset(url: output)
let reader = try AVAssetReader(asset: movie)
let source = movie.tracks(withMediaType: .video)[0]
precondition(source.naturalSize == CGSize(width: width, height: height))
precondition(abs(movie.duration.seconds - time(count).seconds) < 0.001)
let video = AVAssetReaderTrackOutput(track: source, outputSettings: [
    kCVPixelBufferPixelFormatTypeKey as String: kCVPixelFormatType_32BGRA
])
reader.add(video)
precondition(reader.startReading())
let ci = CIContext()
var frames = 0
while let sample = video.copyNextSampleBuffer() {
    precondition(CMTimeCompare(CMSampleBufferGetPresentationTimeStamp(sample), time(frames)) == 0)
    if paired ? [38,62,155,173].contains(frames) : frames % 90 == 45 {
        let file = directory.appendingPathComponent((paired ? "paired-" : "decoded-") + "\(frames).png")
        let image = CIImage(cvPixelBuffer: CMSampleBufferGetImageBuffer(sample)!)
        try ci.writePNGRepresentation(of: image, to: file, format: .RGBA8, colorSpace: color)
    }
    frames += 1
}
precondition(reader.status == .completed && frames == count)
print("Verified", frames, "frames at", fps, "fps,", movie.duration.seconds, "seconds", output.path)
