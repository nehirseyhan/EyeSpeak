// DO NOT EDIT ----------------
import SwiftUI
import UIKit
import ARKit

struct ARView: UIViewControllerRepresentable {
    var onFacePositionUpdate: (simd_float4x4) -> Void  // Add a callback
    
    var onFacePositionUpdate: (simd_float4x4) -> Void

    class ARViewController: UIViewController, ARSCNViewDelegate {
        var sceneView: ARSCNView!
        
        var onFacePositionUpdate: (simd_float4x4) -> Void  // Store the callback
        
        var onFacePositionUpdate: (simd_float4x4) -> Void

        init(onFacePositionUpdate: @escaping (simd_float4x4) -> Void) {
            self.onFacePositionUpdate = onFacePositionUpdate
            super.init(nibName: nil, bundle: nil)
        }
        

        required init?(coder: NSCoder) {
            fatalError("init(coder:) has not been implemented")
        }
        

        override func viewDidLoad() {
            super.viewDidLoad()
            
            // Initialize ARSCNView
            sceneView = ARSCNView(frame: view.bounds)
            sceneView.delegate = self
            sceneView.autoenablesDefaultLighting = true
            sceneView.debugOptions = [.showFeaturePoints, .showWorldOrigin]
            view.addSubview(sceneView)
            
            // Set up AR configuration
            let configuration = ARFaceTrackingConfiguration()
            sceneView.session.run(configuration)
        }
        

        override func viewWillDisappear(_ animated: Bool) {
            super.viewWillDisappear(animated)
            sceneView.session.pause()
        }
        
        // ARSCNViewDelegate method

        func renderer(_ renderer: SCNSceneRenderer, didUpdate node: SCNNode, for anchor: ARAnchor) {
            guard let faceAnchor = anchor as? ARFaceAnchor else { return }
            
            let faceTransform = faceAnchor.transform
            
            // Calling the callback with the updated face position
            onFacePositionUpdate(faceTransform)
        }
    }
    

    func makeUIViewController(context: Context) -> ARViewController {
        return ARViewController(onFacePositionUpdate: onFacePositionUpdate)
    }
    
    func updateUIViewController(_ uiViewController: ARViewController, context: Context) {
        // You can use this function if you want to update the view controller dynamically
    }

    func updateUIViewController(_ uiViewController: ARViewController, context: Context) {}
}
// -------------------------

import Combine

let height = UIScreen.main.bounds.size.height

let delta_time = 0.05
let constant1 = Float(99)
let constant2 = Float(1)

let timer2 = Timer.publish(every: TimeInterval(delta_time), on: .main, in: .common).autoconnect()

let position2 = CGPoint(x: width/2, y: 0)
let position3 = CGPoint(x: width/2, y: height/2)

func getFileURL() -> URL {
    let fileManager = FileManager.default
    let documentsDirectory = fileManager.urls(for: .documentDirectory, in: .userDomainMask).first!
    return documentsDirectory.appendingPathComponent("faceTransformation.dat")
}

func getFileSize(fileURL: URL) -> String? {
    do {
        let resourceValues = try fileURL.resourceValues(forKeys: [.fileSizeKey])
        if let fileSize = resourceValues.fileSize {
            let formatter = ByteCountFormatter()
            formatter.countStyle = .file
            return formatter.string(fromByteCount: Int64(fileSize))
        }
    } catch {
        print("Error retrieving file size: \(error)")
    }
    return nil
}

func countDataEntries(fileURL: URL) -> Int? {
    do {
        let fileSize = try FileManager.default.attributesOfItem(atPath: fileURL.path)[.size] as? Int ?? 0
        let entrySize = MemoryLayout<simd_float4x4>.size + MemoryLayout<Double>.size
        return fileSize / entrySize
    } catch {
        print("Error retrieving file attributes: \(error)")
    }
    return nil
}

func clearFileContent(fileURL: URL) {
        do {
            try FileManager.default.removeItem(at: fileURL)
            print("File content cleared.")
        } catch {
            print("Error clearing file content: \(error)")
        }
    }


struct CalibratorDatum {
    var transformation: simd_float4x4 = simd_float4x4()
    var time = CACurrentMediaTime()
    @State private var p_button = position0
    @State private var p_text = position1
    @State private var p_calibrator = position3
    
