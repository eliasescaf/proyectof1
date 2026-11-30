import sys
import time
from datetime import timedelta
from pathlib import Path

import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.charts import (
    gap_evolution_chart,
    lap_times_chart,
    lap_times_violin_chart,
    telemetry_chart,
)
from app.data import load_car_data, load_drivers, load_laps, load_race_gaps

st.set_page_config(page_title="F1 Telemetry", layout="wide")
st.title("🏎️ F1 Telemetry Analytics")

session_key = st.sidebar.number_input(
    "Session key", value=11291, step=1, format='%d'
)

@st.cache_data
def _load_laps(sk: int):
    return load_laps(sk)
@st.cache_data
def _load_race_gaps(sk: int):
    return load_race_gaps(sk)
@st.cache_data
def _load_drivers(sk: int):
    return load_drivers(sk)
@st.cache_data
def _load_car_data(sk: int, db: int):
    return load_car_data(sk, db)

try:
    gaps_df = _load_race_gaps(session_key)
    laps_df = _load_laps(session_key)
    drivers_df = _load_drivers(session_key)
except FileNotFoundError as e:
    st.error(f"No se encontraron datos: {e}")
    st.stop()

opciones = drivers_df["name_acronym"].tolist()
seleccionados = st.sidebar.multiselect("Pilotos", options=opciones, default=[a for a in ["COL", "NOR"] if a in opciones])
if not seleccionados:
    st.warning("Seleccioná al menos un piloto.")
    st.stop()
driver_numbers = drivers_df.loc[drivers_df["name_acronym"].isin(seleccionados), "driver_number"].tolist()

gaps_df = gaps_df[gaps_df["driver_number"].isin(driver_numbers)]
laps_df = laps_df[laps_df["driver_number"].isin(driver_numbers)]

color_map = {
    row["driver_number"]: f"#{row['team_colour']}"
    for _, row in drivers_df.iterrows()
    if row["team_colour"]
}

## Replay
t_min = (gaps_df["date"].min()).to_pydatetime()
t_max = (gaps_df["date"].max()).to_pydatetime()

if "t_actual" not in st.session_state:
    st.session_state.t_actual = t_max
if "reproduciendo" not in st.session_state:
    st.session_state.reproduciendo = False

replay = st.sidebar.toggle("Modo Replay")

def toggle_play():
    st.session_state.reproduciendo = not st.session_state.reproduciendo

if replay:
    st.sidebar.button(
        "⏸ Pausar" if st.session_state.reproduciendo else "▶ Reproducir",
        on_click=toggle_play
    )

run_every = 1.0 if st.session_state.reproduciendo else None

@st.fragment(run_every=run_every)
def replay_view():
    if st.session_state.reproduciendo:
        ahora = time.time()
        ultimo = st.session_state.get("ultimo_tick", ahora)
        delta_real = ahora - ultimo
        st.session_state.ultimo_tick = ahora
        avance = timedelta(seconds=delta_real * 60)
        nuevo = st.session_state.t_actual + avance
        if nuevo >= t_max:
            nuevo = t_max
            st.session_state.reproduciendo = False
        st.session_state.t_actual = nuevo
        st.session_state.slider_t = nuevo

    if replay:
        st.slider(
            "Tiempo de carrera",
            min_value=t_min,
            max_value=t_max,
            value=st.session_state.t_actual,
            step=timedelta(seconds=60),
            format="HH:mm:ss",
            key="slider_t",
            on_change=lambda: st.session_state.update(t_actual=st.session_state.slider_t),
            disabled=st.session_state.reproduciendo,
        )

    t_actual = st.session_state.t_actual

    gaps_df_replay = gaps_df[gaps_df["date"] <= t_actual]
    laps_df_replay = laps_df[laps_df["date_start"] <= t_actual]


    st.subheader("Evolución del gap al líder")
    st.plotly_chart(gap_evolution_chart(gaps_df_replay, color_map=color_map), use_container_width=True)

    st.subheader("Tiempos de vuelta por piloto")
    st.plotly_chart(lap_times_chart(laps_df_replay, color_map=color_map), use_container_width=True)

    st.subheader("Distribución de tiempos por piloto")
    st.plotly_chart(lap_times_violin_chart(laps_df_replay, color_map=color_map), use_container_width=True)

replay_view()


piloto = st.sidebar.selectbox(
    "Piloto", options=opciones,
    index=opciones.index("COL") if "COL" in opciones else 0,
    key="piloto_select",
)
driver_num = int(drivers_df.loc[drivers_df["name_acronym"] == piloto, "driver_number"].iloc[0])
car_data_df = _load_car_data(session_key, driver_num)

st.subheader(f"Telemetría — {piloto}")

if car_data_df.empty:
    st.warning(f"No hay telemetría disponible para {piloto}.")
else:
    st.plotly_chart(
        telemetry_chart(car_data_df, driver_label=piloto),
        use_container_width=True,
    )
