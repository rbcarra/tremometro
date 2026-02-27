int sensorValue = 0;

void setup() {
  // initialize serial communication at 115200
  pinMode(A0, INPUT);
  pinMode(LED_BUILTIN, OUTPUT);
  Serial.begin(115200);
}

void loop() {
  // read the analog in value
  sensorValue = analogRead(A0);
 
  // print the readings in the Serial Monitor
  Serial.println(sensorValue);

if (sensorValue > 60) {
  digitalWrite(LED_BUILTIN, HIGH);
  } else {
    digitalWrite(LED_BUILTIN, LOW);
    }

}
