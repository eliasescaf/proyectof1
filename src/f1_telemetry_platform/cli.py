import typer

from f1_telemetry_platform.ingestion.run import (ingest_endpoint, ingest_session)

app = typer.Typer()


@app.command()
def ingest(
    endpoint: str = typer.Argument(
        ..., help="Endpoint de OpenF1: laps, intervals, car_data"
    ),
    session: int = typer.Option(..., "--session", "-s", help="session_key de OpenF1"),
) -> None:
    ruta = ingest_endpoint(endpoint, session)
    typer.echo(str(ruta))

@app.command()
def session(
    session_key: int = typer.Option(..., "--session", "-s", help="session_key de OpenF1")
) -> None:
    resultados = ingest_session(session_key)
    for endpoint, path in resultados.items():
        estado = "OK" if path is not None else "ERROR"
        typer.echo(f"{endpoint}: {estado} {path or ''}")



@app.command()
def version() -> None:
    typer.echo("f1tp 0.1.0")
