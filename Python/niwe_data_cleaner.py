
import csv
import os

# --------------------------------------------------
# NIWE DATA LOGGER - DATA CLEANING SCRIPT
# --------------------------------------------------

# Automatically identify the folder containing this script
folder = os.path.dirname(os.path.abspath(__file__))

# Input and output file locations
input_file = os.path.join(folder, "NIWE_raw_data.txt")
output_file = os.path.join(folder, "NIWE_cleaned_data.csv")

# Expected CSV columns
expected_columns = [
    "Time_s",
    "Wind_Hz",
    "Wind_Direction",
    "Wind_Bearing",
    "LM35_Temp_C",
    "DHT_Temp_C",
    "Humidity_RH",
    "Pressure_hPa"
]

valid_rows = []
invalid_rows = 0
header_found = False

print("\n========================================")
print("       NIWE DATA LOGGER")
print("          DATA CLEANER")
print("========================================\n")

# Check whether the input file exists
if not os.path.exists(input_file):
    print("ERROR: Input file not found!")
    print("\nPlease make sure:")
    print("1. NIWE_raw_data.txt is inside the NIWE DATA LOGGER folder.")
    print("2. niwe_data_cleaner.py is in the same folder.")
    print("3. The text file is not named NIWE_raw_data.txt.txt")
    input("Press Enter to exit...")
    raise SystemExit

# Read the raw data file
with open(input_file, "r", encoding="utf-8-sig") as file:

    for line in file:

        line = line.strip()

        if not line:
            continue

        # Find the CSV header
        if line.startswith("Time_s,Wind_Hz"):
            header_found = True
            continue

        # Ignore introductory text before the header
        if not header_found:
            continue

        # Split the data into columns
        values = next(csv.reader([line]))

        # Check that the row has exactly 8 columns
        if len(values) != 8:
            invalid_rows += 1
            continue

        # Remove extra spaces
        values = [value.strip() for value in values]

        # Check for missing values
        if any(value == "" for value in values):
            invalid_rows += 1
            continue

        try:
            # Convert numerical columns
            row = {
                "Time_s": float(values[0]),
                "Wind_Hz": float(values[1]),
                "Wind_Direction": values[2],
                "Wind_Bearing": float(values[3]),
                "LM35_Temp_C": float(values[4]),
                "DHT_Temp_C": float(values[5]),
                "Humidity_RH": float(values[6]),
                "Pressure_hPa": float(values[7])
            }

            valid_rows.append(row)

        except ValueError:
            invalid_rows += 1

# Check whether the header was found
if not header_found:
    print("ERROR: CSV header was not found.")
    print("Please check the contents of NIWE_raw_data.txt.")
    input("\nPress Enter to exit...")
    raise SystemExit

# Save cleaned data into a CSV file
with open(output_file, "w", newline="", encoding="utf-8") as file:

    writer = csv.DictWriter(
        file,
        fieldnames=expected_columns
    )

    writer.writeheader()
    writer.writerows(valid_rows)

# Display cleaning report
print("DATA CLEANING COMPLETED")
print("----------------------------------------")
print("Total valid records :", len(valid_rows))
print("Invalid records     :", invalid_rows)
print("----------------------------------------")

print("\nOutput file:")
print(output_file)

print("\nYour cleaned CSV file is ready!")

input("\nPress Enter to exit...")
