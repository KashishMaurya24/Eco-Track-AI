
def classify_aqi(aqi):

    if aqi <= 50:
        return {
            "category": "Good",
            "risk": "Low",
            "color": "green"
        }

    elif aqi <= 100:
        return {
            "category": "Satisfactory",
            "risk": "Low",
            "color": "lightgreen"
        }

    elif aqi <= 200:
        return {
            "category": "Moderate",
            "risk": "Moderate",
            "color": "orange"
        }

    elif aqi <= 300:
        return {
            "category": "Poor",
            "risk": "High",
            "color": "red"
        }

    elif aqi <= 400:
        return {
            "category": "Very Poor",
            "risk": "Very High",
            "color": "darkred"
        }

    else:
        return {
            "category": "Severe",
            "risk": "Severe",
            "color": "purple"
        }

def calculate_risk_score(aqi, pm25, pm10):

    score = (
        0.40 * min(aqi / 500 * 100, 100)
        +
        0.35 * min(pm25 / 150 * 100, 100)
        +
        0.25 * min(pm10 / 250 * 100, 100)
    )

    return round(score, 2)

def analyze_environment(aqi, pm25, pm10):

    classification = classify_aqi(aqi)

    score = calculate_risk_score(
        aqi,
        pm25,
        pm10
    )

    return {

        "category": classification["category"],

        "risk": classification["risk"],

        "risk_score": score,

        "color": classification["color"]

    }