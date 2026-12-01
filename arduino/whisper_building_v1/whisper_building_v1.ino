// Whisper Building v1: mic + servo flag
// whisper/talk -> flag up + blue | shout -> flag shakes "no" + red | silence 3s -> flag down
// Problems found in testing: servo jitter at 0 degrees, servo noise heard by the mic,
// shout threshold too high. Fixed in v2-v4.
#include <PDM.h>
#include <Servo.h>

const int TALK  = 100;   // above this = voice heard
const int SHOUT = 1200;  // above this = shout

Servo flag;
short sampleBuffer[256];
volatile int samplesRead = 0;
int angle = 0;
unsigned long lastVoice = 0;
unsigned long ignoreUntil = 0;

void onPDMdata() {
  int bytesAvailable = PDM.available();
  PDM.read(sampleBuffer, bytesAvailable);
  samplesRead = bytesAvailable / 2;
}

void moveTo(int target) {
  while (angle != target) {
    if (abs(target - angle) <= 3) angle = target;
    else angle += (target > angle) ? 3 : -3;
    flag.write(angle);
    delay(15);
  }
}

void setup() {
  Serial.begin(115200);
  pinMode(LEDB, OUTPUT);
  pinMode(LEDR, OUTPUT);
  digitalWrite(LEDB, HIGH);
  digitalWrite(LEDR, HIGH);
  flag.attach(D0);
  flag.write(0);
  PDM.onReceive(onPDMdata);
  if (!PDM.begin(1, 16000)) {
    while (1) { Serial.println("Mic failed to start"); delay(1000); }
  }
}

void loop() {
  if (!samplesRead) return;
  long sum = 0;
  for (int i = 0; i < samplesRead; i++) sum += abs(sampleBuffer[i]);
  int level = sum / samplesRead;
  samplesRead = 0;
  Serial.print("level:");
  Serial.println(level);

  if (millis() < ignoreUntil) return;  // ignore the servo's own noise

  if (level > SHOUT) {
    // shout: shake "no", then flag down
    digitalWrite(LEDB, HIGH);
    digitalWrite(LEDR, LOW);
    for (int k = 0; k < 3; k++) {
      flag.write(60);  delay(150);
      flag.write(120); delay(150);
    }
    angle = 120;
    moveTo(0);
    digitalWrite(LEDR, HIGH);
    lastVoice = 0;
    ignoreUntil = millis() + 1500;
  } else if (level > TALK) {
    // whisper or talk: raise the flag
    digitalWrite(LEDB, LOW);
    lastVoice = millis();
    if (angle < 90) { moveTo(90); ignoreUntil = millis() + 300; }
  } else if (angle > 0 && millis() - lastVoice > 3000) {
    // 3 seconds of silence: lower the flag slowly
    digitalWrite(LEDB, HIGH);
    moveTo(0);
    ignoreUntil = millis() + 300;
  }
}
