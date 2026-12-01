
import pandas as pd
import numpy as np
from sklearn.ensemble import IsolationForest

def detect_pollution_anomalies(df, city):
    # Filter data for the selected city
    data = df[df["City"] == city].copy()

    if len(data) < 10:
        raise ValueError("At least 10 observations are required.")

    # Features used for anomaly detection
    features = ["AQI", "PM2.5", "PM10"]

    # Initialize Isolation Forest model
    model = IsolationForest(
        n_estimators=200,
        contamination=0.08,
        random_state=42
    )

    # Detect unusual pollution patterns
    data["Anomaly_Flag"] = model.fit_predict(data[features])

    # Assign anomaly labels
    data["Anomaly_Status"] = np.where(
        data["Anomaly_Flag"] == -1,
        "Pollution Anomaly",
        "Normal"
    )

    data["Anomaly_Severity"] = np.where(
        data["Anomaly_Flag"] == -1,
        "Investigate",
        "Normal"
    )

    return data.sort_values("Date")

def get_anomaly_summary(data):
    anomalies = data[data["Anomaly_Flag"] == -1]

    return {
        "total_records": len(data),
        "anomaly_count": len(anomalies),
        "anomaly_percentage": round(
            len(anomalies) / len(data) * 100, 2
        ),
        "anomalies": anomalies
    }