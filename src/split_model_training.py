import pandas as pd
import lightgbm as lgb
from sklearn.metrics import mean_absolute_error, mean_absolute_percentage_error
import matplotlib.pyplot as plt
import joblib

# loading in data, parameters
df = pd.read_csv('../data/AP_merged_hourly.csv')

df['time_local'] = pd.to_datetime(df['time_local'])
df = df.sort_values('time_local')

df['hour'] = df['time_local'].dt.hour
df['month'] = df['time_local'].dt.month
df['dayofweek'] = df['time_local'].dt.day_of_week

target = 'load_mw'
features = [
    'temperature_2m', 'relative_humidity_2m', 'dew_point_2m',
    'apparent_temperature', 'wind_speed_10m', 'cloud_cover',
    'shortwave_radiation', 'precipitation', 'snow_depth',
    'sunshine_duration', 'hour', 'month', 'dayofweek'
]

df = df.dropna(subset=[target] + features) # drop na vals

## TRAINING
slice_share = 0.8
split_index = int(len(df) * slice_share)
train = df.iloc[:split_index]
test = df.iloc[split_index:]

X_train, y_train = train[features], train[target]
X_test, y_test = test[features], test[target]

model = lgb.LGBMRegressor(
    n_estimators=500,
    learning_rate=0.05,
    random_state=42
)

model.fit(X_train, y_train)


preds = model.predict(X_test)
mae = mean_absolute_error(y_test, preds)
mape = mean_absolute_percentage_error(y_test, preds) * 100

print(f"Mean Absolute Error=: {mae:.2f} MW")
print(f"Mean Absolute Percentage Error: {mape:.2f}%")

## SAVE MODEL ##
joblib.dump(model, "../models/split_model.pkl")
print("Model saved to load_forecasting/split_model.pkl")

## PLOTTING 
plt.figure()
plt.plot(test['time_local'], test['load_mw'], label='Actual load', color='g', alpha=0.7)
plt.plot(test['time_local'], preds, label='Predicted load', color='b', alpha=0.7)
plt.title(f'Predicted vs Actual Load (last {(1-slice_share)*100:.2f}% of dataset)')
plt.ylabel('Load (MW)')
plt.legend(loc='upper right')
plt.savefig('plots/prediction.png')
plt.show()


plt.figure()
lgb.plot_importance(model, max_num_features=10, importance_type='split', figsize=(8, 4))
plt.title('Most important features')
plt.tight_layout()
plt.savefig('plots/importance.png')
plt.show()
