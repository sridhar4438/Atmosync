{{ config(cluster_by=['container_id', 'reading_time']) }}
with readings as (
    select * from {{ ref('readings_enriched') }}
),

profiles as (
    select * from {{ ref('stg_commodity_profiles') }}
),

timed as (
    select
        r.*,
        p.base_shelf_life_days,
        p.quality_threshold_pct,
        coalesce(
            datediff('minute',
                lag(r.reading_time) over (partition by r.container_id order by r.reading_time),
                r.reading_time) / 60.0,
            0
        ) as hours_since_prev
    from readings r
    join profiles p on r.commodity = p.commodity
),

rated as (
    select
        *,
        1
        + {{ var('spoilage_sensitivity', 1) }} * greatest(temperature_c - ideal_temp_max_c, 0)
        + {{ var('spoilage_sensitivity', 1) }} * 0.5 * greatest(ideal_temp_min_c - temperature_c, 0)
            as spoilage_multiplier,
        (100 - quality_threshold_pct) / (base_shelf_life_days * 24.0) as base_loss_pct_per_hour
    from timed
)

select
    *,
    base_loss_pct_per_hour * spoilage_multiplier as loss_pct_per_hour,
    100 - sum(base_loss_pct_per_hour * spoilage_multiplier * hours_since_prev)
        over (partition by container_id order by reading_time
              rows between unbounded preceding and current row) as quality_pct
from rated