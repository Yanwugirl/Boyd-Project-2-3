// Whisper Building v2: mic + servo flag (less jitter)
// talk/whisper -> flag up + blue | shout -> flag shakes "no" + red | silence 3s -> flag down
#include <PDM.h>
#include <Servo.h>

const int TALK  = 100;   // above this = voice
const int SHOUT = 600;   // above this = shout
const int DOWN  = 10;    // flag down angle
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

// move slowly, then let go of the servo so it does not buzz
void moveTo(int target) {
flag.attach(D0);
while (angle != target) {
if (abs(target - angle) <= 3) angle = target;
else angle += (target > angle) ? 3 : -3;
flag.write(angle);
delay(15);
}
delay(150);
flag.detach();
ignoreUntil = millis() + 1000;  // do not listen to our own motor
talkFrames = 0;
shoutFrames = 0;
}

void setup() {
Serial.begin(115200);
pinMode(LEDB, OUTPUT);
pinMode(LEDR, OUTPUT);
digitalWrite(LEDB, HIGH);
digitalWrite(LEDR, HIGH);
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
// shout: red light, shake "no", flag down
digitalWrite(LEDB, HIGH);
digitalWrite(LEDR, LOW);
flag.attach(D0);
for (int k = 0; k < 3; k++) {
flag.write(40);  delay(180);
flag.write(120); delay(180);
}
angle = 120;
moveTo(DOWN);
delay(500);
digitalWrite(LEDR, HIGH);
lastVoice = 0;
} else if (talkFrames >= 4) {
// voice for a moment: raise the flag
digitalWrite(LEDB, LOW);
lastVoice = millis();
if (angle != UP) moveTo(UP);
} else if (angle != DOWN && millis() - lastVoice > 3000) {
// 3 seconds of silence: lower the flag
digitalWrite(LEDB, HIGH);
moveTo(DOWN);
}
}
