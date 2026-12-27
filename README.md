# 🚦 Vehicle Tracking & Overspeed Detection

<div align="center">

![Python](https://img.shields.io/badge/Python-3.10+-blue?style=for-the-badge&logo=python)
![YOLOv8](https://img.shields.io/badge/YOLOv8-Ultralytics-red?style=for-the-badge)
![OpenCV](https://img.shields.io/badge/OpenCV-Computer%20Vision-green?style=for-the-badge&logo=opencv)
![License](https://img.shields.io/badge/License-MIT-purple?style=for-the-badge)

Real-time vehicle detection, tracking, counting, speed estimation, and overspeed red alerts using **YOLOv8** and **OpenCV**.

</div>

---

## Screenshots

| Multi-Class Detection | Speed & Overspeed Alert | Final Counts |
| :---: | :---: | :---: |
| ![Multi-Class Detection](screenshots/02_speed_tracking.jpg) | ![Overspeed Alert](screenshots/03_overspeed_alert.jpg) | ![Final Summary](screenshots/05_final_summary.jpg) |

---

## Features

- Detects & tracks `car`, `bus`, `truck`, and `motorcycle` (`yolov8s.pt`)
- Counts **Entering** and **Leaving** traffic across two virtual lines (`cy1`, `cy2`)
- Border-only boxes colored by class (`Car`: cyan-blue, `Bus`: orange, `Truck`: purple, `Bike`: green)
- Estimates speed (`km/h`) and highlights **only overspeeding vehicles** in **red** (`!`)
- Clean semi-transparent HUD with optional Firebase Realtime Database sync

---

## Quick Start

```bash
git clone https://github.com/AtiaAbk/Vehicle-Tracking-System.git
cd Vehicle-Tracking-System

python3 -m venv .venv
source .venv/bin/activate
pip install -r requirement.txt

python main.py
```

Press **`Esc`** or **`q`** to exit. The sample video `tf.mp4` is included in the repo root.

---

## Configuration (`main.py`)

| Variable | Default | Description |
| :--- | :--- | :--- |
| `ZONE_DISTANCE_METERS` | `4.5` | Real-world distance (m) between `cy1` and `cy2` |
| `SPEED_LIMIT_KMH` | `80.0` | Speed threshold for red overspeed alert |
| `AUTHOR_NAME` | `"Oishi"` | Name shown in the bottom-right badge |
| `cap` | `cv2.VideoCapture('tf.mp4')` | Switch to `cv2.VideoCapture(0)` for webcam |

> *Firebase sync is commented out in `main.py` so the app runs offline out of the box.*

---

## Author & License

**Atia Sanjida (Oishi)** — [GitHub](https://github.com/AtiaAbk)  
Licensed under the [MIT License](LICENSE).
