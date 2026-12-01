
import pandas as pd
import numpy as np
from datetime import date, timedelta

REQUIRED_COLUMNS = [
    "Date",
    "City",
    "AQI",
    "PM2.5",
    "PM10"
]

def generate_environmental_data(days=90):

    np.random.seed(42)

    cities = {
        "Meerut": 155,
        "Delhi": 220,
        "Noida": 175,
        "Lucknow": 145,
        "Jaipur": 115,
        "Dehradun": 75
    }

    records = []

    for city, base_aqi in cities.items():

        for i in range(days):

            current_date = (
                date.today() - timedelta(days=days-i-1)
            )

            seasonal_effect = 18 * np.sin(i / 10)

            random_effect = np.random.normal(0, 12)

            aqi = max(
                15,
                base_aqi + seasonal_effect + random_effect
            )

            pm25 = aqi * np.random.uniform(0.30, 0.45)

            pm10 = aqi * np.random.uniform(0.60, 0.85)

            temperature = np.random.uniform(18, 38)

            humidity = np.random.uniform(25, 90)

            records.append({

                "Date": current_date,

                "City": city,

                "AQI": round(aqi, 2),

                "PM2.5": round(pm25, 2),

                "PM10": round(pm10, 2),

                "Temperature": round(
                    temperature, 2
                ),

                "Humidity": round(
                    humidity, 2
                )

            })

    return pd.DataFrame(records)

def validate_environmental_data(df):

    errors = []

    df = df.copy()

    df.columns = [
        str(column).strip()
        for column in df.columns
    ]

    missing_columns = [
        column
        for column in REQUIRED_COLUMNS
        if column not in df.columns
    ]

    if missing_columns:

        errors.append(
            f"Missing columns: {missing_columns}"
        )

        return False, errors, df

    df["Date"] = pd.to_datetime(
        df["Date"],
        errors="coerce"
    )

    df["City"] = (
        df["City"]
        .astype("string")
        .str.strip()
    )

    numeric_columns = [
        "AQI",
        "PM2.5",
        "PM10"
    ]

    for column in numeric_columns:

        df[column] = pd.to_numeric(
            df[column],
            errors="coerce"
        )

        invalid = (
            df[column].isna()
            | (df[column] < 0)
        )

        if invalid.any():

            errors.append(
                f"{column}: {invalid.sum()} missing or invalid values"
            )

    invalid_dates = df["Date"].isna()

    if invalid_dates.any():

        errors.append(
            f"Invalid dates: {invalid_dates.sum()}"
        )

    invalid_cities = (
        df["City"].isna()
        | (df["City"] == "")
    )

    if invalid_cities.any():

        errors.append(
            f"Invalid city names: {invalid_cities.sum()}"
        )

    valid = len(errors) == 0

    return valid, errors, df

def get_city_statistics(df, city):

    city_data = df[
        df["City"].astype(str) == city
    ].copy()

    if city_data.empty:

        return {}

    return {

        "average_aqi": round(
            city_data["AQI"].mean(), 2
        ),

        "maximum_aqi": round(
            city_data["AQI"].max(), 2
        ),

        "minimum_aqi": round(
            city_data["AQI"].min(), 2
        ),

        "average_pm25": round(
            city_data["PM2.5"].mean(), 2
        ),

        "average_pm10": round(
            city_data["PM10"].mean(), 2
        ),

        "record_count": len(city_data)

    }

def get_city_comparison(df):

    return (

        df.groupby("City")

        .agg(

            Average_AQI=("AQI", "mean"),

            Maximum_AQI=("AQI", "max"),

            Average_PM25=("PM2.5", "mean"),

            Average_PM10=("PM10", "mean")

        )

        .reset_index()

        .round(2)

        .sort_values(
            "Average_AQI",
            ascending=False
        )

    )