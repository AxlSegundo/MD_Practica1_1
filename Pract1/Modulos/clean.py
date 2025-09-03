import pandas as pd

df = pd.read_csv("Pract1/Datasets/fact_table_inventory.csv")

# 1) Si vienen columnas duplicadas con sufijos, preferimos las del catálogo (_y)
prefer_y = ["Description", "Category", "Brand", "Size", "Function", "Colour", "Pallet"]
for col in prefer_y:
    col_x, col_y = f"{col}_x", f"{col}_y"
    if col_y in df.columns:
        # Si existe _y, úsalo; si falta, usa _x
        df[col] = df[col_y].where(df[col_y].notna(), df.get(col_x))
    elif col_x in df.columns:
        df[col] = df[col_x]

# 2) Construir lista final de columnas
keep_cols = [
    "Product", "Description", "Category", "Brand", "Size", "Function", "Colour", "Pallet",
    "Quantity", "Location", "LOCATION", "Localidad"
]
keep_cols = [c for c in keep_cols if c in df.columns]
df_clean = df[keep_cols].copy()

# 3) (Opcional) Renombrar para consistencia
rename_map = {"LOCATION": "Location_code"}
df_clean = df_clean.rename(columns={k:v for k,v in rename_map.items() if k in df_clean.columns})

# 4) Reordenar columnas
order = [
    "Product", "Description", "Category", "Brand", "Size", "Function", "Colour", "Pallet",
    "Quantity", "Location_code", "Location", "Localidad"
]
df_clean = df_clean[[c for c in order if c in df_clean.columns]]

# 5) Chequeos rápidos
print("Filas:", len(df_clean))
print("Productos únicos:", df_clean["Product"].nunique())
if "Localidad" in df_clean.columns:
    print("Registros sin Localidad:", df_clean["Localidad"].isna().sum())
if "Quantity" in df_clean.columns:
    print("Inventario total (suma Quantity):", df_clean["Quantity"].sum())

# 6) Guardar limpio
df_clean.to_csv("Pract1/Datasets/fact_table_inventory_CLEAN.csv", index=False)
print("OK -> fact_table_inventory_CLEAN.csv")


# Cargar el dataset combinado
df = pd.read_csv("Pract1/Datasets/fact_table_inventory_CLEAN.csv")

# Eliminar duplicados de claves
cols_to_drop = [c for c in ["Location_code", "Location"] if c in df.columns]
# Conservar solo una de ellas (por ejemplo "Location_code" como identificador)
if "Location" in cols_to_drop:
    cols_to_drop.remove("Location_code")  # dejamos Location_code, borramos Location

df = df.drop(columns=cols_to_drop, errors="ignore")

# Renombrar para mayor claridad
df = df.rename(columns={"Location_code": "Location"})

# Guardar limpio
df.to_csv("Pract1/Datasets/fact_table_inventory_CLEAN.csv", index=False)

print("OK -> fact_table_inventory_FINAL.csv generado")
print("Columnas finales:", df.columns.tolist())
