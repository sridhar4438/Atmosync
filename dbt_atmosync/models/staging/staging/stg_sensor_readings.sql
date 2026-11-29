with source as (
    select * from {{ source('raw', 'sensor_readings_raw') }}
),

parsed as (
    select
        payload:container_id::string                       as container_id,
        try_to_timestamp_ntz(payload:timestamp::string)    as reading_time,
        payload:temperature_c::float                       as temperature_c,
        payload:humidity_pct::float                        as humidity_pct,
        payload:vibration::float                           as vibration,
        payload:latitude::float                            as latitude,
        payload:longitude::float                           as longitude,
        loaded_at
    from source
),

cleaned as (
    select * from parsed
    where container_id is not null
      and reading_time is not null
      and temperature_c between -30 and 60
      and humidity_pct between 0 and 100
),

deduped as (
    select *,
        row_number() over (
            partition by container_id, reading_time
            order by loaded_at desc
        ) as rn
    from cleaned
)

select
    container_id, reading_time, temperature_c, humidity_pct,
    vibration, latitude, longitude
from deduped
where rn = 1