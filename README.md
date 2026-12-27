# 🚦 Vehicle Tracking & Overspeed Detection System

<div align="center">

![Python](https://img.shields.io/badge/Python-3.10+-blue?style=for-the-badge&logo=python)
![YOLOv8](https://img.shields.io/badge/YOLOv8-Ultralytics-red?style=for-the-badge)
![OpenCV](https://img.shields.io/badge/OpenCV-Computer%20Vision-green?style=for-the-badge&logo=opencv)
![Firebase](https://img.shields.io/badge/Firebase-Realtime%20DB-orange?style=for-the-badge&logo=firebase)
![License](https://img.shields.io/badge/License-MIT-purple?style=for-the-badge)

### 🚗 Real-Time Multi-Class Vehicle Detection, Tracking, Counting & Speed Monitoring

*Detect • Track • Count • Estimate Speed • Flag Overspeeding*

</div>

---

## 📖 Overview

**Vehicle Tracking & Overspeed Detection System** is a real-time highway traffic monitoring application built with **YOLOv8**, **OpenCV**, and optional **Firebase Realtime Database** integration.

It detects and tracks multiple vehicle classes (`car`, `bus`, `truck`, `motorcycle`), counts **entering** and **leaving** traffic across virtual lines, estimates **vehicle speed (`km/h`)**, and highlights **only overspeeding vehicles in bright red** inside a clean, semi-transparent HUD interface.

---

## ✨ Key Features

- **Real-Time Multi-Class Detection (YOLOv8):** Detects `car`, `bus`, `truck`, and `motorcycle` using `yolov8s.pt`.
- **Border-Only Color-Coded Bounding Boxes:** Clean unfilled rectangles colored by class:
  - 🔵 **Car:** Cyan-Blue `(255, 200, 0)`
  - 🟠 **Bus:** Orange `(0, 165, 255)`
  - 🟣 **Truck:** Purple `(220, 80, 220)`
  - 🟢 **Bike (Motorcycle):** Bright Green `(120, 255, 60)`
  - 🔴 **Overspeeding (Any Class):** Pure Red `(0, 0, 255)` with thicker border and `!` alert tag
- **Speed Estimation & Overspeed Alert:** Measures travel time between the two counting lines (`cy1` and `cy2`) using video FPS and `ZONE_DISTANCE_METERS`. Any vehicle exceeding `SPEED_LIMIT_KMH` is flagged in **red** and counted in the top-center `LIMIT | OVERSPEED` badge.
- **Modern Semi-Transparent HUD:**
  - Top-left card: **Entering** vehicle counts by class
  - Top-center pill: **Speed Limit & Overspeed** live counter
  - Top-right card: **Leaving** vehicle counts by class
  - Bottom-right badge: `Authorized by: Oishi`
- **Optional Firebase Integration:** Ready to sync live counts to Firebase Realtime Database (commented out by default so the app runs offline out of the box).

---

## 🎥 Demo Video

<div align="center">

[![Watch Vehicle Tracking & Overspeed Detection Demo](screenshots/03_overspeed_alert.jpg)](https://github.com/AtiaAbk/atiaoishi/blob/main/public/projects/vehicle-tracking-system/demo.mp4)

**[▶ Watch Full Demo Video (MP4 — 960×540, H.264)](https://raw.githubusercontent.com/AtiaAbk/atiaoishi/main/public/projects/vehicle-tracking-system/demo.mp4)** · **[View on GitHub](https://github.com/AtiaAbk/atiaoishi/blob/main/public/projects/vehicle-tracking-system/demo.mp4)**

</div>

> *The compressed demo video is hosted in the [Portfolio repository (`AtiaAbk/atiaoishi`)](https://github.com/AtiaAbk/atiaoishi/blob/main/public/projects/vehicle-tracking-system/demo.mp4) to keep this repository lightweight.*

---

## 📸 Output Screenshots & Step-by-Step Evaluation

### 1. Initial Detection & Line Setup
![Initial Detection](screenshots/01_detection_start.jpg)

### 2. Multi-Vehicle Tracking & Live Speed Estimation
![Speed Tracking](screenshots/02_speed_tracking.jpg)

### 3. Overspeed Alert (Red Highlight Reserved for Overspeeding Vehicles)
![Overspeed Alert](screenshots/03_overspeed_alert.jpg)

### 4. Mid-Run Multi-Class Counting & Highway Flow
![Mid-Run Multi-Class](screenshots/04_multi_class_mid.jpg)

### 5. Final Summary Counts
![Final Summary](screenshots/05_final_summary.jpg)

---

## 📊 Evaluation Summary (Sample Highway Video)

Tested on a 4K highway traffic video (`tf.mp4`, resized to `1020x500` for real-time processing, processing every 3rd frame):

| Metric | Value |
|---|---|
| Input video frames | `4,517` (`29.97 FPS`) |
| Processed frames (1 in 3) | `1,503` |
| End-to-end processing time | `64.68 s` (~`23.24 FPS` effective) |
| Entering counts | **Car:** `25`, **Bus:** `0`, **Truck:** `1`, **Bike:** `0` |
| Leaving counts | **Car:** `52`, **Bus:** `0`, **Truck:** `4`, **Bike:** `0` |
| Total vehicles with speed measured | `82` |
| Configured speed limit | `80 km/h` (`ZONE_DISTANCE_METERS = 4.5`) |
| Average estimated speed | `83.1 km/h` (range: `12.4 – 161.8 km/h`) |
| Flagged overspeeding (`> 80 km/h`) | `67` |

> **Calibration Note:** Single-camera speed estimates depend on the real-world distance between `cy1` and `cy2`. Tune `ZONE_DISTANCE_METERS` and `SPEED_LIMIT_KMH` at the top of `main.py` to match your camera geometry and road speed limit.

---

## 📂 Project Structure

```text
Vehicle-Tracking-System/
├── main.py              # Detection, tracking, speed estimation, overspeed alerts & HUD
├── tracker.py           # Centroid-based multi-object tracker
├── coco.txt             # COCO class label names
├── yolov8s.pt           # Pre-trained YOLOv8s weights
├── requirement.txt      # Python dependencies
├── screenshots/         # Evaluation & README screenshots
├── .gitignore
├── LICENSE
└── README.md
```

---

## ⚙️ Installation & Usage

### 1. Clone the repository

```bash
git clone https://github.com/AtiaAbk/Vehicle-Tracking-System.git
cd Vehicle-Tracking-System
```

### 2. Create a virtual environment & install dependencies

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirement.txt
```

### 3. Add an input video & run

Place your traffic video as `tf.mp4` in the project root (or uncomment `cap = cv2.VideoCapture(0)` in `main.py` to use a webcam), then run:

```bash
python main.py
```

Press **`Esc`** or **`q`** to close the window.

### 4. Tuning Speed Calibration

At the top of `main.py`:

```python
ZONE_DISTANCE_METERS = 4.5   # Real-world distance (m) between cy1 and cy2
SPEED_LIMIT_KMH = 80.0       # Speed threshold for red overspeed marking
```

---

## 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| Ultralytics YOLOv8 (`yolov8s.pt`) | Real-time vehicle detection |
| OpenCV | Video processing, bounding boxes, HUD rendering |
| Custom Tracker (`tracker.py`) | Persistent ID tracking |
| Pandas / NumPy | Detection data handling |
| Firebase Admin (optional) | Cloud realtime database sync |

---

## 👩‍💻 Author

**Atia Sanjida (Oishi)**  
Information & Communication Engineering (ICE), BAUET  
GitHub: [https://github.com/AtiaAbk](https://github.com/AtiaAbk)

---

## 🙏 Acknowledgments

Special thanks to **Masum Billah** for his guidance and advisory support on the original project foundation.

---

## 📜 License

This project is licensed under the **MIT License** — see [LICENSE](LICENSE) for details.
