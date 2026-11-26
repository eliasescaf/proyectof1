SELECT
    session_key,
    meeting_key,
    driver_number,
    lap_number,
    date_start,
    lap_duration,
    duration_sector_1,
    duration_sector_2,
    duration_sector_3,
    is_pit_out_lap
FROM {{ source('silver', 'laps')}}
