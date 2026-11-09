from f1_telemetry_platform.ingestion.bronze import write_bronze
from f1_telemetry_platform.ingestion.openf1 import fetch_session_endpoint

if __name__ == "__main__":
    resultados = fetch_session_endpoint("laps", 11291)
    ruta = write_bronze(resultados, "laps", 11291)

    print("Cantidad de registros: ", len(resultados))
    print("Ruta creada: ", ruta)
