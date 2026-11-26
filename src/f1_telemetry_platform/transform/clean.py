from pathlib import Path
import duckdb

PROJECT_ROOT = Path(__file__).resolve().parents[3]
BRONZE_ROOT = PROJECT_ROOT / "data" / "bronze"
SILVER_ROOT = PROJECT_ROOT / "data" / "silver"
DEFAULT_SESSION_ENDPOINTS = ["drivers", "laps", "intervals", "weather", "pit", "stints", "car_data"]
DEFAULT_CAR_DRIVERS = [41]

def _query_laps(bronze_glob: str, silver_path: Path)->str:
    return f"""
            COPY(
                WITH base as(
                    SELECT
                        md5(CONCAT(
                            COALESCE(payload->>'session_key', ''), '_',
                            COALESCE(payload->>'driver_number', ''), '_',
                            COALESCE(payload->>'lap_number', '')
                            )) as lap_id,
                        (payload->>'meeting_key')::BIGINT as meeting_key,
                        (payload->>'session_key')::BIGINT as session_key,
                        (payload->>'driver_number')::BIGINT as driver_number,
                        (payload->>'lap_number')::INTEGER as lap_number,
                        (payload->>'date_start')::TIMESTAMPTZ as date_start,
                        (payload->>'lap_duration')::DOUBLE as lap_duration,
                        (payload->>'duration_sector_1')::DOUBLE as duration_sector_1,
                        (payload->>'duration_sector_2')::DOUBLE as duration_sector_2,
                        (payload->>'duration_sector_3')::DOUBLE as duration_sector_3,
                        (payload->>'is_pit_out_lap')::BOOLEAN as is_pit_out_lap,
                        (meta->>'ingested_at')::TIMESTAMPTZ as ingested_at
                        FROM read_ndjson('{bronze_glob}')
                ),
                extracted as (
                    SELECT *,
                        ROW_NUMBER() OVER (PARTITION BY lap_id ORDER BY ingested_at DESC)
                        as rn
                    FROM base
                )
                SELECT * EXCLUDE (rn)
                FROM extracted
                WHERE rn = 1
                ) to '{silver_path}' (FORMAT parquet); 
        """

def _query_drivers(bronze_glob:str, silver_path:Path)->str:
    return f"""
    COPY(
        WITH base as(
            SELECT md5(CONCAT(
                COALESCE(payload->>'session_key', ''), '_',
                COALESCE(payload->>'driver_number', '')
                ))as driver_id,
                (payload->>'meeting_key')::BIGINT as meeting_key,
                (payload->>'session_key')::BIGINT as session_key,
                (payload->>'driver_number')::BIGINT as driver_number,
                payload->>'broadcast_name' as broadcast_name,
                payload->>'full_name' as full_name,
                payload->>'name_acronym' as name_acronym,
                payload->>'team_name' as team_name,
                payload->>'team_colour' as team_colour,
                payload->>'first_name' as first_name,
                payload->>'last_name' as last_name,
                payload->>'headshot_url' as headshot_url,
                payload->>'country_code' as country_code,
                (meta->>'ingested_at')::TIMESTAMPTZ as ingested_at
                FROM read_ndjson('{bronze_glob}')
                ),
                extracted as(
                    SELECT *,
                    ROW_NUMBER() OVER (PARTITION BY driver_id ORDER BY ingested_at DESC) as rn
                    FROM base
                )
                SELECT * EXCLUDE (rn)
                FROM extracted
                WHERE rn = 1
                ) TO '{silver_path}' (FORMAT parquet);
    """