    @State private var acceleration = SIMD2<Float>()
    @State private var velocity = SIMD2<Float>()
    @State private var position = SIMD2<Float>()
    

    @State private var time = 0.0
    
    @State private var main_text = "Welcome to the calibration UI!"
    @State private var ft_text = ""
    @State private var oft_text = ""
    @State private var fileSizeText: String = "File Size: N/A"
    @State private var entryCountText: String = "Number of Entries: N/A"
    
    @State private var faceTransformation = simd_float4x4()
    @State private var oldFaceTransformation = simd_float4x4()
    

    @State private var ft = CalibratorDatum()
    @State private var oft = CalibratorDatum()

   
    @State private var isCalibrating = false
    @State private var cornerIndex = 0
   
    @State private var showCalibrateButton = true

    
    @State private var session: ARSession = ARSession()
    
    @State private var instructionStartTime: Double? = nil
  
    @State private var calibrationSequenceStarted = false

    @State private var topLeftData: CalibratorDatum? = nil
    @State private var topRightData: CalibratorDatum? = nil
    @State private var bottomLeftData: CalibratorDatum? = nil
    @State private var bottomRightData: CalibratorDatum? = nil

    let corners: [CGPoint] = [
        CGPoint(x: 30, y: 30),
        CGPoint(x: width - 30, y: 30),
        CGPoint(x: 30, y: height - 30),
        CGPoint(x: width - 30, y: height - 30)
    ]

