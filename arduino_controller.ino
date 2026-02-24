#include <LiquidCrystal.h>
#define trigPin 9
#define echoPin 10
#define buzzer 11
#define led1 12
#define led2 13
LiquidCrystal lcd(7, 8, 4, 5, 6, 3);

void setup() {
  pinMode(trigPin, OUTPUT);
  pinMode(echoPin, INPUT);
  pinMode(buzzer, OUTPUT);
  pinMode(led1, OUTPUT);
  pinMode(led2, OUTPUT);
  lcd.begin(16, 2);
  Serial.begin(9600);
}

void loop() {
  long duration, distance;
  digitalWrite(trigPin, LOW);
  delayMicroseconds(2);
  digitalWrite(trigPin, HIGH);
  delayMicroseconds(10);
  digitalWrite(trigPin, LOW);
  duration = pulseIn(echoPin, HIGH);
  distance = (duration / 2) / 29.1;
  lcd.clear();
  if (distance > 0 && distance <= 7) {
    lcd.setCursor(0, 0);
    lcd.print("Vehicle coming");
    digitalWrite(buzzer, HIGH);
    digitalWrite(led1, HIGH);
    digitalWrite(led2, HIGH);
  } else {
    digitalWrite(buzzer, LOW);
    digitalWrite(led1, LOW);
    digitalWrite(led2, LOW);
  }
  Serial.print("Distance: ");
  Serial.println(distance);
  delay(500);
}
