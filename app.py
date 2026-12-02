import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from datetime import date

from modules.data_engine import generate_environmental_data
from modules.forecast_engine import train_and_forecast
from modules.anomaly_engine import detect_pollution_anomalies, get_anomaly_summary
from modules.risk_engine import analyze_environment
from modules.live_air_engine import get_live_air_quality
# ---------------- PAGE CONFIG ----------------
st.set_page_config(
    page_title="EcoTrack AI | Environmental Intelligence",
    page_icon="🌍",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ---------------- CUSTOM DESIGN ----------------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Space+Grotesk:wght@400;500;600;700&display=swap');

html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
}
.stApp {
    background: linear-gradient(135deg, #071510 0%, #0b2119 55%, #102b20 100%);
    color: #e8f4ed;
}
[data-testid="stSidebar"] {
    background: #091b14;
    border-right: 1px solid #1d4532;
}
[data-testid="stMetric"] {
    background: #10291e;
    border: 1px solid #24513a;
    padding: 19px;
    border-radius: 15px;
}
[data-testid="stMetricValue"] {
    color: #9ae6b4;
    font-family: 'Space Grotesk', sans-serif;
}
[data-testid="stMetricLabel"] {
    color: #a8c4b2;
}
h1, h2, h3 {
    font-family: 'Space Grotesk', sans-serif;
}
.hero {
    padding: 30px;
    background: linear-gradient(110deg, #123c29, #174d34, #0e3022);
    border: 1px solid #2e6947;
    border-radius: 20px;
    margin-bottom: 24px;
}
.hero h1 {
    font-size: 36px;
    color: #d9fbe5;
    margin-bottom: 5px;
}
.hero p {
    color: #b4d9c1;
    font-size: 15px;
}
.section-label {
    color: #9ae6b4;
    font-size: 12px;
    font-weight: 700;
    letter-spacing: 2px;
}
.stButton button {
    background: #1c6842;
    color: white;
    border: 1px solid #4b9d70;
    border-radius: 9px;
}
.stButton button:hover {
    background: #278454;
    color: white;
}
</style>
""", unsafe_allow_html=True)

# ---------------- LOAD DATA ----------------
@st.cache_data
def load_demo_data():
    return generate_environmental_data(days=90)

@st.cache_data(show_spinner=False)
def get_forecast(data, city, horizon):
    return train_and_forecast(data.copy(), city, horizon)

@st.cache_data(show_spinner=False)
def get_anomalies(data, city):
    detected = detect_pollution_anomalies(data.copy(), city)
    summary = get_anomaly_summary(detected)
    return detected, summary

df = load_demo_data()
cities = sorted(df["City"].dropna().unique().tolist())

# ---------------- SIDEBAR ----------------
with st.sidebar:
    st.markdown("## 🌍 ECOTRACK AI")
    st.caption("ENVIRONMENTAL INTELLIGENCE")
    st.divider()

    

    page = st.radio(
        
"NAVIGATION",
[
    "Command Center",
    "Air Intelligence",
    "AI Predictions",
    "Geo Intelligence",
    "Advanced Analytics",
    "AI Recommendations"
]
    )

    st.divider()

    st.markdown("### 📍 Monitoring Region")
    selected_city = st.selectbox("Select City", cities)

    st.divider()
    st.caption("SYSTEM STATUS")
    st.markdown("🟢 Dashboard operational")
    st.markdown("🟡 Synthetic demonstration data")
    st.caption("ML engines: Random Forest + Isolation Forest")

# ---------------- FILTER DATA ----------------
city_df = df[df["City"] == selected_city].copy()
city_df["Date"] = pd.to_datetime(city_df["Date"])
city_df = city_df.sort_values("Date").reset_index(drop=True)

latest = city_df.iloc[-1]
average_aqi = city_df["AQI"].mean()
previous_aqi = city_df.iloc[-2]["AQI"] if len(city_df) > 1 else latest["AQI"]
change = latest["AQI"] - previous_aqi

# ---------------- HEADER ----------------
st.markdown("""
<div class="hero">
    <div class="section-label">SMART ENVIRONMENTAL MONITORING PLATFORM</div>
    <h1>EcoTrack AI 🌱</h1>
    <p>From environmental data to intelligent decisions.</p>
</div>
""", unsafe_allow_html=True)

st.caption(
    "Prototype notice: the included city observations are synthetic demonstration data, "
    "not live measurements or official monitoring-station readings."
)

# ---------------- COMMAND CENTER ----------------# ---------------- COMMAND CENTER ----------------
if page == "Command Center":

    st.markdown("### Environmental Command Center")
    st.caption(f"Monitoring {selected_city} | Updated: {date.today():%d %B %Y}")

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        "Latest demo AQI",
        f"{latest['AQI']:.1f}",
        f"{change:+.1f} vs previous record",
        delta_color="inverse"
    )

    c2.metric("PM2.5", f"{latest['PM2.5']:.1f} µg/m³")
    c3.metric("PM10", f"{latest['PM10']:.1f} µg/m³")
    c4.metric("Average AQI", f"{average_aqi:.1f}")

    st.divider()

    left, right = st.columns([1.7, 1])

    with left:
        st.markdown("### 📈 Pollution Trend")

        fig = px.area(
            city_df,
            x="Date",
            y="AQI",
            color_discrete_sequence=["#54d98c"]
        )

        fig.update_layout(
            template="plotly_dark",
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            height=340
        )

        st.plotly_chart(fig, use_container_width=True)

    with right:
        st.markdown("### 🌡️ Environmental Snapshot")

        fig = go.Figure(go.Indicator(
            mode="gauge+number",
            value=float(latest["AQI"]),
            title={"text": "AQI (illustrative)"},
            gauge={
                "axis": {"range": [0, 500]},
                "bar": {"color": "#54d98c"},
                "bgcolor": "#10291e",
                "steps": [
                    {"range": [0, 50], "color": "#176b43"},
                    {"range": [50, 100], "color": "#8a8b36"},
                    {"range": [100, 200], "color": "#a65b2c"},
                    {"range": [200, 300], "color": "#983d3d"},
                    {"range": [300, 500], "color": "#65316c"}
                ]
            }
        ))

        fig.update_layout(
            template="plotly_dark",
            paper_bgcolor="rgba(0,0,0,0)",
            height=340
        )

        st.plotly_chart(fig, use_container_width=True)

    st.markdown("### 🧠 Environmental Intelligence")

    risk = analyze_environment(
        float(latest["AQI"]),
        float(latest["PM2.5"]),
        float(latest["PM10"])
    )

    r1, r2, r3 = st.columns(3)

    r1.metric("Illustrative category", risk["category"])
    r2.metric("Custom risk score", f"{risk['risk_score']:.1f}/100")
    r3.metric("Risk band", risk["risk"])

    if latest["AQI"] > 200:
        st.warning("Elevated value in the synthetic dataset. Check verified local air-quality sources.")
    elif latest["AQI"] > 100:
        st.info("Moderate-to-elevated value in this demonstration dataset.")
    else:
        st.success("Relatively lower value in this demonstration dataset.")

    st.caption("The custom risk score is illustrative, not an official CPCB score.")

# ---------------- AIR INTELLIGENCE ----------------
elif page == "Air Intelligence":

    st.markdown("### 🌫️ Air Intelligence")

    pollutant = st.selectbox(
        "Choose pollutant",
        ["AQI", "PM2.5", "PM10"]
    )

    fig = px.line(
        city_df,
        x="Date",
        y=pollutant,
        markers=True,
        title=f"{pollutant} trend — {selected_city}",
        color_discrete_sequence=["#54d98c"]
    )

    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        height=420
    )

    st.plotly_chart(fig, use_container_width=True)

    st.markdown("### Pollutant Statistics")

    st.dataframe(
        city_df[["AQI", "PM2.5", "PM10"]].describe().round(2),
        use_container_width=True
    )

    st.markdown("### 🚨 Pollution Anomaly Scan")

    try:
        anomaly_df, anomaly_summary = get_anomalies(df, selected_city)

        a, b, c = st.columns(3)

        a.metric("Records analysed", anomaly_summary["total_records"])
        b.metric("Anomalies detected", anomaly_summary["anomaly_count"])
        c.metric("Anomaly percentage", f"{anomaly_summary['anomaly_percentage']}%")

        flagged = anomaly_df[anomaly_df["Anomaly_Flag"] == -1]

        if flagged.empty:
            st.success("No unusual records were flagged.")
        else:
            st.warning("Unusual pollution patterns detected. Investigate these records.")

            st.dataframe(
                flagged[
                    ["Date", "City", "AQI", "PM2.5", "PM10",
                     "Anomaly_Status", "Anomaly_Severity"]
                ],
                use_container_width=True
            )

        st.caption(
            "Anomaly flags indicate statistically unusual patterns, "
            "not confirmed pollution incidents."
        )

    except Exception as exc:
        st.error(f"Anomaly detection could not run: {exc}")

# ---------------- AI PREDICTIONS ----------------


elif page == "AI Predictions":

    st.markdown("### 🤖 AI Pollution Predictions")
    st.caption(f"Random Forest forecasting engine | {selected_city}")

    forecast_days = st.slider(
        "Forecast horizon (days)",
        min_value=1,
        max_value=14,
        value=7
    )

    with st.spinner("Training model and generating forecast..."):

        try:
            result = get_forecast(df, selected_city, forecast_days)

            forecast_df = result["forecast"].copy()
            forecast_df["Date"] = pd.to_datetime(forecast_df["Date"])
            forecast_df["Predicted_AQI"] = pd.to_numeric(
                forecast_df["Predicted_AQI"]
            )

            st.markdown("#### 🎯 Model Performance")

            m1, m2, m3 = st.columns(3)

            m1.metric("MAE", f"{result['mae']:.2f}")
            m2.metric("RMSE", f"{result['rmse']:.2f}")
            m3.metric("Forecast Horizon", f"{forecast_days} days")

            st.caption(
                "Metrics are calculated on a chronological holdout split "
                "of the synthetic demonstration dataset, not live measurements."
            )

            # FORECAST SUMMARY
            avg_forecast = forecast_df["Predicted_AQI"].mean()
            max_forecast = forecast_df["Predicted_AQI"].max()

            peak_date = forecast_df.loc[
                forecast_df["Predicted_AQI"].idxmax(), "Date"
            ]

            st.markdown("#### 📊 Forecast Intelligence")

            c1, c2, c3 = st.columns(3)

            c1.metric("Average Forecast AQI", f"{avg_forecast:.1f}")
            c2.metric("Peak Forecast AQI", f"{max_forecast:.1f}")
            c3.metric("Peak Date", peak_date.strftime("%d %b"))

            # AQI RISK CLASSIFICATION
            def forecast_band(value):
                if value <= 50:
                    return "Good"
                elif value <= 100:
                    return "Satisfactory"
                elif value <= 200:
                    return "Moderate"
                elif value <= 300:
                    return "Poor"
                elif value <= 400:
                    return "Very Poor"
                return "Severe"

            forecast_df["Risk Band"] = forecast_df[
                "Predicted_AQI"
            ].apply(forecast_band)

            band_counts = forecast_df["Risk Band"].value_counts()

            st.markdown("#### 🚦 Forecast Risk Distribution")

            risk_cols = st.columns(3)

            risk_bands = [
                "Good",
                "Satisfactory",
                "Moderate",
                "Poor",
                "Very Poor",
                "Severe"
            ]

            for index, band in enumerate(risk_bands):
                with risk_cols[index % 3]:
                    st.metric(
                        band,
                        f"{int(band_counts.get(band, 0))} days"
                    )

            if max_forecast > 200:
                st.warning(
                    "⚠️ The forecast includes days in the Poor or higher "
                    "illustrative AQI bands. Consider monitoring conditions."
                )
            else:
                st.success(
                    "No forecast day exceeds the illustrative Poor AQI band."
                )

            st.caption(
                "These bands are indicative only. The model predicts synthetic "
                "AQI values and does not provide official CPCB forecasts."
            )

            # HISTORICAL VS FORECAST CHART
            st.markdown("#### 📅 Historical vs Predicted AQI")

            historical_plot = city_df[["Date", "AQI"]].copy()

            historical_plot["Series"] = "Historical demo AQI"

            historical_plot = historical_plot.rename(
                columns={"AQI": "Value"}
            )

            forecast_plot = forecast_df[
                ["Date", "Predicted_AQI"]
            ].rename(
                columns={"Predicted_AQI": "Value"}
            ).copy()

            forecast_plot["Series"] = "AI Forecast"

            combined = pd.concat(
                [
                    historical_plot[["Date", "Value", "Series"]],
                    forecast_plot[["Date", "Value", "Series"]]
                ],
                ignore_index=True
            )

            fig = px.line(
                combined,
                x="Date",
                y="Value",
                color="Series",
                markers=True,
                color_discrete_map={
                    "Historical demo AQI": "#54d98c",
                    "AI Forecast": "#f4c95d"
                }
            )

            fig.update_layout(
                template="plotly_dark",
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                height=430,
                yaxis_title="AQI (synthetic units)",
                xaxis_title="Date"
            )

            st.plotly_chart(fig, use_container_width=True)

            # FORECAST TABLE
            st.markdown("#### 📋 Detailed Forecast")

            st.dataframe(
                forecast_df[
                    ["Date", "Predicted_AQI", "Risk Band"]
                ].round(2),
                use_container_width=True
            )

            # FEATURE IMPORTANCE
            st.markdown("#### 🧩 Model Feature Importance")

            importance = result["feature_importance"].copy()

            importance = importance.sort_values(
                "Importance",
                ascending=True
            )

            fig_imp = px.bar(
                importance,
                x="Importance",
                y="Feature",
                orientation="h",
                color="Importance",
                color_continuous_scale="Greens"
            )

            fig_imp.update_layout(
                template="plotly_dark",
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                height=390
            )

            st.plotly_chart(fig_imp, use_container_width=True)

            st.caption(
                "Feature importance describes how the model uses its inputs; "
                "it does not establish causation. Future temperature and "
                "humidity are held at their latest observed values."
            )

        except Exception as exc:
            st.error(f"Forecast could not be generated: {exc}")

            st.info(
                "Check that forecast_engine.py is saved and "
                "train_and_forecast() returns the expected result."
            )

elif page == "Water Intelligence":

    st.markdown("### 💧 Water Intelligence")
    st.caption("Water quality monitoring | Synthetic demonstration data")

    # Generate illustrative water quality data
    water_df = pd.DataFrame({
        "Water Source": [
            "River", "Groundwater", "Lake",
            "River", "Groundwater", "Lake"
        ],
        "pH": [7.2, 7.8, 6.8, 8.1, 7.4, 6.5],
        "Turbidity (NTU)": [4.2, 2.1, 8.5, 6.8, 3.0, 9.2],
        "Dissolved Oxygen (mg/L)": [7.1, 6.5, 5.2, 6.0, 7.3, 4.8],
        "TDS (mg/L)": [280, 420, 190, 350, 480, 220]
    })

    st.markdown("#### 📊 Water Quality Overview")

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Average pH", f"{water_df['pH'].mean():.2f}")
    c2.metric("Average Turbidity", f"{water_df['Turbidity (NTU)'].mean():.1f} NTU")
    c3.metric("Average DO", f"{water_df['Dissolved Oxygen (mg/L)'].mean():.1f} mg/L")
    c4.metric("Average TDS", f"{water_df['TDS (mg/L)'].mean():.0f} mg/L")

    st.markdown("#### 🔬 Water Parameter Analysis")

    parameter = st.selectbox(
        "Select water quality parameter",
        ["pH", "Turbidity (NTU)", "Dissolved Oxygen (mg/L)", "TDS (mg/L)"]
    )

    fig = px.bar(
        water_df,
        x="Water Source",
        y=parameter,
        color="Water Source",
        title=f"{parameter} across Demonstration Water Samples"
    )

    fig.update_layout(template="plotly_dark", height=400)
    st.plotly_chart(fig, use_container_width=True)

    st.markdown("#### 📋 Sample-Level Water Data")
    st.dataframe(water_df, use_container_width=True)

    st.info(
        "These are synthetic demonstration values, not actual water "
        "sampling results. Water safety cannot be determined from these "
        "indicators alone; laboratory testing is required."
    )
# ---------------- GEO INTELLIGENCE ----------------


if page == "Geo Intelligence":

    st.markdown("### 🗺️ Environmental Geo Intelligence")

    st.caption(
        "Explore environmental pollution patterns across six Indian cities. "
        "Historical pollution readings are synthetic demonstration data."
    )

    # CITY COORDINATES
    city_coordinates = {
        "Meerut": (28.9845, 77.7064),
        "Delhi": (28.6139, 77.2090),
        "Noida": (28.5355, 77.3910),
        "Lucknow": (26.8467, 80.9462),
        "Jaipur": (26.9124, 75.7878),
        "Dehradun": (30.3165, 78.0322)
    }

    # CITY-WISE ENVIRONMENTAL DATA
    city_map_data = (
        df.groupby("City")
        .agg(
            Average_AQI=("AQI", "mean"),
            Maximum_AQI=("AQI", "max"),
            Average_PM25=("PM2.5", "mean"),
            Average_PM10=("PM10", "mean")
        )
        .reset_index()
    )

    city_map_data["Latitude"] = city_map_data["City"].map(
        lambda x: city_coordinates[x][0]
    )

    city_map_data["Longitude"] = city_map_data["City"].map(
        lambda x: city_coordinates[x][1]
    )

    city_map_data = city_map_data.sort_values(
        "Average_AQI",
        ascending=False
    )

    # POLLUTION HOTSPOT ANALYSIS
    highest_city = city_map_data.iloc[0]
    lowest_city = city_map_data.iloc[-1]

    st.markdown("#### 🔍 Environmental Overview")

    k1, k2, k3, k4 = st.columns(4)

    k1.metric(
        "Cities Monitored",
        len(city_map_data)
    )

    k2.metric(
        "Highest Average AQI",
        f"{highest_city['Average_AQI']:.1f}",
        delta=str(highest_city["City"])
    )

    k3.metric(
        "Lowest Average AQI",
        f"{lowest_city['Average_AQI']:.1f}",
        delta=str(lowest_city["City"])
    )

    k4.metric(
        "Overall Average AQI",
        f"{city_map_data['Average_AQI'].mean():.1f}"
    )

    # INTERACTIVE GEOGRAPHICAL MAP
    st.markdown("#### 🌍 Interactive Pollution Map")

    fig = px.scatter_geo(
        city_map_data,
        lat="Latitude",
        lon="Longitude",
        color="Average_AQI",
        size="Average_AQI",
        hover_name="City",
        hover_data={
            "Average_AQI": ":.1f",
            "Maximum_AQI": ":.1f",
            "Average_PM25": ":.1f",
            "Average_PM10": ":.1f",
            "Latitude": False,
            "Longitude": False
        },
        color_continuous_scale="RdYlGn_r",
        projection="natural earth",
        title="Environmental Pollution Across Indian Cities",
        size_max=35
    )

    fig.update_geos(
        scope="asia",
        center={"lat": 27.5, "lon": 79},
        projection_scale=4,
        showland=True,
        landcolor="#14251D",
        showocean=True,
        oceancolor="#071510",
        showcountries=True,
        countrycolor="#496657",
        showcoastlines=True,
        coastlinecolor="#496657"
    )

    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font_color="#E8F5EE",
        height=550,
        margin=dict(l=10, r=10, t=55, b=10),
        coloraxis_colorbar_title="Average AQI"
    )

    st.plotly_chart(fig, use_container_width=True)

    # CITY COMPARISON
    st.markdown("#### 📊 City Pollution Comparison")

    pollutant_choice = st.selectbox(
        "Choose pollutant for comparison",
        [
            "Average AQI",
            "Average PM2.5",
            "Average PM10"
        ]
    )

    pollutant_columns = {
        "Average AQI": "Average_AQI",
        "Average PM2.5": "Average_PM25",
        "Average PM10": "Average_PM10"
    }

    selected_column = pollutant_columns[pollutant_choice]

    comparison_data = city_map_data.sort_values(
        selected_column,
        ascending=False
    )

    fig_compare = px.bar(
        comparison_data,
        x="City",
        y=selected_column,
        color=selected_column,
        color_continuous_scale="RdYlGn_r",
        text_auto=".1f",
        title=f"{pollutant_choice} Across Cities"
    )

    fig_compare.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        height=400,
        xaxis_title="City",
        yaxis_title=pollutant_choice,
        showlegend=False
    )

    st.plotly_chart(fig_compare, use_container_width=True)

    # HOTSPOT RANKING
    st.markdown("#### 🚨 Pollution Hotspot Ranking")

    ranking = city_map_data.copy()

    ranking["Rank"] = range(1, len(ranking) + 1)

    ranking["Illustrative Status"] = ranking[
        "Average_AQI"
    ].apply(
        lambda x:
            "Good" if x <= 50
            else "Satisfactory" if x <= 100
            else "Moderate" if x <= 200
            else "Poor" if x <= 300
            else "Very Poor" if x <= 400
            else "Severe"
    )

    st.dataframe(
        ranking[
            [
                "Rank",
                "City",
                "Average_AQI",
                "Average_PM25",
                "Average_PM10",
                "Illustrative Status"
            ]
        ].round(2),
        use_container_width=True,
        hide_index=True
    )

    # TOP POLLUTION HOTSPOTS
    st.markdown("#### 🔥 Top 3 Pollution Hotspots")

    top_three = city_map_data.head(3)

    hotspot_cols = st.columns(3)

    for index, (_, row) in enumerate(top_three.iterrows()):
        with hotspot_cols[index]:
            st.metric(
                f"#{index + 1} {row['City']}",
                f"{row['Average_AQI']:.1f}",
                "Average AQI"
            )

    st.info(
        "Map markers show approximate city locations. All historical "
        "pollution values are synthetic demonstration data, not actual "
        "monitoring-station measurements. Status labels are illustrative "
        "and should not be interpreted as official live AQI readings."
    )

elif page == "EcoImpact Simulator":

    st.markdown("### 🌱 EcoImpact Scenario Simulator")

    st.caption(
        "Explore hypothetical environmental interventions "
        "and their illustrative impact on AQI."
    )

    baseline_aqi = float(latest["AQI"])

    st.markdown("#### ⚙️ Configure Your Intervention")

    col1, col2 = st.columns(2)

    with col1:
        traffic_reduction = st.slider(
            "🚗 Traffic emission reduction (%)",
            0, 100, 20
        )

        industry_reduction = st.slider(
            "🏭 Industrial emission reduction (%)",
            0, 100, 15
        )

    with col2:
        green_increase = st.slider(
            "🌳 Green cover improvement (%)",
            0, 100, 10
        )

    # ILLUSTRATIVE SCENARIO MODEL
    estimated_reduction = (
        traffic_reduction * 0.25
        + industry_reduction * 0.45
        + green_increase * 0.10
    )

    simulated_aqi = max(
        0,
        baseline_aqi * (1 - estimated_reduction / 100)
    )

    improvement = baseline_aqi - simulated_aqi

    st.markdown("#### 📊 Scenario Impact")

    m1, m2, m3 = st.columns(3)

    m1.metric(
        "Baseline AQI",
        f"{baseline_aqi:.1f}"
    )

    m2.metric(
        "Simulated AQI",
        f"{simulated_aqi:.1f}",
        delta=f"{simulated_aqi - baseline_aqi:.1f}"
    )

    m3.metric(
        "Illustrative Reduction",
        f"{estimated_reduction:.1f}%"
    )

    # VISUAL COMPARISON
    scenario_df = pd.DataFrame({
        "Scenario": ["Current Environment", "Intervention Scenario"],
        "AQI": [baseline_aqi, simulated_aqi]
    })

    fig = px.bar(
        scenario_df,
        x="Scenario",
        y="AQI",
        color="Scenario",
        text_auto=".1f",
        title="Current vs Simulated Environmental Conditions",
        color_discrete_map={
            "Current Environment": "#e76f51",
            "Intervention Scenario": "#54d98c"
        }
    )

    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        height=400,
        showlegend=False
    )

    st.plotly_chart(fig, use_container_width=True)

    # INTERVENTION BREAKDOWN
    st.markdown("#### 🎯 Intervention Breakdown")

    intervention_df = pd.DataFrame({
        "Intervention": [
            "Traffic Reduction",
            "Industrial Reduction",
            "Green Cover Improvement"
        ],
        "Selected Level (%)": [
            traffic_reduction,
            industry_reduction,
            green_increase
        ],
        "Model Weight (%)": [25, 45, 10]
    })

    fig2 = px.bar(
        intervention_df,
        x="Intervention",
        y="Selected Level (%)",
        color="Intervention",
        title="Selected Environmental Interventions"
    )

    fig2.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        height=380,
        showlegend=False
    )

    st.plotly_chart(fig2, use_container_width=True)

    # SCENARIO REPORT
    st.markdown("#### 📝 Environmental Impact Report")

    st.write(
        f"""
        - Monitoring city: **{selected_city}**
        - Baseline AQI: **{baseline_aqi:.1f}**
        - Simulated AQI: **{simulated_aqi:.1f}**
        - Illustrative AQI reduction: **{improvement:.1f} units**
        - Traffic intervention: **{traffic_reduction}%**
        - Industrial intervention: **{industry_reduction}%**
        - Green cover intervention: **{green_increase}%**
        """
    )

    st.warning(
        "This simulator uses illustrative assumed weights, not a "
        "scientifically validated emissions or atmospheric model. "
        "The scenario is hypothetical and does not predict actual "
        "changes in pollution."
    )


elif page == "Advanced Analytics":

    st.subheader("📊 Advanced Air Quality Analytics")
    st.caption("Explore pollution trends, pollutant relationships and unusual changes.")

    selected_analytics_city = st.selectbox(
        "Select City",
        sorted(df["City"].dropna().unique()),
        key="analytics_city"
    )

    analytics_df = df[
        df["City"] == selected_analytics_city
    ].copy()

    analytics_df["Date"] = pd.to_datetime(
        analytics_df["Date"], errors="coerce"
    )

    for col in ["AQI", "PM2.5", "PM10"]:
        analytics_df[col] = pd.to_numeric(
            analytics_df[col], errors="coerce"
        )

    analytics_df = (
        analytics_df.dropna(subset=["Date", "AQI", "PM2.5", "PM10"])
        .sort_values("Date")
    )

    if analytics_df.empty:
        st.warning("No valid observations available for this city.")

    else:
        # KPI METRICS
        c1, c2, c3 = st.columns(3)

        c1.metric("Average AQI", f"{analytics_df['AQI'].mean():.1f}")
        c2.metric("Maximum AQI", f"{analytics_df['AQI'].max():.1f}")
        c3.metric("Average PM2.5", f"{analytics_df['PM2.5'].mean():.1f}")

        st.divider()

        # POLLUTION TREND
        st.markdown("### 📈 Pollution Trend")

        trend_df = analytics_df.set_index("Date")[["AQI"]]

        st.line_chart(
            trend_df,
            height=350,
            use_container_width=True
        )

        # POLLUTANT ANALYSIS
        st.markdown("### 🌫️ Pollutant Analysis")

        pollutant = st.selectbox(
            "Choose pollutant",
            ["PM2.5", "PM10"],
            key="analytics_pollutant"
        )

        st.area_chart(
            analytics_df.set_index("Date")[[pollutant]],
            height=300,
            use_container_width=True
        )

        # CORRELATION
        st.markdown("### 🔬 Pollutant Correlation")

        correlation = analytics_df[
            ["AQI", "PM2.5", "PM10"]
        ].corr()

        st.dataframe(
            correlation.round(2),
            use_container_width=True
        )

        # ANOMALY DETECTION
        st.markdown("### 🚨 Pollution Spike Detection")

        mean_aqi = analytics_df["AQI"].mean()
        std_aqi = analytics_df["AQI"].std()

        if pd.isna(std_aqi) or std_aqi == 0:
            anomalies = analytics_df.iloc[0:0].copy()
        else:
            anomalies = analytics_df[
                analytics_df["AQI"] > mean_aqi + 2 * std_aqi
            ]

        st.metric(
            "Unusual Pollution Days",
            len(anomalies)
        )

        if not anomalies.empty:
            st.dataframe(
                anomalies[
                    ["Date", "City", "AQI", "PM2.5", "PM10"]
                ],
                use_container_width=True,
                hide_index=True
            )
        else:
            st.success("No unusual pollution spikes detected.")

        st.caption(
            "Historical observations currently use synthetic demonstration "
            "data. Correlations do not establish causation, and detected "
            "spikes are statistical flags rather than verified pollution events."
        )


elif page == "AI Recommendations":
    st.subheader("🤖 Environmental Action Recommendations")

    current_aqi = float(latest["AQI"])

    if current_aqi <= 50:
        st.success("Air quality is in the Good range in this illustrative dataset.")
        recommendations = [
            "Continue monitoring air quality trends.",
            "Maintain public transport and green-space initiatives.",
            "Protect existing green cover."
        ]

    elif current_aqi <= 100:
        recommendations = [
            "Encourage public transport and carpooling.",
            "Monitor construction dust and road cleanliness.",
            "Continue regular air-quality monitoring."
        ]

    elif current_aqi <= 200:
        recommendations = [
            "Prioritise public transport and reduce unnecessary vehicle use.",
            "Inspect construction sites for dust-control practices.",
            "Monitor industrial emission-control measures.",
            "Share practical outdoor-exposure guidance with residents."
        ]

    else:
        recommendations = [
            "Prioritise pollution-source inspections and monitoring.",
            "Review industrial emission-control compliance.",
            "Strengthen road-dust and construction-dust management.",
            "Encourage reduced unnecessary vehicle use.",
            "Communicate current air-quality information to residents."
        ]

    st.metric("Selected City AQI", f"{current_aqi:.1f}")

    for i, recommendation in enumerate(recommendations, start=1):
        st.markdown(f"**{i}.** {recommendation}")

    st.caption(
        "Recommendations are rule-based examples triggered by the demo AQI. "
        "They are not generated by a language model or official public-health advisory."
    )

elif page == "Data Studio":
    st.subheader("📊 Environmental Data Studio")

    st.write("Explore the demo dataset or upload your own CSV file.")

    uploaded_file = st.file_uploader(
        "Upload an environmental CSV file",
        type=["csv"]
    )

    if uploaded_file is not None:
        try:
            uploaded_df = pd.read_csv(uploaded_file)

            st.success("CSV uploaded successfully.")

            a, b = st.columns(2)
            a.metric("Rows", uploaded_df.shape[0])
            b.metric("Columns", uploaded_df.shape[1])

            st.markdown("#### Uploaded Data Preview")
            st.dataframe(
                uploaded_df.head(100),
                use_container_width=True
            )

            st.markdown("#### Missing Values")
            missing_df = (
                uploaded_df.isnull()
                .sum()
                .reset_index()
            )
            missing_df.columns = ["Column", "Missing Values"]

            st.dataframe(
                missing_df,
                use_container_width=True,
                hide_index=True
            )

            numeric_columns = uploaded_df.select_dtypes(
                include=np.number
            ).columns.tolist()

            if numeric_columns:
                st.markdown("#### Numeric Summary")
                st.dataframe(
                    uploaded_df[numeric_columns].describe().round(2),
                    use_container_width=True
                )
            else:
                st.info("No numeric columns found in this file.")

        except Exception as error:
            st.error(f"Unable to read this CSV: {error}")

    else:
        st.info("Showing the built-in synthetic demonstration dataset.")

        st.metric("Total Records", len(df))

        st.dataframe(
            df.head(100),
            use_container_width=True
        )

        st.download_button(
            "Download Demo Dataset",
            data=df.to_csv(index=False).encode("utf-8"),
            file_name="ecotrack_demo_data.csv",
            mime="text/csv"
        )



elif page == "Live Air Quality":
    st.subheader("🌐 Live Air Quality Intelligence")

    st.caption(
        "Current modelled air-quality data from Open-Meteo."
    )

    try:
        live = get_live_air_quality(selected_city)

        st.success(f"Live data retrieved for {selected_city}")

        st.caption(
            f"Model timestamp: {live['Time']} | Source: {live['Source']}"
        )

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "US AQI",
            live["US_AQI"] if live["US_AQI"] is not None else "N/A"
        )

        col2.metric(
            "PM2.5",
            f"{live['PM2.5']} µg/m³"
            if live["PM2.5"] is not None else "N/A"
        )

        col3.metric(
            "PM10",
            f"{live['PM10']} µg/m³"
            if live["PM10"] is not None else "N/A"
        )

        pollutant_data = pd.DataFrame({
            "Pollutant": ["PM2.5", "PM10", "Ozone", "NO₂"],
            "Value": [
                live["PM2.5"],
                live["PM10"],
                live["Ozone"],
                live["NO2"]
            ]
        }).dropna()

        st.markdown("#### Current Pollutant Levels")

        fig = px.bar(
            pollutant_data,
            x="Pollutant",
            y="Value",
            color="Pollutant",
            title="Modelled Pollutant Concentrations"
        )

        st.plotly_chart(fig, use_container_width=True)

    except Exception as error:
        st.error(f"Live data error: {error}")

    st.warning(
        "Data is modelled by Open-Meteo, not verified CPCB station data. "
        "US AQI is different from Indian AQI."
    )

# ---------------- FOOTER ----------------

st.divider()

st.caption(
    "EcoTrack AI | Environmental Intelligence Dashboard | "
    "Hackathon Prototype | Demonstration data is synthetic."
)