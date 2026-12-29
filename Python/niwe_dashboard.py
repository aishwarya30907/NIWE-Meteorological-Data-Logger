\
import csv
import os
import math
import tkinter as tk
from tkinter import filedialog, messagebox
from collections import Counter
from statistics import mean

# ============================================================
# NIWE METEOROLOGICAL DATA ANALYSIS WORKSTATION
# Python 3.13 | Tkinter Canvas | Standard library only
# ============================================================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DEFAULT_FILE = os.path.join(BASE_DIR, "NIWE_cleaned_data.csv")

COLORS = {
    "background": "#F2F5F7",
    "white": "#FFFFFF",
    "sidebar": "#E8EDF1",
    "sidebar_line": "#D5DEE5",
    "nav": "#536879",
    "nav_active": "#DCEAF2",
    "nav_active_text": "#205C7A",
    "text": "#273746",
    "muted": "#778795",
    "subtle": "#9BA9B4",
    "border": "#DCE4EA",
    "grid": "#E9EEF2",
    "blue": "#397DA5",
    "blue_light": "#EAF2F7",
    "teal": "#378A83",
    "orange": "#B9854C",
    "purple": "#8175A5",
    "green": "#58876C",
    "red": "#B96C68",
    "dark": "#263D50",
}

FIELDS = [
    "Time_s", "Wind_Hz", "Wind_Direction", "Wind_Bearing",
    "LM35_Temp_C", "DHT_Temp_C", "Humidity_RH", "Pressure_hPa"
]

FIELD_LABELS = {
    "Time_s": "TIME (s)",
    "Wind_Hz": "WIND (Hz)",
    "Wind_Direction": "DIRECTION",
    "Wind_Bearing": "BEARING (°)",
    "LM35_Temp_C": "LM35 (°C)",
    "DHT_Temp_C": "DHT22 (°C)",
    "Humidity_RH": "HUMIDITY (%)",
    "Pressure_hPa": "PRESSURE (hPa)",
}

PARAMETERS = {
    "Wind frequency": ("Wind_Hz", "Hz", COLORS["blue"]),
    "LM35 temperature": ("LM35_Temp_C", "°C", COLORS["orange"]),
    "DHT22 temperature": ("DHT_Temp_C", "°C", COLORS["purple"]),
    "Relative humidity": ("Humidity_RH", "% RH", COLORS["teal"]),
    "Atmospheric pressure": ("Pressure_hPa", "hPa", COLORS["green"]),
    "Wind bearing": ("Wind_Bearing", "degrees", COLORS["red"]),
}


