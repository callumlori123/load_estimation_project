import pandas as pd

EIA_CSV = "data/EIA/raw/AP_raw_2026-10-01T04_2026-12-01T03.csv"
WEATHER_CSV = "data/meteo/AP_Weighted_Weather_Total_2026-10-01_2026-12-01.csv"
OUT_CSV = "data/AP_merged_hourly_FORECAST.csv"
TZ = "America/New_York"

eia = pd.read_csv(EIA_CSV)
eia.index = pd.to_datetime(eia.pop("period"), format="%Y-%m-%dT%H", utc=True)
load = eia["value"]  # EIA 'megawatthours' per hour = average MW

wx = pd.read_csv(WEATHER_CSV)
wx.index = pd.to_datetime(wx.pop("time"), unit="s", utc=True)
wx = wx.drop(columns=["datetime", "day_of_week"], errors="ignore")

assert not load.index.duplicated().any() and not wx.index.duplicated().any(), "duplicate timestamps"

grid = pd.date_range(load.index.min(), load.index.max(), freq="h", tz="UTC", name="time_utc")
local = grid.tz_convert(TZ)
df = pd.DataFrame({"time_local": local.strftime("%Y-%m-%d %H:%M"),
                   "load_mw": load.reindex(grid),
                   "day_of_week": local.day_name()}, index=grid).join(wx)

mismatch = int((eia["day_of_week"] != df["day_of_week"].reindex(eia.index)).sum())
print(f"EIA day_of_week disagrees with the local weekday on {mismatch} rows" + (" <-- CHECK" if mismatch else ""))

df.to_csv(OUT_CSV)


gap = df["load_mw"].isna()

print(f"{len(df):,} hourly rows, {df.index.min()} -> {df.index.max()} (UTC)")
print(f"{gap.sum()} hours with no EIA load (left empty); {(~gap).sum():,} usable for training")
print(f"hours with any weather value missing: {int(df[wx.columns].isna().any(axis=1).sum())}")
for _, g in df[gap].groupby((gap != gap.shift()).cumsum()[gap]):
    print(f"  no load: {g.time_local.iloc[0]} -> {g.time_local.iloc[-1]} local ({len(g)} h)")
print(f"saved {OUT_CSV}")
