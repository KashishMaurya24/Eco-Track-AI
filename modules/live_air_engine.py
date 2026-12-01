
import requests
import pandas as pd

CITY_COORDINATES = {
    "Meerut": (28.9845, 77.7064),
    "Delhi": (28.6139, 77.2090),
    "Noida": (28.5355, 77.3910),
    "Lucknow": (26.8467, 80.9462),
    "Jaipur": (26.9124, 75.7873),
    "Dehradun": (30.3165, 78.0322)
}

def get_live_air_quality(city):
    if city not in CITY_COORDINATES:
        raise ValueError(f"Coordinates unavailable for {city}")

    latitude, longitude = CITY_COORDINATES[city]

    url = "https://air-quality-api.open-meteo.com/v1/air-quality"

    params = {
        "latitude": latitude,
        "longitude": longitude,
        "current": "us_aqi,pm2_5,pm10,ozone,nitrogen_dioxide",
        "timezone": "Asia/Kolkata"
    }

    response = requests.get(url, params=params, timeout=20)
    response.raise_for_status()

    result = response.json()
    current = result.get("current")

    if not current:
        raise ValueError("The API did not return current air-quality data.")

    return {
        "City": city,
        "Time": current.get("time"),
        "US_AQI": current.get("us_aqi"),
        "PM2.5": current.get("pm2_5"),
        "PM10": current.get("pm10"),
        "Ozone": current.get("ozone"),
        "NO2": current.get("nitrogen_dioxide"),
        "Source": "Open-Meteo / CAMS model"
    }

def get_multiple_city_air_quality(cities):
    records = []

    for city in cities:
        try:
            records.append(get_live_air_quality(city))
        except Exception as error:
            records.append({
                "City": city,
                "Error": str(error)
            })

    return pd.DataFrame(records)