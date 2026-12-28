
#include <Wire.h>
#include <LiquidCrystal.h>
#include <DHT.h>
#include <Adafruit_BMP280.h>

// ---------------- PIN CONFIGURATION ----------------

#define ANEMOMETER_PIN 2
#define DHT_PIN 3
#define WIND_VANE_PIN A0
#define LM35_PIN A1

#define DHT_TYPE DHT22

// LCD: RS, EN, D4, D5, D6, D7
LiquidCrystal lcd(4, 5, 6, 7, 8, 9);

// ---------------- SENSOR OBJECTS ----------------

DHT dht(DHT_PIN, DHT_TYPE);
Adafruit_BMP280 bmp;

// ---------------- VARIABLES ----------------

volatile unsigned long pulseCount = 0;

unsigned long previousMillis = 0;
unsigned long previousDisplayMillis = 0;

const unsigned long SAMPLE_INTERVAL = 2000;

bool bmpAvailable = false;

int displayPage = 0;

// ---------------- WIND DIRECTION ----------------

struct WindDirection {
  const char* name;
  int bearing;
};

WindDirection getWindDirection(int raw) {

  if (raw <= 138)
    return {"E", 90};

  else if (raw <= 235)
    return {"SE", 135};

  else if (raw <= 373)
    return {"S", 180};

  else if (raw <= 544)
    return {"NE", 45};

  else if (raw <= 707)
    return {"SW", 225};

  else if (raw <= 836)
    return {"N", 0};

  else if (raw <= 915)
    return {"NW", 315};

  else
    return {"W", 270};
}

// ---------------- ANEMOMETER INTERRUPT ----------------

void countPulse() {
  pulseCount++;
}

// ---------------- SERIAL PRINT HELPER ----------------

void printReading(float value, int decimals = 2) {

  if (isnan(value)) {
    Serial.print("NA");
  } else {
    Serial.print(value, decimals);
  }
}

// ---------------- SETUP ----------------

void setup() {

  Serial.begin(9600);
  Wire.begin();

  lcd.begin(16, 2);

  lcd.setCursor(0, 0);
  lcd.print("NIWE DATA LOGGER");

  lcd.setCursor(0, 1);
  lcd.print("Initializing...");

  dht.begin();

  bmpAvailable = bmp.begin(0x76);

  pinMode(ANEMOMETER_PIN, INPUT);

  attachInterrupt(
    digitalPinToInterrupt(ANEMOMETER_PIN),
    countPulse,
    RISING
  );

  Serial.println();
  Serial.println("NIWE WIND AND METEOROLOGICAL DATA LOGGER");
  Serial.println("========================================");

  Serial.println(
    "Time_s,Wind_Hz,Wind_Direction,"
    "Wind_Bearing,LM35_Temp_C,"
    "DHT_Temp_C,Humidity_RH,Pressure_hPa"
  );

  delay(2000);

  lcd.clear();
}

// ---------------- MAIN LOOP ----------------

void loop() {

  unsigned long currentMillis = millis();

  if (currentMillis - previousMillis >= SAMPLE_INTERVAL) {

    previousMillis = currentMillis;

    // 1. ANEMOMETER

    noInterrupts();
    unsigned long pulses = pulseCount;
    pulseCount = 0;
    interrupts();

    float windFrequency = pulses / 2.0;

    // 2. WIND VANE

    int vaneRaw = analogRead(WIND_VANE_PIN);

    WindDirection direction =
      getWindDirection(vaneRaw);

    // 3. LM35 TEMPERATURE

    int tempRaw = analogRead(LM35_PIN);

    float voltage = tempRaw * (5.0 / 1023.0);

    float lm35Temperature = voltage * 100.0;

    // 4. DHT22 TEMPERATURE AND HUMIDITY

    float dhtTemperature = dht.readTemperature();

    float humidity = dht.readHumidity();

    // 5. BMP280 ATMOSPHERIC PRESSURE

    float pressure = NAN;

    if (bmpAvailable) {
      pressure = bmp.readPressure() / 100.0;
    }

    // 6. ELAPSED TIME

    float elapsedTime = currentMillis / 1000.0;

    // 7. SERIAL CSV DATA LOGGING

    Serial.print(elapsedTime, 2);
    Serial.print(",");

    printReading(windFrequency);
    Serial.print(",");

    Serial.print(direction.name);
    Serial.print(",");

    Serial.print(direction.bearing);
    Serial.print(",");

    printReading(lm35Temperature);
    Serial.print(",");

    printReading(dhtTemperature);
    Serial.print(",");

    printReading(humidity);
    Serial.print(",");

    printReading(pressure);

    Serial.println();

    // 8. LCD DISPLAY

    if (currentMillis - previousDisplayMillis >= 2000) {

      previousDisplayMillis = currentMillis;

      displayPage++;

      if (displayPage > 2) {
        displayPage = 0;
      }
    }

    lcd.clear();

    // PAGE 1: WIND INFORMATION

    if (displayPage == 0) {

      lcd.setCursor(0, 0);
      lcd.print("Wind:");
      lcd.print(windFrequency, 1);
      lcd.print(" Hz");

      lcd.setCursor(0, 1);
      lcd.print("Dir:");
      lcd.print(direction.name);
      lcd.print(" ");
      lcd.print(direction.bearing);
      lcd.print((char)223);
    }

    // PAGE 2: TEMPERATURE AND HUMIDITY

    else if (displayPage == 1) {

      lcd.setCursor(0, 0);
      lcd.print("LM35:");
      lcd.print(lm35Temperature, 1);
      lcd.print(" C");

      lcd.setCursor(0, 1);
      lcd.print("RH:");

      if (isnan(humidity)) {
        lcd.print("ERR");
      } else {
        lcd.print(humidity, 1);
        lcd.print("%");
      }

      lcd.print(" T:");

      if (isnan(dhtTemperature)) {
        lcd.print("ERR");
      } else {
        lcd.print(dhtTemperature, 0);
        lcd.print("C");
      }
    }

    // PAGE 3: ATMOSPHERIC PRESSURE

    else if (displayPage == 2) {

      lcd.setCursor(0, 0);
      lcd.print("ATM PRESSURE");

      lcd.setCursor(0, 1);

      if (isnan(pressure)) {
        lcd.print("BMP280 ERROR");
      } else {
        lcd.print(pressure, 1);
        lcd.print(" hPa");
      }
    }
  }
}
