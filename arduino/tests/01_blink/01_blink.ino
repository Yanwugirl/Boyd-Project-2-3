// Test 1: blink the blue LED on the XIAO nRF52840 Sense (LEDs are on when LOW)
void setup() {
  pinMode(LEDB, OUTPUT);
  Serial.begin(115200);
}

void loop() {
  digitalWrite(LEDB, LOW);
  delay(200);
  digitalWrite(LEDB, HIGH);
  delay(200);
  Serial.println("Hello from XIAO");
}
