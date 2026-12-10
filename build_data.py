"""Build data/counties_factors.csv from the files in data_raw/.

Run from the project folder:  python build_data.py
Every county code is read as text so leading zeros survive.
"""
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).parent
RAW = HERE / "data_raw"
OUT = HERE / "data"
OUT.mkdir(exist_ok=True)

# 1. Base: the course county table (795 counties)
base = pd.read_csv(RAW / "course_counties_2026-12-09.csv", dtype={"fips": str})

# 2. Census gazetteer 2025: land area and the county's interior point
with zipfile.ZipFile(RAW / "census_gazetteer_counties_2025_2026-12-08.zip") as z:
    gaz = pd.read_csv(z.open(z.namelist()[0]), sep="|", dtype={"GEOID": str})
gaz.columns = [c.strip() for c in gaz.columns]
gaz = gaz.rename(columns={"GEOID": "fips", "ALAND_SQMI": "land_sqmi",
                          "INTPTLAT": "lat", "INTPTLONG": "lon"})[["fips", "land_sqmi", "lat", "lon"]]

# 3. Census Vintage 2024 population estimates
pop = pd.read_csv(RAW / "census_popest_counties_2024_2026-12-09.csv",
                  dtype={"SUMLEV": str, "STATE": str, "COUNTY": str}, encoding="latin-1")
pop = pop[pop["SUMLEV"] == "050"].copy()
pop["fips"] = pop["STATE"] + pop["COUNTY"]
pop = pop.rename(columns={"POPESTIMATE2024": "population"})[["fips", "population"]]

# 4. County Health Rankings 2025: reading and math scores, homicide rate
#    The file has two header rows; the second holds the variable codes.
chr_ = pd.read_csv(RAW / "chr_analytic_data2025_v3_2026-12-09.csv", header=1,
                   dtype={"fipscode": str}, low_memory=False)
chr_ = chr_[chr_["countycode"].astype(str).str.zfill(3) != "000"]  # drop state/national rows
chr_ = chr_.rename(columns={"fipscode": "fips",
                            "v159_rawvalue": "reading_score",
                            "v160_rawvalue": "math_score",
                            "v015_rawvalue": "homicide_rate",
                            "v067_rawvalue": "drive_alone"})
chr_["fips"] = chr_["fips"].str.zfill(5)
chr_ = chr_[["fips", "reading_score", "math_score", "homicide_rate", "drive_alone"]]
for c in ["reading_score", "math_score", "homicide_rate", "drive_alone"]:
    chr_[c] = pd.to_numeric(chr_[c], errors="coerce")
chr_["drive_alone"] = chr_["drive_alone"] * 100   # share of workers who drive alone to work, percent

# 5. NCES postsecondary school locations (current): colleges and universities only
nces = pd.read_csv(RAW / "nces_postsecondary_locations_current_2026-12-09.csv", dtype=str)
name = nces["Name of institution"]
is_college = name.str.contains(r"\b(?:University|College)\b", case=False, regex=True)
# system offices and boards are administration buildings, not campuses
is_office = name.str.contains(r"System (?:Administration|Office)|Central (?:Office|Administration)|Board of",
                              case=False, regex=True)
nces = nces[is_college & ~is_office].copy()
nces["clat"] = pd.to_numeric(nces["Latitude of school location"])
nces["clon"] = pd.to_numeric(nces["Longitude of school location"])
nces = nces.dropna(subset=["clat", "clon"])
# branch campuses listed twice at the same point count once
nces = nces.drop_duplicates(subset=["Name of institution", "clat", "clon"])

# 5b. Census 2020 county centers of population: where the county's people live,
#     used for college distance and the map (better than the geographic center
#     for large counties such as Washoe County, Nevada)
cen = pd.read_csv(RAW / "census_cenpop2020_mean_co_2026-12-09.txt",
                  dtype={"STATEFP": str, "COUNTYFP": str}, encoding="utf-8-sig")
cen["fips"] = cen["STATEFP"] + cen["COUNTYFP"]
cen = cen.rename(columns={"LATITUDE": "pop_lat", "LONGITUDE": "pop_lon"})[["fips", "pop_lat", "pop_lon"]]

