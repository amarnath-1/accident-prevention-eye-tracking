# Accident Prevention System Using Eye Tracking

A real-time driver drowsiness detection system that uses a webcam to monitor eye movements. When the driver's eyes remain closed beyond a threshold, the system triggers an alarm, activates LEDs, displays a warning on an LCD, and uses an ultrasonic sensor to detect nearby obstacles — all controlled through Arduino.


---

## Project Photo

![Project Setup](proj.png)

---

## Circuit Diagram

![Circuit Diagram](diag.png)

---

## How It Works

The system has two parts working together:

**Python (eye_tracking.py)** runs on a laptop with a webcam. It uses dlib to track 68 facial landmarks and calculates the Eye Aspect Ratio (EAR) for both eyes on every frame. When EAR drops below 0.25 and stays there for 1.5 seconds, it sends a signal to the Arduino over USB serial.

**Arduino (arduino_controller.ino)** reads distance from an ultrasonic sensor and monitors for the serial signal from Python. When drowsiness is detected, the buzzer sounds, both LEDs turn on, and the LCD displays a warning message.

```
Webcam
  │
  ▼
Python — calculates EAR every frame
  │
  │  eyes closed > 1.5 sec
  ▼
Arduino (via USB Serial)
  ├── Buzzer ON
  ├── LED1 + LED2 ON
  ├── LCD: "Vehicle coming"
  └── Ultrasonic sensor monitors obstacle distance
```

---

## Hardware Components

| Component | Pin |
|-----------|-----|
| Ultrasonic Sensor (trig) | 9 |
| Ultrasonic Sensor (echo) | 10 |
| Buzzer | 11 |
| LED 1 | 12 |
| LED 2 | 13 |
| LCD (RS, EN, D4, D5, D6, D7) | 7, 8, 4, 5, 6, 3 |

> The pin numbers above match the code exactly. If your hardware is wired differently, update the `#define` values at the top of `arduino_controller.ino` to match your setup before uploading.

## Hardware Customization & Portability
The logic of this system is modular and can be adapted based on your specific components:

Controllers: While written for Arduino Uno, the .ino sketch can be ported to ESP32 or STM32 by updating the pin definitions.

Sensors: The Eye Aspect Ratio (EAR) threshold (0.25) may need calibration depending on your webcam's resolution and lighting conditions.

Modular Design: You can replace the webcam/Python setup with an Infrared (IR) Obstacle Sensor directed at the eyelid for a standalone hardware-only version.

---

## Files

```
accident-prevention-eye-tracking/
├── eye_tracking.py                        ← Python script (runs on laptop)
├── arduino_controller.ino                 ← Arduino sketch (upload to board)
├── requirements.txt                       ← Python libraries
├── proj.png                               ← Project photo
└── diag.png                               ← Circuit diagram
```

> `shape_predictor_68_face_landmarks.dat` is required but not included (100MB). Download it separately — see Setup Step 1.

---

## Setup

### Step 1 — Download the dlib model file

1. Download: `http://dlib.net/files/shape_predictor_68_face_landmarks.dat.bz2`
2. Extract using 7-Zip
3. Place `shape_predictor_68_face_landmarks.dat` in the same folder as `eye_tracking.py`

### Step 2 — Install Python libraries

Open **Command Prompt** and run:
```
pip install opencv-python dlib scipy numpy pyserial
```

> If dlib fails, install Visual Studio Build Tools from `https://visualstudio.microsoft.com/visual-cpp-build-tools/` then retry.

### Step 3 — Upload Arduino sketch

1. Open `arduino_controller.ino` in Arduino IDE
2. Tools → Board → **Arduino Uno**
3. Tools → Port → select your COM port
4. Click **Upload**

### Step 4 — Set your COM port

Open `eye_tracking.py` and update line 6:
```python
COM_PORT = 'COM3'
```
Find your port: Arduino IDE → Tools → Port.

---

## Running

Plug in the Arduino, then in Command Prompt:
```
cd D:\github\project\antisleep
python eye_tracking.py
```

The webcam window shows eye status and EAR value in real time. Press **Q** to quit.

---

## Adjusting Sensitivity

| Setting | Default | Effect |
|---------|---------|--------|
| `EYE_AR_THRESH` | `0.25` | Raise if closed eyes aren't detected, lower if too many false alerts |
| `CLOSED_THRESH` | `1.5` | Seconds before alert fires — lower for faster response |
| `BUZZER_DURATION` | `7` | How long the buzzer stays on |