def _query_intervals(bronze_glob:str, silver_path:Path)->str:
    return f"""
    COPY(
        WITH base as(
            SELECT md5(CONCAT(
                COALESCE(payload->>'session_key', ''), '_',
                COALESCE(payload->>'driver_number', ''), '_',
                COALESCE(payload->>'date', '')
                )) as interval_id,
                (payload->>'meeting_key')::BIGINT as meeting_key,
                (payload->>'session_key')::BIGINT as session_key,
                (payload->>'driver_number')::BIGINT as driver_number,
                (payload->>'date')::TIMESTAMPTZ as date,
                (payload->>'gap_to_leader') as gap_to_leader,
                (payload->>'interval') as interval,
                (meta->>'ingested_at')::TIMESTAMPTZ as ingested_at
            FROM read_ndjson('{bronze_glob}')
        ),
        extracted as (
            SELECT *, 
                ROW_NUMBER() OVER (PARTITION BY interval_id ORDER BY ingested_at DESC) as rn
            FROM base
        )
        SELECT * EXCLUDE(rn)
        FROM extracted
        WHERE rn = 1
        ) TO '{silver_path}' (FORMAT parquet);
    """

def _query_stints(bronze_glob:str, silver_path:Path)->str:
    return f"""
    COPY(
        WITH base as(
            SELECT md5(CONCAT(
                COALESCE(payload->>'session_key', ''), '_',
                COALESCE(payload->>'driver_number', ''), '_',
                COALESCE(payload->>'stint_number', '')
                )) as stint_id,
                (payload->>'meeting_key')::BIGINT as meeting_key,
                (payload->>'driver_number')::BIGINT as driver_number,
                (payload->>'stint_number')::BIGINT as stint_number,
                (payload->>'session_key')::BIGINT as session_key,
                (payload->>'lap_start')::BIGINT as lap_start,
                (payload->>'lap_end')::BIGINT as lap_end,
                (payload->>'compound') as compound,
                (payload->>'tyre_age_at_start')::BIGINT as tyre_age_at_start,
                (meta->>'ingested_at')::TIMESTAMPTZ as ingested_at
                FROM read_ndjson('{bronze_glob}')
            ),
            extracted as (
                SELECT *, ROW_NUMBER() OVER (PARTITION BY stint_id ORDER BY ingested_at DESC) as rn
                FROM base
            )
                SELECT * EXCLUDE(rn)
                FROM extracted
                WHERE rn = 1
                ) TO '{silver_path}' (FORMAT parquet);
    """
def _query_pit(bronze_glob:str, silver_path:Path)->str:
    return f"""
    COPY(
        WITH base as(
                SELECT md5(CONCAT(
                COALESCE(payload->>'session_key', ''), '_',
                COALESCE(payload->>'driver_number', ''), '_',
                COALESCE(payload->>'lap_number', '')
                )) as pit_id,
                (payload->>'meeting_key')::BIGINT as meeting_key,
                (payload->>'session_key')::BIGINT as session_key,
                (payload->>'driver_number')::BIGINT as driver_number,
                (payload->>'lap_number')::BIGINT as lap_number,
                (payload->>'date')::TIMESTAMPTZ as date,
                (payload->>'stop_duration')::DOUBLE as stop_duration,
                (payload->>'lane_duration')::DOUBLE as lane_duration,
                (payload->>'pit_duration')::DOUBLE as pit_duration,
                (meta->>'ingested_at')::TIMESTAMPTZ as ingested_at
                FROM read_ndjson('{bronze_glob}')
            ),
            extracted as (
                SELECT *,
                ROW_NUMBER() OVER (PARTITION BY pit_id ORDER BY ingested_at DESC) as rn
                FROM base)
                SELECT * EXCLUDE(rn)
                FROM extracted
                WHERE rn = 1
            ) TO '{silver_path}' (FORMAT parquet);
    """

def _query_weather(bronze_glob:str, silver_path:Path)->str:
    return f"""
    COPY(
        WITH base as(
            SELECT md5(CONCAT(
                COALESCE(payload->>'session_key', ''), '_',
                COALESCE(payload->>'date', '')
                )) as weather_id,
                (payload->>'session_key')::BIGINT as session_key,
                (payload->>'wind_direction')::BIGINT as wind_direction,
                (payload->>'meeting_key')::BIGINT as meeting_key,
                (payload->>'rainfall')::BIGINT as rainfall,
                (payload->>'pressure')::DOUBLE as pressure,
                (payload->>'humidity')::DOUBLE as humidity,
                (payload->>'air_temperature')::DOUBLE as air_temperature,
                (payload->>'track_temperature')::DOUBLE as track_temperature,
                (payload->>'wind_speed')::DOUBLE as wind_speed,
                (payload->>'date')::TIMESTAMPTZ as date,
                (meta->>'ingested_at')::TIMESTAMPTZ as ingested_at
                FROM read_ndjson('{bronze_glob}')
            ),
            extracted as(
                SELECT *,
                    ROW_NUMBER() OVER (PARTITION BY weather_id ORDER BY ingested_at DESC) as rn
                FROM base
            )
            SELECT * EXCLUDE(rn)
            FROM extracted
            WHERE rn=1
            ) TO '{silver_path}' (FORMAT parquet);
    """

