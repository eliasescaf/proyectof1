SELECT
    s.session_key,
    s.meeting_key,
    s.driver_number, 
    s.stint_number,
    s.lap_start,
    s.lap_end,
    s.compound,
    s.tyre_age_at_start,
    (s.lap_end - s.lap_start + 1) as laps_in_stint
FROM {{ ref('stg_stints')}} as s
