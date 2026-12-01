// Test 3: SG90 servo flag up / down. Wiring: orange -> D0, red -> 5V, brown -> GND.
#include <Servo.h>

Servo flag;

void setup() {
  flag.attach(D0);
}

void loop() {
  flag.write(90);   // flag up
  delay(2000);
  flag.write(0);    // flag down
  delay(2000);
}
