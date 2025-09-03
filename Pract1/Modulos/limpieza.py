import pandas as pd

# --- lee el csv que ya preparaste (ajusta el nombre si es distinto) ---
df = pd.read_csv("Pract1/Datasets/fact_table_inventory_PREP.csv")

# --- corrige el typo de marca TRAMK -> TRAMA ---
if "Brand" in df.columns:
    df["Brand"] = df["Brand"].replace({"TRAMK": "TRAMA"})

# --- unificar duplicados por Product ---

if "Product" in df.columns:
    agg_cols = {col: "first" for col in df.columns if col not in ["Quantity", "Valor_inventario", "Volumen_total"]}
    agg_cols.update({"Quantity": "sum", "Valor_inventario": "sum", "Volumen_total": "sum"})
    df = df.groupby("Product", as_index=False).agg(agg_cols)

# --- elimina la columna 'Localidad' (ya tenemos Estado/Municipio/LocalidadNombre) ---
if "Localidad" in df.columns:
    df = df.drop(columns=["Localidad"])

# --- elimina columnas completamente duplicadas por contenido ---
df = df.loc[:, ~df.T.duplicated(keep="first")]

# --- orden de columnas final recomendado para los cubos ---
order = [
    "Product", "Description", "Category", "Brand", "Size", "Function", "Colour",
    "Quantity",
    "Precio_unitario", "Valor_inventario",
    "Volumen", "Volumen_total",
    "Location",        # código del CD/almacén
    "Estado", "Municipio", "LocalidadNombre"
]
front = [c for c in order if c in df.columns]
tail  = [c for c in df.columns if c not in front]
df = df[front + tail]

# --- chequeo rápido ---
print("Filas:", len(df))
print("Columnas:", len(df.columns))
print("Primeras columnas:", df.columns.tolist()[:12])

# --- guardado ---
df.to_csv("Pract1/Datasets/fact_table_inventory_READY.csv", index=False)
