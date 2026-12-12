
import streamlit as st
import requests
import pandas as pd
import plotly.express as px

from ml.anomaly import detect_anomalies

# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

API_URL = "http://127.0.0.1:8000"

st.set_page_config(
    page_title="Shacktiva 3.0",
    page_icon="🏍️",
    layout="wide"
)

# --------------------------------------------------
# DATA FETCHING
# --------------------------------------------------

@st.cache_data(ttl=2)
def get_telemetry():
    try:
        latest_response = requests.get(
            f"{API_URL}/telemetry/latest",
            timeout=3
        )
        history_response = requests.get(
            f"{API_URL}/telemetry/history",
            timeout=3
        )

        latest_response.raise_for_status()
        history_response.raise_for_status()

        latest = latest_response.json()
        history = history_response.json()

        if not isinstance(history, list):
            history = []

        return latest, history, None

    except requests.RequestException as error:
        return None, [], str(error)


# --------------------------------------------------
# HEADER
# --------------------------------------------------

st.title("🏍️ Shacktiva 3.0")
st.caption(
    "Intelligent Motorcycle Telemetry and Anomaly Detection System"
)

if st.button("🔄 Refresh Telemetry"):
    st.cache_data.clear()
    st.rerun()

latest, history, error = get_telemetry()

if error:
    st.error(f"Backend connection failed: {error}")
    st.info("Start the FastAPI backend and refresh this dashboard.")
    st.stop()

if not latest or "rpm" not in latest:
    st.warning("No telemetry data available yet. Start the simulator.")
    st.stop()

# --------------------------------------------------
# MAIN METRICS
# --------------------------------------------------

st.subheader("Live Telemetry")

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Engine RPM",
    f"{latest.get('rpm') or 0:.0f}"
)

col2.metric(
    "Speed",
    f"{latest.get('speed') or 0:.1f} km/h"
)

temperature = latest.get("temperature")

col3.metric(
    "Temperature",
    f"{temperature:.1f} °C" if temperature is not None else "N/A"
)

col4.metric(
    "Data Source",
    str(latest.get("source", "Unknown")).title()
)

st.divider()

# --------------------------------------------------
# TELEMETRY GRAPHS
# --------------------------------------------------

st.subheader("Telemetry Analytics")

df = pd.DataFrame(history)

if not df.empty:
    if "timestamp" in df.columns:
        df["timestamp"] = pd.to_datetime(
            df["timestamp"],
            errors="coerce"
        )

    graph_col1, graph_col2 = st.columns(2)

    with graph_col1:
        if "rpm" in df.columns:
            rpm_df = df.dropna(subset=["rpm"])

            if not rpm_df.empty:
                fig_rpm = px.line(
                    rpm_df,
                    x="timestamp",
                    y="rpm",
                    title="Engine RPM History"
                )
                st.plotly_chart(fig_rpm, use_container_width=True)

    with graph_col2:
        if "speed" in df.columns:
            speed_df = df.dropna(subset=["speed"])

            if not speed_df.empty:
                fig_speed = px.line(
                    speed_df,
                    x="timestamp",
                    y="speed",
                    title="Vehicle Speed History"
                )
                st.plotly_chart(fig_speed, use_container_width=True)

    # --------------------------------------------------
    # SENSOR DATA
    # --------------------------------------------------

    st.subheader("Motion Sensor Data")

    sensor_col1, sensor_col2 = st.columns(2)

    with sensor_col1:
        st.write("**Accelerometer**")
        st.write(f"X: {latest.get('acceleration_x', 0)}")
        st.write(f"Y: {latest.get('acceleration_y', 0)}")
        st.write(f"Z: {latest.get('acceleration_z', 0)}")

    with sensor_col2:
        st.write("**Gyroscope**")
        st.write(f"X: {latest.get('gyro_x', 0)}")
        st.write(f"Y: {latest.get('gyro_y', 0)}")
        st.write(f"Z: {latest.get('gyro_z', 0)}")

    # --------------------------------------------------
    # GPS
    # --------------------------------------------------

    st.subheader("GPS Location")

    latitude = latest.get("latitude")
    longitude = latest.get("longitude")

    if latitude is not None and longitude is not None:
        st.write(f"Latitude: {latitude}")
        st.write(f"Longitude: {longitude}")

        map_df = pd.DataFrame({
            "latitude": [latitude],
            "longitude": [longitude]
        })

        st.map(map_df)
    else:
        st.info("GPS coordinates are not available.")

    # --------------------------------------------------
    # TELEMETRY TABLE
    # --------------------------------------------------

    st.subheader("Telemetry History")

    st.dataframe(
        df.sort_values("timestamp", ascending=False)
        if "timestamp" in df.columns else df,
        use_container_width=True
    )

else:
    st.info("Waiting for telemetry history.")

# --------------------------------------------------
# AI ANOMALY DETECTION
# --------------------------------------------------

st.divider()
st.header("🤖 AI Ride Anomaly Detection")

if st.button("Run Anomaly Detection"):
    try:
        alerts = detect_anomalies()

        if not alerts:
            st.success("No unusual readings detected.")

        else:
            st.write(f"Detected {len(alerts)} result(s):")

            for alert in alerts:
                if isinstance(alert, dict):
                    timestamp = alert.get("timestamp", "Unknown")

                    st.warning(
                        f"**{alert['parameter'].upper()}**: "
                        f"{alert['value']:.2f} — "
                        f"{alert['alert']} | "
                        f"Time: {timestamp}"
                    )
                else:
                    st.info(str(alert))

    except Exception as error:
        st.error(f"Anomaly detection failed: {error}")

# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.divider()

st.caption(
    "Shacktiva 3.0 | Python • FastAPI • Streamlit • SQLite • Machine Learning"
)
