# Eye Gaze Tracking System

A graduation project that tracks eye movements and maps them to screen coordinates using computer vision and machine learning.

## What This Project Does

This system predicts where you're looking on a screen by tracking your eye movements. It combines:
- ARKit face tracking on iOS to collect calibration data
- MediaPipe for real-time eye position detection
- Machine learning models (Random Forest and Polynomial Regression) to map gaze to screen coordinates

## Project Structure

```
├── ios/
│   └── app.swift                 # iOS calibration interface
├── models/
│   ├── randomforest.py          # Random Forest model training
│   └── mappingml.py             # Polynomial regression training
├── tracking/
│   ├── mapping_2eyes.py         # Real-time tracking with both eyes
│   └── mapping_5_point.py       # Five-point iris tracking
├── data/
│   └── data2.json               # Training data (not included in repo)
├── requirements.txt
└── README.md
```

## Features

**iOS Calibration App**
- Uses ARKit to track face position and orientation
- Guides users through a calibration sequence at screen corners
- Saves calibration data for model training

**Machine Learning Models**
- Random Forest Regressor with grid search optimization
- Polynomial feature expansion for non-linear relationships
- Automatic outlier detection and removal
- Saves trained models for later use

**Real-time Tracking**
- Detects iris position using MediaPipe Face Mesh
- Adjusts for depth to improve accuracy
- Works with standard webcams

## Requirements

**Python (version 3.7+)**
```
pandas
numpy
scikit-learn
matplotlib
opencv-python
mediapipe
joblib
```

**iOS Development**
- iPhone X or newer (needs TrueDepth camera)
- Xcode 12 or later
- Swift 5+

## Getting Started

### Installation

Clone this repository and install Python dependencies:

```bash
git clone https://github.com/yourusername/eye-gaze-tracking.git
cd eye-gaze-tracking

# Create a virtual environment (recommended)
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### Running the iOS Calibration App

1. Open `ios/app.swift` in Xcode
2. Connect an iPhone with Face ID capability
3. Build and run the app
4. Follow the on-screen calibration instructions
5. Calibration data is saved to `faceTransformation.dat`

### Training the Models

After collecting calibration data:

```bash
# Train Random Forest model
python models/randomforest.py

# Or train Polynomial Regression model
python models/mappingml.py
```

Both scripts will output model performance metrics and save the trained model.

### Real-time Tracking

Run one of the tracking scripts:

```bash
# Two-eye tracking
python tracking/mapping_2eyes.py

# Five-point tracking
python tracking/mapping_5_point.py
```

Press 'q' to quit the tracking window.

## Configuration

You can adjust screen dimensions in the tracking scripts:

```python
SCREEN_WIDTH = 1920
SCREEN_HEIGHT = 1200
```

For model training, hyperparameters can be modified in the grid search:

```python
param_grid = {
    "rf__n_estimators": [100, 200, 300],
    "rf__max_depth": [5, 10, 20, None],
    "rf__max_features": ["auto", "sqrt"]
}
```

## How It Works

**Data Collection**: The iOS app guides you to look at specific points on the screen while recording face tracking data from ARKit.

**Feature Engineering**: Raw gaze coordinates and pupil positions are processed into features like gaze mean, gaze difference, and 3D pupil coordinates.

**Model Training**: Machine learning models learn the relationship between face/eye features and actual screen positions.

**Prediction**: In real-time, the trained model predicts screen coordinates based on live camera input.

## Data Format

Training data is structured as JSON:

```json
[
  {
    "left_gaze": [x, y],
    "right_gaze": [x, y],
    "left_pupil_world_coord": [x, y, z],
    "right_pupil_world_coord": [x, y, z],
    "mouse_position": [x, y]
  }
]
```

## Team and Acknowledgments

**Team Members**: Alp Beysir, Ahmet Umut AKKAŞ, Nehir Seyhan, Yahya Alp AKÇAY, Burak UÇAR 

**Sponsored by**: Otsimo

**Institution**: Middle East Technical University

**Supervisor**: Hakan Yıldız

We built this project on top of excellent open-source tools:
- Apple ARKit for face tracking
- Google MediaPipe for facial landmarks
- scikit-learn for machine learning

## License

MIT License - see LICENSE file for details.

## Contributing

This is a graduation project, but we welcome suggestions and feedback. Feel free to open an issue or submit a pull request.
