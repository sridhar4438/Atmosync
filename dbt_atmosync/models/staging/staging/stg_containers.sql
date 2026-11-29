select
    container_id,
    commodity,
    origin,
    destination,
    departure_time
from {{ ref('containers') }}