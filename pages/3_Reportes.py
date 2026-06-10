import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from datetime import date, timedelta
import io

# ── Configuración de página ──────────────────────────────────────────────────
st.set_page_config(page_title="Reportes", page_icon="📊")

# ── Título ───────────────────────────────────────────────────────────────────
st.title("📊 Dashboards y Reportes")
st.markdown("Monitorea el rendimiento del negocio en tiempo real.")

st.markdown("---")

# ── Datos de ejemplo: ventas mensuales ───────────────────────────────────────
meses = pd.date_range(start="2024-01-01", periods=12, freq="MS")
ventas_mensuales = [32_400, 28_900, 41_200, 38_750, 45_100, 52_300,
                    49_800, 55_600, 47_200, 61_000, 58_400, 73_500]

df_ventas = pd.DataFrame({"Fecha": meses, "Ventas (USD)": ventas_mensuales})

# ── KPI Cards ────────────────────────────────────────────────────────────────
st.subheader("📈 Indicadores Clave")

col1, col2, col3 = st.columns(3)

with col1:
    st.metric(
        label="💵 Ventas Totales",
        value=f"${sum(ventas_mensuales):,}",
        delta="+12.4% vs año anterior",
    )

with col2:
    st.metric(
        label="👥 Clientes Activos",
        value="1,284",
        delta="+87 este mes",
    )

with col3:
    st.metric(
        label="📦 Productos Vendidos",
        value="8,463",
        delta="+5.2% vs mes anterior",
    )

st.markdown("---")

# ── Selector de rango de fechas ──────────────────────────────────────────────
st.subheader("📅 Filtrar por rango de fechas")

col_fecha1, col_fecha2 = st.columns(2)

with col_fecha1:
    fecha_inicio = st.date_input(
        "Desde",
        value=date(2024, 1, 1),
        min_value=date(2024, 1, 1),
        max_value=date(2024, 12, 1),
    )

with col_fecha2:
    fecha_fin = st.date_input(
        "Hasta",
        value=date(2024, 12, 1),
        min_value=date(2024, 1, 1),
        max_value=date(2024, 12, 1),
    )

# Validación de rango
if fecha_inicio > fecha_fin:
    st.warning("⚠️ La fecha de inicio debe ser anterior a la fecha de fin.")
    df_filtrado = df_ventas.copy()
else:
    mask = (df_ventas["Fecha"].dt.date >= fecha_inicio) & \
           (df_ventas["Fecha"].dt.date <= fecha_fin)
    df_filtrado = df_ventas[mask].copy()

st.markdown("---")

# ── Gráfico de líneas ────────────────────────────────────────────────────────
st.subheader("📉 Ventas por Mes")

if df_filtrado.empty:
    st.info("No hay datos para el rango seleccionado.")
else:
    fig, ax = plt.subplots(figsize=(10, 4))

    # Área bajo la curva
    ax.fill_between(
        df_filtrado["Fecha"],
        df_filtrado["Ventas (USD)"],
        alpha=0.12,
        color="#2563EB",
    )

    # Línea principal
    ax.plot(
        df_filtrado["Fecha"],
        df_filtrado["Ventas (USD)"],
        color="#2563EB",
        linewidth=2.5,
        marker="o",
        markersize=6,
        markerfacecolor="white",
        markeredgewidth=2,
        markeredgecolor="#2563EB",
    )

    # Etiquetas de valor sobre cada punto
    for _, row in df_filtrado.iterrows():
        ax.text(
            row["Fecha"],
            row["Ventas (USD)"] + 1_200,
            f"${int(row['Ventas (USD)']):,}",
            ha="center",
            fontsize=7.5,
            color="#1e3a6e",
        )

    # Formato de ejes
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%b %Y"))
    ax.xaxis.set_major_locator(mdates.MonthLocator())
    plt.xticks(rotation=45, ha="right", fontsize=9)
    ax.yaxis.set_major_formatter(
        plt.FuncFormatter(lambda x, _: f"${int(x):,}")
    )
    ax.set_ylabel("Ventas (USD)", fontsize=10)
    ax.spines[["top", "right"]].set_visible(False)
    ax.set_ylim(0, max(df_filtrado["Ventas (USD)"]) * 1.18)
    ax.grid(axis="y", linestyle="--", linewidth=0.5, alpha=0.5)

    fig.tight_layout()
    st.pyplot(fig)
    plt.close(fig)

st.markdown("---")

# ── Tabla resumen ────────────────────────────────────────────────────────────
st.subheader("📋 Detalle mensual")

df_display = df_filtrado.copy()
df_display["Fecha"] = df_display["Fecha"].dt.strftime("%B %Y")
df_display["Ventas (USD)"] = df_display["Ventas (USD)"].apply(lambda x: f"${x:,}")
st.dataframe(df_display.reset_index(drop=True), use_container_width=True, hide_index=True)

st.markdown("---")

# ── Botón de descarga ────────────────────────────────────────────────────────
st.subheader("⬇️ Descargar Reporte")

# Generar CSV en memoria
csv_buffer = io.StringIO()
df_filtrado.assign(
    Fecha=df_filtrado["Fecha"].dt.strftime("%Y-%m-%d")
).to_csv(csv_buffer, index=False)
csv_bytes = csv_buffer.getvalue().encode("utf-8")

st.download_button(
    label="📥 Descargar reporte en CSV",
    data=csv_bytes,
    file_name=f"reporte_ventas_{fecha_inicio}_a_{fecha_fin}.csv",
    mime="text/csv",
    help="Descarga el reporte filtrado según el rango de fechas seleccionado.",
)