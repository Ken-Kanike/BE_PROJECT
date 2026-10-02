"""
01_clean_csv.py
===============
Cleans the 69K railway CSV file.

Problems fixed:
  - Train numbers wrapped in single quotes: '00851' → 00851
  - Station codes with trailing spaces: 'BBS ' → 'BBS'
  - Time values with quotes and seconds: '06:30:00' → '06:30'
  - Duplicate rows
  - Encoding issues (BOM, latin-1 chars)

Outputs:
  datasets/railway_domain/railway_clean.csv     — full cleaned data
  datasets/railway_domain/trains_master.csv     — unique trains (1 row per train)
  datasets/railway_domain/stations_master.csv   — unique stations
  datasets/railway_domain/route_pairs.csv       — all (src, dst) pairs that have trains

Run: python data_pipeline/01_clean_csv.py
"""

import pandas as pd
import numpy as np
import os
import sys

if sys.platform == "win32":
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8", errors="replace")

# ─── Paths ───────────────────────────────────────────────────
# Works from both slm/ root OR the data_pipeline/ folder
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
SLM_ROOT   = os.path.dirname(SCRIPT_DIR)

# Railway CSV is at project root: BE_PROJECT/data/
POSSIBLE_CSV_PATHS = [
    os.path.join(SLM_ROOT, "..", "data", "isl_wise_train_detail_03082015_v1.csv"),
    os.path.join(SLM_ROOT, "data", "isl_wise_train_detail_03082015_v1.csv"),
    "/content/drive/MyDrive/BE_PROJECT/data/isl_wise_train_detail_03082015_v1.csv",  # Colab
    "isl_wise_train_detail_03082015_v1.csv",  # Current dir fallback
]

INPUT_CSV = None
for p in POSSIBLE_CSV_PATHS:
    if os.path.exists(p):
        INPUT_CSV = os.path.abspath(p)
        break

if INPUT_CSV is None:
    print("❌ CSV file not found!")
    print("Expected: BE_PROJECT/data/isl_wise_train_detail_03082015_v1.csv")
    print("On Colab: Upload the CSV to /content/drive/MyDrive/BE_PROJECT/data/")
    sys.exit(1)

OUT_DIR = os.path.join(SLM_ROOT, "datasets", "railway_domain")
os.makedirs(OUT_DIR, exist_ok=True)

print(f"📂 Input CSV: {INPUT_CSV}")
print(f"📂 Output dir: {OUT_DIR}")

# ─── Load ─────────────────────────────────────────────────────
print("\n[1/6] Loading CSV...")
try:
    df = pd.read_csv(INPUT_CSV, encoding="utf-8", encoding_errors="replace", low_memory=False)
except Exception:
    df = pd.read_csv(INPUT_CSV, encoding="latin-1", low_memory=False)

print(f"  Rows: {len(df):,}   Columns: {len(df.columns)}")
print(f"  Columns: {list(df.columns)}")

# Normalise column names regardless of casing/spacing
df.columns = [c.strip().lower().replace(" ", "_") for c in df.columns]
print(f"  Normalised columns: {list(df.columns)}")

# ─── Identify actual column names (they vary between CSV versions) ──
# The CSV has 12 columns — map whatever they are to standard names
EXPECTED_COLS = [
    "train_no.",      # or "train_number"
    "train_name",
    "seq",            # stop sequence
    "station_code",
    "station_name",
    "arrival_time",   # or "arrival_time"
    "departure_time",
    "distance",
    "source_station_code",
    "source_station_name",
    "destination_station_code",
    "destination_station_name",
]

# Flexible rename map — covers known variations
RENAME_MAP = {}
cols = list(df.columns)
for col in cols:
    c = col.strip().lower()
    if "train" in c and "no" in c:       RENAME_MAP[col] = "train_number"
    elif c == "train_name" or ("train" in c and "name" in c): RENAME_MAP[col] = "train_name"
    elif c in ("seq", "sno", "stop_no", "sequence"): RENAME_MAP[col] = "stop_seq"
    elif "station" in c and "code" in c and "source" not in c and "dest" not in c and "origin" not in c:
        RENAME_MAP[col] = "station_code"
    elif "station" in c and "name" in c and "source" not in c and "dest" not in c:
        RENAME_MAP[col] = "station_name"
    elif "arrival" in c:   RENAME_MAP[col] = "arrival"
    elif "departure" in c: RENAME_MAP[col] = "departure"
    elif "distance" in c:  RENAME_MAP[col] = "distance_km"
    elif "source" in c and "code" in c:  RENAME_MAP[col] = "source_code"
    elif "source" in c and "name" in c:  RENAME_MAP[col] = "source_name"
    elif "dest" in c and "code" in c:    RENAME_MAP[col] = "dest_code"
    elif "dest" in c and "name" in c:    RENAME_MAP[col] = "dest_name"

df = df.rename(columns=RENAME_MAP)
print(f"  After rename: {list(df.columns)}")

