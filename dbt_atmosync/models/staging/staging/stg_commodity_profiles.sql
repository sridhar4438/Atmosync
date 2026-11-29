select
    commodity,
    ideal_temp_min_c,
    ideal_temp_max_c,
    ideal_humidity_min_pct,
    ideal_humidity_max_pct,
    base_shelf_life_days,
    quality_threshold_pct
from {{ ref('commodity_profiles') }}