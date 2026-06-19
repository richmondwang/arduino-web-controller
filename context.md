# Project Context — Arduino LED Controller

This file is for AI session continuity. It documents decisions, architecture, and conventions so future sessions can resume without re-deriving context from the code.

---

## Purpose

Web-controlled LEDs: a Flask server translates HTTP button clicks into serial commands that drive two LEDs on an Arduino breadboard.

---

## Architecture

```
Browser (HTML/CSS/JS)
  │  HTTP POST /api/led/<color>  { state: "on"|"off" }
  ▼
Flask (web/app.py)
  │  serial write "G1\n" | "G0\n" | "R1\n" | "R0\n"
  ▼
Arduino (arduino/led_controller/led_controller.ino)
  │  digitalWrite
  ▼
LED on breadboard (pin 9 = green, pin 10 = red)
```

## Key decisions

| Decision | Rationale |
|----------|-----------|
| Flask (not FastAPI/Django) | Most widely used Python web framework; minimal overhead for this scale |
| pyserial over USB | Simplest reliable channel; no extra hardware (Wi-Fi shield, etc.) needed |
| Flask sessions (signed cookies) | Lightweight state — no database needed; user asked for cookie/store storage |
| Toggle semantics | Each button toggles its LED independently; they do not mutually exclude |
| 220 Ω resistors | Standard current-limiting value for 5 V Arduino GPIO with common LEDs |
| Baud rate 9600 | Conservative and universally supported; latency is negligible for this use case |
| Single-threaded Flask dev server | Prevents concurrent serial writes; adequate for single-user local use |
| Lazy serial open | Port opened on first request, not at import time — avoids startup failures when Arduino is not yet connected |
| 2-second delay after Serial.begin | Arduino Uno resets on DTR assertion when serial port is opened; delay waits for bootloader |

---

## File map

| File | Role |
|------|------|
| `web/app.py` | Flask app, serial singleton, all routes |
| `web/templates/index.html` | Jinja2 page; passes `led_states` dict from session |
| `web/static/css/style.css` | Dark-theme UI; `.active` class drives glow effects |
| `web/static/js/main.js` | Fetch-based toggle; polls `/api/status` every 5 s |
| `web/requirements.txt` | flask, pyserial, python-dotenv |
| `web/.env.example` | Template for `ARDUINO_PORT` and `SECRET_KEY` |
| `arduino/led_controller/led_controller.ino` | Reads newline-terminated commands from Serial |

---

## Serial protocol

| Command | Meaning |
|---------|---------|
| `G1\n` | Green LED → HIGH |
| `G0\n` | Green LED → LOW |
| `R1\n` | Red LED → HIGH |
| `R0\n` | Red LED → LOW |

---

## Environment variables (web/.env)

| Variable | Default | Purpose |
|----------|---------|---------|
| `ARDUINO_PORT` | `COM3` | OS serial port identifier |
| `SECRET_KEY` | hardcoded dev string | Flask session signing |

---

## Hardware wiring

- **Pin 9** → 220 Ω → Green LED anode → GND
- **Pin 10** → 220 Ω → Red LED anode → GND

---

## Known constraints / future considerations

- Single-user only (Flask dev server, one serial port).
- If multiple browser tabs are open, the session cookie reflects whichever tab last sent a command — no server-sent events or websocket sync between tabs.
- Adding more LEDs: extend the serial protocol (e.g., `B1`/`B0` for blue), add a pin constant in the sketch, add a route parameter and button on the web side.
- For multi-user or networked use: replace serial with an ESP8266/ESP32 over Wi-Fi; Flask endpoints remain the same, only `send_command()` changes.
