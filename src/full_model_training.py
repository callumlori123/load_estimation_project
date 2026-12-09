import pandas as pd
import lightgbm as lgb
from sklearn.metrics import mean_absolute_error, mean_absolute_percentage_error
import matplotlib.pyplot as plt
import joblib

target = 'load_mw'
features = [
    'temperature_2m', 'relative_humidity_2m', 'dew_point_2m',
    'apparent_temperature', 'wind_speed_10m', 'cloud_cover',
    'shortwave_radiation', 'precipitation', 'snow_depth',
    'sunshine_duration', 'hour', 'month', 'dayofweek',
]

def prepare_data(df):
    df['time_local'] = pd.to_datetime(df['time_local'])
    df = df.sort_values('time_local')
    df['hour'] = df['time_local'].dt.hour
    df['month'] = df['time_local'].dt.month
    df['dayofweek'] = df['time_local'].dt.day_of_week
    return df.dropna(subset=[target] + features)

### TRAINING MODEL ON 100% of available data
train_df = pd.read_csv('../data/AP_merged_hourly.csv')
train_df = prepare_data(train_df)

train_start = '2023-10-01 04:00:00'
train_end = '2026-10-02 03:00:00'
train = train_df[(train_df['time_local'] >= train_start) & (train_df['time_local'] <= train_end)]

X_train, y_train = train[features], train[target]

model = lgb.LGBMRegressor(
    n_estimators=500,
    learning_rate=0.05,
    random_state=42
)
model.fit(X_train, y_train)

# saving the model
joblib.dump(model, "../models/full_model.pkl")
print(f"Model trained on {len(train)} rows ({train_start} to {train_end}) and saved.")

# testing performance over nov. and dec.
forecast_df = pd.read_csv('../data/AP_merged_hourly_FORECAST.csv')
forecast_df = prepare_data(forecast_df)

test_start = '2026-10-03 00:00:00'
test_end = '2026-12-03 23:59:59'
test = forecast_df[(forecast_df['time_local'] >= test_start) & (forecast_df['time_local'] <= test_end)]

X_test, y_test = test[features], test[target]

# evaluating accuracy
preds = model.predict(X_test)
mae = mean_absolute_error(y_test, preds)
mape = mean_absolute_percentage_error(y_test, preds) * 100

print(f"Forecast Evaluation ({test_start[:10]} to {test_end[:10]}):")
print(f"Mean Absolute Error: {mae:.2f} MW")
print(f"Mean Absolute Percentage Error: {mape:.2f}%")

# plots
plt.figure(figsize=(12, 5))
plt.plot(test['time_local'], y_test, label='Actual load', color='g', alpha=0.7)
plt.plot(test['time_local'], preds, label='Predicted load (from forecast)', color='b', alpha=0.7)
plt.title('Predicted vs Actual Load Using Forecasted Weather (2026-10-03 to 2026-12-03)')
plt.ylabel('Load (MW)')
plt.xticks(rotation=45)
plt.legend(loc='upper right')
plt.tight_layout()
plt.savefig('plots/prediction_forecasted.png')
plt.show()

plt.figure()
lgb.plot_importance(model, max_num_features=10, importance_type='split', figsize=(8, 4))
plt.title('Most important features')
plt.tight_layout()
plt.savefig('plots/importance.png')
plt.show()