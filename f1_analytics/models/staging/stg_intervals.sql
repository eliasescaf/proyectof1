SELECT
    meeting_key,
    session_key,
    driver_number,
    date,
    gap_to_leader,
    interval
FROM {{ source('silver', 'intervals')}}