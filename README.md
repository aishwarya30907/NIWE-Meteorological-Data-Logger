# NIWE Meteorological Data Logger

A simulation-based meteorological data logging system developed using **Arduino Uno, Proteus 8 Professional and Python**. The project simulates the acquisition of environmental parameters, processes sensor readings into a structured dataset, and presents the results through a custom graphical dashboard.

## Project Overview

Meteorological monitoring involves collecting environmental parameters such as wind speed, wind direction, temperature, humidity and atmospheric pressure.

This project explores a basic meteorological data logger through circuit simulation and offline data analysis. Sensor readings are generated in Proteus, processed using Arduino programming, collected through the Virtual Terminal, and analysed using Python.

The project is developed as an individual engineering project for learning and demonstrating embedded systems, sensor interfacing, simulation and data visualisation.

## System Architecture

**Data acquisition → Data processing → Data cleaning → Visualisation**

1. **Sensor simulation:** Environmental sensors are interfaced with an Arduino Uno in Proteus.
2. **Embedded processing:** Arduino code reads sensor values and formats the measurements.
3. **Data collection:** Readings are displayed through the Proteus Virtual Terminal.
4. **Data cleaning:** Python processes the raw readings and generates a structured CSV dataset.
5. **Visualisation:** A custom Python dashboard presents the processed data through instrument readouts, graphs and a data explorer.

## Components and Technologies

### Hardware components simulated in Proteus

- Arduino Uno R3
- Anemometer
- Wind vane
- DHT22 temperature and humidity sensor
- LM35 temperature sensor
- BMP280 pressure sensor
- 16×2 LCD
- Virtual Terminal

### Software and tools

- Proteus 8 Professional
- Arduino IDE
- Python 3.13
- Tkinter
- Python standard libraries

## Monitored Parameters

| Parameter | Sensor / Source |
|---|---|
| Wind frequency | Anemometer |
| Wind direction | Wind vane |
| Temperature | LM35 |
| Temperature and humidity | DHT22 |
| Atmospheric pressure | BMP280 |

Wind direction is classified into eight directional sectors. Wind frequency is recorded in Hz and is not presented as calibrated wind speed in km/h.

## Python Data Processing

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

The dashboard uses this cleaned dataset for offline analysis and visualisation.

## Dashboard Features

The custom Tkinter dashboard includes:

- Meteorological parameter readouts
- Wind frequency trend graph
- Wind direction sector distribution
- Temperature, humidity and pressure summaries
- Parameter trend explorer
- Searchable data records

## Repository Structure

```text
NIWE-Meteorological-Data-Logger/
│
├── Arduino/
│   └── NIWE_data_logger_ino.ino
│
├── Dataset/
│   ├── NIWE_raw_data.txt
│   └── NIWE_cleaned_data.csv
│
├── Proteus/
│   ├── NIWE-project.pdsprj
│   └── NIWE_running_simulation.png
│
├── Python/
│   ├── niwe_data_cleaner.py
│   └── niwe_dashboard.py
│
├── Screenshots/
│   ├── Dashboard_part_1.png
│   ├── Dashboard_part_2.png
│   └── Dashboard_part_3.png
│
└── README.md
```

*The filenames shown above illustrate the intended organisation. Refer to the repository for the actual filenames.*

## Running the Python Programs

**Requirements:** Python 3.13 or a compatible Python version. The programs use Python's built-in libraries and do not require external packages.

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

**Note:** This is an independent educational and engineering project. It is not an official NIWE product and is not affiliated with or endorsed by NIWE.
