// Build on macOS with xcrun swiftc. Input is a sequence of real UE frames.
import AVFoundation
import CoreGraphics
import CoreVideo
import Foundation
import ImageIO
import CoreImage

let width = 1280, height = 800
let count = CommandLine.arguments.count > 4 ? Int(CommandLine.arguments[4])! : 360
precondition(count > 0 && count % 90 == 0, "Each shot is 90 frames")
let fps: Int32 = 30
let directory = URL(fileURLWithPath: CommandLine.arguments[1], isDirectory: true)
let output = URL(fileURLWithPath: CommandLine.arguments[2])
let prefix = CommandLine.arguments.count > 3 ? CommandLine.arguments[3] : "Mire"
precondition(!FileManager.default.fileExists(atPath: output.path), "Choose a new output path")
let writer = try AVAssetWriter(outputURL: output, fileType: .mp4)
let settings: [String: Any] = [
    AVVideoCodecKey: AVVideoCodecType.h264, AVVideoWidthKey: width, AVVideoHeightKey: height,
    AVVideoCompressionPropertiesKey: [AVVideoAverageBitRateKey: 10000000,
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
func time(_ i: Int) -> CMTime { CMTime(value: Int64(i), timescale: fps) }
for i in 0..<count {
    autoreleasepool {
        let url = directory.appendingPathComponent(prefix + String(format: "_%04d.png", i))
        let src = CGImageSourceCreateWithURL(url as CFURL, nil)!
        let image = CGImageSourceCreateImageAtIndex(src, 0, nil)!
        precondition(image.width == width && image.height == height, url.lastPathComponent)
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
        ctx.draw(image, in: CGRect(x: 0, y: 0, width: width, height: height))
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
    if frames % 90 == 45 {
        let file = directory.appendingPathComponent("decoded-\(frames).png")
        let image = CIImage(cvPixelBuffer: CMSampleBufferGetImageBuffer(sample)!)
        try ci.writePNGRepresentation(of: image, to: file, format: .RGBA8, colorSpace: color)
    }
    frames += 1
}
precondition(reader.status == .completed && frames == count)
print("Verified", frames, "frames at", fps, "fps,", movie.duration.seconds, "seconds", output.path)
