SELECT
    session_key,
    driver_number,
    full_name,
    name_acronym,
    team_name,
    team_colour
FROM {{ ref('stg_drivers')}}

