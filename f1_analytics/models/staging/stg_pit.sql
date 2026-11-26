SELECT
    meeting_key,
    session_key,
    driver_number,
    lap_number,
    date,
    stop_duration,
    lane_duration,
    pit_duration
FROM {{ source('silver', 'pit')}}