import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import plotly.graph_objects as go
# --------------------
# 0) Cargar datos
# --------------------
CSV_PATH = "Pract1/Datasets/fact_table_inventory_READY.csv"
df = pd.read_csv(CSV_PATH)

# Asegurar tipos numéricos
for col in ["Quantity", "Precio_unitario", "Valor_inventario", "Volumen", "Volumen_total"]:
    if col in df.columns:
        df[col] = pd.to_numeric(df[col], errors="coerce")

# ===============================
# CUBO 1: Regiones con más stock
# ===============================
# Pregunta: ¿Qué regiones concentran mayor cantidad de stock?

# Agregación por Estado (puedes cambiar a Municipio o LocalidadNombre)
stock_por_estado = (
    df.groupby("Estado", dropna=False)["Quantity"]
      .sum()
      .sort_values(ascending=False)
      .reset_index()
)

# Mostrar tabla (consola)
print("\n[CUBO 1] Top 25 Estados por Stock:")
print(stock_por_estado.head(25))

# Gráfica: Top-N Estados por stock total
TOP_N = 15
subset = stock_por_estado.head(TOP_N)

plt.figure(figsize=(10, 5))
plt.bar(subset["Estado"].astype(str), subset["Quantity"])
plt.title(f"Top {TOP_N} Estados por Stock Total")
plt.xlabel("Estado")
plt.ylabel("Stock (Quantity)")
plt.xticks(rotation=45, ha="right")
plt.tight_layout()
plt.show()

# ===============================
# CUBO 2: Productos con mayor inversión
# ===============================
# Pregunta: ¿Qué productos representan mayor inversión en stock?

# (a) Top productos por inversión
inv_por_producto = (
    df.groupby(["Product", "Description"], dropna=False)["Valor_inventario"]
      .sum()
      .sort_values(ascending=False)
      .reset_index()
)

print("\n[CUBO 2] Top 25 Productos por Inversión Total:")
print(inv_por_producto.head(25))

# Gráfica: Top-N productos por inversión
subset2 = inv_por_producto.head(TOP_N)
etiquetas2 = (subset2["Product"] + " - " + subset2["Description"].astype(str)).str.slice(0, 40) + "..."

plt.figure(figsize=(10, 5))
plt.bar(etiquetas2, subset2["Valor_inventario"])
plt.title(f"Top {TOP_N} Productos por Inversión Total")
plt.xlabel("Producto (truncado)")
plt.ylabel("Valor de inventario")
plt.xticks(rotation=45, ha="right")
plt.tight_layout()
plt.show()

# (b) Inversión por categoría
inv_por_categoria = (
    df.groupby("Category", dropna=False)["Valor_inventario"]
      .sum()
      .sort_values(ascending=False)
      .reset_index()
)

print("\n[CUBO 2] Inversión total por Categoría:")
print(inv_por_categoria)

# Gráfica: Top-N categorías por inversión
subset3 = inv_por_categoria.head(TOP_N)

plt.figure(figsize=(10, 5))
plt.bar(subset3["Category"].astype(str), subset3["Valor_inventario"])
plt.title(f"Top {TOP_N} Categorías por Inversión Total")
plt.xlabel("Categoría")
plt.ylabel("Valor de inventario")
plt.xticks(rotation=45, ha="right")
plt.tight_layout()
plt.show()

# =============================================
# CUBO 3: Sobrecarga/Subutilización por centro
# =============================================
# Pregunta: ¿Existen centros con sobrecarga o subutilización?

# Stock total por centro (Location)
stock_por_centro = (
    df.groupby("Location", dropna=False)["Quantity"]
      .sum()
      .sort_values(ascending=False)
      .reset_index()
)

# Umbrales por percentiles
P_HIGH = 90  # percentil alto (sobrecarga)
P_LOW  = 10  # percentil bajo (subutilización)

p90 = np.percentile(stock_por_centro["Quantity"], P_HIGH)
p10 = np.percentile(stock_por_centro["Quantity"], P_LOW)

def clasificar(q):
    if q > p90:
        return "Sobrecargado"
    if q < p10:
        return "Subutilizado"
    return "Balanceado"

stock_por_centro["KPI_Carga"] = stock_por_centro["Quantity"].apply(clasificar)

# Resumen KPI
resumen_kpi = stock_por_centro["KPI_Carga"].value_counts().reset_index()
resumen_kpi.columns = ["KPI_Carga", "Centros"]

print("\n[CUBO 3] Resumen KPI de Carga (percentiles 90/10):")
print(resumen_kpi)

