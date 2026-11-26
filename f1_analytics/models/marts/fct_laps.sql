SELECT
    la.session_key,
    la.meeting_key,
    la.driver_number,
    la.date_start,
    la.lap_duration,
    la.lap_number,
    la.duration_sector_1,
    la.duration_sector_2,
    la.duration_sector_3,
    st.stint_number,
    st.compound,
    st.tyre_age_at_start
FROM {{ ref('stg_laps')}} as la
INNER JOIN {{ ref('stg_stints')}} as st
ON la.session_key = st.session_key
AND la.driver_number = st.driver_number
AND la.lap_number BETWEEN st.lap_start AND st.lap_end