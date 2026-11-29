select commodity, market_name, price_per_kg_inr
from {{ ref('commodity_prices') }}