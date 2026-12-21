"""FloodSense N9: river-risk dashboard for the 7 districts of Negeri Sembilan.

Files needed next to this one: floodsense_model.joblib, model_info.json, requirements.txt,
texts.py (all wording, English and Malay) and .streamlit/config.toml (colours and fonts)
Run locally:  streamlit run app.py
"""
import json

import altair as alt
import joblib
import numpy as np
import pandas as pd
import pydeck as pdk
import requests
import streamlit as st

from texts import DAYS_MS, MONTHS_MS, TEXT

FORECAST_URL = "https://api.open-meteo.com/v1/forecast"
FLOOD_URL = "https://flood-api.open-meteo.com/v1/flood"
WEATHER_VARS = ["precipitation_sum", "precipitation_hours", "temperature_2m_mean"]

# ---- colours: blue theme, plus one colour and one icon per risk level ----
NAVY, BLUE, INK, MUTED = "#0F2537", "#1F6FA8", "#13202C", "#4A5B69"
LEVELS = ["Low", "Moderate", "High"]
RISK = {
    "Low":      {"solid": "#2E9E5B", "dark": "#1A6339", "tint": "#E5F4EB", "icon": "check_circle"},
    "Moderate": {"solid": "#E0A100", "dark": "#765000", "tint": "#FDF2D3", "icon": "error"},
    "High":     {"solid": "#D7263D", "dark": "#A3162A", "tint": "#FCE6E9", "icon": "warning"},
}

