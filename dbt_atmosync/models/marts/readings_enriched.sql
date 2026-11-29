select
    r.container_id,
    r.reading_time,
    r.temperature_c,
    r.humidity_pct,
    r.vibration,
    r.latitude,
    r.longitude,
    c.commodity,
    c.origin,
    c.destination,
    p.ideal_temp_min_c,
    p.ideal_temp_max_c,
    p.ideal_humidity_min_pct,
    p.ideal_humidity_max_pct,
    case
        when r.temperature_c > p.ideal_temp_max_c then 'TOO_HOT'
        when r.temperature_c < p.ideal_temp_min_c then 'TOO_COLD'
        else 'OK'
    end as temp_status
from {{ ref('stg_sensor_readings') }} r
join {{ ref('stg_containers') }} c
    on r.container_id = c.container_id
join {{ ref('stg_commodity_profiles') }} p
    on c.commodity = p.commodity