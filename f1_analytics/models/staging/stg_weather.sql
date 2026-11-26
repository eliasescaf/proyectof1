SELECT
    session_key,
    meeting_key,
    wind_direction,
    rainfall,
    pressure,
    humidity,
    air_temperature,
    track_temperature,
    wind_speed,
    date
FROM {{ source('silver', 'weather')}}