def load_dataset(path):
    records = []

    with open(path, "r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)

        if not reader.fieldnames:
            raise ValueError("The CSV file is empty.")

        missing = [f for f in FIELDS if f not in reader.fieldnames]

        if missing:
            raise ValueError(
                "Missing expected CSV columns: " + ", ".join(missing)
            )

        for row in reader:
            try:
                item = {}

                for field in FIELDS:
                    if field == "Wind_Direction":
                        item[field] = row[field].strip().upper()
                    else:
                        item[field] = float(row[field])

                if item["Wind_Direction"]:
                    records.append(item)

            except (ValueError, TypeError, KeyError):
                continue

    if not records:
        raise ValueError("No valid records were found.")

    return records


class NIWEWorkstation:

    def __init__(self, root, records, filepath):
        self.root = root
        self.records = records
        self.filepath = filepath

        self.page = "overview"
        self.parameter_names = list(PARAMETERS.keys())
        self.parameter_index = 0
        self.table_offset = 0
        self.search_var = tk.StringVar()
        self.search_window = None
        self.hit_regions = []

        self.root.title("NIWE | Meteorological Data Analysis Workstation")
        self.root.geometry("1360x860")
        self.root.minsize(1050, 700)
        self.root.configure(bg=COLORS["background"])

        self.canvas = tk.Canvas(
            root,
            bg=COLORS["background"],
            highlightthickness=0
        )
        self.canvas.pack(fill="both", expand=True)

        self.search_entry = tk.Entry(
            self.canvas,
            textvariable=self.search_var,
            font=("Segoe UI", 10),
            relief="flat",
            bd=0,
            bg=COLORS["white"],
            fg=COLORS["text"],
            insertbackground=COLORS["blue"]
        )

        self.search_var.trace_add(
            "write",
            lambda *_: self.search_changed()
        )

        self.canvas.bind("<Configure>", self.on_resize)
        self.canvas.bind("<Button-1>", self.on_click)
        self.canvas.bind("<MouseWheel>", self.on_mousewheel)
        self.canvas.bind("<Button-4>", lambda e: self.scroll_table(-1))
        self.canvas.bind("<Button-5>", lambda e: self.scroll_table(1))

        self.draw()

    # --------------------------------------------------------
    # DRAWING UTILITIES
    # --------------------------------------------------------

    def rect(self, x1, y1, x2, y2, fill, outline=None, width=1):
        self.canvas.create_rectangle(
            x1, y1, x2, y2,
            fill=fill,
            outline=outline or fill,
            width=width
        )

    def line(self, x1, y1, x2, y2, fill, width=1):
        self.canvas.create_line(
            x1, y1, x2, y2,
            fill=fill,
            width=width
        )

    def text(
        self, x, y, value, size=10,
        color=None, bold=False, anchor="w"
    ):
        self.canvas.create_text(
            x, y,
            text=str(value),
            fill=color or COLORS["text"],
            font=("Segoe UI", size, "bold" if bold else "normal"),
            anchor=anchor
        )

    def panel(self, x, y, width, height, title=None, subtitle=None):
        self.rect(
            x, y, x + width, y + height,
            COLORS["white"], COLORS["border"]
        )

        if title:
            self.text(
                x + 17, y + 20,
                title.upper(), 9, COLORS["muted"], True
            )

        if subtitle:
            self.text(
                x + 17, y + 39,
                subtitle, 8, COLORS["subtle"]
            )

    def button(self, x, y, width, height, title, action):
        self.rect(
            x, y, x + width, y + height,
            COLORS["white"], COLORS["border"]
        )
        self.text(
            x + width / 2, y + height / 2,
            title, 9, COLORS["blue"], True, "center"
        )
        self.add_hit(x, y, x + width, y + height, action)

    def add_hit(self, x1, y1, x2, y2, action):
        self.hit_regions.append((x1, y1, x2, y2, action))

    # --------------------------------------------------------
    # MAIN DRAW
    # --------------------------------------------------------

    def on_resize(self, event=None):
        self.draw()

    def draw(self):
        self.canvas.delete("all")
        self.hit_regions = []
        self.search_window = None

        width = self.canvas.winfo_width()
        height = self.canvas.winfo_height()

        if width < 300 or height < 300:
            return

        self.draw_sidebar(height)
        self.draw_header(width)
        self.draw_page(width, height)
        self.draw_footer(width, height)

    # --------------------------------------------------------
    # SIDEBAR
    # --------------------------------------------------------

    def draw_sidebar(self, height):
        side_width = 205

        self.rect(0, 0, side_width, height, COLORS["sidebar"])
        self.line(side_width, 0, side_width, height, COLORS["sidebar_line"])

        self.text(25, 38, "NIWE", 24, COLORS["dark"], True)
        self.text(26, 62, "METEOROLOGICAL SYSTEMS", 7, COLORS["muted"], True)
        self.line(20, 88, 184, 88, COLORS["sidebar_line"])

        self.text(24, 119, "WORKSPACE", 8, COLORS["muted"], True)

        nav_items = [
            ("overview", "01", "Overview"),
            ("trends", "02", "Trend analysis"),
            ("records", "03", "Data explorer"),
        ]

        for i, (key, number, title) in enumerate(nav_items):
            y = 143 + i * 48
            active = self.page == key

            if active:
                self.rect(12, y - 16, 193, y + 20, COLORS["nav_active"])
                self.rect(12, y - 16, 15, y + 20, COLORS["blue"])

            color = COLORS["nav_active_text"] if active else COLORS["nav"]

            self.text(27, y + 1, number, 8, COLORS["muted"], True)
            self.text(53, y + 1, title, 10, color, active)

            self.add_hit(12, y - 16, 193, y + 20, ("page", key))

        self.line(20, height - 116, 184, height - 116, COLORS["sidebar_line"])
        self.text(23, height - 94, "DATA SOURCE", 8, COLORS["muted"], True)
        self.text(23, height - 72, "Proteus simulation", 9, COLORS["text"])
        self.text(23, height - 53, "Python 3.13", 8, COLORS["muted"])
        self.text(23, height - 24, "NIWE DATA LOGGER", 7, COLORS["muted"], True)

    # --------------------------------------------------------
    # HEADER
    # --------------------------------------------------------

    def draw_header(self, width):
        self.rect(205, 0, width, 76, COLORS["white"])
        self.line(205, 75, width, 75, COLORS["border"])

        titles = {
            "overview": ("Overview", "METEOROLOGICAL MONITORING"),
            "trends": ("Sensor analysis", "TIME-SERIES INVESTIGATION"),
            "records": ("Data explorer", "RECORDED SENSOR DATA"),
        }

        title, subtitle = titles[self.page]

        self.text(232, 29, title, 17, COLORS["dark"], True)
        self.text(233, 51, subtitle, 7, COLORS["muted"], True)

        badge_x = width - 280
        self.rect(badge_x, 22, width - 25, 53, COLORS["blue_light"])
        self.text(badge_x + 12, 32, "DATASET", 7, COLORS["muted"], True)
        self.text(
            badge_x + 12, 46,
            os.path.basename(self.filepath),
            9, COLORS["blue"], True
        )

    # --------------------------------------------------------
    # FOOTER
    # --------------------------------------------------------

    def draw_footer(self, width, height):
        self.rect(205, height - 27, width, height, COLORS["white"])
        self.line(205, height - 27, width, height - 27, COLORS["border"])

        self.text(
            228, height - 13,
            "SIMULATION DATA  /  OFFLINE ANALYSIS",
            7, COLORS["muted"], True
        )

        self.text(
            width - 20, height - 13,
            f"{len(self.records)} VALID RECORDS",
            7, COLORS["muted"], True, "e"
        )

    # --------------------------------------------------------
    # PAGE DISPATCH
    # --------------------------------------------------------

    def draw_page(self, width, height):
        if self.page == "overview":
            self.draw_overview(width, height)
        elif self.page == "trends":
            self.draw_trends(width, height)
        elif self.page == "records":
            self.draw_records(width, height)

    # --------------------------------------------------------
    # INSTRUMENT PANEL
    # --------------------------------------------------------

    def instrument(self, x, y, width, height, title,
                   value, unit, detail, accent):
        self.rect(x, y, x + width, y + height, COLORS["white"], COLORS["border"])
        self.rect(x, y, x + 3, y + height, accent)

        self.text(x + 16, y + 20, title.upper(), 8, COLORS["muted"], True)
        self.text(x + 16, y + 56, value, 23, COLORS["dark"], True)
        self.text(x + 16, y + 76, unit, 8, accent, True)

        self.line(
            x + 15, y + height - 30,
            x + width - 15, y + height - 30,
            COLORS["grid"]
        )
        self.text(x + 16, y + height - 15, detail, 7, COLORS["muted"])

    # --------------------------------------------------------
    # OVERVIEW
    # --------------------------------------------------------

    def draw_overview(self, width, height):
        x = 228
        available = width - x - 24

        self.text(x, 103, "INSTRUMENT SUMMARY", 9, COLORS["muted"], True)
        self.text(x, 120, "Recorded environmental parameters", 8, COLORS["subtle"])

        gap = 10
        card_width = (available - gap * 3) / 4
        card_y = 139
        card_height = 111

        definitions = [
            ("WIND FREQUENCY", "Wind_Hz", "Hz", COLORS["blue"]),
            ("AIR TEMPERATURE", "DHT_Temp_C", "°C", COLORS["orange"]),
            ("RELATIVE HUMIDITY", "Humidity_RH", "% RH", COLORS["teal"]),
            ("ATMOSPHERIC PRESSURE", "Pressure_hPa", "hPa", COLORS["green"]),
        ]

        for i, (title, field, unit, accent) in enumerate(definitions):
            values = [r[field] for r in self.records]
            detail = f"MIN {min(values):.2f}   MAX {max(values):.2f}"

            self.instrument(
                x + i * (card_width + gap),
                card_y, card_width, card_height,
                title, f"{mean(values):.2f}", unit, detail, accent
            )

        section_y = 269
        section_h = min(325, max(230, height - 500))
        compass_w = min(310, available * 0.31)
        chart_w = available - compass_w - 12

        self.panel(
            x, section_y, chart_w, section_h,
            "Wind frequency / time series",
            "Anemometer pulse frequency · Hz"
        )

        self.draw_chart(
            x + 12, section_y + 56,
            chart_w - 24, section_h - 74,
            [(r["Time_s"], r["Wind_Hz"]) for r in self.records],
            COLORS["blue"], "Hz"
        )

        compass_x = x + chart_w + 12

        self.panel(
            compass_x, section_y, compass_w, section_h,
            "Wind direction",
            "Most frequently recorded sector"
        )

        counts = Counter(r["Wind_Direction"] for r in self.records)

        self.draw_compass(
            compass_x + compass_w / 2,
            section_y + section_h * 0.53,
            min(compass_w * 0.34, section_h * 0.34),
            counts
        )

        lower_y = section_y + section_h + 12
        lower_h = max(80, height - lower_y - 49)

        self.panel(
            x, lower_y, available, lower_h,
            "ADDITIONAL SENSOR INFORMATION"
        )

        lm = [r["LM35_Temp_C"] for r in self.records]
        dht = [r["DHT_Temp_C"] for r in self.records]
        bearing = [r["Wind_Bearing"] for r in self.records]

        direction, count = counts.most_common(1)[0]
        percentage = count / len(self.records) * 100

        columns = [
            ("LM35 TEMPERATURE", f"{mean(lm):.2f} °C", "ANALOGUE SENSOR"),
            ("DHT22 TEMPERATURE", f"{mean(dht):.2f} °C", "DIGITAL SENSOR"),
            ("WIND BEARING", f"{mean(bearing):.1f}°", "NUMERICAL BEARING"),
            ("PREVAILING SECTOR", direction, f"{percentage:.1f}% OF RECORDS"),
        ]

        cell_w = available / 4

        for i, (title, value, detail) in enumerate(columns):
            cx = x + i * cell_w + 15

            if i:
                self.line(
                    x + i * cell_w, lower_y + 44,
                    x + i * cell_w, lower_y + lower_h - 10,
                    COLORS["border"]
                )

            self.text(cx, lower_y + 57, title, 7, COLORS["muted"], True)
            self.text(cx, lower_y + 80, value, 14, COLORS["dark"], True)

            if lower_h > 105:
                self.text(cx, lower_y + 99, detail, 7, COLORS["muted"])

    # --------------------------------------------------------
    # CHART ENGINE
    # --------------------------------------------------------

    def draw_chart(self, x, y, width, height, points, color, unit):
        if width < 100 or height < 90 or len(points) < 2:
            return

        left = x + 48
        right = x + width - 12
        top = y + 10
        bottom = y + height - 30

        xs = [p[0] for p in points]
        ys = [p[1] for p in points]

        xmin, xmax = min(xs), max(xs)
        ymin, ymax = min(ys), max(ys)

        if xmin == xmax:
            xmax += 1
        if ymin == ymax:
            ymin -= 1
            ymax += 1

        padding = (ymax - ymin) * 0.12
        ymin -= padding
        ymax += padding

        plot_w = right - left
        plot_h = bottom - top

        for i in range(5):
            fraction = i / 4
            gy = bottom - fraction * plot_h
            value = ymin + fraction * (ymax - ymin)

            self.line(left, gy, right, gy, COLORS["grid"])
            self.text(left - 8, gy, f"{value:.1f}", 7, COLORS["muted"], anchor="e")

        for i in range(5):
            fraction = i / 4
            gx = left + fraction * plot_w
            value = xmin + fraction * (xmax - xmin)

            self.line(gx, top, gx, bottom, COLORS["grid"])
            self.text(gx, bottom + 13, f"{value:.0f}", 7, COLORS["muted"], anchor="center")

        coordinates = []

        for xv, yv in points:
            px = left + (xv - xmin) / (xmax - xmin) * plot_w
            py = bottom - (yv - ymin) / (ymax - ymin) * plot_h
            coordinates.extend([px, py])

        self.canvas.create_line(
            *coordinates,
            fill=color,
            width=2,
            smooth=False
        )

        step = max(1, len(points) // 30)

        for i in range(0, len(points), step):
            px = coordinates[i * 2]
            py = coordinates[i * 2 + 1]

            self.canvas.create_oval(
                px - 2, py - 2, px + 2, py + 2,
                fill=color,
                outline=COLORS["white"],
                width=1
            )

        self.text(x + 5, top + plot_h / 2, unit, 7, COLORS["muted"], anchor="center")
        self.text(
            (left + right) / 2, y + height - 3,
            "ELAPSED TIME (SECONDS)",
            7, COLORS["muted"], anchor="center"
        )

    # --------------------------------------------------------
    # WIND COMPASS
    # --------------------------------------------------------

    def draw_compass(self, cx, cy, radius, counts):
        directions = ["N", "NE", "E", "SE", "S", "SW", "W", "NW"]
        maximum = max(counts.values()) if counts else 1
        prevailing = counts.most_common(1)[0][0] if counts else "N"

        self.canvas.create_oval(
            cx - radius, cy - radius,
            cx + radius, cy + radius,
            outline=COLORS["border"], width=1
        )

        self.canvas.create_oval(
            cx - radius * 0.67, cy - radius * 0.67,
            cx + radius * 0.67, cy + radius * 0.67,
            outline=COLORS["border"], dash=(3, 4)
        )

        for i, direction in enumerate(directions):
            angle = math.radians(i * 45 - 90)
            outer = radius * 0.87
            inner = radius * 0.23

            value = counts.get(direction, 0)
            fraction = value / maximum if maximum else 0
            length = inner + fraction * (outer - inner)

            x1 = cx + inner * math.cos(angle)
            y1 = cy + inner * math.sin(angle)
            x2 = cx + length * math.cos(angle)
            y2 = cy + length * math.sin(angle)

            bar_color = COLORS["blue"] if direction == prevailing else COLORS["teal"]

            self.canvas.create_line(
                x1, y1, x2, y2,
                fill=bar_color, width=4, capstyle=tk.ROUND
            )

            lx = cx + radius * 1.12 * math.cos(angle)
            ly = cy + radius * 1.12 * math.sin(angle)

            self.text(
                lx, ly, direction, 8,
                COLORS["blue"] if direction == prevailing else COLORS["muted"],
                direction == prevailing,
                "center"
            )

        self.canvas.create_oval(
            cx - 5, cy - 5, cx + 5, cy + 5,
            fill=COLORS["dark"], outline=""
        )

        self.text(
            cx, cy + radius + 24,
            f"PREVAILING: {prevailing}",
            8, COLORS["blue"], True, "center"
        )

    # --------------------------------------------------------
    # TREND ANALYSIS
    # --------------------------------------------------------

    def draw_trends(self, width, height):
        x = 228
        available = width - x - 25

        self.text(x, 105, "PARAMETER INVESTIGATION", 9, COLORS["muted"], True)
        self.text(x, 123, "Select a measurement to inspect its temporal behaviour.", 8, COLORS["subtle"])

        selector_x = x
        selector_y = 145
        selector_w = 205

        self.rect(
            selector_x, selector_y,
            selector_x + selector_w, selector_y + 39,
            COLORS["white"], COLORS["border"]
        )

        selected = self.parameter_names[self.parameter_index]

        self.text(selector_x + 13, selector_y + 20, selected, 9, COLORS["text"], True)
        self.text(selector_x + selector_w - 18, selector_y + 20, "▼", 8, COLORS["blue"], True, "center")

        self.add_hit(
            selector_x, selector_y,
            selector_x + selector_w, selector_y + 39,
            ("next_parameter",)
        )

        field, unit, color = PARAMETERS[selected]
        values = [r[field] for r in self.records]

        summary_x = selector_x + selector_w + 20
        summary_width = (available - selector_w - 20) / 3

        summaries = [
            ("AVERAGE", mean(values)),
            ("MINIMUM", min(values)),
            ("MAXIMUM", max(values)),
        ]

        for i, (title, value) in enumerate(summaries):
            sx = summary_x + i * summary_width
            self.text(sx, selector_y + 7, title, 7, COLORS["muted"], True)
            self.text(sx, selector_y + 25, f"{value:.3f} {unit}", 12, COLORS["dark"], True)

        chart_y = 203
        chart_h = height - chart_y - 65

        self.panel(
            x, chart_y, available, chart_h,
            selected.upper() + " / TIME SERIES",
            "Recorded sensor measurements · chronological order"
        )

        self.draw_chart(
            x + 12, chart_y + 56,
            available - 24, chart_h - 75,
            [(r["Time_s"], r[field]) for r in self.records],
            color, unit
        )

        note_y = chart_y + chart_h + 12

        self.text(
            x, note_y,
            f"OBSERVATIONS: {len(values)} measurements  |  "
            f"RANGE: {max(values) - min(values):.3f} {unit}",
            8, COLORS["muted"]
        )

    # --------------------------------------------------------
    # DATA EXPLORER
    # --------------------------------------------------------

    def search_changed(self):
        self.table_offset = 0

        if self.page == "records":
            self.draw()

    def filtered_records(self):
        query = self.search_var.get().strip().lower()

        if not query:
            return self.records

        result = []

        for row in self.records:
            values = " ".join(str(row[f]) for f in FIELDS)

            if query in values.lower():
                result.append(row)

        return result

    def draw_records(self, width, height):
        x = 228
        available = width - x - 25

        self.text(x, 105, "DATA INSPECTION", 9, COLORS["muted"], True)
        self.text(x, 123, "Search and inspect individual sensor readings.", 8, COLORS["subtle"])

        search_x = x
        search_y = 145
        search_w = 290
        search_h = 36

        self.rect(
            search_x, search_y,
            search_x + search_w, search_y + search_h,
            COLORS["white"], COLORS["border"]
        )

        self.text(search_x + 12, search_y + 18, "⌕", 15, COLORS["muted"], anchor="center")

        self.canvas.create_window(
            search_x + 35,
            search_y + 18,
            window=self.search_entry,
            width=search_w - 48,
            height=25,
            anchor="center"
        )

        filtered = self.filtered_records()

        self.text(
            search_x + search_w + 18, search_y + 19,
            f"{len(filtered)} MATCHING RECORDS",
            8, COLORS["muted"], True
        )

        table_y = 199
        table_bottom = height - 55
        table_h = table_bottom - table_y

        self.rect(x, table_y, x + available, table_bottom, COLORS["white"], COLORS["border"])

        header_h = 38
        self.rect(x, table_y, x + available, table_y + header_h, "#EDF2F5")

        column_weights = [0.105, 0.105, 0.105, 0.105, 0.13, 0.13, 0.13, 0.19]
        col_x = [x]

        for weight in column_weights:
            col_x.append(col_x[-1] + available * weight)

        for i, field in enumerate(FIELDS):
            self.text(
                col_x[i] + 8, table_y + header_h / 2,
                FIELD_LABELS[field], 7, COLORS["muted"], True
            )

        row_height = 34
        visible_rows = max(1, int((table_h - header_h) / row_height))
        max_offset = max(0, len(filtered) - visible_rows)

        self.table_offset = min(self.table_offset, max_offset)

        displayed = filtered[
            self.table_offset:self.table_offset + visible_rows
        ]

        for index, row in enumerate(displayed):
            ry = table_y + header_h + index * row_height

            if index % 2 == 0:
                self.rect(x, ry, x + available, ry + row_height, "#FAFCFD")

            self.line(x, ry + row_height, x + available, ry + row_height, COLORS["grid"])

            for i, field in enumerate(FIELDS):
                value = row[field]
                display = value if field == "Wind_Direction" else f"{value:.2f}"

                self.text(
                    col_x[i] + 8, ry + row_height / 2,
                    display, 8,
                    COLORS["blue"] if field == "Wind_Direction" else COLORS["text"],
                    field == "Wind_Direction"
                )

        self.button(
            x + available - 150, height - 47,
            65, 25, "PREVIOUS", ("table_scroll", -1)
        )

        self.button(
            x + available - 77, height - 47,
            65, 25, "NEXT", ("table_scroll", 1)
        )

        self.text(
            x + 10, height - 34,
            f"Showing {self.table_offset + 1 if filtered else 0} "
            f"to {self.table_offset + len(displayed)} of {len(filtered)}",
            7, COLORS["muted"]
        )

    # --------------------------------------------------------
    # INTERACTIONS
    # --------------------------------------------------------

    def on_click(self, event):
        for x1, y1, x2, y2, action in reversed(self.hit_regions):
            if x1 <= event.x <= x2 and y1 <= event.y <= y2:
                self.handle_action(action)
                return

    def handle_action(self, action):
        kind = action[0]

        if kind == "page":
            self.page = action[1]
            self.table_offset = 0
            self.draw()

        elif kind == "next_parameter":
            self.parameter_index = (
                self.parameter_index + 1
            ) % len(self.parameter_names)
            self.draw()

        elif kind == "table_scroll":
            self.scroll_table(action[1])

    def on_mousewheel(self, event):
        if self.page == "records":
            self.scroll_table(-1 if event.delta > 0 else 1)

    def scroll_table(self, amount):
        if self.page != "records":
            return

        filtered = self.filtered_records()
        self.table_offset += amount * 5

        self.table_offset = max(
            0,
            min(self.table_offset, max(0, len(filtered) - 1))
        )

        self.draw()


# ============================================================
# STARTUP
# ============================================================

def main():
    path = DEFAULT_FILE

    if not os.path.exists(path):
        temp = tk.Tk()
        temp.withdraw()

        messagebox.showinfo(
            "NIWE Dataset",
            "Select your NIWE_cleaned_data.csv file."
        )

        path = filedialog.askopenfilename(
            title="Open NIWE cleaned dataset",
            filetypes=[("CSV files", "*.csv")]
        )

        temp.destroy()

        if not path:
            return

    try:
        records = load_dataset(path)

    except Exception as error:
        temp = tk.Tk()
        temp.withdraw()

        messagebox.showerror("Dataset error", str(error))
        temp.destroy()
        return

    root = tk.Tk()
    NIWEWorkstation(root, records, path)
    root.mainloop()


if __name__ == "__main__":
    main()
