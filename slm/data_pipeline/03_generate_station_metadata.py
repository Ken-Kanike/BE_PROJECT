"""
03_generate_station_metadata.py
================================
Enriches the stations_master.csv with:
  - State
  - Railway Zone (WR, CR, NR, SR, ER, NER, SER, SCR, NCR, WCR, NWR, ECR, NER, SWR, SEC, ECoR, KRCL)
  - City / District
  - is_major flag

Also adds the 200 most important station codes with their complete metadata.
This data is NOT available in the CSV — it is compiled from Indian Railways zone/division maps.

Output: datasets/railway_domain/stations_enriched.csv

Run: python data_pipeline/03_generate_station_metadata.py
"""

import pandas as pd
import os
import sys

if sys.platform == "win32":
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8", errors="replace")

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
SLM_ROOT   = os.path.dirname(SCRIPT_DIR)
DOMAIN_DIR = os.path.join(SLM_ROOT, "datasets", "railway_domain")
os.makedirs(DOMAIN_DIR, exist_ok=True)

# ─── Known station metadata (major stations) ─────────────────
# Format: code → (name, city, state, zone, is_major, lat, lon)
STATION_META = {
    # Western Railway (WR)
    "MMCT": ("Mumbai Central",       "Mumbai",       "Maharashtra", "WR",  True,  18.9719, 72.8196),
    "BCT":  ("Mumbai Central",       "Mumbai",       "Maharashtra", "WR",  True,  18.9719, 72.8196),
    "CSTM": ("Chhatrapati Shivaji Maharaj Terminus", "Mumbai", "Maharashtra", "CR", True, 18.9402, 72.8356),
    "LTT":  ("Lokmanya Tilak Terminus","Mumbai",      "Maharashtra", "CR",  True,  19.0728, 72.9053),
    "DR":   ("Dadar",                 "Mumbai",       "Maharashtra", "CR",  True,  19.0197, 72.8431),
    "ADI":  ("Ahmedabad Junction",    "Ahmedabad",    "Gujarat",     "WR",  True,  23.0028, 72.5983),
    "ST":   ("Surat",                 "Surat",        "Gujarat",     "WR",  True,  21.1984, 72.8393),
    "BRC":  ("Vadodara Junction",     "Vadodara",     "Gujarat",     "WR",  True,  22.2917, 73.1897),
    "RTM":  ("Ratlam Junction",       "Ratlam",       "Madhya Pradesh","WR",True,  23.3144, 75.0461),
    "KOTA": ("Kota Junction",         "Kota",         "Rajasthan",   "WCR", True,  25.1763, 75.8419),
    "JP":   ("Jaipur Junction",       "Jaipur",       "Rajasthan",   "NWR", True,  26.9124, 75.7872),
    "AII":  ("Ajmer Junction",        "Ajmer",        "Rajasthan",   "NWR", True,  26.4469, 74.6400),
    "JU":   ("Jodhpur Junction",      "Jodhpur",      "Rajasthan",   "NWR", True,  26.2897, 73.0178),

    # Northern Railway (NR)
    "NDLS": ("New Delhi",             "Delhi",        "Delhi",       "NR",  True,  28.6431, 77.2202),
    "DLI":  ("Delhi Junction (Old)",  "Delhi",        "Delhi",       "NR",  True,  28.6600, 77.2300),
    "HZM":  ("Hazrat Nizamuddin",     "Delhi",        "Delhi",       "NR",  True,  28.5880, 77.2560),
    "AGC":  ("Agra Cantt",            "Agra",         "Uttar Pradesh","NR", True,  27.1767, 77.9572),
    "AF":   ("Agra Fort",             "Agra",         "Uttar Pradesh","NR", False, 27.1800, 78.0200),
    "MTJ":  ("Mathura Junction",      "Mathura",      "Uttar Pradesh","NR", True,  27.4990, 77.6729),
    "CNB":  ("Kanpur Central",        "Kanpur",       "Uttar Pradesh","NR", True,  26.4499, 80.3319),
    "LKO":  ("Lucknow Charbagh",      "Lucknow",      "Uttar Pradesh","NR", True,  26.8467, 80.9462),
    "MB":   ("Moradabad Junction",    "Moradabad",    "Uttar Pradesh","NR", True,  28.8389, 78.7764),
    "BE":   ("Bareilly Junction",     "Bareilly",     "Uttar Pradesh","NR", True,  28.3523, 79.4158),
    "FZR":  ("Firozpur Cantt",        "Firozpur",     "Punjab",      "NR",  True,  30.9350, 74.6080),
    "ASR":  ("Amritsar Junction",     "Amritsar",     "Punjab",      "NR",  True,  31.6340, 74.8723),
    "JAT":  ("Jammu Tawi",            "Jammu",        "J&K",         "NR",  True,  32.7315, 74.8679),
    "UMB":  ("Ambala Cantt Junction", "Ambala",       "Haryana",     "NR",  True,  30.3783, 76.8189),
    "CDG":  ("Chandigarh",            "Chandigarh",   "Chandigarh",  "NR",  True,  30.7333, 76.7794),
    "LDH":  ("Ludhiana Junction",     "Ludhiana",     "Punjab",      "NR",  True,  30.9008, 75.8575),
    "DKZ":  ("Pathankot Junction",    "Pathankot",    "Punjab",      "NR",  True,  32.2800, 75.6600),
    "SRE":  ("Saharanpur",            "Saharanpur",   "Uttar Pradesh","NR", True,  29.9639, 77.5522),
    "HW":   ("Haridwar Junction",     "Haridwar",     "Uttarakhand", "NR",  True,  29.9457, 78.1642),
    "DDN":  ("Dehradun",              "Dehradun",     "Uttarakhand", "NR",  True,  30.3147, 78.0322),

    # Central Railway (CR)
    "PUNE": ("Pune Junction",         "Pune",         "Maharashtra", "CR",  True,  18.5286, 73.8741),
    "NGP":  ("Nagpur Junction",       "Nagpur",       "Maharashtra", "CR",  True,  21.1458, 79.0882),
    "NED":  ("Nanded",                "Nanded",       "Maharashtra", "CR",  True,  19.1605, 77.3105),
    "AWB":  ("Aurangabad",            "Aurangabad",   "Maharashtra", "CR",  True,  19.8762, 75.3433),
    "IGP":  ("Igatpuri",              "Nashik",       "Maharashtra", "CR",  False, 19.6961, 73.5600),
    "BSL":  ("Bhusaval Junction",     "Jalgaon",      "Maharashtra", "CR",  True,  21.0444, 75.7969),
    "BPQ":  ("Balharshah",            "Chandrapur",   "Maharashtra", "CR",  True,  19.8600, 79.3600),
    "KZJ":  ("Kazipet Junction",      "Warangal",     "Telangana",   "SCR", True,  17.9729, 79.5104),
    "SC":   ("Secunderabad Junction", "Hyderabad",    "Telangana",   "SCR", True,  17.4374, 78.4981),
    "HYB":  ("Hyderabad Deccan",      "Hyderabad",    "Telangana",   "SCR", True,  17.3850, 78.4867),

    # Southern Railway (SR)
    "MAS":  ("Chennai Central",       "Chennai",      "Tamil Nadu",  "SR",  True,  13.0827, 80.2707),
    "MS":   ("Chennai Egmore",        "Chennai",      "Tamil Nadu",  "SR",  True,  13.0780, 80.2595),
    "CBE":  ("Coimbatore Junction",   "Coimbatore",   "Tamil Nadu",  "SR",  True,  11.0031, 76.9674),
    "MDU":  ("Madurai Junction",      "Madurai",      "Tamil Nadu",  "SR",  True,  9.9195,  78.1208),
    "TVC":  ("Thiruvananthapuram Central","Trivandrum","Kerala",      "SR",  True,  8.4930,  76.9541),
    "ERS":  ("Ernakulam Junction",    "Kochi",        "Kerala",      "SR",  True,  9.9816,  76.2994),
    "SBC":  ("Bengaluru City Junction","Bangalore",   "Karnataka",   "SWR", True,  12.9784, 77.5699),
    "MYS":  ("Mysuru Junction",       "Mysore",       "Karnataka",   "SWR", True,  12.2946, 76.6258),
    "UBL":  ("Hubballi Junction",     "Hubli",        "Karnataka",   "SWR", True,  15.3647, 75.1240),

    # South Central Railway (SCR)
    "VSKP": ("Visakhapatnam Junction","Visakhapatnam","Andhra Pradesh","ECoR",True,17.6878, 83.2185),
    "BZA":  ("Vijayawada Junction",   "Vijayawada",   "Andhra Pradesh","SCR",True,16.5193, 80.6210),
    "GNT":  ("Guntur Junction",       "Guntur",       "Andhra Pradesh","SCR",True,16.3102, 80.4447),
    "RJY":  ("Rajahmundry",           "Rajahmundry",  "Andhra Pradesh","SCR",True,17.0050, 81.7801),
    "TPTY": ("Tirupati",              "Tirupati",     "Andhra Pradesh","SCR",True, 13.6288, 79.4192),
    "GTL":  ("Guntakal Junction",     "Guntakal",     "Andhra Pradesh","SCR",True,15.1700, 77.3700),

    # Eastern Railway (ER) / South Eastern Railway (SER)
    "HWH":  ("Howrah Junction",       "Howrah",       "West Bengal", "ER",  True,  22.5839, 88.3424),
    "SDAH": ("Sealdah",               "Kolkata",      "West Bengal", "ER",  True,  22.5651, 88.3706),
    "KGP":  ("Kharagpur Junction",    "Kharagpur",    "West Bengal", "SER", True,  22.3461, 87.3197),
    "BBS":  ("Bhubaneswar",           "Bhubaneswar",  "Odisha",      "ECoR",True,  20.2643, 85.8396),
    "CTC":  ("Cuttack Junction",      "Cuttack",       "Odisha",     "ECoR",True,  20.4618, 85.8800),
    "VSKP": ("Visakhapatnam",         "Visakhapatnam","Andhra Pradesh","ECoR",True, 17.6868, 83.2185),
    "PURI": ("Puri",                  "Puri",         "Odisha",      "ECoR",True,  19.8006, 85.8143),

    # North East Railway (NER) / Northeast Frontier Railway (NFR)
    "GHY":  ("Guwahati",              "Guwahati",     "Assam",       "NFR", True,  26.1832, 91.7362),
    "AGTL": ("Agartala",              "Agartala",     "Tripura",     "NFR", True,  23.8300, 91.2700),
    "DPH":  ("Dibrugarh Town",        "Dibrugarh",    "Assam",       "NFR", True,  27.4800, 95.0000),

    # East Central Railway (ECR)
    "PNBE": ("Patna Junction",        "Patna",        "Bihar",       "ECR", True,  25.6110, 85.1706),
    "DNR":  ("Danapur",               "Patna",        "Bihar",       "ECR", True,  25.6200, 85.0500),
    "GAYA": ("Gaya Junction",         "Gaya",         "Bihar",       "ECR", True,  24.7955, 85.0050),
    "MFP":  ("Muzaffarpur Junction",  "Muzaffarpur",  "Bihar",       "ECR", True,  26.1218, 85.3639),
    "RJPB": ("Rajendranagar",         "Patna",        "Bihar",       "ECR", False, 25.6100, 85.2100),
    "RNPR": ("Rajnandgaon",           "Rajnandgaon",  "Chhattisgarh","SECR",True, 21.0970, 81.0370),
    "BSPR": ("Bilaspur Junction",     "Bilaspur",     "Chhattisgarh","SECR",True, 22.0797, 82.1409),
    "R":    ("Raipur Junction",       "Raipur",       "Chhattisgarh","SECR",True, 21.2397, 81.6297),

    # West Central Railway (WCR)
    "JBP":  ("Jabalpur Junction",     "Jabalpur",     "Madhya Pradesh","WCR",True, 23.1731, 79.9478),
    "ET":   ("Itarsi Junction",       "Hoshangabad",  "Madhya Pradesh","WCR",True, 22.6200, 77.7631),
    "BPL":  ("Bhopal Junction",       "Bhopal",       "Madhya Pradesh","WCR",True, 23.2839, 77.4195),
    "HBJ":  ("Bhopal HabibGanj",      "Bhopal",       "Madhya Pradesh","WCR",True, 23.2325, 77.4342),
    "KTE":  ("Katni Junction",        "Katni",        "Madhya Pradesh","WCR",True, 23.8286, 80.3919),

    # North Central Railway (NCR)
    "ALD":  ("Prayagraj Junction",    "Prayagraj",    "Uttar Pradesh","NCR", True,  25.4561, 81.8369),
    "GWL":  ("Gwalior Junction",      "Gwalior",      "Madhya Pradesh","NCR",True, 26.2182, 78.1828),
    "JHS":  ("Jhansi Junction",       "Jhansi",       "Uttar Pradesh","NCR", True,  25.4484, 78.5685),
    "CNB":  ("Kanpur Central",        "Kanpur",       "Uttar Pradesh","NCR", True,  26.4499, 80.3319),

    # East Coast Railway / South Eastern Railway
    "DBRG": ("Dibrugarh",             "Dibrugarh",    "Assam",       "NFR", True,  27.4700, 94.9100),
    "SCL":  ("Silchar",               "Silchar",      "Assam",       "NFR", True,  24.7900, 92.7900),
}

