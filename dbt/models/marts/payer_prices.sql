-- One row per hospital, service, setting and payer
select
    hospital_name,
    description,
    setting,
    revenue_code,
    hcpcs_code,
    ms_drg_code,
    payer_name_clean as payer_name,
    count(distinct negotiated_rate) as rate_count,
    min(negotiated_rate) as lowest_rate,
    max(negotiated_rate) as highest_rate,
    min(cash_price) as lowest_cash_price
from {{ ref('stg_rates') }}
group by 1, 2, 3, 4, 5, 6, 7
