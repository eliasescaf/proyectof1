SELECT 
    session_key,
    driver_number,
    date,
    CASE
        WHEN gap_to_leader is NULL then NULL
        WHEN gap_to_leader = 'LEADER' then 0.0
        WHEN gap_to_leader LIKE '%LAP%' then NULL
        ELSE CAST(REPLACE(gap_to_leader, '+', '')AS DOUBLE)
    END as gap_to_leader_seconds,
    CASE
        WHEN gap_to_leader LIKE '%LAP%' THEN
            CAST(REGEXP_EXTRACT(gap_to_leader, '(\d+)', 1)AS INTEGER)
        ELSE 0
    END as gap_to_leader_laps,
    gap_to_leader LIKE '%LAP%' as is_lapped
FROM {{ ref('stg_intervals')}}