# ─── Fix Train Numbers ────────────────────────────────────────
print("\n[2/6] Fixing train numbers...")
df["train_number"] = (
    df["train_number"].astype(str)
    .str.replace("'", "", regex=False)
    .str.replace('"', "", regex=False)
    .str.strip()
    .str.zfill(5)
)
sample = df["train_number"].head(5).tolist()
print(f"  Sample train numbers: {sample}")

# ─── Fix Station Codes ────────────────────────────────────────
print("\n[3/6] Fixing station codes and names...")
for col in ["station_code", "source_code", "dest_code"]:
    if col in df.columns:
        df[col] = df[col].astype(str).str.strip().str.upper()

for col in ["station_name", "source_name", "dest_name", "train_name"]:
    if col in df.columns:
        df[col] = df[col].astype(str).str.strip().str.title()

# ─── Fix Times ────────────────────────────────────────────────
print("\n[4/6] Fixing times...")
def fix_time(val):
    """Converts '06:30:00' or '6:30' or ' 6:30' to 'HH:MM'."""
    s = str(val).replace("'", "").strip()
    if s in ("nan", "None", "Source", "Dest", "--"):
        return "00:00"
    parts = s.split(":")
    if len(parts) >= 2:
        try:
            hh = int(parts[0]) % 24
            mm = int(parts[1][:2])
            return f"{hh:02d}:{mm:02d}"
        except:
            pass
    return "00:00"

df["arrival"]   = df["arrival"].apply(fix_time) if "arrival" in df.columns else "00:00"
df["departure"] = df["departure"].apply(fix_time) if "departure" in df.columns else "00:00"

# ─── Fix Distance ─────────────────────────────────────────────
def fix_distance(val):
    try:
        return float(str(val).replace("'", "").strip())
    except:
        return 0.0

df["distance_km"] = df["distance_km"].apply(fix_distance) if "distance_km" in df.columns else 0.0

# ─── Fix Stop Sequence ───────────────────────────────────────
def fix_seq(val):
    try:
        return int(float(str(val).replace("'", "").strip()))
    except:
        return 0

df["stop_seq"] = df["stop_seq"].apply(fix_seq) if "stop_seq" in df.columns else 0

# ─── Drop bad rows ────────────────────────────────────────────
print("\n[5/6] Dropping invalid rows...")
before = len(df)

# Drop rows where train_number is 'nan' or too short
df = df[df["train_number"].str.match(r"^\d{4,6}$", na=False)]

# Drop exact duplicates
df = df.drop_duplicates()

# Sort by train, stop
df = df.sort_values(["train_number", "stop_seq"]).reset_index(drop=True)

print(f"  Before: {before:,} → After: {len(df):,} rows dropped: {before-len(df):,}")

# ─── Save cleaned CSV ────────────────────────────────────────
print("\n[6/6] Saving outputs...")
csv_out = os.path.join(OUT_DIR, "railway_clean.csv")
df.to_csv(csv_out, index=False)
print(f"  ✅ railway_clean.csv  ({len(df):,} rows)")

# ─── Trains master ────────────────────────────────────────────
trains = df.groupby("train_number").agg(
    train_name  = ("train_name",  "first"),
    source_code = ("source_code", "first"),
    source_name = ("source_name", "first"),
    dest_code   = ("dest_code",   "first"),
    dest_name   = ("dest_name",   "first"),
    num_stops   = ("station_code","count"),
    total_km    = ("distance_km", "max"),
).reset_index()
trains.to_csv(os.path.join(OUT_DIR, "trains_master.csv"), index=False)
print(f"  ✅ trains_master.csv  ({len(trains):,} trains)")

# ─── Stations master ─────────────────────────────────────────
stations = df[["station_code","station_name"]].drop_duplicates().sort_values("station_code")
stations.to_csv(os.path.join(OUT_DIR, "stations_master.csv"), index=False)
print(f"  ✅ stations_master.csv ({len(stations):,} stations)")

# ─── Route pairs ─────────────────────────────────────────────
# For each train: all (src_code, dst_code) pairs reachable
route_pairs = trains[["source_code","source_name","dest_code","dest_name"]].drop_duplicates()
route_pairs.to_csv(os.path.join(OUT_DIR, "route_pairs.csv"), index=False)
print(f"  ✅ route_pairs.csv    ({len(route_pairs):,} origin-destination pairs)")

# ─── EDA Summary ─────────────────────────────────────────────
print("\n" + "="*50)
print("📊 EDA SUMMARY")
print("="*50)
print(f"  Total rows (stops): {len(df):,}")
print(f"  Unique trains:      {df['train_number'].nunique():,}")
print(f"  Unique stations:    {df['station_code'].nunique():,}")
print(f"  Avg stops/train:    {df.groupby('train_number').size().mean():.1f}")
print(f"  Max distance (km):  {df['distance_km'].max():,.0f}")
print(f"\n  Top 10 source stations:")
for _, row in trains["source_code"].value_counts().head(10).reset_index().iterrows():
    print(f"    {row['source_code']:<8} {row['count']:,} trains")

print("\n✅ CSV cleaning complete!")
print(f"Outputs in: {OUT_DIR}")
print("\nNext: Run 02_generate_rag_docs.py")
