// Test 2: microphone volume (whisper vs shout). Open Tools > Serial Plotter to see "level".
#include <PDM.h>

short sampleBuffer[256];
volatile int samplesRead = 0;

void onPDMdata() {
  int bytesAvailable = PDM.available();
  PDM.read(sampleBuffer, bytesAvailable);
  samplesRead = bytesAvailable / 2;
}

void setup() {
  Serial.begin(115200);
  pinMode(LEDB, OUTPUT);
  pinMode(LEDR, OUTPUT);
  digitalWrite(LEDB, HIGH);
  digitalWrite(LEDR, HIGH);
  PDM.onReceive(onPDMdata);
  if (!PDM.begin(1, 16000)) {
    while (1) { Serial.println("Mic failed to start"); delay(1000); }
  }
}

void loop() {
  if (samplesRead) {
    long sum = 0;
    for (int i = 0; i < samplesRead; i++) sum += abs(sampleBuffer[i]);
    int level = sum / samplesRead;
    samplesRead = 0;
    Serial.print("level:");
    Serial.println(level);
    // blue = voice heard, red = shouting
    digitalWrite(LEDB, (level > 150 && level <= 1500) ? LOW : HIGH);
    digitalWrite(LEDR, (level > 1500) ? LOW : HIGH);
  }
}
