# Plataforma de datos de telemetría de F1

Proyecto de Data Engineering de punta a punta construido con datos de telemetría y tiempos de Fórmula 1 obtenidos desde la [API pública OpenF1](https://openf1.org/docs).

El proyecto ingiere datos de sesiones, conserva la fuente original en una capa Bronze, transforma los datos a Parquet y a modelos analíticos con dbt, y presenta los resultados mediante un dashboard interactivo en Streamlit.

## Demo en vivo

El dashboard está desplegado con Streamlit Community Cloud y actualmente se enfoca en **Montreal 2026 — sesión `11291`**.

> https://proyectof1-eliasescaf.streamlit.app/

## Qué demuestra el proyecto

- Ingesta de una API REST con Python y `httpx`.
- Preservación de los datos originales en una capa Bronze append-only.
- Metadata de ingesta y trazabilidad de la fuente.
- Escrituras atómicas mediante archivo temporal y rename.
- Ingesta idempotente usando el estado de SQLite.
- Manejo de reintentos para rate limits, errores del servidor y fallas de transporte.
- Análisis basado en el tiempo del evento para telemetría e intervalos de carrera.
- Datos Silver almacenados en formato Parquet.
- Modelos de hechos y dimensiones con dbt y DuckDB.
- Tests de calidad con `pytest` y dbt.
- Análisis interactivo y visualizaciones tipo replay con Streamlit y Plotly.
- Ejecución compatible con procesadores antiguos usando `polars[rtcompat]` y DuckDB `1.4.5`.

## Arquitectura

```text
API REST de OpenF1
      |
      v
Cliente de ingesta en Python
      |
      v
Bronze: NDJSON crudo + metadata de ingesta
      |
      v
Silver: Parquet tipado y limpio
      |
      v
Gold: modelos dbt en DuckDB
      |
      +------------------+
      |                  |
      v                  v
Dashboard Streamlit   Consultas analíticas
```

### Bronze

Bronze conserva el payload original de la API y agrega metadata como:

- endpoint;
- session key;
- fuente;
- timestamp de ingesta;
- filtros utilizados en la consulta;
- versión del esquema.

Ejemplo de ruta:

```text
data/bronze/endpoint=laps/session_key=11291/ingest_date=YYYY-MM-DD/*.ndjson
```

Cada línea sigue esta estructura:

```json
{
  "payload": {
    "driver_number": 43,
    "lap_number": 1
  },
  "meta": {
    "endpoint": "laps",
    "session_key": 11291,
    "source": "openf1_rest",
    "schema_version": 1
  }
}
```

### Silver y Gold

Silver contiene datasets limpios en formato Parquet. Gold se construye con dbt sobre DuckDB e incluye modelos como:

- `dim_drivers`;
- `fct_laps`;
- `fct_race_gaps`;
- `fct_car_data`;
- `fct_stints`.

## Dashboard

El dashboard incluye actualmente:

- evolución del gap respecto del líder;
- análisis de tiempos de vuelta por piloto;
- distribución de tiempos de vuelta;
- selección de pilotos;
- gráficos de telemetría para velocidad, acelerador y freno;
- modo replay basado en los timestamps de la sesión.

La sesión predeterminada es `11291`, pero el dashboard permite cambiar el `session_key` cuando los modelos correspondientes existen en DuckDB.

## Estructura del proyecto

```text
.
├── app/
│   ├── dashboard.py       # Aplicación Streamlit
│   ├── data.py            # Consultas DuckDB utilizadas por la app
│   └── charts.py          # Gráficos de Plotly
├── f1_analytics/
│   ├── dbt_project.yml
│   ├── dev.duckdb         # Base de demo utilizada por el dashboard
│   └── models/
├── src/f1_telemetry_platform/
│   ├── ingestion/
│   │   ├── bronze.py      # Escritor Bronze atómico
│   │   ├── openf1.py      # Cliente OpenF1 y reintentos
│   │   ├── rate_limit.py  # Limitación de requests
│   │   ├── run.py         # Orquestación de ingesta
│   │   └── state.py        # Estado de ingesta en SQLite
│   └── streaming/         # Componentes de streaming en desarrollo
├── tests/
├── data/
│   └── silver/            # Datos Parquet transformados localmente
├── docs/
└── pyproject.toml
```

## Requisitos

- Python 3.12 o superior;
- [`uv`](https://docs.astral.sh/uv/);
- Git.

El proyecto fue diseñado para ejecutarse en hardware modesto. El paquete estándar de Polars puede requerir instrucciones de CPU que no están disponibles en procesadores antiguos, por eso este proyecto utiliza el runtime compatible:

```toml
polars[rtcompat]
```

## Instalación

```bash
git clone <url-del-repositorio>
cd f1-telemetry-platform
uv sync
```

## Ejecutar el dashboard localmente

El dashboard desplegado lee la base DuckDB de demo ubicada en `f1_analytics/dev.duckdb`.

```bash
uv run streamlit run app/dashboard.py
```

Después abrí la URL local que muestre Streamlit, normalmente:

```text
http://localhost:8501
```

## Ejecutar la CLI de ingesta

La CLI está disponible como `f1tp`:

```bash
uv run f1tp --help
uv run f1tp ingest laps --session 11291
uv run f1tp ingest intervals --session 11291
```

La ingesta es idempotente para la misma combinación de endpoint, sesión y filtros. Repetir un comando ya completado devuelve la ruta Bronze existente en lugar de descargar y escribir nuevamente los mismos datos.

## Construir los modelos analíticos

El proyecto dbt utiliza DuckDB y lee los datos Parquet limpios de Silver.

Desde la raíz del repositorio:

```bash
uv run dbt deps --project-dir f1_analytics --profiles-dir f1_analytics
uv run dbt build --project-dir f1_analytics --profiles-dir f1_analytics
```

La ruta exacta de Silver puede modificarse cuando sea necesario:

```bash
uv run dbt build \
  --project-dir f1_analytics \
  --profiles-dir f1_analytics \
  --vars '{"silver_root": "data/silver"}'
```

## Tests y linting

```bash
uv run pytest -q
uv run ruff check .
uv run ruff format --check .
```

Los tests cubren la ingesta, la escritura Bronze, la salida atómica, los reintentos, el rate limiting, la gestión del estado y los componentes de streaming.

## Decisiones de calidad y confiabilidad

### Primero los datos crudos

El payload original de la API se conserva antes de cualquier transformación. Esto permite auditar la información y reprocesarla si cambia la lógica de transformación.

### Tiempo del evento versus tiempo de ingesta

El timestamp de OpenF1 representa cuándo ocurrió el evento. `ingested_at` representa cuándo el pipeline recibió el dato. Se almacenan por separado porque la latencia de red y la disponibilidad de la fuente pueden afectar el momento de ingesta.

### Idempotencia

El estado de ingesta identifica una carga completada mediante:

```text
endpoint + session_key + filtros de la consulta
```

Esto evita que ejecuciones repetidas creen archivos Bronze duplicados para la misma consulta.

### Escrituras atómicas

Los registros se escriben primero en un archivo temporal. El archivo temporal se renombra a `.ndjson` solamente cuando la escritura completa correctamente. Si el proceso falla, no queda un archivo parcial que parezca válido.

### Política de reintentos

El cliente HTTP reintenta fallas transitorias como:

- HTTP `429`;
- HTTP `5xx`;
- errores de conexión y timeout.

Los errores del cliente, como `400` o `404`, no se reintentan.

## Alcance actual y limitaciones

- El dashboard público utiliza una base DuckDB de demo ya preparada.
- La sesión principal demostrada es Montreal 2026, sesión `11291`.
- El acceso público a OpenF1 puede requerir autenticación mientras una sesión de F1 está en curso.
- Los datos crudos y Bronze se excluyen intencionalmente de Git para evitar versionar datasets grandes.
- El dashboard desplegado no ejecuta el pipeline de ingesta ni el build de dbt en cada visita.
- Los componentes de streaming son experimentales y no son necesarios para la demo del dashboard.
- La versión actual no incluye modelos de Machine Learning.

## Fuente de datos y atribución

Los datos provienen de OpenF1, una API no oficial y open source de datos de Fórmula 1. Antes de redistribuir datos o utilizar el proyecto con fines comerciales, revisá y cumplí los términos y condiciones de licencia vigentes de la fuente.

Este es un proyecto educativo de portfolio y no está afiliado con Fórmula 1, la FIA ni ningún equipo de competición.

## Roadmap

- Agregar un comando completamente reproducible para la transformación a Silver.
- Agregar un workflow público para actualizar datos con nuevas sesiones.
- Mejorar el manejo de sesiones que no tienen telemetría para todos los pilotos.
- Agregar métricas de salud del pipeline y observabilidad de la ingesta.
- Validar el camino de streaming compatible con Kafka mediante tests de equivalencia con replay.
- Agregar una pequeña adaptación de telemetría industrial para demostrar la transferencia de conocimientos hacia Oil & Gas.

## Autor

Elias — Proyecto de portfolio de Data Engineering enfocado en telemetría, calidad de datos y analítica operacional.
