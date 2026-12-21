import csv
from decimal import Decimal
from pathlib import Path
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq

PAYER_FIXES = {"BLUE SHEILD OF CA": "BLUE SHIELD OF CALIFORNIA"}
CODE_TYPES = {"CDM": "cdm_code", "RC": "revenue_code", "NDC": "ndc_code",
              "HCPCS": "hcpcs_code", "MS-DRG": "ms_drg_code"}
PRICES = {"standard_charge|gross": "gross_charge",
          "standard_charge|discounted_cash": "cash_price",
          "standard_charge|negotiated_dollar": "negotiated_rate"}

def read_hospital(path):
    with open(path, encoding="utf-8-sig", errors="replace", newline="") as f:
        reader = csv.reader(f)
        info = dict(zip(next(reader), next(reader)))
    assert "hospital_name" in info, f"{path} is not a hospital price file"

    raw = pd.read_csv(path, skiprows=2, dtype=str, low_memory=False,
                      encoding="utf-8-sig", encoding_errors="replace")
    raw = raw.apply(lambda col: col.str.strip())
    before = len(raw)
    raw = raw.drop_duplicates()

    out = pd.DataFrame(index=raw.index)
    out["hospital_name"] = info["hospital_name"].strip()
    out["last_updated_on"] = pd.to_datetime(info["last_updated_on"].strip()).date()
    out["description"] = raw["description"]
    out["setting"] = raw["setting"].str.lower()

    # Put each code in a column named after its type
    for name in CODE_TYPES.values():
        out[name] = None
    for n in range(1, 10):
        if f"code|{n}" not in raw:
            break
        kinds = raw[f"code|{n}|type"]
        unknown = set(kinds.dropna()) - set(CODE_TYPES)
        assert not unknown, f"New code types: {unknown}"
        for kind, name in CODE_TYPES.items():
            out[name] = out[name].where(kinds != kind, raw[f"code|{n}"])
    out["revenue_code"] = out["revenue_code"].str.zfill(4)

    out["payer_name"] = raw["payer_name"]
    out["payer_name_clean"] = raw["payer_name"].replace(PAYER_FIXES)
    out["plan_name"] = raw["plan_name"]
    out["methodology"] = raw["standard_charge|methodology"].str.lower()
    for old, new in PRICES.items():
        out[new] = raw[old].map(Decimal, na_action="ignore")
    out["source_file"] = path.name

    assert out["negotiated_rate"].dropna().gt(0).all(), "Bad rate"
    print(f"{out['hospital_name'].iloc[0]}: {before:,} -> {len(out):,} rows")
    return out

files = sorted(Path("raw").glob("*/*/*.csv"))
assert files, "No files found in raw/"
df = pd.concat([read_hospital(f) for f in files], ignore_index=True)

schema = pa.schema([(c, pa.decimal128(18, 4) if c in PRICES.values()
                     else pa.date32() if c == "last_updated_on"
                     else pa.string()) for c in df.columns])
pq.write_table(pa.Table.from_pandas(df, schema=schema, preserve_index=False),
               "rates.parquet")
print(f"Saved rates.parquet: {len(df):,} rows, "
      f"{df['hospital_name'].nunique()} hospitals")