def _query_car_data(bronze_glob:str, silver_path:Path)->str:
    return f"""
    COPY(
        WITH base as (
            SELECT md5(CONCAT(
            COALESCE(payload->>'session_key', ''), '_',
            COALESCE(payload->>'driver_number', ''), '_',
            COALESCE(payload->>'date', '')
            )) as car_data_id,
            (payload->>'meeting_key')::BIGINT as meeting_key,
            (payload->>'session_key')::BIGINT as session_key,
            (payload->>'driver_number')::BIGINT as driver_number,
            (payload->>'n_gear')::BIGINT as n_gear,
            (payload->>'speed')::BIGINT as speed,
            (payload->>'brake')::BIGINT as brake,
            (payload->>'throttle')::BIGINT as throttle,
            (payload->>'rpm')::BIGINT as rpm,
            (payload->>'date')::TIMESTAMPTZ as date,
            (payload->>'drs')as drs,
            (meta->>'ingested_at')::TIMESTAMPTZ as ingested_at
            FROM read_ndjson('{bronze_glob}')
        ),
        extracted as (
            SELECT *, 
                ROW_NUMBER() OVER (PARTITION BY car_data_id ORDER BY ingested_at DESC) as rn
            FROM base
        )
        SELECT * EXCLUDE(rn)
        FROM extracted
        WHERE rn=1
        ) TO '{silver_path}' (FORMAT parquet);
    """

SQL_TRANSFORMS={
    "laps": _query_laps,
    "intervals": _query_intervals,
    "stints": _query_stints,
    "pit": _query_pit,
    "weather": _query_weather,
    "car_data": _query_car_data,
    "drivers": _query_drivers
}


def clean_endpoint_to_silver(
    endpoint:str, 
    session_key:int,    
    bronze_root: Path=BRONZE_ROOT, 
    silver_root: Path=SILVER_ROOT
) -> Path:
    if endpoint not in SQL_TRANSFORMS:
        raise ValueError(
            f"Endpoint no soportado en Silver: {endpoint}."
            f"Endpoints soportados: {list(SQL_TRANSFORMS)}"
        )
    bronze_glob = str(bronze_root / f"endpoint={endpoint}" / f"session_key={session_key}" / "ingest_date=*" / "*.ndjson")
    silver_dir = silver_root / endpoint / f"session_key={session_key}"
    silver_dir.mkdir(parents=True, exist_ok=True)
    silver_path = silver_dir / "data.parquet"

    con = duckdb.connect()
    try:
        query=SQL_TRANSFORMS[endpoint](bronze_glob, silver_path)
        con.execute(query)
    finally:
        con.close()
    return silver_path

def clean_session_to_silver(session_key: int, endpoints: list[str] | None = None)->dict[str, Path|None]:
    if endpoints is None:
        endpoints = DEFAULT_SESSION_ENDPOINTS
    
    resultados: dict[str, Path|None]= {}
    errores: dict[str, str]= {}

    for endpoint in endpoints:
        try:
            resultados[endpoint]=clean_endpoint_to_silver(endpoint, session_key)
        except Exception as e:
            resultados[endpoint] = None
            errores[endpoint] = str(e)
            print(f"[clean_session] {endpoint} fallo: {e}")
        
    if errores:
        print(f"[clean_session] {len(errores)} endpoint(s) fallaron: {list(errores)}")
    
    return resultados