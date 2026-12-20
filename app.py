"""FloodSense N9 — 3-day flood-risk dashboard for the 7 districts of Negeri Sembilan.

Files needed next to this one: floodsense_model.joblib, model_info.json, requirements.txt
Optional: .streamlit/config.toml (colour theme)
Run locally:  streamlit run app.py
"""
import json
from datetime import date

import altair as alt
import joblib
import numpy as np
import pandas as pd
import pydeck as pdk
import requests
import streamlit as st

APP_URL = "https://floodsense-n9-jdrdsddwuh2hntvsrctpqq.streamlit.app"
FORECAST_URL = "https://api.open-meteo.com/v1/forecast"
FLOOD_URL = "https://flood-api.open-meteo.com/v1/flood"
WEATHER_VARS = ["precipitation_sum", "precipitation_hours", "temperature_2m_mean"]

# ---- colours (water theme + traffic-light risk levels) ----
NAVY, BLUE, PAPER, TINT, INK, MUTED = "#0F2537", "#1F6FA8", "#F4F6F2", "#E4ECF1", "#1B2A38", "#4A5568"
LEVELS = ["Low", "Moderate", "High"]
RISK = {
    "Low":      {"hex": "#2E9E5B", "rgb": [46, 158, 91],  "icon": "🟢",
                 "meaning": "No unusual river rise expected.",
                 "advice": "Carry on as normal and keep an eye on the weather."},
    "Moderate": {"hex": "#E0A100", "rgb": [224, 161, 0],  "icon": "🟡",
                 "meaning": "The river may rise above its usual level.",
                 "advice": "Stay alert, follow official updates and keep important items ready."},
    "High":     {"hex": "#D7263D", "rgb": [215, 38, 61],  "icon": "🔴",
                 "meaning": "The river is likely to rise sharply.",
                 "advice": "Follow APM and JKM instructions and be ready to move to a relief centre."},
}

CSS = f"""
<style>
.block-container {{ padding-top: 2rem; max-width: 1200px; }}
.hero {{ background: linear-gradient(120deg, {NAVY} 0%, {BLUE} 100%); color: {PAPER};
        padding: 28px 32px; border-radius: 16px; margin-bottom: 18px; }}
.hero h1 {{ color: {PAPER}; font-size: 2.3rem; margin: 0 0 6px 0; }}
.hero p {{ color: #D6E4EE; font-size: 1.08rem; margin: 0; line-height: 1.5; }}
.card {{ background: white; border-radius: 14px; padding: 18px 20px; border: 1px solid #DCE4EA;
        height: 100%; }}
.card h4 {{ margin: 0 0 6px 0; color: {INK}; font-size: 1.05rem; }}
.card p {{ margin: 0; color: {MUTED}; font-size: 0.95rem; line-height: 1.45; }}
.level {{ border-radius: 14px; padding: 16px 18px; color: white; height: 100%; }}
.level h4 {{ margin: 0 0 4px 0; color: white; font-size: 1.1rem; }}
.level p {{ margin: 0; font-size: 0.93rem; line-height: 1.45; color: white; }}
.dcard {{ background: white; border-radius: 14px; padding: 14px 16px; border-left: 8px solid #999;
         border-top: 1px solid #DCE4EA; border-right: 1px solid #DCE4EA; border-bottom: 1px solid #DCE4EA; }}
.dcard .name {{ font-weight: 700; color: {INK}; font-size: 1.02rem; }}
.dcard .lvl {{ font-weight: 700; font-size: 1.25rem; margin-top: 2px; }}
.dcard .sub {{ color: {MUTED}; font-size: 0.86rem; }}
.step {{ background: white; border-radius: 14px; padding: 16px; border-top: 5px solid {BLUE}; height: 100%; }}
.step .n {{ color: {BLUE}; font-weight: 700; font-size: 0.8rem; letter-spacing: 1px; }}
.step h4 {{ margin: 4px 0; color: {INK}; }}
.step p {{ margin: 0; color: {MUTED}; font-size: 0.92rem; }}
.note {{ background: {TINT}; border-radius: 12px; padding: 12px 16px; color: {INK}; font-size: 0.92rem; }}
</style>
"""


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
    with open("model_info.json") as f:
        info = json.load(f)
    return joblib.load("floodsense_model.joblib"), info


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
    # the server runs in UTC, so take "today" in Malaysian time (UTC+8)
    today = pd.Timestamp(today) if today else pd.Timestamp.now(tz="Asia/Kuala_Lumpur").normalize().tz_localize(None)
    out = []
    for name, (lat, lon) in info["districts"].items():
        df = make_features(fetch_district(lat, lon), info["thresholds"][name]["median"])
        df = df[df["date"] >= today].dropna(subset=info["features"]).copy()
        df["prob"] = model.predict_proba(df[info["features"]])[:, 1]
        df["risk"] = risk_level(df["prob"].values)
        df["district"], df["lat"], df["lon"] = name, lat, lon
        out.append(df)
    return pd.concat(out, ignore_index=True)