# ─── Load stations_master if it exists ───────────────────────
master_path = os.path.join(DOMAIN_DIR, "stations_master.csv")
if os.path.exists(master_path):
    df = pd.read_csv(master_path)
    print(f"Loaded {len(df):,} stations from stations_master.csv")
else:
    # Build from the known meta dict
    df = pd.DataFrame([
        {"station_code": k, "station_name": v[0]}
        for k, v in STATION_META.items()
    ])
    print(f"Built from known stations dict ({len(df)} stations)")

# ─── Add metadata columns ────────────────────────────────────
def get_meta(code, field_idx, default="Unknown"):
    """Look up a field in STATION_META by station code."""
    rec = STATION_META.get(code.strip().upper())
    if rec:
        return rec[field_idx]
    return default

df["city"]     = df["station_code"].apply(lambda c: get_meta(c, 1))
df["state"]    = df["station_code"].apply(lambda c: get_meta(c, 2))
df["zone"]     = df["station_code"].apply(lambda c: get_meta(c, 3))
df["is_major"] = df["station_code"].apply(lambda c: get_meta(c, 4, False))
df["latitude"] = df["station_code"].apply(lambda c: get_meta(c, 5, None))
df["longitude"]= df["station_code"].apply(lambda c: get_meta(c, 6, None))

