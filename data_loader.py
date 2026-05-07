import os
import json
import requests
import streamlit as st
import pandas as pd

_DIR = os.path.dirname(os.path.abspath(__file__))
_GEOJSON_DIR = os.path.join(_DIR, "geojson_cache")
_REGIONS_GEOJSON_LOCAL = os.path.join(_GEOJSON_DIR, "regions.json")
_REGIONS_GEOJSON_URL = (
    "https://raw.githubusercontent.com/faeldon/philippines-json-maps"
    "/master/2019/geojson/regions/lowres/regions.0.001.json"
)

# Maps regional_pi_2023.json short codes → region_province values in processed_sae.json
REGION_CODE_TO_SAE_NAME = {
    "NCR":        "National Capital Region (NCR)",
    "CAR":        "Cordillera Administrative Region (CAR)",
    "Region I":   "Region I (Ilocos Region)",
    "Region II":  "Region II (Cagayan Valley)",
    "Region III": "Region III (Central Luzon)",
    "Region IV-A":"Region IV-A (CALABARZON)",
    "Region IV-B":"Region IV-B (MIMAROPA)",
    "Region V":   "Region V (Bicol Region)",
    "Region VI":  "Region VI (Western Visayas)",
    "Region VII": "Region VII (Central Visayas)",
    "Region VIII":"Region VIII (Eastern Visayas)",
    "Region IX":  "Region IX (Zamboanga Peninsula)",
    "Region X":   "Region X (Northern Mindanao)",
    "Region XI":  "Region XI (Davao Region)",
    "Region XII": "Region XII (SOCCSKSARGEN)",
    "Region XIII":"Region XIII (Caraga)",
    "BARMM":      "Bangsamoro Autonomous Region in Muslim Mindanao (BARMM)",
    "NIR":        "Negros Island Region",
}

# Maps short codes → GeoJSON ADM1_EN property values (verified from faeldon 2019 GeoJSON)
REGION_CODE_TO_GEOJSON_NAME = {
    "NCR":        "National Capital Region",
    "CAR":        "Cordillera Administrative Region",
    "Region I":   "Region I",
    "Region II":  "Region II",
    "Region III": "Region III",
    "Region IV-A":"Region IV-A",
    "Region IV-B":"Region IV-B",
    "Region V":   "Region V",
    "Region VI":  "Region VI",
    "Region VII": "Region VII",
    "Region VIII":"Region VIII",
    "Region IX":  "Region IX",
    "Region X":   "Region X",
    "Region XI":  "Region XI",
    "Region XII": "Region XII",
    "Region XIII":"Region XIII",
    "BARMM":      "Autonomous Region in Muslim Mindanao",
    "NIR":        "Negros Island Region",
}

# Full region display names for UI labels
REGION_DISPLAY_NAMES = {
    "NCR":        "NCR (National Capital Region)",
    "CAR":        "CAR (Cordillera Administrative Region)",
    "Region I":   "Region I – Ilocos Region",
    "Region II":  "Region II – Cagayan Valley",
    "Region III": "Region III – Central Luzon",
    "Region IV-A":"Region IV-A – CALABARZON",
    "Region IV-B":"Region IV-B – MIMAROPA",
    "Region V":   "Region V – Bicol Region",
    "Region VI":  "Region VI – Western Visayas",
    "Region VII": "Region VII – Central Visayas",
    "Region VIII":"Region VIII – Eastern Visayas",
    "Region IX":  "Region IX – Zamboanga Peninsula",
    "Region X":   "Region X – Northern Mindanao",
    "Region XI":  "Region XI – Davao Region",
    "Region XII": "Region XII – SOCCSKSARGEN",
    "Region XIII":"Region XIII – Caraga",
    "BARMM":      "BARMM",
    "NIR":        "NIR – Negros Island Region",
}

_LUZON    = {"NCR","CAR","Region I","Region II","Region III","Region IV-A","Region IV-B","Region V"}
_VISAYAS  = {"Region VI","Region VII","Region VIII","NIR"}
_MINDANAO = {"Region IX","Region X","Region XI","Region XII","Region XIII","BARMM"}

# Per-region 2021 PI values from PSA 2021 poverty estimates
_PI_2021 = {
    "NCR":1.4, "CAR":5.5, "Region I":10.1, "Region II":8.9, "Region III":7.3,
    "Region IV-A":9.9, "Region IV-B":18.2, "Region V":23.0, "Region VI":14.1,
    "Region VII":15.0, "Region VIII":25.7, "Region IX":26.1, "Region X":19.7,
    "Region XI":12.5, "Region XII":19.5, "Region XIII":22.6, "BARMM":35.9, "NIR":22.6,
}


@st.cache_data
def load_municipal_data() -> pd.DataFrame:
    path = os.path.join(_DIR, "processed_sae.json")
    df = pd.read_json(path)
    for col in ["pi_2018", "pi_2021", "pi_2023"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    df["psgc_str"] = df["psgc"].astype(str).str.zfill(6)
    df["province_code"] = df["psgc_str"].str[:4]
    return df


@st.cache_data
def load_regional_data() -> pd.DataFrame:
    path = os.path.join(_DIR, "regional_pi_2023.json")
    rdf = pd.read_json(path)
    rdf.columns = ["region_code", "pi_2023"]
    rdf["sae_name"]     = rdf["region_code"].map(REGION_CODE_TO_SAE_NAME)
    rdf["geojson_name"] = rdf["region_code"].map(REGION_CODE_TO_GEOJSON_NAME)
    rdf["display_name"] = rdf["region_code"].map(REGION_DISPLAY_NAMES)
    rdf["island_group"] = rdf["region_code"].map(
        lambda c: "Luzon" if c in _LUZON else ("Visayas" if c in _VISAYAS else "Mindanao")
    )
    rdf["pi_2021"]  = rdf["region_code"].map(_PI_2021)
    rdf["pi_change"] = rdf["pi_2023"] - rdf["pi_2021"]
    return rdf


@st.cache_data(show_spinner="Loading map data...")
def load_regions_geojson() -> dict | None:
    if os.path.exists(_REGIONS_GEOJSON_LOCAL):
        with open(_REGIONS_GEOJSON_LOCAL, "r", encoding="utf-8") as f:
            return json.load(f)
    try:
        os.makedirs(_GEOJSON_DIR, exist_ok=True)
        resp = requests.get(_REGIONS_GEOJSON_URL, timeout=30)
        resp.raise_for_status()
        data = resp.json()
        with open(_REGIONS_GEOJSON_LOCAL, "w", encoding="utf-8") as f:
            json.dump(data, f)
        return data
    except Exception as e:
        st.warning(f"Could not load map boundary data: {e}. The map will be unavailable.")
        return None


@st.cache_data
def load_province_aggregates() -> pd.DataFrame:
    df = load_municipal_data()
    prov = (
        df.groupby(["province_code", "region_province"])
        .agg(
            pi_2018=("pi_2018", "mean"),
            pi_2021=("pi_2021", "mean"),
            pi_2023=("pi_2023", "mean"),
            municipality_count=("municipality_city", "count"),
        )
        .reset_index()
    )
    return prov
