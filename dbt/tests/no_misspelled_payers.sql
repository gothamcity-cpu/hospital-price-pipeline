-- Passes when it returns no rows
select * from {{ ref('stg_rates') }}
where payer_name_clean like '%SHEILD%'
