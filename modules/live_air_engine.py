

import requests
import pandas as pd
from datetime import datetime

CITY_COORDINATES = {
    "Meerut": (28.9845, 77.7064),
    "Delhi": (28.6139, 77.2090),
    "Noida": (28.5355, 77.3910),
    "Lucknow": (26.8467, 80.9462),
    "Jaipur": (26.9124, 75.7873),
    "Dehradun": (30.3165, 78.0322)
}

API_URL = "https://air-quality-api.open-meteo.com/v1/air-quality"

def _get_api_data(city, params):
    if city not in CITY_COORDINATES:
        raise ValueError(f"Coordinates unavailable for {city}")

    latitude, longitude = CITY_COORDINATES[city]

    request_params = {
        "latitude": latitude,
        "longitude": longitude,
        "timezone": "Asia/Kolkata",
        **params
    }

    response = requests.get(
        API_URL,
        params=request_params,
        timeout=30
    )
    response.raise_for_status()

    return response.json()


def get_live_air_quality(city):
    data = _get_api_data(city, {
        "current": (
            "us_aqi,pm2_5,pm10,ozone,"
            "nitrogen_dioxide"
        )
    })

    current = data.get("current")

    if not current:
        raise ValueError("Current air-quality data unavailable.")

    return {
        "City": city,
        "Time": current.get("time"),
        "US_AQI": current.get("us_aqi"),
        "PM2.5": current.get("pm2_5"),
        "PM10": current.get("pm10"),
        "Ozone": current.get("ozone"),
        "NO2": current.get("nitrogen_dioxide"),
        "Source": "Open-Meteo / CAMS model",
        "Status": "Modelled current conditions"
    }


def get_multiple_city_air_quality(cities=None):
    if cities is None:
        cities = list(CITY_COORDINATES.keys())

    records = []

    for city in cities:
        try:
            records.append(get_live_air_quality(city))
        except Exception as error:
            records.append({
                "City": city,
                "Error": str(error),
                "Status": "Unavailable"
            })

    return pd.DataFrame(records)


def get_historical_air_quality(city, past_days=7):
    if not 1 <= past_days <= 92:
        raise ValueError("past_days must be between 1 and 92.")

    data = _get_api_data(city, {
        "hourly": (
            "us_aqi,pm2_5,pm10,ozone,"
            "nitrogen_dioxide"
        ),
        "past_days": past_days,
        "forecast_days": 0
    })

    hourly = data.get("hourly", {})

    if not hourly or not hourly.get("time"):
        raise ValueError("Historical data unavailable.")

    result = pd.DataFrame({
        "Date": hourly.get("time", []),
        "US_AQI": hourly.get("us_aqi", []),
        "PM2.5": hourly.get("pm2_5", []),
        "PM10": hourly.get("pm10", []),
        "Ozone": hourly.get("ozone", []),
        "NO2": hourly.get("nitrogen_dioxide", [])
    })

    result["Date"] = pd.to_datetime(result["Date"])
    result["City"] = city

    numeric_columns = [
        "US_AQI", "PM2.5", "PM10", "Ozone", "NO2"
    ]

    for column in numeric_columns:
        result[column] = pd.to_numeric(
            result[column], errors="coerce"
        )

    result = result.dropna(subset=["US_AQI"])

    result["Source"] = "Open-Meteo / CAMS model"
    result["Status"] = "Historical modelled data"

    return result.sort_values("Date").reset_index(drop=True)


def get_all_cities_historical_air_quality(
    cities=None,
    past_days=7
):
    if cities is None:
        cities = list(CITY_COORDINATES.keys())

    frames = []

    for city in cities:
        try:
            frames.append(
                get_historical_air_quality(city, past_days)
            )
        except Exception as error:
            print(f"Could not retrieve {city}: {error}")

    if not frames:
        return pd.DataFrame()

    return pd.concat(frames, ignore_index=True)

