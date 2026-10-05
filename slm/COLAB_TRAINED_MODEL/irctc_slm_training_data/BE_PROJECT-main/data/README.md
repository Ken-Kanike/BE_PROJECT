# 📁 data/ — Raw Railway Data

This folder contains the raw datasets used by the project.

## Files

| File | Description |
|---|---|
| `isl_wise_train_detail_03082015_v1.csv` | **Main railway CSV** — 69,000+ route rows with train numbers, station codes, arrival/departure times, distances. Source: Indian Railways (2015 static snapshot). |

## Important Notes

1. **This is 2015 static data.** All live data (fares, seat availability, live status, PNR) must come from the **RailRadar API** at runtime.
2. **The SLM team member** will copy/read this CSV from `../data/isl_wise_train_detail_03082015_v1.csv` in their pipeline scripts.
3. **The backend team member** will seed PostgreSQL from the cleaned version of this CSV.

## How This Data Is Used

```
data/
  isl_wise_train_detail_03082015_v1.csv
        │
        ├─→ slm/data_pipeline/02_clean_railway_csv.py
        │       └─ Produces: slm/datasets/railway_domain/railway_clean.csv
        │
        └─→ backend/app/db/seed.py
                └─ Seeds: PostgreSQL trains + stations + train_stops tables
```

## Column Reference

| Original Column | Cleaned Name | Description |
|---|---|---|
| Train No. | train_number | 5-digit train number (had single-quote wrapping) |
| train Name | train_name | Name of the train |
| SEQ | stop_seq | Stop sequence number |
| station Code | station_code | 2-6 char station code |
| Station Name | station_name | Full station name |
| Arrival time | arrival | HH:MM format |
| Departure time | departure | HH:MM format |
| Distance | distance_km | Distance from source in KM |
| Source Station Code | source_code | Train's origin station code |
| source Station Name | source_name | Train's origin station name |
| Destination station Code | dest_code | Train's final destination code |
| Destination Station Name | dest_name | Train's final destination name |