def day_label(d):
    return pd.Timestamp(d).strftime("%a %d %b")


# ---------------------------------------------------------------- pages
def page_overview(day_df, day, all_df):
    st.markdown(
        "<div class='hero'><h1>🌧️ FloodSense N9</h1>"
        "<p>A free early-warning dashboard that estimates the <b>risk of flooding in the next 3 days</b> "
        "for each district of Negeri Sembilan, using rain and river forecasts and a machine learning model.</p></div>",
        unsafe_allow_html=True)

    st.subheader("What you are looking at")
    c1, c2, c3 = st.columns(3)
    c1.markdown("<div class='card'><h4>1 · Rain and rivers</h4><p>Every few hours, the app reads the latest "
                "7-day rain forecast and river-flow forecast for each district.</p></div>", unsafe_allow_html=True)
    c2.markdown("<div class='card'><h4>2 · A trained model</h4><p>A model trained on 26 years of past rain and "
                "river data (2000–2026) estimates how likely the river is to rise unusually high.</p></div>",
                unsafe_allow_html=True)
    c3.markdown("<div class='card'><h4>3 · A simple colour</h4><p>That chance is turned into a colour for each "
                "district and each day: green, yellow or red.</p></div>", unsafe_allow_html=True)

    st.subheader("How to read the colours")
    cols = st.columns(3)
    ranges = {"Low": "below 30%", "Moderate": "30% to 60%", "High": "60% or more"}
    for col, lvl in zip(cols, LEVELS):
        r = RISK[lvl]
        col.markdown(f"<div class='level' style='background:{r['hex']}'><h4>{r['icon']} {lvl} risk · {ranges[lvl]}"
                     f"</h4><p>{r['meaning']} {r['advice']}</p></div>", unsafe_allow_html=True)

    st.subheader(f"Situation for {day_label(day)}")
    if day_df.empty:
        st.info("No district matches your filters. Change the filters in the sidebar.")
        return
    counts = day_df["risk"].value_counts()
    top = day_df.sort_values("prob", ascending=False).iloc[0]
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("🔴 High risk districts", int(counts.get("High", 0)))
    m2.metric("🟡 Moderate risk districts", int(counts.get("Moderate", 0)))
    m3.metric("🟢 Low risk districts", int(counts.get("Low", 0)))
    m4.metric("Highest risk", top["district"], f"{top['prob']:.0%} chance", delta_color="off")

    cols = st.columns(4)
    for i, (_, r) in enumerate(day_df.sort_values("prob", ascending=False).iterrows()):
        c = RISK[r["risk"]]
        cols[i % 4].markdown(
            f"<div class='dcard' style='border-left-color:{c['hex']}; margin-bottom:12px'>"
            f"<div class='name'>{r['district']}</div>"
            f"<div class='lvl' style='color:{c['hex']}'>{c['icon']} {r['risk']}</div>"
            f"<div class='sub'>{r['prob']:.0%} chance · {r['rain_1d']:.0f} mm rain expected</div></div>",
            unsafe_allow_html=True)

    week_high = all_df[all_df["risk"] == "High"]
    if not week_high.empty:
        first = week_high.sort_values("date").iloc[0]
        st.warning(f"Heads up: **{first['district']}** reaches High risk on **{day_label(first['date'])}** "
                   "within the next 7 days. See the *District forecast* tab for details.")
    st.markdown("<div class='note'>Use the <b>filters on the left</b> to pick a day, districts or risk levels. "
                "The other tabs show the map, a 7-day forecast for each district, and how the system works."
                "</div>", unsafe_allow_html=True)