# 6. Zillow Observed Rent Index: typical monthly rent in the latest month
zori = pd.read_csv(RAW / "zillow_zori_county_2026-12-08.csv",
                   dtype={"StateCodeFIPS": str, "MunicipalCodeFIPS": str})
zori["fips"] = zori["StateCodeFIPS"].str.zfill(2) + zori["MunicipalCodeFIPS"].str.zfill(3)
month_cols = [c for c in zori.columns if c[:2] == "20"]
RENT_MONTH = month_cols[-1]
zori = zori[["fips", RENT_MONTH]].rename(columns={RENT_MONTH: "rent"})
print(f"Rent month used: {RENT_MONTH}")

# Every source must have one row per county before it is joined
for label, t in [("gazetteer", gaz), ("population", pop), ("CHR", chr_), ("Zillow rent", zori),
                 ("population centers", cen)]:
    assert not t["fips"].duplicated().any(), f"duplicate county codes in {label}"

# Join everything onto the base table by county code
df = (base.merge(gaz, on="fips", how="left")
          .merge(pop, on="fips", how="left")
          .merge(chr_, on="fips", how="left")
          .merge(zori, on="fips", how="left")
          .merge(cen, on="fips", how="left"))

# Derived factors
df["density"] = df["population"] / df["land_sqmi"]           # people per square mile
# average of reading and math; a county with only one of the two uses that one
df["school_score"] = df[["reading_score", "math_score"]].mean(axis=1, skipna=True)


def haversine_miles(lat1, lon1, lat2, lon2):
    lat1, lon1, lat2, lon2 = map(np.radians, (lat1, lon1, lat2, lon2))
    a = (np.sin((lat2 - lat1) / 2) ** 2
         + np.cos(lat1) * np.cos(lat2) * np.sin((lon2 - lon1) / 2) ** 2)
    return 3958.8 * 2 * np.arcsin(np.sqrt(a))


clat, clon = nces["clat"].to_numpy(), nces["clon"].to_numpy()
cname = nces["Name of institution"].to_numpy()
dist, nearest = [], []
for la, lo in zip(df["pop_lat"], df["pop_lon"]):
    if pd.isna(la):
        dist.append(np.nan); nearest.append(None); continue
    d = haversine_miles(la, lo, clat, clon)
    i = int(np.argmin(d))
    dist.append(d[i]); nearest.append(cname[i])
df["college_miles"] = dist
df["nearest_college"] = nearest

# 7. Nature: miles from the county's center of population to the nearest edge of
#    a natural national park unit, national forest, or national wildlife refuge
#    (0 when the population center sits inside one)
import geopandas as gpd  # noqa: E402

NPS_NATURE = ["National Parks", "National Preserves", "National Recreation Areas",
              "National Seashores", "National Lakeshores", "National Rivers",
              "National Wild & Scenic Rivers", "National Reserves"]
nps = gpd.read_file("zip://" + str(RAW / "nps_boundaries_gdb_2026-12-09.zip")
                    + "!Administrative Boundaries of National Park System Units.gdb")
nps = nps[nps["unit_type"].isin(NPS_NATURE)]
nps = nps.assign(nature_name=nps["unit_name"], nature_kind="National Park Service")[["nature_name", "nature_kind", "geometry"]]

usfs = gpd.read_file("zip://" + str(RAW / "usfs_forest_admin_boundaries_2026-12-09.zip"))
usfs = usfs.assign(nature_name=usfs["FORESTNAME"], nature_kind="National Forest")[["nature_name", "nature_kind", "geometry"]]

fws = gpd.read_file("zip://" + str(RAW / "fws_realty_boundaries_2026-12-09.zip"))
fws = fws[fws["RSL_TYPE"].isin(["NWR", "WMA", "WPA"])]  # refuges and wildlife/waterfowl areas
fws = fws.assign(nature_name=fws["ORGNAME"].str.title(), nature_kind="Wildlife Refuge")[["nature_name", "nature_kind", "geometry"]]

