// LED pins
const int PIN_GREEN = 9;
const int PIN_RED   = 10;

void setup() {
  Serial.begin(9600);
  pinMode(PIN_GREEN, OUTPUT);
  pinMode(PIN_RED,   OUTPUT);
  digitalWrite(PIN_GREEN, LOW);
  digitalWrite(PIN_RED,   LOW);
}

void loop() {
  if (Serial.available() > 0) {
    String cmd = Serial.readStringUntil('\n');
    cmd.trim();

    if      (cmd == "G1") digitalWrite(PIN_GREEN, HIGH);
    else if (cmd == "G0") digitalWrite(PIN_GREEN, LOW);
    else if (cmd == "R1") digitalWrite(PIN_RED,   HIGH);
    else if (cmd == "R0") digitalWrite(PIN_RED,   LOW);
  }
}
