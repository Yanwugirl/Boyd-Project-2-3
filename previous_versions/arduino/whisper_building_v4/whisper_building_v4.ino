// Whisper Building v4: mic + servo flag (shout threshold 700)
// talk/whisper -> flag up + blue | shout -> flag shakes "no" + red | silence 3s -> flag down
#include <PDM.h>
#include <Servo.h>

const int TALK  = 100;   // above this = voice
const int SHOUT = 700;   // above this = shout
const int DOWN  = 20;    // flag down angle
const int UP    = 100;   // flag up angle

Servo flag;
short sampleBuffer[256];
volatile int samplesRead = 0;
int angle = DOWN;
int talkFrames = 0;
int shoutFrames = 0;
unsigned long lastVoice = 0;
unsigned long ignoreUntil = 0;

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
talkFrames = 0;
shoutFrames = 0;
}

void setup() {
Serial.begin(115200);
pinMode(LEDB, OUTPUT);
pinMode(LEDR, OUTPUT);
digitalWrite(LEDB, HIGH);
digitalWrite(LEDR, HIGH);
// safety: wait 3 s after power-on, so a reset loop cannot make the servo twitch nonstop
for (int i = 0; i < 6; i++) { digitalWrite(LEDR, LOW); delay(250); digitalWrite(LEDR, HIGH); delay(250); }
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
if (!samplesRead) return;
long sum = 0;
for (int i = 0; i < samplesRead; i++) sum += abs(sampleBuffer[i]);
int level = sum / samplesRead;
samplesRead = 0;
Serial.print("level:");
Serial.print(level);
Serial.print(",talk:");
Serial.print(TALK);
Serial.print(",shout:");
Serial.println(SHOUT);

if (millis() < ignoreUntil) return;

shoutFrames = (level > SHOUT) ? shoutFrames + 1 : 0;
talkFrames  = (level > TALK)  ? talkFrames + 1  : 0;

if (shoutFrames >= 2) {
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
} else if (talkFrames >= 4) {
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