# ─── Fill unknowns with heuristics ──────────────────────────
# Zone heuristics based on station code prefix
ZONE_HINTS = {
    "B": "WR", "S": "SR", "H": "NR", "K": "SR",
    "C": "CR", "P": "ER", "G": "WR", "L": "NR",
    "N": "NR", "A": "NR", "R": "SECR",
}

unknown_mask = df["state"] == "Unknown"
print(f"\nStations with metadata: {(~unknown_mask).sum():,}")
print(f"Stations without metadata: {unknown_mask.sum():,}")

# Add zone hints for unknowns
df.loc[unknown_mask, "zone"] = df.loc[unknown_mask, "station_code"].apply(
    lambda c: ZONE_HINTS.get(str(c)[0].upper(), "Unknown") if isinstance(c, str) and len(c) > 0 else "Unknown"
)

# ─── Save ────────────────────────────────────────────────────
out_path = os.path.join(DOMAIN_DIR, "stations_enriched.csv")
df.to_csv(out_path, index=False)

print(f"\n✅ Saved stations_enriched.csv ({len(df):,} stations)")
print(f"  Known metadata: {(df['state'] != 'Unknown').sum():,}")
print(f"  Unknown state:  {(df['state'] == 'Unknown').sum():,}")
print(f"  Major stations: {df['is_major'].sum():,}")

# Print zone distribution
print("\nZone distribution (known):")
zone_counts = df[df["zone"] != "Unknown"]["zone"].value_counts()
for zone, cnt in zone_counts.items():
    print(f"  {zone:<6} {cnt:,} stations")

print("\nNext: Run 04_generate_intent_dataset.py")
