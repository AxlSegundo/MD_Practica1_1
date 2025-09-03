import pandas as pd


products = pd.read_csv("Pract1/Datasets/Product_list.csv")
stocks = pd.read_csv("Pract1/Datasets/warehouse_stocks.csv")
locations = pd.read_csv("Pract1/Datasets/dc_locations.csv")
# --- Normalizar claves para evitar problemas de espacios/casos ---
for df, col in [(products, "Product"), (stocks, "Product")]:
    if col in df.columns:
        df[col] = df[col].astype(str).str.strip()

# Claves de ubicación: Location en stocks, LOCATION en locations
if "Location" in stocks.columns:
    stocks["Location_norm"] = stocks["Location"].astype(str).str.strip().str.upper()
else:
    raise KeyError("No se encontró la columna 'Location' en warehouse_stocks.csv")

if "LOCATION" in locations.columns:
    locations["LOCATION_norm"] = locations["LOCATION"].astype(str).str.strip().str.upper()
else:
    raise KeyError("No se encontró la columna 'LOCATION' en dc_locations.csv")

# --- 1) Merge stocks + products por 'Product' ---
# Evitar duplicar Quantity: conservamos la de 'stocks'
cols_to_drop = [c for c in ["Quantity"] if c in products.columns]
products_clean = products.drop(columns=cols_to_drop, errors='ignore')

sp = pd.merge(
    stocks,
    products_clean,
    on="Product",
    how="left"
)

# --- 2) Merge con locations por claves normalizadas ---
spl = pd.merge(
    sp,
    locations,
    how="left",
    left_on="Location_norm",
    right_on="LOCATION_norm"
)

drop_aux = [c for c in ["LOCATION_norm", "Location_norm"] if c in spl.columns]
spl = spl.drop(columns=drop_aux, errors='ignore')

# Renombrar la descripción de la localidad
if "LOCALIDAD_SINTETICA" in spl.columns:
    spl = spl.rename(columns={"LOCALIDAD_SINTETICA": "Localidad"})



sin_localidad = spl["Localidad"].isna().sum()
total = len(spl)
print(f"Registros totales: {total}")
print(f"Registros SIN localidad (no hicieron match): {sin_localidad}")

if sin_localidad > 0:
    no_match = spl[spl["Localidad"].isna()].copy()
    no_match.to_csv("registros_sin_localidad.csv", index=False)
    print("Se guardó 'registros_sin_localidad.csv' para revisar claves de Location que no encontraron match.")

spl.to_csv("Pract1/Datasets/fact_table_inventory.csv", index=False)
print("OK -> 'fact_table_inventory.csv' generado con warehouse + products + locations.")