ALBERS = "EPSG:5070"  # equal-area projection in meters
nature = pd.concat([g.to_crs(ALBERS) for g in (nps, usfs, fws)], ignore_index=True)
nature = gpd.GeoDataFrame(nature, geometry="geometry", crs=ALBERS)
nature["geometry"] = nature.geometry.simplify(200)  # 200 m tolerance keeps it fast
pts = gpd.GeoDataFrame(df[["fips"]], geometry=gpd.points_from_xy(df["pop_lon"], df["pop_lat"]),
                       crs="EPSG:4326").to_crs(ALBERS)
near_nat = gpd.sjoin_nearest(pts, nature, how="left", distance_col="meters")
near_nat = near_nat.sort_values("meters").drop_duplicates("fips")
near_nat["nature_miles"] = near_nat["meters"] / 1609.344
df = df.merge(near_nat[["fips", "nature_miles", "nature_name", "nature_kind"]], on="fips", how="left")

# 8. Poverty: share of all residents below the poverty line, 2023
#    (Census SAIPE estimates, published by USDA ERS in long format)
povr = pd.read_csv(RAW / "ers_poverty2023_2026-12-09.csv", dtype={"FIPS_Code": str}, encoding="latin-1")
povr = povr[povr["Attribute"] == "PCTPOVALL_2023"].copy()
povr["fips"] = povr["FIPS_Code"].str.zfill(5)
povr["poverty_rate"] = pd.to_numeric(povr["Value"], errors="coerce")
povr = povr[~povr["fips"].str.endswith("000")][["fips", "poverty_rate"]]
assert not povr["fips"].duplicated().any(), "duplicate county codes in poverty"
df = df.merge(povr, on="fips", how="left")

# 9. Entry-level finance salary: 25th-percentile annual wage of financial and investment
#    analysts (SOC 13-2051), BLS OEWS May 2025, for the county's metro area; the state's
#    25th percentile where BLS publishes no metro value or the county is not in a metro area.
import zipfile as _zf  # noqa: E402
OCC = "13-2051"


def _oews(zip_name, member):
    with _zf.ZipFile(RAW / zip_name) as z:
        x = pd.read_excel(z.open(member), dtype=str)
    x = x[x["OCC_CODE"] == OCC].copy()
    x["entry_salary"] = pd.to_numeric(x["A_PCT25"], errors="coerce")   # "*" / "#" -> blank
    return x


msa = _oews("bls_oews_msa_may2025_2026-12-09.zip", "oesm25ma/MSA_M2025_dl.xlsx")
msa = msa.rename(columns={"AREA": "cbsa", "AREA_TITLE": "salary_area"})[["cbsa", "salary_area", "entry_salary"]]
sta = _oews("bls_oews_state_may2025_2026-12-09.zip", "oesm25st/state_M2025_dl.xlsx")
sta = sta.rename(columns={"PRIM_STATE": "state", "entry_salary": "entry_salary_state"})[["state", "entry_salary_state"]]
deli = pd.read_excel(RAW / "census_cbsa_delineation_2023_2026-12-09.xlsx", header=2, dtype=str)
deli = deli.dropna(subset=["FIPS County Code"])
deli["fips"] = deli["FIPS State Code"].str.zfill(2) + deli["FIPS County Code"].str.zfill(3)
deli = deli.rename(columns={"CBSA Code": "cbsa"})[["fips", "cbsa"]].drop_duplicates("fips")
for label, tt, key in [("OEWS metro", msa, "cbsa"), ("OEWS state", sta, "state")]:
    assert not tt[key].duplicated().any(), f"duplicate keys in {label}"
df = df.merge(deli, on="fips", how="left").merge(msa, on="cbsa", how="left").merge(sta, on="state", how="left")
df["entry_salary_level"] = np.where(df["entry_salary"].notna(), "metro area", "state")
df["salary_area"] = df["salary_area"].where(df["entry_salary"].notna(), df["state"] + " statewide")
df["entry_salary"] = df["entry_salary"].fillna(df["entry_salary_state"])

df.to_csv(OUT / "counties_factors.csv", index=False)
df.to_csv(HERE / "counties_factors.csv", index=False)   # copy the website reads
print(f"Wrote {len(df)} counties to {OUT / 'counties_factors.csv'}")
