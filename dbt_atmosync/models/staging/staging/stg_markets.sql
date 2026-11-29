select market_name, latitude, longitude
from {{ ref('markets') }}