CSS = """
<style>
[data-testid="stMain"] [data-testid="stButtonGroup"] button { min-height: 2.7rem; padding: .3rem 1.05rem; }
[data-testid="stMain"] [data-testid="stButtonGroup"] button p { font-size: 1rem; }
.answer, .gridwrap { margin: .5rem 0 .7rem; }
.block-container { padding-top: 3.2rem; padding-bottom: 4rem; max-width: 1180px; }
.ic { font-family: "Material Symbols Rounded"; font-weight: 400; font-style: normal; line-height: 1;
      display: inline-block; white-space: nowrap; font-feature-settings: "liga"; font-variation-settings: "FILL" 1; }
.lead { color: #4A5B69; font-size: 1.2rem; line-height: 1.5; max-width: 46rem; margin: -.4rem 0 1rem; }

/* sidebar */
[data-testid="stSidebarContent"] { display: flex; flex-direction: column; }
[data-testid="stSidebarNav"]::before { content: "FloodSense N9"; display: block; color: #fff; white-space: nowrap;
      font: 700 1.45rem/40px Montserrat, sans-serif; padding-left: 46px; margin: 0 0 1.1rem .4rem;
      background: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 34 40'%3E%3Cpath d='M17 1C17 1 3 16 3 25a14 14 0 0 0 28 0C31 16 17 1 17 1z' fill='%235DB4EC'/%3E%3Cpath d='M3.4 24c4.5-3.5 9 3 13.6 0s9-3 13.6 0a14 14 0 0 1-27.2 2z' fill='%23fff'/%3E%3C/svg%3E") left center / 34px 40px no-repeat; }
[data-testid="stSidebarNavLink"] { padding: .75rem 1rem; border-radius: 9px; gap: .8rem; margin-bottom: .4rem; }
[data-testid="stSidebarNavLink"] span { font-size: 1.05rem; font-weight: 600; color: #fff !important; }
[data-testid="stSidebarNavLink"] [data-testid="stIconMaterial"] { font-size: 1.5rem; }
[data-testid="stSidebarNavLink"]:hover { background: #1B3C57; }
[data-testid="stSidebarNavLink"][aria-current="page"] { background: #24547A; }
[data-testid="stSidebarNavSeparator"] { display: none; }
[data-testid="stSidebarUserContent"] { margin-top: auto; padding-bottom: 1.5rem; }
.st-key-langbox [data-testid="stHorizontalBlock"] { flex-wrap: nowrap; gap: .6rem; }
.st-key-langbox [data-testid="stColumn"] { min-width: 0; }
.st-key-langbox button { min-height: 3rem; }
.st-key-langbox button p { font-weight: 600; }
.st-key-langbox button[kind="primary"] { background: #F1F6FA; border-color: #F1F6FA; }
.st-key-langbox button[kind="primary"] p { color: #0F2537; }
.st-key-langbox button[kind="secondary"] { background: transparent; border-color: #5B7F9C; }
.st-key-langbox button[kind="secondary"] p { color: #fff; }
.proto { color: #C3D5E3; font-size: .88rem; line-height: 1.45; }

/* the three big buttons on Home */
[class*="st-key-go_"] button { min-height: 11.5rem; padding: 1.5rem 1.7rem; border-radius: 10px; border: 2px solid #C9D7E2;
      background: #fff; justify-content: flex-start; align-items: flex-start; text-align: left; }
[class*="st-key-go_"] button > div, [class*="st-key-go_"] button > div > span { flex-direction: column;
      align-items: flex-start; justify-content: flex-start; gap: .6rem; }
[class*="st-key-go_"] button [data-testid="stIconMaterial"] { font-size: 2.6rem; color: #1F6FA8; font-variation-settings: "FILL" 1; }
[class*="st-key-go_"] button [data-testid="stMarkdownContainer"] { white-space: normal; overflow: visible; padding: 0 !important; margin: 0 !important; }
[class*="st-key-go_"] button p { white-space: normal; display: block; color: #13202C; font-size: 1.05rem; line-height: 1.45; text-align: left; }
[class*="st-key-go_"] button p strong { display: block; font-family: Montserrat, sans-serif; font-size: 1.28rem; font-weight: 700; margin-bottom: .2rem; }
[class*="st-key-go_"] button:hover { border-color: #1F6FA8; }
.st-key-go_check button { background: #1F6FA8; border-color: #1F6FA8; }
.st-key-go_check button p, .st-key-go_check button [data-testid="stIconMaterial"] { color: #fff; }
.st-key-go_check button:hover { background: #185A89; border-color: #185A89; }

/* answer panel */
.answer { border-radius: 12px; padding: 1.8rem 2rem; display: flex; gap: 1.5rem; color: #13202C; }
.answer > .ic { font-size: 4rem; flex: none; }
.answer .body { flex: 1; min-width: 0; }
.answer .big { font-family: Montserrat, sans-serif; font-weight: 700; font-size: 2rem; line-height: 1.2; }
.answer p { font-size: 1.12rem; line-height: 1.5; margin: .5rem 0 0; }
.answer p.small { font-size: .98rem; color: #3F4F5C; }
.answer a { color: #14527F; }
.pins { display: grid; grid-template-columns: repeat(7, minmax(0, 1fr)); gap: .5rem; margin: 1.3rem 0 .6rem; }
.pin { text-align: center; font-size: .95rem; line-height: 1.3; }
.pin .ic { font-size: 2.7rem; display: block; margin: 0 auto .2rem; }
.pin b { display: block; }

/* chance bar */
.bar { position: relative; height: 18px; border-radius: 9px; margin: 1.3rem 0 .3rem; overflow: hidden; background: #fff; }
.bar i { position: absolute; inset: 0 auto 0 0; border-radius: 9px 0 0 9px; }
.bar s { position: absolute; top: 0; bottom: 0; width: 2px; background: #13202C; opacity: .55; }
.ticks { position: relative; height: 1.4rem; font-size: .9rem; color: #3F4F5C; }
.ticks span { position: absolute; transform: translateX(-50%); }

/* 7-day grid */
.gridwrap { overflow-x: auto; }
.grid { border-collapse: separate; border-spacing: 5px; width: 100%; min-width: 760px; table-layout: fixed; border: 0; }
.grid th, .grid td { border: 0 !important; padding: .65rem .3rem; text-align: center; font-size: 1rem; }
.grid th { color: #4A5B69; font-weight: 600; font-size: .92rem; }
.grid th[scope="row"] { text-align: left; color: #13202C; font-size: 1.02rem; white-space: nowrap; }
.grid td { border-radius: 7px; font-weight: 700; font-variant-numeric: tabular-nums; }
.grid td span { display: block; font-weight: 500; font-size: .84rem; }

/* key to colours */
.key { border-radius: 10px; padding: 1.2rem 1.3rem; height: 100%; color: #13202C; }
.key .t { font-family: Montserrat, sans-serif; font-weight: 700; font-size: 1.15rem; display: flex; gap: .5rem; align-items: center; }
.key .t .ic { font-size: 1.6rem; }
.key p { margin: .45rem 0 0; line-height: 1.5; }

@media (max-width: 640px) {
  .answer { flex-direction: column; gap: .8rem; padding: 1.3rem; }
  .answer .big { font-size: 1.55rem; }
  .pins { grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 1rem .4rem; }
  [class*="st-key-go_"] button { min-height: 0; }
}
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


def malaysia_now():
    # the server runs in UTC, so take the time in Malaysia (UTC+8)
    return pd.Timestamp.now(tz="Asia/Kuala_Lumpur").tz_localize(None)


@st.cache_data(ttl=3 * 3600, show_spinner=False)
def forecast_all(_model, info, today):
    """Risk for every district and day. Cached for 3 hours, and renewed when the date changes."""
    out = []
    for name, (lat, lon) in info["districts"].items():
        df = make_features(fetch_district(lat, lon), info["thresholds"][name]["median"])
        df = df[df["date"] >= today].dropna(subset=info["features"]).copy()
        df["prob"] = _model.predict_proba(df[info["features"]])[:, 1]
        df["risk"] = risk_level(df["prob"].values)
        df["district"], df["lat"], df["lon"] = name, lat, lon
        out.append(df)
    return pd.concat(out, ignore_index=True), malaysia_now()


# ---------------------------------------------------------------- helpers
def t(key, **kw):
    text = TEXT[key][st.session_state.lang]
    return text.format(**kw) if kw else text


def pct(p):
    # round down, so the number always agrees with the risk level (29.6% is Low, so it reads 29%)
    return f"{int(p * 100 + 1e-9)}%"


def day_label(d):
    d = pd.Timestamp(d)
    if st.session_state.lang == "ms":
        return f"{DAYS_MS[d.dayofweek]} {d.day} {MONTHS_MS[d.month - 1]}"
    return f"{d:%a} {d.day} {d:%b}"


def when(d, today):
    return t("today") if pd.Timestamp(d) == today else day_label(d)


def html(s):
    st.markdown(s, unsafe_allow_html=True)


def icon(name, color):
    return f"<span class='ic' aria-hidden='true' style='color:{color}'>{name}</span>"


def answer(level, title, body):
    r = RISK[level]
    html(f"<div class='answer' style='background:{r['tint']}'>{icon(r['icon'], r['dark'])}"
         f"<div class='body'><div class='big'>{title}</div>{body}</div></div>")


def choose(label, options, key, default, fmt=str):
    """A row of buttons that always keeps one choice, and remembers it on other pages."""
    if st.session_state.get(key) not in options:
        st.session_state[key] = default
    widget = f"w_{key}_{st.session_state.lang}"
    if st.session_state.get(widget) not in options:
        st.session_state[widget] = st.session_state[key]

    def keep():
        if st.session_state[widget] is None:
            st.session_state[widget] = st.session_state[key]
        st.session_state[key] = st.session_state[widget]

    st.pills(label, options, key=widget, format_func=fmt, on_change=keep)
    return st.session_state[key]


def choose_day(fc, today):
    days = sorted(fc["date"].unique())
    return choose(t("pick_day"), days, "day", days[0], lambda d: when(d, today))


def risk_grid(rows, days, today, first_col):
    """rows: list of (name, dataframe for one district)."""
    head = "".join(f"<th scope='col'>{when(d, today)}</th>" for d in days)
    body = ""
    for name, d in rows:
        d = d.set_index("date")
        cells = ""
        for day in days:
            if day not in d.index:
                cells += "<td>–</td>"
                continue
            r = RISK[d.loc[day, "risk"]]
            cells += (f"<td style='background:{r['tint']};color:{r['dark']}'>{pct(d.loc[day, 'prob'])}"
                      f"<span>{t(d.loc[day, 'risk'])}</span></td>")
        body += f"<tr><th scope='row'>{name}</th>{cells}</tr>"
    html(f"<div class='gridwrap'><table class='grid'><thead><tr><th scope='col' style='text-align:left'>{first_col}</th>"
         f"{head}</tr></thead><tbody>{body}</tbody></table></div>")


def colour_key():
    for col, lvl in zip(st.columns(3), LEVELS):
        r = RISK[lvl]
        col.markdown(f"<div class='key' style='background:{r['tint']}'><div class='t'>{icon(r['icon'], r['dark'])}"
                     f"{t(lvl)} · {t('range_' + lvl)}</div><p>{t('meaning_' + lvl)} {t('advice_' + lvl)}</p></div>",
                     unsafe_allow_html=True)


# ---------------------------------------------------------------- pages
def page_home():
    fc, today, pages = st.session_state.fc, st.session_state.today, st.session_state.pages
    st.title(t("home_title"), anchor=False)
    html(f"<div class='lead'>{t('home_lead')}</div>")

    cards = [("check", "location_on"), ("map", "map"), ("compare", "bar_chart")]
    for col, (name, ic) in zip(st.columns(3), cards):
        if col.button(f"**{t('card_' + name)}** {t('card_' + name + '_text')}", key=f"go_{name}",
                      icon=f":material/{ic}:", width="stretch"):
            st.switch_page(pages[name])

    now = fc[fc["date"] == fc["date"].min()].sort_values("prob", ascending=False)
    n, total = now["risk"].value_counts(), len(now)
    level = next((lv for lv in ("High", "Moderate") if n.get(lv, 0)), "Low")
    title = t("banner_" + level, n=n.get(level, 0), total=total)
    top = now.iloc[0]
    pins = "".join(
        f"<div class='pin'>{icon('location_on', RISK[r.risk]['solid'])}<b>{r.district}</b>"
        f"<span style='color:{RISK[r.risk]['dark']}'>{t(r.risk)}<br>{pct(r.prob)}</span></div>" for r in now.itertuples())
    answer(level, title,
           f"<p>{t('banner_top', district=top['district'], pct=pct(top['prob']))}</p><div class='pins'>{pins}</div>"
           f"<p class='small'>{t('advice_' + level)} {t('official')}</p>"
           f"<p class='small'>{t('updated', time=day_label(st.session_state.updated) + ', ' + format(st.session_state.updated, '%H:%M'))}</p>")


def page_check():
    fc, today = st.session_state.fc, st.session_state.today
    st.title(t("card_check"), anchor=False)
    html(f"<div class='lead'>{t('check_lead')}</div>")
    names = list(st.session_state.info["districts"])
    district = choose(t("pick_district"), names, "district", names[0])
    day = choose_day(fc, today)
    d = fc[fc["district"] == district].sort_values("date")
    r = d[d["date"] == day].iloc[0]
    lvl, c = r["risk"], RISK[r["risk"]]

    answer(lvl, t("answer_title", district=district, level=t("risk_" + lvl)),
           f"<p>{t('answer_text', pct=pct(r['prob']), day=when(day, today))}</p>"
           f"<div class='bar' aria-hidden='true'><i style='width:{r['prob'] * 100:.0f}%;background:{c['solid']}'></i>"
           f"<s style='left:30%'></s><s style='left:60%'></s></div>"
           f"<div class='ticks' aria-hidden='true'><span style='left:30%'>30%</span><span style='left:60%'>60%</span></div>"
           f"<p><b>{t('what_to_do')}</b> {t('advice_' + lvl)} {t('official')}</p>"
           + (f"<p class='small'>{t('low_note')}</p>" if lvl == "Low" else ""))

    a, b, e = st.columns(3)
    a.metric(t("m_rain"), f"{r['rain_1d']:.0f} mm")
    b.metric(t("m_rain7"), f"{r['rain_7d']:.0f} mm")
    e.metric(t("m_flow"), t("times", x=f"{r['flow_ratio']:.1f}"), help=t("m_flow_help"))

    st.subheader(t("week_title", district=district), anchor=False)
    days = sorted(fc["date"].unique())
    risk_grid([(district, d)], days, today, t("district"))
    st.caption(t("later_days"))

    d = d.assign(day=[when(x, today) for x in d["date"]])
    order = list(d["day"])
    x = alt.X("day:N", sort=order, title=None, axis=alt.Axis(labelAngle=0, labelOverlap=False, labelFontSize=12))
    rain = alt.Chart(d).mark_bar(color="#5B9BD0", cornerRadiusTopLeft=4, cornerRadiusTopRight=4, size=38).encode(
        x=x, y=alt.Y("rain_1d:Q", title="mm"),
        tooltip=[alt.Tooltip("day:N", title=t("day")), alt.Tooltip("rain_1d:Q", title="mm", format=".1f")],
    ).properties(height=230)
    st.markdown(f"**{t('chart_rain')}**")
    st.altair_chart(rain, width="stretch")

    with st.expander(t("numbers")):
        table = d[["day", "risk", "prob", "rain_1d", "rain_7d", "flow_today"]].copy()
        show_table(table, t("day"))


def show_table(table, first):
    table["risk"] = table["risk"].map(t)
    table["prob"] = np.floor(table["prob"] * 100 + 1e-9)
    cols = [first, t("risk"), t("chance"), t("m_rain") + " (mm)", t("m_rain7") + " (mm)", t("flow_col")]
    table.columns = cols
    cfg = {c: st.column_config.NumberColumn(format="%.1f") for c in cols[3:]}
    cfg[cols[2]] = st.column_config.ProgressColumn(min_value=0, max_value=100, format="%.0f%%")
    st.dataframe(table, hide_index=True, width="stretch", column_config=cfg)


def page_map():
    fc, today = st.session_state.fc, st.session_state.today
    st.title(t("card_map"), anchor=False)
    html(f"<div class='lead'>{t('map_lead')}</div>")
    day = choose_day(fc, today)
    mp = fc[fc["date"] == day].copy()
    mp["color"] = mp["risk"].map(lambda k: [int(RISK[k]["solid"][i:i + 2], 16) for i in (1, 3, 5)] + [215])
    mp["radius"] = 12 + 20 * mp["prob"]
    mp["offset"] = [[0, -(r + 13)] for r in mp["radius"]]
    mp["tip"] = [f"{r.district}\n{t('risk')}: {t(r.risk)} ({pct(r.prob)})\n{t('m_rain')}: {r.rain_1d:.0f} mm"
                 for r in mp.itertuples()]
    mp["label"] = [f"{r.district} {pct(r.prob)}" for r in mp.itertuples()]
    pts = mp[["lon", "lat", "color", "radius", "offset", "tip", "label"]]
    layers = [
        pdk.Layer("ScatterplotLayer", data=pts, get_position="[lon, lat]", get_fill_color="color",
                  get_radius="radius", radius_units=pdk.types.String("pixels"), pickable=True, stroked=True, get_line_color=[255, 255, 255],
                  line_width_min_pixels=2),
        pdk.Layer("TextLayer", data=pts, get_position="[lon, lat]", get_text="label", get_size=15,
                  get_color=[15, 37, 55], get_pixel_offset="offset", font_family=pdk.types.String("Inter, Arial, sans-serif"),
                  font_weight=600),
    ]
    st.pydeck_chart(pdk.Deck(layers=layers, map_style="light", tooltip={"text": "{tip}"},
                             initial_view_state=pdk.ViewState(latitude=2.70, longitude=102.1, zoom=8.9)), height=500)
    colour_key()
    with st.expander(t("numbers")):
        show_table(mp.sort_values("prob", ascending=False)[
            ["district", "risk", "prob", "rain_1d", "rain_7d", "flow_today"]], t("district"))


def page_compare():
    fc, today = st.session_state.fc, st.session_state.today
    st.title(t("card_compare"), anchor=False)
    html(f"<div class='lead'>{t('compare_lead')}</div>")
    names = list(st.session_state.info["districts"])
    picked = st.pills(t("pick_many"), names, selection_mode="multi", default=names)
    if not picked:
        st.info(t("pick_one"))
        return
    d = fc[fc["district"].isin(picked)]
    order = d.groupby("district")["prob"].max().sort_values(ascending=False).index
    peak = d.loc[d["prob"].idxmax()]
    answer(peak["risk"], t("compare_top", district=peak["district"]),
           f"<p>{t('compare_text', pct=pct(peak['prob']), day=when(peak['date'], today))}</p>")
    risk_grid([(n, d[d["district"] == n]) for n in order], sorted(d["date"].unique()), today, t("district"))
    st.caption(t("compare_note") + " " + t("later_days"))


def page_help():
    info = st.session_state.info
    st.title(t("nav_help"), anchor=False)
    st.markdown(t("help_steps"))
    st.subheader(t("colours_title"), anchor=False)
    colour_key()
    st.markdown(t("colours_note"))
    st.subheader(t("how_title"), anchor=False)
    st.markdown(t("how_text"))
    st.subheader(t("good_title"), anchor=False)
    m = info["metrics_test"]
    for col, k in zip(st.columns(4), ["ROC-AUC", "F1", "Precision", "Recall"]):
        col.metric(k, f"{m[k]:.2f}", help=t("help_" + k))
    st.markdown(t("good_text", model=info["model"]))
    st.subheader(t("limits_title"), anchor=False)
    st.markdown(t("limits_text"))
    st.subheader(t("sources_title"), anchor=False)
    st.markdown(t("sources_text"))


# ---------------------------------------------------------------- main
def set_lang(code):
    st.session_state.lang = code


def main():
    st.set_page_config(page_title="FloodSense N9", page_icon="💧", layout="wide")
    ss = st.session_state
    ss.setdefault("lang", "en")
    html(CSS)

    pages = {
        "home": st.Page(page_home, title=t("nav_home"), icon=":material/home:", default=True),
        "check": st.Page(page_check, title=t("card_check"), icon=":material/location_on:", url_path="district"),
        "map": st.Page(page_map, title=t("card_map"), icon=":material/map:", url_path="map"),
        "compare": st.Page(page_compare, title=t("card_compare"), icon=":material/bar_chart:", url_path="compare"),
        "help": st.Page(page_help, title=t("nav_help"), icon=":material/help:", url_path="help"),
    }
    current = st.navigation(list(pages.values()), expanded=True)
    with st.sidebar:
        with st.container(key="langbox"):
            html(f"<div class='proto'>{t('prototype')}</div>")
            for col, (code, name) in zip(st.columns(2), [("en", "English"), ("ms", "Bahasa")]):
                col.button(name, key=f"lang_{code}", type="primary" if ss.lang == code else "secondary",
                           on_click=set_lang, args=(code,), width="stretch")

    model, info = load_model()
    today = malaysia_now().normalize()
    try:
        with st.spinner(t("loading")):
            fc, updated = forecast_all(model, info, today)
    except requests.RequestException:
        st.error(t("no_service"))
        st.stop()
    ss.fc, ss.updated, ss.today, ss.info, ss.pages = fc, updated, today, info, pages
    current.run()


if __name__ == "__main__":
    main()
