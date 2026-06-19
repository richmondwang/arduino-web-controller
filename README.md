# Arduino LED Controller

A web-based LED controller: click a button in the browser, the corresponding LED on your Arduino breadboard lights up.

---

## Project structure

```
arduino-led-controller/
├── web/                        # Flask web application
│   ├── app.py                  # Server + serial communication logic
│   ├── requirements.txt        # Python dependencies
│   ├── .env.example            # Environment variable template
│   ├── templates/
│   │   └── index.html          # Main page
│   └── static/
│       ├── css/style.css
│       └── js/main.js
├── arduino/
│   └── led_controller/
│       └── led_controller.ino  # Arduino sketch
├── .gitignore
├── context.md                  # Project context for AI sessions
└── README.md
```

---

## How it works

```
Browser ──HTTP POST──► Flask (Python) ──Serial (USB)──► Arduino ──► LED
```

1. You click a button on the web page.
2. The browser sends a `POST /api/led/<color>` request to the Flask server.
3. Flask writes a short command (`G1`, `G0`, `R1`, `R0`) over the USB serial connection.
4. The Arduino reads the command and drives the corresponding LED pin HIGH or LOW.
5. LED state is stored in a signed browser cookie (Flask session) so the page reflects the correct state after a refresh.

---

## Hardware setup

### Parts needed

| Part | Quantity |
|------|----------|
| Arduino Uno (or any board with digital I/O) | 1 |
| Green LED | 1 |
| Red LED | 1 |
| 220 Ω resistor | 2 |
| Breadboard | 1 |
| Jumper wires | ~6 |
| USB cable (A to B for Uno) | 1 |

### Wiring

```
Arduino pin 9  ──► 220Ω resistor ──► Green LED anode (+)
Arduino pin 10 ──► 220Ω resistor ──► Red LED anode (+)
LED cathodes (–) ──► GND rail ──► Arduino GND pin
```

> **Tip:** The longer leg of the LED is the anode (+).

---

## Arduino setup

1. Open the **Arduino IDE** (download from [arduino.cc](https://www.arduino.cc/en/software)).
2. Open `arduino/led_controller/led_controller.ino`.
3. Select your board: **Tools → Board → Arduino Uno** (or your board).
4. Select the port: **Tools → Port → COM3** (Windows) or `/dev/ttyACM0` (Linux/macOS).
5. Click **Upload** (→ arrow button).

After uploading, the Serial Monitor will not be needed — but if you open it, set the baud rate to **9600** and make sure to **close it before starting the Flask server** (only one process can hold the serial port at a time).

---

## Web server setup

### 1. Find your Arduino port

**Windows:** Open Device Manager → Ports (COM & LPT) → look for "Arduino Uno (COM*X*)".

**Linux:**
```bash
ls /dev/ttyACM* /dev/ttyUSB*
```

**macOS:**
```bash
ls /dev/cu.*
```

### 2. Configure environment

```bash
cd web
cp .env.example .env
```

Edit `.env` and set `ARDUINO_PORT` to the port you found above. Example:

```
ARDUINO_PORT=COM4        # Windows
# ARDUINO_PORT=/dev/ttyACM0   # Linux
# ARDUINO_PORT=/dev/cu.usbmodem14201  # macOS
SECRET_KEY=replace-with-a-random-string
```

### 3. Install Python dependencies

Requires **Python 3.9+**.

```bash
cd web
python -m venv .venv

# Windows
.venv\Scripts\activate

# Linux / macOS
source .venv/bin/activate

pip install -r requirements.txt
```

### 4. Run the server

```bash
python app.py
```

You should see:
```
 * Running on http://0.0.0.0:5000
```

Open your browser at **http://localhost:5000**.

---

## Using the app

- Click the **green circle** to toggle the green LED on/off.
- Click the **red circle** to toggle the red LED on/off.
- The connection indicator at the top shows whether Flask can reach the Arduino.
- LED states persist across page refreshes (stored in a browser session cookie).

---

## Serial protocol

| Command | Effect |
|---------|--------|
| `G1\n` | Green LED ON  |
| `G0\n` | Green LED OFF |
| `R1\n` | Red LED ON    |
| `R0\n` | Red LED OFF   |

---

## Troubleshooting

| Symptom | Fix |
|---------|-----|
| "Arduino not found on COM3" | Set the correct port in `.env` and restart Flask |
| Serial port already in use | Close Arduino IDE Serial Monitor before starting Flask |
| Arduino resets randomly | Normal — it resets once when Flask opens the serial port; LEDs return to OFF |
| Page shows wrong LED state after reboot | Clear your browser cookies or press the button to resync |
| Nothing happens on click | Open browser DevTools → Network tab; check the `/api/led/*` response for error details |

---

## Development notes

- The Flask dev server is single-threaded by default, which is intentional — it prevents concurrent serial writes.
- The `_serial` connection is a module-level singleton. On reconnect it automatically reopens.
- Button state is toggled client-side only after a successful API response, so UI and hardware stay in sync.
