import time
from pathlib import Path
import pandas as pd
import requests

""" OLD IMPLEMENTATION """
""" consists of areas covered by both APS and AEP. currently, no AEP data is being trained on """
""" ap_weather_data_aquisition.py can also get historical forecast data """
URL = "https://archive-api.open-meteo.com/v1/archive"

START_DATE = "2025-10-01"
END_DATE = "2026-10-02"
TIMEZONE = "America/New_York"

TEMP_UNIT = "fahrenheit"
WIND_UNIT = "mph"
PRECIP_UNIT = "inch"

LOCATIONS = {
    # WV
    "Charleston_WV":  (38.3498, -81.6326),
    "Huntington_WV":  (38.4192, -82.4452),
    "Parkersburg_WV": (39.2667, -81.5615),
    "Wheeling_WV":    (40.0640, -80.7209),
    "Morgantown_WV":  (39.6295, -79.9559),
    "Clarksburg_WV":  (39.2807, -80.3445),
    "Elkins_WV":      (38.9262, -79.8467),
    "Martinsburg_WV": (39.4562, -77.9639),
    "Moorefield_WV":  (39.0626, -78.9695),
    "Summersville_WV": (38.2812, -80.8559),
    "Beckley_WV":     (37.7782, -81.1882),
    "Lewisburg_WV":   (37.8018, -80.4456),
    "Logan_WV":       (37.8487, -81.9926),
    "Bluefield_WV":   (37.2698, -81.2223),
    # OH
    "Columbus_OH":    (39.9612, -82.9988),
    "Canton_OH":      (40.7989, -81.3784),
    "Athens_OH":      (39.3292, -82.1013),
    "Lima_OH":        (40.7426, -84.1052),
    # Indiana
    "FortWayne_IN":   (41.0793, -85.1394),
    "SouthBend_IN":   (41.6764, -86.2520),
    # Kentucky
    "Pikeville_KY":   (37.4793, -82.5188),
    # Virginia
    "Roanoke_VA":     (37.2710, -79.9414),
    # Tennessee
    "Bristol_TN":     (36.5951, -82.1887),
    # Pennsylvania
    "Washington_PA":  (40.1740, -80.2462),
    "Butler_PA":      (40.8612, -79.8953),
    "Johnstown_PA":   (40.3267, -78.9220),
    "Chambersburg_PA": (39.9376, -77.6619),
    # Maryland
    "Cumberland_MD":  (39.6529, -78.7625),
    "Frederick_MD":   (39.4143, -77.4105),
}

HOURLY_VARS = [
    "temperature_2m",
    "relative_humidity_2m",
    "dew_point_2m",
    "apparent_temperature",
    "wind_speed_10m",
    "cloud_cover",
    "shortwave_radiation",
    "precipitation",
    "snow_depth",
    "sunshine_duration"
]

DATA_DIR = Path("../data/meteo/raw")
PAUSE_BETWEEN_REQUESTS = 3

##---------------------------------

def fetch_data(lat, lon):
    """fetches hourly weather conditions for specified latitude and longitude and variables"""
    params = {"latitude": lat, "longitude": lon, "start_date": START_DATE, "end_date": END_DATE,
              "hourly": ",".join(HOURLY_VARS),
              "timezone": TIMEZONE, "timeformat": "unixtime"}
    for attempt in range(1, 6):
        r = requests.get(URL, params=params, timeout=60)
        if r.status_code == 200:
            return r.json()
        if r.status_code == 429 or r.status_code >= 500:
            time.sleep(20 * attempt)
            continue
        raise RuntimeError(f"Open-Meteo error {r.status_code}: {r.text[:300]}")
    raise RuntimeError("Open-Meteo kept failing after 5 tries")


def main():
    n = 1
    for location in LOCATIONS:
        lat, lon = LOCATIONS[location]
        rows = fetch_data(lat, lon)

        rows_df = pd.DataFrame(rows)

        file_path = DATA_DIR / f"{location:}_weather_{START_DATE:}_{END_DATE:}.csv"
        rows_df.to_csv(file_path, index=False)

        print(f"{location:} done. {n} / {len(LOCATIONS)} complete.")
        n += 1

        time.sleep(PAUSE_BETWEEN_REQUESTS)


if __name__ == "__main__":
    main()