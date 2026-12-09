import time
from pathlib import Path
from datetime import date
import numpy as np
import pandas as pd
import requests
import joblib


class LoadForecaster:
    def __init__(self, model_path="load_forecasting/split_model.pkl"):
        ##--------- CONFIG ---------##
        self.URL = "https://api.open-meteo.com/v1/forecast"

        self.TIMEZONE = "America/New_York"
        self.DATE = date.today().strftime("%Y-%m-%d")

        self.TEMP_UNIT = "fahrenheit"
        self.WIND_UNIT = "mph"
        self.PRECIP_UNIT = "inch"

        self.LOCATIONS = {
            # WV
            "Monongalia, WV": {"center_coords": (39.6295, -79.9559), "gdp_millions": 9410, "households": 44629, "ap_coverage_pct": 100},
            "Marion, WV": {"center_coords": (39.4851, -80.1426), "gdp_millions": 2510, "households": 23410, "ap_coverage_pct": 100},
            "Wetzel, WV": {"center_coords": (39.6059, -80.6409), "gdp_millions": 845, "households": 6120, "ap_coverage_pct": 100},
            "Preston, WV": {"center_coords": (39.4674, -79.6738), "gdp_millions": 915, "households": 13650, "ap_coverage_pct": 100},
            "Taylor, WV": {"center_coords": (39.3364, -80.0306), "gdp_millions": 480, "households": 6450, "ap_coverage_pct": 100},
            "Harrison, WV": {"center_coords": (39.2844, -80.3601), "gdp_millions": 4250, "households": 27800, "ap_coverage_pct": 100},
            "Barbour, WV": {"center_coords": (39.1363, -79.9983), "gdp_millions": 395, "households": 6350, "ap_coverage_pct": 100},
            "Tucker, WV": {"center_coords": (39.1172, -79.5714), "gdp_millions": 290, "households": 2950, "ap_coverage_pct": 100},
            "Tyler, WV": {"center_coords": (39.4756, -80.8741), "gdp_millions": 580, "households": 3450, "ap_coverage_pct": 100},
            "Pleasants, WV": {"center_coords": (39.3900, -81.1643), "gdp_millions": 610, "households": 2900, "ap_coverage_pct": 100},
            "Ritchie, WV": {"center_coords": (39.1866, -81.0558), "gdp_millions": 420, "households": 3750, "ap_coverage_pct": 100},
            "Doddridge, WV": {"center_coords": (39.2604, -80.6728), "gdp_millions": 650, "households": 2850, "ap_coverage_pct": 100},
            "Gilmer, WV": {"center_coords": (38.9329, -80.8528), "gdp_millions": 240, "households": 2700, "ap_coverage_pct": 100},
            "Lewis, WV": {"center_coords": (38.9950, -80.5050), "gdp_millions": 630, "households": 6900, "ap_coverage_pct": 100},
            "Upshur, WV": {"center_coords": (38.8997, -80.2312), "gdp_millions": 710, "households": 9300, "ap_coverage_pct": 100},
            "Randolph, WV": {"center_coords": (38.7844, -79.8732), "gdp_millions": 980, "households": 11400, "ap_coverage_pct": 100},
            "Pocahontas, WV": {"center_coords": (38.3184, -80.0101), "gdp_millions": 310, "households": 3500, "ap_coverage_pct": 95},
            "Greenbrier, WV": {"center_coords": (37.9549, -80.4439), "gdp_millions": 1250, "households": 14500, "ap_coverage_pct": 100},
            "Nicholas, WV": {"center_coords": (38.2938, -80.7963), "gdp_millions": 820, "households": 10200, "ap_coverage_pct": 100},
            "Fayette, WV": {"center_coords": (38.0401, -81.0543), "gdp_millions": 1450, "households": 16800, "ap_coverage_pct": 60},
            "Monroe, WV": {"center_coords": (37.5552, -80.5401), "gdp_millions": 330, "households": 5600, "ap_coverage_pct": 100},
            "Summers, WV": {"center_coords": (37.6631, -80.8913), "gdp_millions": 340, "households": 5200, "ap_coverage_pct": 100},
            "Wood, WV": {"center_coords": (39.2064, -81.5173), "gdp_millions": 4850, "households": 35400, "ap_coverage_pct": 100},
            "Wirt, WV": {"center_coords": (39.0232, -81.3780), "gdp_millions": 140, "households": 2300, "ap_coverage_pct": 100},
            "Calhoun, WV": {"center_coords": (38.8475, -81.1171), "gdp_millions": 130, "households": 2600, "ap_coverage_pct": 100},
            "Clay, WV": {"center_coords": (38.4619, -81.0694), "gdp_millions": 190, "households": 3200, "ap_coverage_pct": 40},
            "Webster, WV": {"center_coords": (38.4830, -80.4283), "gdp_millions": 200, "households": 3400, "ap_coverage_pct": 100},
            "Brooke, WV": {"center_coords": (40.2796, -80.5960), "gdp_millions": 950, "households": 9300, "ap_coverage_pct": 100},
            "Hancock, WV": {"center_coords": (40.5284, -80.5841), "gdp_millions": 1150, "households": 12500, "ap_coverage_pct": 100},
            "Pendleton, WV": {"center_coords": (38.6811, -79.3569), "gdp_millions": 210, "households": 2700, "ap_coverage_pct": 100},
            "Grant, WV": {"center_coords": (39.1030, -79.1824), "gdp_millions": 650, "households": 4800, "ap_coverage_pct": 100},
            "Hardy, WV": {"center_coords": (39.0142, -78.8576), "gdp_millions": 620, "households": 5600, "ap_coverage_pct": 100},
            "Mineral, WV": {"center_coords": (39.4184, -78.9377), "gdp_millions": 850, "households": 11300, "ap_coverage_pct": 100},
            "Hampshire, WV": {"center_coords": (39.3149, -78.6019), "gdp_millions": 610, "households": 9400, "ap_coverage_pct": 100},
            "Morgan, WV": {"center_coords": (39.5606, -78.2570), "gdp_millions": 480, "households": 7300, "ap_coverage_pct": 100},
            "Berkeley, WV": {"center_coords": (39.4674, -78.0264), "gdp_millions": 4950, "households": 48500, "ap_coverage_pct": 100},
            "Jefferson, WV": {"center_coords": (39.3082, -77.8631), "gdp_millions": 2150, "households": 22100, "ap_coverage_pct": 100},

            # MD
            "Garrett, MD": {"center_coords": (39.5298, -79.2319), "gdp_millions": 1150, "households": 11900, "ap_coverage_pct": 100},
            "Allegany, MD": {"center_coords": (39.6251, -78.6946), "gdp_millions": 2850, "households": 27300, "ap_coverage_pct": 100},
            "Washington, MD": {"center_coords": (39.6015, -77.8105), "gdp_millions": 7850, "households": 59800, "ap_coverage_pct": 100},
            "Frederick, MD": {"center_coords": (39.4721, -77.4011), "gdp_millions": 15400, "households": 104500, "ap_coverage_pct": 100},
            "Carroll, MD": {"center_coords": (39.5663, -77.0163), "gdp_millions": 6850, "households": 62100, "ap_coverage_pct": 40},

            # VA
            "Frederick, VA": {"center_coords": (39.2069, -78.2618), "gdp_millions": 5850, "households": 34200, "ap_coverage_pct": 100},
            "Winchester, VA": {"center_coords": (39.1857, -78.1633), "gdp_millions": 2950, "households": 11400, "ap_coverage_pct": 100},
            "Clarke, VA": {"center_coords": (39.1189, -77.9863), "gdp_millions": 610, "households": 5600, "ap_coverage_pct": 100},
            "Warren, VA": {"center_coords": (38.9048, -78.2045), "gdp_millions": 1650, "households": 15200, "ap_coverage_pct": 100},
            "Rappahannock, VA": {"center_coords": (38.6811, -78.1691), "gdp_millions": 380, "households": 3100, "ap_coverage_pct": 100},
            "Madison, VA": {"center_coords": (38.3846, -78.2831), "gdp_millions": 490, "households": 5400, "ap_coverage_pct": 50},
            "Highland, VA": {"center_coords": (38.3582, -79.5693), "gdp_millions": 85, "households": 950, "ap_coverage_pct": 100},

            # PA
            "Washington, PA": {"center_coords": (40.1873, -80.2543), "gdp_millions": 12450, "households": 87400, "ap_coverage_pct": 100},
            "Greene, PA": {"center_coords": (39.8517, -80.2223), "gdp_millions": 2350, "households": 13900, "ap_coverage_pct": 100},
            "Fayette, PA": {"center_coords": (39.9189, -79.6738), "gdp_millions": 4150, "households": 54200, "ap_coverage_pct": 100},
            "Westmoreland, PA": {"center_coords": (40.3103, -79.4674), "gdp_millions": 19390, "households": 154979, "ap_coverage_pct": 100},
            "Armstrong, PA": {"center_coords": (40.8123, -79.4674), "gdp_millions": 1950, "households": 28100, "ap_coverage_pct": 100},
            "Indiana, PA": {"center_coords": (40.6300, -79.0911), "gdp_millions": 2850, "households": 33200, "ap_coverage_pct": 100},
            "Jefferson, PA": {"center_coords": (41.1306, -78.9950), "gdp_millions": 1450, "households": 17800, "ap_coverage_pct": 40},
            "Clarion, PA": {"center_coords": (41.1912, -79.4217), "gdp_millions": 1250, "households": 15600, "ap_coverage_pct": 50},
            "Somerset, PA": {"center_coords": (39.9723, -79.0253), "gdp_millions": 2550, "households": 29800, "ap_coverage_pct": 100},
            "Bedford, PA": {"center_coords": (40.0071, -78.4908), "gdp_millions": 1850, "households": 19900, "ap_coverage_pct": 100},
            "Fulton, PA": {"center_coords": (39.9248, -78.0125), "gdp_millions": 420, "households": 5800, "ap_coverage_pct": 100},
            "Franklin, PA": {"center_coords": (39.9298, -77.7214), "gdp_millions": 7950, "households": 61200, "ap_coverage_pct": 100},
            "Butler, PA": {"center_coords": (40.9126, -79.9142), "gdp_millions": 10850, "households": 79400, "ap_coverage_pct": 70},
        }

        self.HOURLY_VARS = [
            "temperature_2m",
            "relative_humidity_2m",
            "dew_point_2m",
            "apparent_temperature",
            "wind_speed_10m",
            "cloud_cover",
            "shortwave_radiation",
            "precipitation",
            "snow_depth",
            "sunshine_duration",
        ]

        self.DATA_DIR = Path("weather_forecasts/")
        self.PAUSE_BETWEEN_REQUESTS = 3.5

        for loc, data in self.LOCATIONS.items():
            coverage_multiplier = data["ap_coverage_pct"] / 100.0
            data["adj_gdp"] = data["gdp_millions"] * coverage_multiplier
            data["adj_households"] = data["households"] * coverage_multiplier

        total_adj_gdp = sum(data["adj_gdp"] for data in self.LOCATIONS.values())
        total_adj_households = sum(data["adj_households"] for data in self.LOCATIONS.values())

        for loc, data in self.LOCATIONS.items():
            gdp_weight = data["adj_gdp"] / total_adj_gdp
            household_weight = data["adj_households"] / total_adj_households
            data["weight"] = (gdp_weight + household_weight) / 2.0

        self.trained_model = joblib.load(model_path)

    def fetch_data(self, lat, lon):
        params = {
            "latitude": lat,
            "longitude": lon,
            "hourly": ",".join(self.HOURLY_VARS),
            "timezone": self.TIMEZONE,
            "timeformat": "unixtime",
            "temperature_unit": self.TEMP_UNIT,
            "wind_speed_unit": self.WIND_UNIT,
            "precipitation_unit": self.PRECIP_UNIT,
            "forecast_days": 7,
        }

        for attempt in range(1, 6):
            r = requests.get(self.URL, params=params, timeout=60)
            if r.status_code == 200:
                return r.json()
            if r.status_code == 429 or r.status_code >= 500:
                time.sleep(20 * attempt)
                continue
            raise RuntimeError(f"Open-Meteo error {r.status_code}: {r.text[:300]}")
        raise RuntimeError("Open-Meteo kept failing after 5 tries")

    def get_weighted_weather_forecast(self, progress_callback=None):
        self.DATA_DIR.mkdir(parents=True, exist_ok=True)
        file_path = self.DATA_DIR / f"AP_Weighted_Weather_Total_{self.DATE}.csv"
        if file_path.is_file():
            return file_path

        master_df = None
        total_locs = len(self.LOCATIONS)

        for n, (loc_name, data) in enumerate(self.LOCATIONS.items(), 1):
            lat, lon = data["center_coords"]
            weight = data["weight"]

            raw_json = self.fetch_data(lat, lon)
            temp_df = pd.DataFrame(raw_json["hourly"])

            time_col = temp_df["time"]
            weighted_metrics = temp_df[self.HOURLY_VARS] * weight

            if master_df is None:
                master_df = weighted_metrics.copy()
                master_df["time"] = time_col
            else:
                master_df[self.HOURLY_VARS] += weighted_metrics

            if progress_callback:
                progress_callback(n / total_locs, f"Fetching {loc_name} ({n}/{total_locs})")

            time.sleep(self.PAUSE_BETWEEN_REQUESTS)

        master_df = master_df[["time"] + self.HOURLY_VARS]
        master_df["time_local"] = pd.to_datetime(
            master_df["time"], unit="s", utc=True
        ).dt.tz_convert(self.TIMEZONE)
        master_df["day_of_week"] = master_df["time_local"].dt.day_name()

        master_df.to_csv(file_path, index=False)
        return file_path

    def get_load_forecast(self, progress_callback=None):
        file_path = self.get_weighted_weather_forecast(progress_callback=progress_callback)
        df = pd.read_csv(file_path)

        df["time_local"] = pd.to_datetime(df["time_local"], utc=True).dt.tz_convert(self.TIMEZONE)
        df = df.sort_values("time_local").reset_index(drop=True)

        df["hour"] = df["time_local"].dt.hour
        df["month"] = df["time_local"].dt.month
        df["dayofweek"] = df["time_local"].dt.dayofweek
        df["date"] = df["time_local"].dt.strftime("%Y-%m-%d")
        df["day_label"] = df["time_local"].dt.strftime("%a %b %d")

        features = self.HOURLY_VARS + ["hour", "month", "dayofweek"]
        df = df.dropna(subset=features).copy()

        df["pred_load_mw"] = self.trained_model.predict(df[features])
        df["load_upper"] = df["pred_load_mw"] * 1.035
        df["load_lower"] = df["pred_load_mw"] * 0.965

        return df

    def estimate_cost(
        self,
        forecast_df,
        flat_rate=0.142,
        typical_daily_kwh=33.0,
        baseline_load_mw=5200.0,
        weather_sensitivity=0.65,
        commercial_baseline_kw=100.0,
        demand_charge_rate=18.20,
        peak_threshold_mw=7200.0,
        minimum_load = 4000.0,
        maximum_load = 9000.0
    ):
        df = forecast_df.copy()

        # Weather adjusted bill forecast
        load_deviation = (df["pred_load_mw"] - baseline_load_mw) / baseline_load_mw
        df["usage_multiplier"] = np.clip(1.0 + weather_sensitivity * load_deviation, 0.60, 1.80)

        baseline_hourly_kwh = typical_daily_kwh / 24.0
        df["est_hourly_kwh"] = baseline_hourly_kwh * df["usage_multiplier"]
        df["est_hourly_cost"] = df["est_hourly_kwh"] * flat_rate
        df["baseline_hourly_cost"] = baseline_hourly_kwh * flat_rate

        # Grid strain
        df["grid_strain_pct"] = (
            np.clip((df["pred_load_mw"] - minimum_load) / (maximum_load - minimum_load),
                    0.0, 1.0) * 100.0
        )
        df["strain_level"] = pd.cut(
            df["grid_strain_pct"],
            bins=[-1, 40, 65, 80, 101],
            labels=["Normal", "Elevated", "High Strain", "Very High Strain"],
        )

        # Commercial peak demand penalty estimate
        df["est_commercial_kw"] = commercial_baseline_kw * (df["pred_load_mw"] / peak_threshold_mw)
        df["peak_demand_warning"] = df["pred_load_mw"] >= peak_threshold_mw
        df["est_demand_penalty"] = (
            np.maximum(df["est_commercial_kw"] - commercial_baseline_kw, 0.0) * demand_charge_rate
        )

        return df