def page_map(day_df, day):
    st.subheader(f"Risk map · {day_label(day)}")
    st.caption("Each circle is a district. Bigger and redder means a higher chance of the river rising unusually "
               "high within 3 days. Hover over a circle for details.")
    if day_df.empty:
        st.info("No district matches your filters.")
        return
    mp = day_df.copy()
    mp["color"] = mp["risk"].map(lambda k: RISK[k]["rgb"] + [210])
    mp["radius"] = 2500 + 5000 * mp["prob"]
    mp["prob_pct"] = (mp["prob"] * 100).round().astype(int).astype(str) + "%"
    mp["rain_txt"] = mp["rain_1d"].round(1).astype(str) + " mm"
    layers = [
        pdk.Layer("ScatterplotLayer", data=mp, get_position="[lon, lat]", get_fill_color="color",
                  get_radius="radius", pickable=True, stroked=True, get_line_color=[255, 255, 255],
                  line_width_min_pixels=2),
        pdk.Layer("TextLayer", data=mp, get_position="[lon, lat]", get_text="district", get_size=14,
                  get_color=[15, 37, 55], get_pixel_offset=[0, -26]),
    ]
    st.pydeck_chart(pdk.Deck(
        layers=layers, initial_view_state=pdk.ViewState(latitude=2.72, longitude=102.1, zoom=8.4),
        tooltip={"text": "{district}\nRisk: {risk} ({prob_pct})\nRain expected: {rain_txt}"}))
    legend = " · ".join(f"{RISK[l]['icon']} {l}" for l in LEVELS)
    st.caption(f"Legend: {legend}")

    table = day_df.sort_values("prob", ascending=False)[["district", "risk", "prob", "rain_1d", "rain_7d", "flow_today"]]
    table["prob"] = table["prob"] * 100
    table.columns = ["District", "Risk", "Chance", "Rain today (mm)", "Rain last 7 days (mm)", "River flow (m³/s)"]
    st.dataframe(table, hide_index=True, use_container_width=True,
                 column_config={"Chance": st.column_config.ProgressColumn("Chance", min_value=0, max_value=100,
                                                                          format="%.0f%%"),
                                "Rain today (mm)": st.column_config.NumberColumn(format="%.1f"),
                                "Rain last 7 days (mm)": st.column_config.NumberColumn(format="%.1f"),
                                "River flow (m³/s)": st.column_config.NumberColumn(format="%.1f")})


