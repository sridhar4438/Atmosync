with positions as (
    select *
    from {{ ref('spoilage_by_reading') }}
    qualify row_number() over (
        partition by container_id order by reading_time
    ) = {{ var('as_of_reading', 6) }}
),

candidates as (
    select
        p.container_id,
        p.commodity,
        p.reading_time,
        p.quality_pct,
        p.loss_pct_per_hour,
        p.quality_threshold_pct,
        c.destination,
        m.market_name,
        haversine(p.latitude, p.longitude, m.latitude, m.longitude) as distance_km,
        pr.price_per_kg_inr
    from positions p
    join {{ ref('stg_containers') }} c on c.container_id = p.container_id
    cross join {{ ref('stg_markets') }} m
    join {{ ref('stg_commodity_prices') }} pr
        on pr.commodity = p.commodity and pr.market_name = m.market_name
),

scored as (
    select
        *,
        distance_km / {{ var('avg_speed_kmph', 50) }} as transit_hours,
        quality_pct - loss_pct_per_hour * (distance_km / {{ var('avg_speed_kmph', 50) }})
            as quality_at_arrival_pct
    from candidates
),

valued as (
    select
        *,
        case when quality_at_arrival_pct >= quality_threshold_pct
             then price_per_kg_inr * quality_at_arrival_pct / 100
             else 0 end as expected_value_per_kg
    from scored
),

best as (
    select *
    from valued
    qualify row_number() over (
        partition by container_id
        order by expected_value_per_kg desc, distance_km asc
    ) = 1
)

,

final as (
    select
        d.container_id,
        d.commodity,
        d.reading_time                       as as_of_time,
        d.quality_pct                        as current_quality_pct,
        case when d.loss_pct_per_hour > 0
             then greatest(d.quality_pct - d.quality_threshold_pct, 0) / d.loss_pct_per_hour
        end                                  as hours_to_spoilage,
        d.market_name                        as original_destination,
        d.transit_hours                      as hours_to_destination,
        d.quality_at_arrival_pct             as quality_at_destination_pct,
        d.expected_value_per_kg              as value_at_destination,
        b.market_name                        as best_market,
        b.transit_hours                      as best_hours,
        b.expected_value_per_kg              as best_value,
        (d.quality_at_arrival_pct < d.quality_threshold_pct) as is_at_risk
    from valued d
    join best b on b.container_id = d.container_id
    where d.market_name = d.destination
)

select
    container_id,
    commodity,
    as_of_time,
    current_quality_pct,
    hours_to_spoilage,
    original_destination,
    hours_to_destination,
    quality_at_destination_pct,
    value_at_destination,
    case when is_at_risk and best_value > 0 then best_market
         when is_at_risk then 'NO VIABLE MARKET'
         else original_destination end as recommended_market,
    case when is_at_risk and best_value > 0 then best_hours
         else hours_to_destination end as hours_to_recommended,
    case when is_at_risk and best_value > 0 then best_value
         else value_at_destination end as value_at_recommended,
    case when is_at_risk and best_value > 0 then best_value - value_at_destination
         else 0 end as arbitrage_margin_per_kg,
    is_at_risk
from final