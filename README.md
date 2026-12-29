# NIWE Meteorological Data Logger

A simulation-based meteorological data logging system developed using **Arduino Uno, Proteus 8 Professional and Python**.

The project simulates the acquisition of environmental parameters, processes sensor readings into a structured dataset, and presents the results through a custom graphical dashboard.

## Project Overview

Meteorological monitoring involves collecting environmental parameters such as wind frequency, wind direction, temperature, humidity and atmospheric pressure.

This project explores a basic meteorological data logger through circuit simulation and offline data analysis.

Sensor readings are generated in Proteus, processed using Arduino programming, collected through the Virtual Terminal, and analysed using Python.

## System Architecture

**Data Acquisition → Embedded Processing → Data Cleaning → Data Visualisation**

1. Sensor readings are generated through the Proteus simulation.
2. Arduino processes the sensor values.
3. Readings are displayed through the Virtual Terminal.
4. Python cleans and validates the raw data.
5. A custom Tkinter dashboard visualises the processed dataset.

## Technologies Used

| Technology | Purpose |
|---|---|
| Arduino Uno R3 | Embedded data acquisition |
| Proteus 8 Professional | Circuit simulation |
| Arduino IDE | Embedded programming |
| Python 3.13 | Data processing and visualisation |
| Tkinter | Graphical dashboard |
| CSV | Structured data storage |

## Simulated Components

- Arduino Uno R3
- Anemometer
- Wind vane
- DHT22 temperature and humidity sensor
- LM35 temperature sensor
- BMP280 atmospheric pressure sensor
- 16×2 LCD
- Virtual Terminal

## Monitored Parameters

| Parameter | Sensor / Source |
|---|---|
| Wind frequency | Anemometer |
| Wind direction | Wind vane |
| Temperature | LM35 |
| Temperature and humidity | DHT22 |
| Atmospheric pressure | BMP280 |

Wind direction is classified into eight directional sectors. Wind frequency is recorded in Hz and is not presented as calibrated wind speed in km/h.

## Proteus Simulation

The complete circuit is developed and simulated using Proteus 8 Professional.

The simulation displays sensor readings through the LCD and Virtual Terminal.

See the `Proteus` folder for the project file and simulation screenshot.

## Python Dashboard

A custom Tkinter dashboard was developed to present and analyse the cleaned meteorological dataset.

### Dashboard Overview

![NIWE Dashboard Overview](Screenshots/NIWE_Dashboard_Overview.png)

### Data Analysis

![NIWE Data Analysis](Screenshots/NIWE_Data_Analysis.png)

### Sensor Analysis

![NIWE Sensor Analysis](Screenshots/NIWE_Sensor_Analysis.png)

## Data Processing

The Python data cleaner processes the raw Virtual Terminal output and generates a structured CSV dataset.

The cleaned dataset contains the following fields:

- `Time_s`
- `Wind_Hz`
- `Wind_Direction`
- `Wind_Bearing`
- `LM35_Temp_C`
- `DHT_Temp_C`
- `Humidity_RH`
- `Pressure_hPa`

Both raw and cleaned datasets are available in the `Dataset` folder.

## Repository Structure

```text
NIWE-Meteorological-Data-Logger/
│
├── Arduino/
├── Dataset/
├── Proteus/
├── Python/
├── Screenshots/
├── LICENSE
└── README.md
```

## Running the Python Programs

**Requirements:** Python 3.13 or a compatible version. The programs use Python's built-in libraries and do not require external packages.

1. Download or clone this repository.
2. Keep the raw dataset and Python scripts in their respective folders.
3. Run `niwe_data_cleaner.py` to process the raw data.
4. Run `niwe_dashboard.py` to launch the dashboard.
5. If prompted, select the cleaned CSV dataset.

## Project Limitations

- The current implementation is simulation-based and does not use a physically deployed meteorological station.
- Data acquisition is performed through the Proteus Virtual Terminal.
- Python analysis is performed on collected offline data rather than through live serial communication.
- Wind frequency is not converted into calibrated wind speed.
- Wind direction is classified into eight sectors.
- Sensor accuracy and calibration have not been independently validated against professional meteorological instruments.

## Future Scope

- Live data acquisition through a secure serial communication interface.
- Physical implementation using an Arduino-based hardware system.
- Sensor calibration and validation.
- Real-time monitoring and automated data storage.
- Extended statistical analysis and improved visualisation.

## Author

Developed as an individual engineering project exploring embedded systems, meteorological data acquisition, simulation and Python-based data analysis.

---

**Disclaimer:** This is an independent educational and engineering project. It is not an official NIWE product and is not affiliated with or endorsed by NIWE.
