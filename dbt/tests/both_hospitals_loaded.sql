-- Passes when it returns no rows
select count(distinct hospital_name) as hospitals
from {{ ref('stg_rates') }}
having count(distinct hospital_name) < 2
