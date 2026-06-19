import os
import time
import serial
from flask import Flask, jsonify, render_template, request, session

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'arduino-led-dev-secret')

SERIAL_PORT = os.environ.get('ARDUINO_PORT', 'COM3')
BAUD_RATE = 9600

_serial = None


def get_serial():
    global _serial
    if _serial is not None and _serial.is_open:
        return _serial
    try:
        _serial = serial.Serial(SERIAL_PORT, BAUD_RATE, timeout=1)
        time.sleep(2)  # Arduino resets on new serial connection; wait for it to boot
        _serial.reset_input_buffer()
        return _serial
    except serial.SerialException:
        _serial = None
        return None


def send_command(cmd):
    global _serial
    conn = get_serial()
    if conn is None:
        return False
    try:
        conn.write(f'{cmd}\n'.encode())
        conn.flush()
        return True
    except serial.SerialException:
        _serial = None
        return False


@app.route('/')
def index():
    led_states = session.get('led_states', {'green': False, 'red': False})
    return render_template('index.html', led_states=led_states)


@app.route('/api/led/<color>', methods=['POST'])
def control_led(color):
    if color not in ('green', 'red'):
        return jsonify({'error': 'Invalid color. Use "green" or "red".'}), 400

    body = request.get_json(silent=True) or {}
    state = body.get('state')

    if state not in ('on', 'off'):
        return jsonify({'error': 'Invalid state. Use "on" or "off".'}), 400

    code = 'G' if color == 'green' else 'R'
    level = '1' if state == 'on' else '0'

    if not send_command(f'{code}{level}'):
        return jsonify({'error': 'Arduino not reachable. Check the USB cable and ARDUINO_PORT setting.'}), 503

    led_states = session.get('led_states', {'green': False, 'red': False})
    led_states[color] = (state == 'on')
    session['led_states'] = led_states

    return jsonify({'success': True, 'color': color, 'state': state})


@app.route('/api/status')
def status():
    conn = get_serial()
    led_states = session.get('led_states', {'green': False, 'red': False})
    return jsonify({
        'arduino_connected': conn is not None,
        'led_states': led_states,
        'port': SERIAL_PORT,
    })


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
