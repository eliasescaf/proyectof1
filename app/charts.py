import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots


def gap_evolution_chart(gaps_df: pd.DataFrame, color_map: dict | None = None) -> go.Figure:
    df = gaps_df.dropna(subset=["gap_to_leader_seconds"])
    return px.line(
        df,
        x="date",
        y="gap_to_leader_seconds",
        color="driver_number",
        color_discrete_map=color_map,
        title="Evolución del gap al lider",
        labels={"date":"Tiempo", "gap_to_leader_seconds": "Gap (s)", "driver_number": "Piloto"}
    )

def lap_times_chart(laps_df: pd.DataFrame, color_map: dict | None = None) -> go.Figure:
    df = laps_df.dropna(subset=["lap_duration"])
    return px.scatter(
        df,
        x="lap_number",
        y="lap_duration",
        color="driver_number",
        color_discrete_map = color_map,
        title="Tiempos de vuelta por piloto",
        labels={"lap_number": "Vuelta", "lap_duration": "Duración de vuelta", "driver_number": "Piloto"}
    )

def lap_times_violin_chart(laps_df: pd.DataFrame, color_map: dict | None = None) -> go.Figure:
    df = laps_df.dropna(subset=["lap_duration"])
    return px.violin(
        df,
        x="driver_number",
        y="lap_duration",
        color="driver_number",
        box=True,
        points="outliers",
        color_discrete_map=color_map,
        title="Distribución de tiempos por piloto",
        labels={"lap_duration": "Duración(s)", "driver_number": "Piloto"}
    )

def telemetry_chart(car_data_df: pd.DataFrame, driver_label: str = "", ) -> go.Figure:
    df = car_data_df.sort_values("date")

    fig = make_subplots(
        rows=3, cols=1,
        shared_xaxes=True,
        subplot_titles=("Velocidad (km/h)", "Acelerador (%)", "Freno (%)"),
        vertical_spacing=0.08
    )

    fig.add_trace(
        go.Scatter(x=df["date"], y=df["speed"], name="Speed", line=dict(color="#1f77b4")),
        row=1, col=1
    )
    fig.add_trace(
        go.Scatter(x=df["date"], y=df["throttle"], name="Throttle", line=dict(color="#2ca02c")),
        row=2, col=1
    )
    fig.add_trace(
        go.Scatter(x=df["date"], y=df["brake"], name="Brake", line=dict(color="#d62728")),
        row=3, col=1
    )

    fig.update_layout(
        height=700,
        title=f"Telemetría {driver_label}".strip(),
        showlegend=False,
        hovermode="x unified"
    )
    fig.update_xaxes(title_text="Tiempo", row=3, col=1)
    return fig
