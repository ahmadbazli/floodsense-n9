"""FloodSense N9 — Streamlit dashboard for 3-day flood-risk forecasts in Negeri Sembilan.

Put floodsense_model.joblib and model_info.json (from the Colab notebook) next to this file.
Run locally:  streamlit run app.py
"""
import json
from datetime import date

import joblib
import numpy as np
import pandas as pd
import requests
import streamlit as st

FORECAST_URL = "https://api.open-meteo.com/v1/forecast"
FLOOD_URL = "https://flood-api.open-meteo.com/v1/flood"
WEATHER_VARS = ["precipitation_sum", "precipitation_hours", "temperature_2m_mean"]
RISK_COLOURS = {"Low": "#2E9E5B", "Moderate": "#F2A900", "High": "#D7263D"}


# ---- same feature logic as the notebook (keep in sync) ----
def make_features(df, flow_median):
    df = df.sort_values("date").copy()
    p = df["precipitation_sum"].fillna(0)
    df["rain_1d"] = p
    for w in (3, 7, 14, 30):
        df[f"rain_{w}d"] = p.rolling(w, min_periods=1).sum()
    df["rain_max_7d"] = p.rolling(7, min_periods=1).max()
    df["rain_hours_3d"] = df["precipitation_hours"].fillna(0).rolling(3, min_periods=1).sum()
    df["temp_mean"] = df["temperature_2m_mean"].ffill()
    m = df["date"].dt.month
    df["month_sin"] = np.sin(2 * np.pi * m / 12)
    df["month_cos"] = np.cos(2 * np.pi * m / 12)
    df["ne_monsoon"] = m.isin([11, 12, 1, 2, 3]).astype(int)
    df["inter_monsoon"] = m.isin([4, 10]).astype(int)
    q = df["river_discharge"].ffill()
    df["flow_today"] = q
    df["flow_change_3d"] = q - q.shift(3)
    df["flow_ratio"] = q / flow_median
    return df


def risk_level(prob):
    return np.where(prob >= 0.6, "High", np.where(prob >= 0.3, "Moderate", "Low"))


@st.cache_resource
def load_model():
    return joblib.load("floodsense_model.joblib"), json.load(open("model_info.json"))


@st.cache_data(ttl=3 * 3600, show_spinner=False)
def fetch_district(lat, lon):
    w = requests.get(FORECAST_URL, params={
        "latitude": lat, "longitude": lon, "daily": ",".join(WEATHER_VARS),
        "past_days": 35, "forecast_days": 7, "timezone": "Asia/Kuala_Lumpur"}, timeout=30)
    w.raise_for_status()
    f = requests.get(FLOOD_URL, params={
        "latitude": lat, "longitude": lon, "daily": "river_discharge",
        "past_days": 35, "forecast_days": 7}, timeout=30)
    f.raise_for_status()
    wd = pd.DataFrame(w.json()["daily"]).rename(columns={"time": "date"})
    fd = pd.DataFrame(f.json()["daily"]).rename(columns={"time": "date"})
    df = wd.merge(fd, on="date", how="left")
    df["date"] = pd.to_datetime(df["date"])
    return df


def forecast_all(model, info, today=None):
    today = pd.Timestamp(today or date.today())
    out = []
    for name, (lat, lon) in info["districts"].items():
        df = make_features(fetch_district(lat, lon), info["thresholds"][name]["median"])
        df = df[df["date"] >= today].dropna(subset=info["features"]).copy()
        df["prob"] = model.predict_proba(df[info["features"]])[:, 1]
        df["risk"] = risk_level(df["prob"].values)
        df["district"], df["lat"], df["lon"] = name, lat, lon
        out.append(df)
    return pd.concat(out, ignore_index=True)


def main():
    st.set_page_config(page_title="FloodSense N9", page_icon="🌧️", layout="wide")
    st.title("🌧️ FloodSense N9")
    st.caption("3-day flood risk forecast for 7 districts of Negeri Sembilan · "
               "Machine learning + open data (Open-Meteo, GloFAS)")

    model, info = load_model()
    with st.spinner("Fetching the latest weather and river discharge forecasts..."):
        fc = forecast_all(model, info)

    today = fc.groupby("district").first().reset_index()
    cols = st.columns(len(today))
    for c, (_, r) in zip(cols, today.iterrows()):
        c.markdown(f"**{r['district']}**")
        c.markdown(f"<span style='color:{RISK_COLOURS[r['risk']]};font-size:1.4em;font-weight:700'>"
                   f"{r['risk']}</span><br><small>{r['prob']:.0%}</small>", unsafe_allow_html=True)

    left, right = st.columns([1, 1.3])
    with left:
        st.subheader("Today's risk map")
        mp = today.assign(color=today["risk"].map(RISK_COLOURS), size=1500 + 4000 * today["prob"])
        st.map(mp, latitude="lat", longitude="lon", color="color", size="size", zoom=8)
    with right:
        district = st.selectbox("Select a district", list(info["districts"]))
        d = fc[fc["district"] == district].set_index("date")
        st.subheader(f"7-day forecast: {district}")
        st.bar_chart(d["rain_1d"], y_label="Rainfall (mm)", color="#8FB8DE")
        st.line_chart(d["prob"], y_label="Flood risk probability", color="#D7263D")
        table = d[["rain_1d", "rain_7d", "flow_today", "prob", "risk"]].copy()
        table.columns = ["Rainfall (mm)", "7-day rainfall (mm)", "River discharge (m³/s)", "Probability", "Risk"]
        table.index = table.index.strftime("%a %d %b")
        st.dataframe(table.style.format({"Rainfall (mm)": "{:.1f}", "7-day rainfall (mm)": "{:.1f}",
                                         "River discharge (m³/s)": "{:.1f}", "Probability": "{:.0%}"}))

    m = info["metrics_test"]
    st.info(f"Model: **{info['model']}** · Performance on 2020–present test data: "
            f"Recall {m['Recall']:.2f}, Precision {m['Precision']:.2f}, ROC-AUC {m['ROC-AUC']:.2f}. "
            "This is an early-warning aid, not an official warning. Always refer to JPS (Public InfoBanjir) and MetMalaysia.")


if __name__ == "__main__":
    main()