    var body: some View {
        ZStack {
            ARView(onFacePositionUpdate: { newPosition in
                let fileURL = getFileURL()
                
                var datum = Data()
                withUnsafeBytes(of: ft.transformation) { bytes in
                    datum.append(contentsOf: bytes)
                    withUnsafeBytes(of: ft.time) { bytes in
                        datum.append(contentsOf: bytes)
                    }
                    
                    // Appending to the file
                    do {
                        let fileHandle = try FileHandle(forWritingTo: fileURL)
                        fileHandle.seekToEndOfFile() // Move the file pointer to the end
                        fileHandle.write(datum)
                        fileHandle.closeFile()
                        //print("Matrix appended successfully.")
                    } catch {
                        print("Error appending matrix: \(error)")
                    }
                    
                    do {
                        let dataRead = try Data(contentsOf: fileURL)

                        var offset = 0
                        while offset + MemoryLayout<simd_float4x4>.size + MemoryLayout<Double>.size <= dataRead.count {
                            let matrixData = dataRead.subdata(in: offset..<(offset + MemoryLayout<simd_float4x4>.size))
                            let timeData = dataRead.subdata(in: (offset + MemoryLayout<simd_float4x4>.size)..<(offset + MemoryLayout<simd_float4x4>.size + MemoryLayout<Double>.size))

                            matrixData.withUnsafeBytes { (pointer: UnsafeRawBufferPointer) in
                                if let baseAddress = pointer.baseAddress {
                                    _ = memcpy(&oft.transformation, baseAddress, MemoryLayout<simd_float4x4>.size)
                                }
                            }

                            timeData.withUnsafeBytes { (pointer: UnsafeRawBufferPointer) in
                                if let baseAddress = pointer.baseAddress {
                                    _ = memcpy(&oft.time, baseAddress, MemoryLayout<Double>.size)
                                }
                            }

                            print("Old face transformation loaded.")
                            
                            // Move the offset to the next chunk of data
                            offset += MemoryLayout<simd_float4x4>.size + MemoryLayout<Double>.size
                        }

                    } catch {
                        print("Error loading old face transformation: \(error)")
                    }

                    
                    ft.transformation = newPosition
                    ft.time = CACurrentMediaTime()
                }
                oft = ft
                ft.transformation = newPosition
                ft.time = CACurrentMediaTime()
            })
            .edgesIgnoringSafeArea(.all)
            .onAppear(perform: {
                p_calibrator.x += 1
            })
            

            VStack {
                Circle()
                    .frame(width: 22, height: 22)
                    .position(p_calibrator)
                    .gesture(
                        DragGesture()
                            .onChanged { value in
                                p_calibrator = value.location
                            }
                    )

                Circle()
                    .frame(width: 55, height: 55)
                    .position(p_button)
                    .foregroundColor(.blue)
                    .gesture(
                        TapGesture()
                            .onEnded {
                                p_calibrator.x = CGFloat.random(in: 0..<width)
                                p_calibrator.y = CGFloat.random(in: 0..<height)
                            }
                    )
                

                Text(main_text)
                    .position(position2)
                //.font(.system(size: 11))
                    .frame(minWidth: 0, maxWidth: 999, minHeight: 0, maxHeight: 999)
                Text(ft_text)
                    .font(.system(size: 14))
                    .foregroundColor(.white)
                    .position(CGPoint(x: 300, y: 100))
                Text(oft_text)
                    .font(.system(size: 14))
                    .foregroundColor(.white)
                    .position(CGPoint(x: 300, y: 100))
                
                HStack {
                    Text(fileSizeText)
                    Text(entryCountText)
                }
                .padding()

                Button(action: {
                    clearFileContent(fileURL: getFileURL())
                }) {
                    Text("Clear File Content")
                        .padding()
                        .background(Color.red)
                        .foregroundColor(.white)
                        .cornerRadius(8)
                
                if showCalibrateButton {
                    Button("Calibrate") {
                       
                        instructionStartTime = time
                        showCalibrateButton = false
                    }
                    .padding()
                    .background(Color.blue)
                    .foregroundColor(.white)
                    .cornerRadius(10)
                }
                .padding()
            }
            .ignoresSafeArea()
            .onReceive(timer2, perform: { _ in
                time += delta_time
                
                updateTextForTime()
                
                ft_text = "Current Face Transformation:\n\(ft.transformation.columns.0.x) \(ft.transformation.columns.0.y) \(ft.transformation.columns.0.z) \(ft.transformation.columns.0.w) \n\(ft.transformation.columns.1.x) \(ft.transformation.columns.1.y) \(ft.transformation.columns.1.z) \(ft.transformation.columns.1.w) \n\(ft.transformation.columns.2.x) \(ft.transformation.columns.2.y) \(ft.transformation.columns.2.z) \(ft.transformation.columns.2.w) \n\(ft.transformation.columns.3.x) \(ft.transformation.columns.3.y) \(ft.transformation.columns.3.z) \(ft.transformation.columns.3.w) \n \(ft.time)"
                oft_text = "Old Face Transformation:\n\(oft.transformation.columns.0.x) \(oft.transformation.columns.0.y) \(oft.transformation.columns.0.z) \(oft.transformation.columns.0.w) \n\(oft.transformation.columns.1.x) \(oft.transformation.columns.1.y) \(oft.transformation.columns.1.z) \(oft.transformation.columns.1.w) \n\(oft.transformation.columns.2.x) \(oft.transformation.columns.2.y) \(oft.transformation.columns.2.z) \(oft.transformation.columns.2.w) \n\(oft.transformation.columns.3.x) \(oft.transformation.columns.3.y) \(oft.transformation.columns.3.z) \(oft.transformation.columns.3.w) \n \(oft.time)"
                
                let fileURL = getFileURL()
                if let sizeText = getFileSize(fileURL: fileURL) {
                    fileSizeText = "File Size: \(sizeText)"
                }
                if let count = countDataEntries(fileURL: fileURL) {
                    entryCountText = "Number of Entries: \(count)"

                if let start = instructionStartTime, !calibrationSequenceStarted {
                    updateTextForTime(startTime: start)
                }
            })
            .background(Color(.black))

            if !isCalibrating,
               topLeftData != nil,
               topRightData != nil,
               bottomLeftData != nil,
               bottomRightData != nil {
                VStack(alignment: .leading, spacing: 10) {
                    Text("Captured Corner Data:")
                        .font(.headline)
                        .foregroundColor(.white)
                    Text("Top Left:\n\(matrixToString(topLeftData!.transformation))")
                        .foregroundColor(.white)
                    Text("Top Right:\n\(matrixToString(topRightData!.transformation))")
                        .foregroundColor(.white)
                    Text("Bottom Left:\n\(matrixToString(bottomLeftData!.transformation))")
                        .foregroundColor(.white)
                    Text("Bottom Right:\n\(matrixToString(bottomRightData!.transformation))")
                        .foregroundColor(.white)
                }
                .padding()
                .background(Color.black.opacity(0.7))
                .cornerRadius(10)
                .padding()
            }
        }
    }
    
    func updateTextForTime() {
        let context_time = 5
        
        if time < delta_time {} else if time > 5 && time <= 5 + delta_time {

    func updateTextForTime(startTime: Double) {
        let elapsed = time - startTime

        if elapsed > 0 && elapsed <= delta_time {
            main_text = "This is the initial calibration phase of iSpeak."
        } else if time > 10 && time <= 10 + delta_time {
            main_text = "In this phase, program will collect data about and then analyze how you use your eyes and head when you are gazing towards specific positions on the screen."
        } else if time > 15 && time <= 15 + delta_time {
        } else if elapsed > 5 && elapsed <= 5 + delta_time {
            main_text = "In this phase, the program will collect data about how you use your eyes and head when gazing towards specific positions on the screen."
        } else if elapsed > 10 && elapsed <= 10 + delta_time {
            main_text = "There will be a count-down, and then no text will be displayed until the calibration ends. It will take not more than a minute."
        } else if time > 20 && time <= 20 + delta_time {
            main_text = "There will be a count-down, and then no text will be displayed until the calibration ends. It will take not more than a minute."
        } else if time > 28 && time <= 29 + delta_time {
            main_text = String(round(29 - time))
        } else if time > 30 && time <= 30 + delta_time {
        } else if elapsed > 15 && !calibrationSequenceStarted {
            main_text = ""
            calibrationSequenceStarted = true
            startCalibrationSequence()
        }
    }
    
    func moveBall() {
        let errorx = Float(width/2 - p_calibrator.x)/Float(width)
        let errory = Float(height/2 - p_calibrator.y)/Float(height)
        let vel_error = Float(velocity.x.magnitude + velocity.y.magnitude)
        
        acceleration.x = (Float(width/2 - p_calibrator.x) / Float(width) + Float.random(in: -constant2..<constant2)) * constant1
        acceleration.y = (Float(height/2 - p_calibrator.y) / Float(height) + Float.random(in: -constant2..<constant2)) * constant1
        velocity += acceleration * Float(delta_time)
        p_calibrator.x += CGFloat(velocity.x * Float(delta_time))
        p_calibrator.y += CGFloat(velocity.y * Float(delta_time))


    func startCalibrationSequence() {
        isCalibrating = true

        guard cornerIndex < corners.count else {
            isCalibrating = false
            main_text = "Calibration Complete!"
            return
        }

        withAnimation(.linear(duration: 2.0)) {
            p_calibrator = corners[cornerIndex]
        }

        DispatchQueue.main.asyncAfter(deadline: .now() + 3.0) {
            let capturedData = ft
            switch cornerIndex {
            case 0: topLeftData = capturedData
            case 1: topRightData = capturedData
            case 2: bottomLeftData = capturedData
            case 3: bottomRightData = capturedData
            default: break
            }

            cornerIndex += 1
            if cornerIndex < corners.count {
                DispatchQueue.main.asyncAfter(deadline: .now() + 0.5) {
                    startCalibrationSequence()
                }
            } else {
                isCalibrating = false
                main_text = "Calibration Complete!"
            }
        }
    }

    func matrixToString(_ matrix: simd_float4x4) -> String {
        let row0 = "[\(matrix.columns.0.x), \(matrix.columns.0.y), \(matrix.columns.0.z), \(matrix.columns.0.w)]"
        let row1 = "[\(matrix.columns.1.x), \(matrix.columns.1.y), \(matrix.columns.1.z), \(matrix.columns.1.w)]"
        let row2 = "[\(matrix.columns.2.x), \(matrix.columns.2.y), \(matrix.columns.2.z), \(matrix.columns.2.w)]"
        let row3 = "[\(matrix.columns.3.x), \(matrix.columns.3.y), \(matrix.columns.3.z), \(matrix.columns.3.w)]"
        return "\(row0)\n\(row1)\n\(row2)\n\(row3)"
    }
}
