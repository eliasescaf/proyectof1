SELECT 
    meeting_key,
    session_key,
    driver_number,
    n_gear,
    speed,
    brake,
    throttle,
    rpm,
    date,
    drs
FROM {{ source('silver', 'car_data')}}