def page_district(all_df, districts):
    st.subheader("7-day forecast for one district")
    if not districts:
        st.info("Select at least one district in the sidebar.")
        return
    district = st.selectbox("Choose a district", districts)
    d = all_df[all_df["district"] == district].sort_values("date").copy()
    peak = d.sort_values("prob", ascending=False).iloc[0]
    c = RISK[peak["risk"]]
    a, b, e = st.columns(3)
    a.metric("Highest risk this week", f"{c['icon']} {peak['risk']}", f"{peak['prob']:.0%} on {day_label(peak['date'])}",
             delta_color="off")
    b.metric("Total rain expected (7 days)", f"{d['rain_1d'].sum():.0f} mm")
    e.metric("Wettest day", day_label(d.sort_values('rain_1d').iloc[-1]["date"]),
             f"{d['rain_1d'].max():.0f} mm", delta_color="off")
    st.markdown(f"<div class='note'><b>What this means:</b> {c['meaning']} {c['advice']}</div>",
                unsafe_allow_html=True)

    d["day"] = d["date"].dt.strftime("%a %d %b")
    order = list(d["day"])
    rain = alt.Chart(d).mark_bar(color="#8FB8DE", cornerRadiusTopLeft=4, cornerRadiusTopRight=4).encode(
        x=alt.X("day:N", sort=order, title=None),
        y=alt.Y("rain_1d:Q", title="Rain (mm)"),
        tooltip=[alt.Tooltip("day:N", title="Day"), alt.Tooltip("rain_1d:Q", title="Rain (mm)", format=".1f")],
    ).properties(height=220, title="Expected rain each day")

    bands = pd.DataFrame({"lo": [0, 0.3, 0.6], "hi": [0.3, 0.6, 1.0], "level": LEVELS})
    band = alt.Chart(bands).mark_rect(opacity=0.13).encode(
        y=alt.Y("lo:Q", scale=alt.Scale(domain=[0, 1])), y2="hi:Q",
        color=alt.Color("level:N", scale=alt.Scale(domain=LEVELS, range=[RISK[l]["hex"] for l in LEVELS]),
                        legend=alt.Legend(title="Risk level", orient="top")))
    line = alt.Chart(d).mark_line(color=NAVY, strokeWidth=3, point=alt.OverlayMarkDef(size=90, color=NAVY)).encode(
        x=alt.X("day:N", sort=order, title=None),
        y=alt.Y("prob:Q", title="Chance of high river", scale=alt.Scale(domain=[0, 1]), axis=alt.Axis(format="%")),
        tooltip=[alt.Tooltip("day:N", title="Day"), alt.Tooltip("prob:Q", title="Chance", format=".0%"),
                 alt.Tooltip("risk:N", title="Risk")],
    )
    risk_chart = alt.layer(band, line).properties(height=260, title="Flood risk each day")
    st.altair_chart(rain, use_container_width=True)
    st.altair_chart(risk_chart, use_container_width=True)

    table = d[["day", "risk", "prob", "rain_1d", "rain_7d", "flow_today"]].copy()
    table["prob"] = table["prob"] * 100
    table.columns = ["Day", "Risk", "Chance", "Rain (mm)", "Rain last 7 days (mm)", "River flow (m³/s)"]
    with st.expander("See the numbers"):
        st.dataframe(table, hide_index=True, use_container_width=True,
                     column_config={"Chance": st.column_config.ProgressColumn("Chance", min_value=0, max_value=100,
                                                                              format="%.0f%%"),
                                    "Rain (mm)": st.column_config.NumberColumn(format="%.1f"),
                                    "Rain last 7 days (mm)": st.column_config.NumberColumn(format="%.1f"),
                                    "River flow (m³/s)": st.column_config.NumberColumn(format="%.1f")})


