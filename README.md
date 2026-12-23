# Fremont Hospital Price Pipeline

Combines the price files that two Fremont, CA hospitals must publish
into one BigQuery table.

**Flow:** hospital CSVs -> raw/ -> pipeline.py -> Parquet -> BigQuery

## Results
- 524,876 raw rows from 2 hospitals became 523,942 clean rows
- At Washington Hospital, listed brain MRI rates (HCPCS 70551) run from
  $439.07 to $4,216.83. The cash price is $2,740.94.

## Problems I handled
- **Repeated rows:** 934 of Fremont Hospital's 1,041 rows were exact copies
- **Clashing codes:** 124 is a room type in one file and a diagnosis group
  in the other, so each code type has its own column
- **Misspelled payer:** corrected in a new column, original kept
- **Safe reruns:** each load replaces the table, so rows never double
- **Validation:** stops on wrong files, unknown code types or bad rates

## Known limits
- The hospitals offer different services, so their prices are not
  directly comparable yet
- Some payers have several rates with no explanation in the source file
- Some listed rates equal the full price and may not be true negotiated rates
- Washington's site blocks scripted downloads, so that file is added by hand

## Run it
1. Put each file in raw/<hospital>/<date>/
2. pip install pandas pyarrow
3. Set your own project ID in load.sh
4. bash load.sh

## dbt models
- **stg_rates** (view): flags rates above cash and rates equal to full price
- **payer_prices** (table): one row per hospital, service, setting and payer
- **7 tests:** missing values, allowed settings, payer spelling and
  both hospitals present

Set your own project ID in dbt/profiles.yml, then run from the dbt folder:
`dbt build --project-dir . --profiles-dir .`

## Scheduling (Airflow)
`airflow/hospital_prices.py` runs weekly:
check raw files -> pipeline.py -> BigQuery load -> dbt build.
Each task retries twice, and a failure stops the steps after it.
Replace `__PATH__` with your shell's PATH before copying it to your DAGs folder.
