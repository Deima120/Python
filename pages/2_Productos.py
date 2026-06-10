import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker

# ── Configuración de página ──────────────────────────────────────────────────
st.set_page_config(page_title="Productos", page_icon="📦")

# ── Título ───────────────────────────────────────────────────────────────────
st.title("📦 Catálogo de Productos")

# ── Imagen desde Unsplash ────────────────────────────────────────────────────
st.image(
    "https://images.unsplash.com/photo-1523275335684-37898b6baf30?w=900&auto=format&fit=crop",
    caption="Nuestro catálogo de productos",
    use_container_width=True,
)

st.markdown("---")

# ── Datos ────────────────────────────────────────────────────────────────────
data = {
    "Nombre": [
        "Laptop Pro 15",
        "Teclado Mecánico",
        "Monitor 4K",
        "Auriculares BT",
        "Silla Ergonómica",
        "Webcam HD",
        "Mouse Inalámbrico",
    ],
    "Categoría": [
        "Computadores",
        "Periféricos",
        "Monitores",
        "Audio",
        "Mobiliario",
        "Periféricos",
        "Periféricos",
    ],
    "Precio (USD)": [1_299, 89, 449, 129, 349, 79, 45],
    "Stock": [12, 35, 8, 22, 5, 18, 40],
}

df = pd.DataFrame(data)

# ── Métrica total ────────────────────────────────────────────────────────────
st.metric(label="Total de productos en catálogo", value=len(df))

st.markdown("---")

# ── Filtro por categoría ─────────────────────────────────────────────────────
categorias = sorted(df["Categoría"].unique().tolist())

seleccion = st.multiselect(
    "🔍 Filtrar por categoría",
    options=categorias,
    default=categorias,
    help="Selecciona una o más categorías para filtrar el catálogo.",
)

df_filtrado = df[df["Categoría"].isin(seleccion)] if seleccion else df

# ── Tabla filtrada ───────────────────────────────────────────────────────────
st.subheader("Productos disponibles")
st.dataframe(
    df_filtrado.reset_index(drop=True),
    use_container_width=True,
    hide_index=True,
)

st.markdown("---")

# ── Gráfico de barras: precio por producto ───────────────────────────────────
st.subheader("💰 Precio por producto")

if df_filtrado.empty:
    st.info("Selecciona al menos una categoría para ver el gráfico.")
else:
    fig, ax = plt.subplots(figsize=(10, 4))

    colores = plt.cm.Blues_r(
        [0.3 + 0.5 * i / max(len(df_filtrado) - 1, 1) for i in range(len(df_filtrado))]
    )

    bars = ax.barh(
        df_filtrado["Nombre"],
        df_filtrado["Precio (USD)"],
        color=colores,
        edgecolor="none",
        height=0.6,
    )

    # Etiquetas de valor al final de cada barra
    for bar, val in zip(bars, df_filtrado["Precio (USD)"]):
        ax.text(
            bar.get_width() + 15,
            bar.get_y() + bar.get_height() / 2,
            f"${val:,}",
            va="center",
            fontsize=9,
            color="#333333",
        )

    ax.set_xlabel("Precio (USD)", fontsize=10)
    ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"${int(x):,}"))
    ax.invert_yaxis()
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.tick_params(axis="y", length=0)
    ax.set_xlim(0, df_filtrado["Precio (USD)"].max() * 1.2)
    fig.tight_layout()

    st.pyplot(fig)
    plt.close(fig)