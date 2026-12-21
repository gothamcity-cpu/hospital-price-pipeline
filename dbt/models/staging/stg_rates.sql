select
    *,
    negotiated_rate > cash_price as is_above_cash,
    negotiated_rate = gross_charge as is_full_price
from {{ source('hospital', 'rates') }}
