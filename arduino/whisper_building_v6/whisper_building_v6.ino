// Whisper Building v6: calmer in noisy rooms (v5 + higher voice threshold, harder knock,
// knocks ignored for 2 s after the servo moves so its own shaking is not a knock)
// knock twice on the mailbox -> "come in": flag wiggles, TouchDesigner lights the door and sign
// talk/whisper -> flag up + blue | shout -> flag shakes "no" + red | silence 3s -> flag down
// Serial line: level:<n>,talk:<n>,shout:<n>,knocks:<total>
// Needs libraries: Servo, Seeed Arduino LSM6DS3
#include <PDM.h>
#include <Servo.h>
#include <Wire.h>
#include "LSM6DS3.h"

const int TALK  = 160;     // above this = voice (classroom noise stays below)
const int SHOUT = 700;     // above this = shout
const int DOWN  = 20;      // flag down angle
const int UP    = 100;     // flag up angle
const float TAP_G = 0.60;  // jump in acceleration (g) that counts as a tap
const unsigned long TAP_MIN_GAP = 120;  // ms between two taps (ignore the rattle of one tap)
const unsigned long TAP_MAX_GAP = 700;  // second tap must come within this time

LSM6DS3 imu(I2C_MODE, 0x6A);
Servo flag;
short sampleBuffer[256];
volatile int samplesRead = 0;
int angle = DOWN;
int talkFrames = 0;
int shoutFrames = 0;
unsigned long lastVoice = 0;
unsigned long ignoreUntil = 0;
unsigned long knockIgnoreUntil = 0;   // the servo shakes the box: no knocks right after it moves
float baseG = 1.0;
unsigned long lastTap = 0;
int tapCount = 0;
unsigned long knocks = 0;
bool imuOK = false;

void onPDMdata() {
  int bytesAvailable = PDM.available();
  PDM.read(sampleBuffer, bytesAvailable);
  samplesRead = bytesAvailable / 2;
}

// move gently, then let go of the servo so it never keeps pushing
void moveTo(int target) {
  flag.attach(D0);
  while (angle != target) {
    if (abs(target - angle) <= 2) angle = target;
    else angle += (target > angle) ? 2 : -2;
    flag.write(angle);
    delay(15);
  }
  delay(150);
  flag.detach();
  ignoreUntil = millis() + 1000;
  knockIgnoreUntil = millis() + 2000;
  talkFrames = 0;
  shoutFrames = 0;
}

void wiggle() {  // small "come in" wave, ends where it started
  flag.attach(D0);
  int a = angle;
  for (int k = 0; k < 2; k++) {
    flag.write(a + 15); delay(160);
    flag.write(a);      delay(160);
  }
  delay(100);
  flag.detach();
  ignoreUntil = millis() + 800;
  knockIgnoreUntil = millis() + 2000;
}

void checkKnock() {
  if (!imuOK) return;
  float x = imu.readFloatAccelX(), y = imu.readFloatAccelY(), z = imu.readFloatAccelZ();
  float g = sqrt(x * x + y * y + z * z);
  float jump = fabs(g - baseG);
  baseG = baseG * 0.98 + g * 0.02;          // slow average = the board at rest
  unsigned long now = millis();
  if (now < ignoreUntil || now < knockIgnoreUntil) return;  // our own servo shakes the box
  if (jump > TAP_G && now - lastTap > TAP_MIN_GAP) {
    tapCount = (now - lastTap < TAP_MAX_GAP) ? tapCount + 1 : 1;
    lastTap = now;
    ignoreUntil = now + 250;                // the knock is also a sound: do not treat it as a voice
    if (tapCount >= 2) {
      tapCount = 0;
      knocks++;
      digitalWrite(LEDG, LOW);
      wiggle();
      digitalWrite(LEDG, HIGH);
    }
  }
}

void setup() {
  Serial.begin(115200);
  pinMode(LEDB, OUTPUT); pinMode(LEDR, OUTPUT); pinMode(LEDG, OUTPUT);
  digitalWrite(LEDB, HIGH); digitalWrite(LEDR, HIGH); digitalWrite(LEDG, HIGH);
  // safety: wait 3 s after power-on, so a reset loop cannot make the servo twitch nonstop
  for (int i = 0; i < 6; i++) { digitalWrite(LEDR, LOW); delay(250); digitalWrite(LEDR, HIGH); delay(250); }
  imuOK = (imu.begin() == 0);
  flag.attach(D0);
  flag.write(DOWN);
  delay(400);
  flag.detach();
  PDM.onReceive(onPDMdata);
  if (!PDM.begin(1, 16000)) {
    while (1) { Serial.println("Mic failed to start"); delay(1000); }
  }
}

void loop() {
  checkKnock();
  if (!samplesRead) return;
  long sum = 0;
  for (int i = 0; i < samplesRead; i++) sum += abs(sampleBuffer[i]);
  int level = sum / samplesRead;
  samplesRead = 0;
  Serial.print("level:");  Serial.print(level);
  Serial.print(",talk:");  Serial.print(TALK);
  Serial.print(",shout:"); Serial.print(SHOUT);
  Serial.print(",knocks:"); Serial.println(knocks);

  if (millis() < ignoreUntil) return;

  shoutFrames = (level > SHOUT) ? shoutFrames + 1 : 0;
  talkFrames  = (level > TALK)  ? talkFrames + 1  : 0;

  if (shoutFrames >= 3) {
    // shout: red light, small shake "no", flag down
    digitalWrite(LEDB, HIGH);
    digitalWrite(LEDR, LOW);
    flag.attach(D0);
    for (int k = 0; k < 3; k++) {
      flag.write(45); delay(200);
      flag.write(85); delay(200);
    }
    angle = 85;
    moveTo(DOWN);
    delay(500);
    digitalWrite(LEDR, HIGH);
    lastVoice = 0;
  } else if (talkFrames >= 6) {
    // voice: raise the flag
    digitalWrite(LEDB, LOW);
    lastVoice = millis();
    if (angle != UP) moveTo(UP);
  } else if (angle != DOWN && millis() - lastVoice > 3000) {
    // 3 s of silence: lower the flag
    digitalWrite(LEDB, HIGH);
    moveTo(DOWN);
  }
}