def page_about(info):
    st.subheader("How FloodSense N9 works")
    st.caption("District-Level Flood Early Warning from Free Open Data – A Machine Learning Dashboard for "
               "Negeri Sembilan")
    steps = [("STEP 1", "Collect", "Daily rain (Open-Meteo) and river flow (GloFAS, Copernicus) for 7 districts, 2000–2026."),
             ("STEP 2", "Label", "A day is 'at risk' if river flow passes its 95th percentile within the next 3 days."),
             ("STEP 3", "Learn", "15 signals such as rain over 1–30 days, monsoon season and current river level."),
             ("STEP 4", "Test", "Trained on 2000–2019 and tested on 2020–2026, years the model never saw."),
             ("STEP 5", "Forecast", "Today’s 7-day forecasts go through the model and become a colour.")]
    for col, (n, t, txt) in zip(st.columns(5), steps):
        col.markdown(f"<div class='step'><div class='n'>{n}</div><h4>{t}</h4><p>{txt}</p></div>",
                     unsafe_allow_html=True)

    st.subheader("How good is it?")
    m = info["metrics_test"]
    a, b, c, d = st.columns(4)
    a.metric("ROC-AUC", f"{m['ROC-AUC']:.2f}", help="How well it separates risky days from safe days. 0.5 = guessing, 1.0 = perfect.")
    b.metric("F1-score", f"{m['F1']:.2f}", help="Balance between catching risky days and avoiding false alarms.")
    c.metric("Precision", f"{m['Precision']:.2f}", help="When it says 'at risk', how often it is right.")
    d.metric("Recall", f"{m['Recall']:.2f}", help="Of all risky days, how many it caught.")
    st.markdown(f"Model: **{info['model']}**, tested on 2020–2026 data. Against **ten real flood evacuations** "
                "reported in the news, it gave a Moderate or High warning before **three**, including a High "
                "warning before Tropical Storm Senyar in Port Dickson (November 2025).")

    st.subheader("Limits you should know")
    st.markdown(
        "- **Few real events to test against.** Ten evacuations are too few for reliable real-world figures; "
        "a larger, systematic flood record is needed.\n"
        "- **The label is a proxy.** The model predicts unusually high river flow (above the 95th percentile), "
        "not confirmed flooding, so its scores measure agreement with that proxy.\n"
        "- **One train/test split.** Models were compared on a single 2000–2019 / 2020–2026 split, so the small "
        "gap between Random Forest and Gradient Boosting is indicative, not conclusive.\n"
        "- **Short, local flash floods are often missed**, because river data is simulated on a grid of about "
        "5 km and rainfall is daily. Each district is represented by one point at its main town.\n"
        "- **This is a research prototype, not an official warning.** Always follow JPS (Public InfoBanjir), "
        "MetMalaysia, APM and JKM.")

    st.subheader("Data sources")
    st.markdown("- Weather: [Open-Meteo](https://open-meteo.com) (Zippenfenig, 2023)\n"
                "- River flow: [GloFAS](https://global-flood.emergency.copernicus.eu/), Copernicus Emergency "
                "Management Service, via the Open-Meteo Flood API\n"
                "- Built for INVENTOPIA 2027 by Nooradilla Abu Hasan, Ahmad Bazli Khairuddin, Amni Farhat Ahmad "
                "Farid and Amira Safiah Md Suhaimi (Universiti Teknologi MARA; Disaster Preparedness and "
                "Prevention Centre, MJIIT, Universiti Teknologi Malaysia).")


# ---------------------------------------------------------------- main
def main():
    st.set_page_config(page_title="FloodSense N9 · Flood risk forecast", page_icon="🌧️", layout="wide")
    st.markdown(CSS, unsafe_allow_html=True)

    model, info = load_model()
    try:
        with st.spinner("Loading the latest rain and river forecasts..."):
            fc = forecast_all(model, info)
    except requests.RequestException:
        st.error("The weather service could not be reached just now. Please refresh the page in a minute.")
        st.stop()

    # ---- sidebar filters ----
    st.sidebar.markdown("## 🔎 Filters")
    days = sorted(fc["date"].unique())
    day = st.sidebar.select_slider("Forecast day", options=days, value=days[0], format_func=day_label,
                                   help="Slide to see the risk on a later day.")
    all_names = list(info["districts"])
    districts = st.sidebar.multiselect("Districts", all_names, default=all_names)
    levels = st.sidebar.multiselect("Risk levels to show", LEVELS, default=LEVELS)
    st.sidebar.markdown("---")
    st.sidebar.markdown("**Risk levels**  \n🟢 Low · below 30%  \n🟡 Moderate · 30–60%  \n🔴 High · 60% or more")
    st.sidebar.caption("Forecasts refresh every 3 hours. Prototype, not an official warning.")

    picked = fc[fc["district"].isin(districts)]
    day_df = picked[(picked["date"] == day) & (picked["risk"].isin(levels))]

    t1, t2, t3, t4 = st.tabs(["🏠 Overview", "🗺️ Risk map", "📈 District forecast", "ℹ️ How it works"])
    with t1:
        page_overview(day_df, day, picked)
    with t2:
        page_map(day_df, day)
    with t3:
        page_district(picked, [n for n in all_names if n in districts])
    with t4:
        page_about(info)


if __name__ == "__main__":
    main()
