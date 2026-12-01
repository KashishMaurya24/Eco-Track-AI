
import numpy as np
import pandas as pd

from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error

FEATURES = [
    "lag_1",
    "lag_2",
    "lag_3",
    "lag_7",
    "rolling_mean_3",
    "rolling_mean_7",
    "day_of_week",
    "day_of_year",
    "temperature",
    "humidity"
]

def prepare_features(city_df):

    data = city_df.copy()

    # Standardize column names
    data.columns = (
        data.columns.str.strip().str.lower()
    )

    data["date"] = pd.to_datetime(
        data["date"],
        errors="coerce"
    )

    data["aqi"] = pd.to_numeric(
        data["aqi"],
        errors="coerce"
    )

    data = data.dropna(
        subset=["date", "aqi"]
    )

    data = data.sort_values(
        "date"
    ).reset_index(drop=True)

    if "temperature" not in data.columns:
        data["temperature"] = data["aqi"].mean()

    if "humidity" not in data.columns:
        data["humidity"] = 50.0

    for column in ["temperature", "humidity"]:
        data[column] = pd.to_numeric(
            data[column],
            errors="coerce"
        )

        data[column] = data[column].fillna(
            data[column].median()
        )

    # Historical AQI features
    data["lag_1"] = data["aqi"].shift(1)
    data["lag_2"] = data["aqi"].shift(2)
    data["lag_3"] = data["aqi"].shift(3)
    data["lag_7"] = data["aqi"].shift(7)

    data["rolling_mean_3"] = (
        data["aqi"].shift(1).rolling(3).mean()
    )

    data["rolling_mean_7"] = (
        data["aqi"].shift(1).rolling(7).mean()
    )

    data["day_of_week"] = data["date"].dt.dayofweek
    data["day_of_year"] = data["date"].dt.dayofyear

    data = data.dropna(
        subset=FEATURES + ["aqi"]
    )

    return data

def train_and_forecast(df, city, horizon=7):

    if horizon < 1:
        raise ValueError("Forecast horizon must be at least 1.")

    # Select city
    city_df = df[
        df["City"].astype(str) == str(city)
    ].copy()

    if len(city_df) < 20:
        raise ValueError(
            "At least 20 historical records are required."
        )

    prepared = prepare_features(city_df)

    if len(prepared) < 15:
        raise ValueError(
            "Not enough valid records for model training."
        )

    X = prepared[FEATURES]
    y = prepared["aqi"]

    # Chronological train/test split
    split_index = int(len(prepared) * 0.8)

    X_train = X.iloc[:split_index]
    X_test = X.iloc[split_index:]

    y_train = y.iloc[:split_index]
    y_test = y.iloc[split_index:]

    if len(X_test) == 0:
        raise ValueError("Test dataset is empty.")

    # Evaluation model
    evaluation_model = RandomForestRegressor(
        n_estimators=200,
        max_depth=8,
        min_samples_leaf=2,
        random_state=42,
        n_jobs=-1
    )

    evaluation_model.fit(
        X_train,
        y_train
    )

    test_predictions = evaluation_model.predict(
        X_test
    )

    mae = mean_absolute_error(
        y_test,
        test_predictions
    )

    rmse = np.sqrt(
        mean_squared_error(
            y_test,
            test_predictions
        )
    )

    # Final model using all historical observations
    final_model = RandomForestRegressor(
        n_estimators=200,
        max_depth=8,
        min_samples_leaf=2,
        random_state=42,
        n_jobs=-1
    )

    final_model.fit(X, y)

    # Prepare historical records for recursive forecasting
    history = city_df.copy()

    history.columns = (
        history.columns.str.strip().str.lower()
    )

    history["date"] = pd.to_datetime(
        history["date"]
    )

    history["aqi"] = pd.to_numeric(
        history["aqi"],
        errors="coerce"
    )

    history = history.dropna(
        subset=["date", "aqi"]
    )

    history = history.sort_values(
        "date"
    ).reset_index(drop=True)

    aqi_history = (
        history["aqi"].astype(float).tolist()
    )

    last_date = history["date"].iloc[-1]

    last_temperature = (
        float(history["temperature"].iloc[-1])
        if "temperature" in history.columns
        else 25.0
    )

    last_humidity = (
        float(history["humidity"].iloc[-1])
        if "humidity" in history.columns
        else 50.0
    )

    # Recursive forecast
    forecast_records = []

    for step in range(1, horizon + 1):

        next_date = (
            last_date + pd.Timedelta(days=step)
        )

        feature_row = pd.DataFrame([{

            "lag_1": aqi_history[-1],

            "lag_2": aqi_history[-2],

            "lag_3": aqi_history[-3],

            "lag_7": aqi_history[-7],

            "rolling_mean_3": np.mean(
                aqi_history[-3:]
            ),

            "rolling_mean_7": np.mean(
                aqi_history[-7:]
            ),

            "day_of_week": next_date.dayofweek,

            "day_of_year": next_date.dayofyear,

            "temperature": last_temperature,

            "humidity": last_humidity

        }])

        prediction = float(
            final_model.predict(
                feature_row[FEATURES]
            )[0]
        )

        prediction = max(0, prediction)

        aqi_history.append(prediction)

        forecast_records.append({

            "Date": next_date,

            "Predicted_AQI": round(
                prediction, 2
            )

        })

    forecast_df = pd.DataFrame(
        forecast_records
    )

    # Feature importance
    importance_df = pd.DataFrame({

        "Feature": FEATURES,

        "Importance": final_model.feature_importances_

    }).sort_values(
        "Importance",
        ascending=False
    )

    return {

        "model": final_model,

        "mae": round(float(mae), 2),

        "rmse": round(float(rmse), 2),

        "forecast": forecast_df,

        "actual": y_test.reset_index(drop=True),

        "predicted": pd.Series(
            test_predictions
        ),

        "feature_importance": importance_df

    }