# Top-N sobrecargados
top_over = stock_por_centro[stock_por_centro["KPI_Carga"] == "Sobrecargado"].head(TOP_N)
print(f"\n[CUBO 3] Top {TOP_N} Centros Sobrecargados:")
print(top_over)

plt.figure(figsize=(10, 5))
plt.bar(top_over["Location"].astype(str), top_over["Quantity"])
plt.title(f"Top {TOP_N} Centros Sobrecargados (según P{P_HIGH})")
plt.xlabel("Centro (Location)")
plt.ylabel("Stock (Quantity)")
plt.xticks(rotation=45, ha="right")
plt.tight_layout()
plt.show()

# Top-N subutilizados
top_under = stock_por_centro[stock_por_centro["KPI_Carga"] == "Subutilizado"].head(TOP_N)
print(f"\n[CUBO 3] Top {TOP_N} Centros Subutilizados:")
print(top_under)

plt.figure(figsize=(10, 5))
plt.bar(top_under["Location"].astype(str), top_under["Quantity"])
plt.title(f"Top {TOP_N} Centros Subutilizados (según P{P_LOW})")
plt.xlabel("Centro (Location)")
plt.ylabel("Stock (Quantity)")
plt.xticks(rotation=45, ha="right")
plt.tight_layout()
plt.show()

# ===============================
def cube3d(df_src, dims, measure, top_limits=None, title="Cubo OLAP 3D"):
    assert len(dims) == 3, "Debes pasar exactamente 3 dimensiones"
    d1, d2, d3 = dims
    work = df_src[[d1, d2, d3, measure]].dropna(subset=[measure]).copy()

    # Recorte por top-k en cada dimensión (por suma de la medida)
    top_limits = top_limits or {}
    for d in dims:
        if d in top_limits:
            keep = (
                work.groupby(d, dropna=False)[measure]
                    .sum()
                    .sort_values(ascending=False)
                    .head(top_limits[d])
                    .index
            )
            work = work[work[d].isin(keep)]

    # Agregación
    g = (work.groupby([d1, d2, d3], dropna=False)[measure]
              .sum()
              .reset_index()
              .sort_values(measure, ascending=False))

    # Mapear categorías -> 0..n
    def make_map(series):
        cats = series.astype(str).unique().tolist()
        return {c: i for i, c in enumerate(cats)}, cats

    m1, lab1 = make_map(g[d1]); g["x"] = g[d1].astype(str).map(m1)
    m2, lab2 = make_map(g[d2]); g["y"] = g[d2].astype(str).map(m2)
    m3, lab3 = make_map(g[d3]); g["z"] = g[d3].astype(str).map(m3)

    # Tooltip
    g["tooltip"] = (
        f"{d1}: " + g[d1].astype(str) + "<br>" +
        f"{d2}: " + g[d2].astype(str) + "<br>" +
        f"{d3}: " + g[d3].astype(str) + f"<br>{measure}: " + g[measure].round(2).astype(str)
    )

    # Gráfico 3D
    fig = go.Figure(
        data=go.Scatter3d(
            x=g["x"], y=g["y"], z=g["z"],
            mode="markers",
            text=g["tooltip"],
            hoverinfo="text",
            marker=dict(
                size=6,
                color=g[measure],
                colorscale="Viridis",
                opacity=0.85,
                colorbar=dict(title=measure)
            )
        )
    )
    fig.update_layout(
        title=title,
        scene=dict(
            xaxis=dict(title=d1, tickvals=list(range(len(lab1))), ticktext=lab1),
            yaxis=dict(title=d2, tickvals=list(range(len(lab2))), ticktext=lab2),
            zaxis=dict(title=d3, tickvals=list(range(len(lab3))), ticktext=lab3),
        ),
        margin=dict(l=0, r=0, t=40, b=0),
        height=650
    )
    fig.show()
    return g


_agg1 = cube3d(
    df,
    dims=["Estado", "Municipio", "Category"],
    measure="Quantity",
    top_limits={"Estado": 10, "Municipio": 15, "Category": 10},
    title="Cubo 3D: Stock por Estado × Municipio × Categoría (Quantity)"
)


_agg2 = cube3d(
    df,
    dims=["Category", "Brand", "Product"],
    measure="Valor_inventario",
    top_limits={"Category": 10, "Brand": 12, "Product": 30},
    title="Cubo 3D: Inversión por Categoría × Marca × Producto (Valor_inventario)"
)


_agg3 = cube3d(
    df,
    dims=["Estado", "Location", "Category"],
    measure="Quantity",
    top_limits={"Estado": 10, "Location": 50, "Category": 10},
    title="Cubo 3D: Stock por Estado × Centro (Location) × Categoría (Quantity)"
)
