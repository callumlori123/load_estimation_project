import time
from pathlib import Path
import pandas as pd
import requests

### CONFIG ###
API_KEY = "gSUWTlFxkm7fOFqA4L4NJ2iPogvEnNZpuBopjfQy"
URL = "https://api.eia.gov/v2/electricity/rto/region-sub-ba-data/data/"

PARENT = "PJM"
SUBBAS = "AP"

START_TIME = "2017-10-01T04"  # first sample at 10-01-2025 at 12:00am ETC
END_TIME = "2026-10-01T03"    # last sample at 10-01-2026 at 11:00pm ETC

PAGES = 5000 # EIA max rows per request
PAUSE_BETWEEN_PAGES = 0.3 # seconds, avoids overloading server
MAX_RETRIES = 5 # program will retry failed requests 5 times before giving up

DATA_DIR = Path("../data/EIA/raw")

###

def fetch_data(start_time, end_time):
    """fetches data from EIA API in 5000-page increments until all data is collected"""
    params = {
        "api_key": API_KEY,
        "frequency": "hourly",
        "data[0]": "value",
        "facets[parent][]": [PARENT],
        "facets[subba][]": SUBBAS,
        "start": start_time,
        "end": end_time,
        "sort[0][column]": "period",
        "sort[0][direction]": "asc",
        "length": PAGES,
        "offset": 0,
    }

    rows, offset, total = [], 0, None

    with requests.Session() as s:
        while True:
            params["offset"] = offset

            for attempt in range(1, MAX_RETRIES + 1):
                try:
                    resp = s.get(URL, params=params, timeout=75)
                except requests.RequestException as exc:
                    if attempt == MAX_RETRIES:
                        raise
                    print(f"  network error ({exc}); retrying in {2 ** attempt}s")
                    time.sleep(2 ** attempt)
                    continue

                if resp.status_code == 200:
                    break

                if resp.status_code == 429 or resp.status_code >= 500:
                    if attempt == MAX_RETRIES:
                        raise RuntimeError(f"EIA API error {resp.status_code}: {resp.text[:500]}")
                    print(f"  HTTP {resp.status_code}; retrying in {2 ** attempt}s")
                    time.sleep(2 ** attempt)
                    continue

                raise RuntimeError(f"EIA API error {resp.status_code}: {resp.text[:500]}")

            payload = resp.json()
            if not isinstance(payload, dict):
                raise RuntimeError(f"Unexpected EIA response: {payload!r}")

            response = payload.get("response", {})
            for warning in response.get("warnings", []) or []:
                print(f"EIA warning: {warning}")

            data = response.get("data", [])
            total = int(response.get("total", 0))
            if not data:
                break

            rows.extend(data)
            offset += len(data)
            print(f"  fetched {offset:,} / {total:,} rows")

            if offset >= total:
                break

            time.sleep(PAUSE_BETWEEN_PAGES)

    return rows


###

def main() -> None:
    rows = fetch_data(START_TIME, END_TIME)

    rows_df = pd.DataFrame(rows)

    if 'period' in rows_df.columns:
        rows_df['day_of_week'] = pd.to_datetime(rows_df['period'], utc=True).dt.tz_convert(
            'America/New_York').dt.day_name()

    file_path = DATA_DIR / f"AP_raw_{START_TIME:}_{END_TIME:}.csv"
    rows_df.to_csv(file_path, index=False)

if __name__ == '__main__':
    main()