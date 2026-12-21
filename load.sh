#!/bin/bash
set -e
python pipeline.py
bq --project_id=hospital-prices-1221094328 --location=US load --replace \
  --source_format=PARQUET hospital-prices-1221094328:hospital.rates rates.parquet
