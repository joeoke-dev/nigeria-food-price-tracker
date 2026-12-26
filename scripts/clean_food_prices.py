import re, sys
import pandas as pd

src = sys.argv[1] if len(sys.argv) > 1 else "wfp_food_prices_nga.csv"
d = pd.read_csv(src)
d["date"] = pd.to_datetime(d["date"])
d["year"], d["month"] = d["date"].dt.year, d["date"].dt.month

def parse(unit):
    """Return (quantity, basis), where basis is kg, litre or other."""
    m = re.fullmatch(r"\s*([\d.]+)?\s*(KG|G|L)\s*", unit)
    if not m:
        return None, "other"
    q = float(m.group(1) or 1)
    u = m.group(2)
    if u == "G":
        return q / 1000, "kg"
    return q, "kg" if u == "KG" else "litre"

parsed = d["unit"].map(parse)
d["quantity"] = parsed.str[0]
d["unit_basis"] = parsed.str[1]
for basis in ("kg", "litre"):
    mask = d["unit_basis"] == basis
    d[f"price_per_{basis}"] = (d["price"] / d["quantity"]).where(mask).round(2)
    d[f"usdprice_per_{basis}"] = (d["usdprice"] / d["quantity"]).where(mask).round(4)

d = d.sort_values(["date", "admin1", "market", "commodity", "pricetype"])
d.to_csv("wfp_food_prices_nga_clean.csv", index=False)
print(len(d), d["unit_basis"].value_counts().to_dict())
print(d.drop_duplicates("unit")[["unit","quantity","unit_basis","price","price_per_kg","price_per_litre"]].to_string(index=False))
