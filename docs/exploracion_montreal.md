# Exploración - Montreal 2026 Race

## Sesión
- session_key: 11291
- Fuente: OpenF1

## Campos relevantes
- laps: driver_number, lap_number, lap_duration, duration_sector_1, duration_sector_2, duration_sector_3, date_start, is_pit_out_lap, st_speed
- intervals: driver_number, gap_to_leader, interval, date
- car_data_colapinto: date, driver_number, n_gear, speed, brake, rpm, drs, throttle

## Volumen
| Endpoint | Filas | Pilotos | Rango temporal |
|---|---:|---:|---|
| laps | 1212 22| 2026-05-24T20:09:47.754000+00:00 - 2026-05-24T21:37:55.888000+00:00|
| intervals | 22532| 21| 2026-05-24T19:07:54.848000+00:00 - 2026-05-24T21:39:12.383000+00:00 |
| car_data_colapinto | 34527| 1| 2026-05-24T19:08:02.715000+00:00 - 2026-05-24T21:42:40.829000+00:00|

## Calidad
- `lap_duration` nulo: 6
- `gap_to_leader` nulo: 75
- `is_pit_out_lap` true: 34
- 'interval' nulo: 111 
- Piloto presente en laps y ausente en intervals: 41
- Hipótesis: El piloto 41 corrió solo una vuelta, puede que haya tenido fallas mecanicas o un choque.
