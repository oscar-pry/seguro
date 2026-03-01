import streamlit as st

from src.data_load import load_raw_data
from src.cleaning import prepare_data
from src.metrics import (
    kpi_total,
    kpi_shares_by_insurance,
    kpi_top_departments,
    kpi_yoy_change,
)
from src.charts import (
    chart_insurance_distribution,
    chart_zone_by_insurance,
    chart_top_departments,
    chart_heatmap_dept_insurance,
)
from src.utils import format_int, format_pct


st.set_page_config(
    page_title="Seguro Médico (2022–2024)",
    page_icon="📊",
    layout="wide",
)

st.title("📊Seguro Médico. Paraguay(2022–2024)")
#st.caption(
#    "Proyecto de analítica en Python (Streamlit + Plotly). "
 #   "Incluye estandarización de categorías (ej. IPS), segmentación por año (1 a la vez), zona, departamento y tipo de seguro."
#)

# -----------------------------
# Carga + preparación
# -----------------------------
# -----------------------------
# Carga: archivo local o carga manual (más portable)
# -----------------------------
uploaded = st.sidebar.file_uploader("📄 Subir CSV (opcional)", type=["csv"])
if uploaded is not None:
    raw = load_raw_data(uploaded)
else:
    raw = load_raw_data()

model = prepare_data(raw)


fact = model["fact"]                 # long por año/seguro/zona
dept_long = model["dept_long"]       # long por año/seguro/departamento (sin zona)
notes = model["notes"]               # warnings para UX

# -----------------------------
# Sidebar: filtros
# -----------------------------
st.sidebar.header("Filtros")

years = sorted(fact["year"].dropna().unique().tolist())
default_year = max(years) if years else None

if years:
    year = st.sidebar.selectbox("Año (1 a la vez)", years, index=years.index(default_year))
else:
    year = None
    st.sidebar.info("No se detectó una columna de año. Se ocultó la segmentación temporal.")

zone_options = ["Todas", "Urbana", "Rural"]
zone = st.sidebar.selectbox("Zona", zone_options, index=0)

insurance_options = sorted(fact["seguro_std"].dropna().unique().tolist())
insurance_sel = st.sidebar.multiselect("Tipo de seguro (puede seleccionar varios)", insurance_options, default=insurance_options)

dept_options = sorted(dept_long["departamento_std"].dropna().unique().tolist())
dept_sel = st.sidebar.multiselect("Departamento (opcional)", dept_options, default=[])

col_reset, col_space = st.sidebar.columns([1, 2])
with col_reset:
    if st.button("Reset filtros"):
        st.rerun()

# Aplicar filtros a fact (zona sí aplica)
f = fact.copy()
if year is not None:
    f = f[f["year"] == year]
if zone != "Todas":
    f = f[f["zona_std"] == zone]
if insurance_sel:
    f = f[f["seguro_std"].isin(insurance_sel)]

# Aplicar filtros a departamentos (zona NO aplica)
d = dept_long.copy()
if year is not None:
    d = d[d["year"] == year]
if insurance_sel:
    d = d[d["seguro_std"].isin(insurance_sel)]
if dept_sel:
    d = d[d["departamento_std"].isin(dept_sel)]


# -----------------------------
# KPIs por tipo de seguro
# -----------------------------

st.subheader("Resumen general")

# Total general
total = kpi_total(f)

st.metric("Población Total", format_int(total))

st.markdown("### Distribución por tipo de seguro")

# Agrupar por seguro
kpi_seguro = (
    f.groupby("seguro_std", as_index=False)["value"]
    .sum()
    .sort_values("value", ascending=False)
)

# Calcular porcentaje
kpi_seguro["pct"] = kpi_seguro["value"] / total

# Crear columnas dinámicas según cantidad de categorías
cols = st.columns(len(kpi_seguro))

for i, row in kpi_seguro.iterrows():
    with cols[i]:
        st.metric(
            label=row["seguro_std"],
            value=format_int(row["value"]),
            delta=f"{row['pct']:.1%} del total"
        )

st.divider()
# -----------------------------
# Gráficos principales
# -----------------------------
c1, c2 = st.columns([1, 1])

with c1:
    st.subheader("Distribución por tipo de seguro")
    st.plotly_chart(chart_insurance_distribution(fact, year=year, zone=zone, insurance_sel=insurance_sel), use_container_width=True)

with c2:
    st.subheader("Rural vs Urbana por seguro")
    st.plotly_chart(chart_zone_by_insurance(fact, year=year, insurance_sel=insurance_sel), use_container_width=True)

c3, c4 = st.columns([1, 1])

with c3:
    st.subheader("Top departamentos")
    st.plotly_chart(chart_top_departments(d, n=10), use_container_width=True)
    if zone != "Todas":
        st.caption("⚠️ Nota: el archivo no trae desagregación por zona a nivel departamento; este gráfico usa totales.")

with c4:
    st.subheader("Heatmap: departamento × seguro")
    st.plotly_chart(chart_heatmap_dept_insurance(d, top_depts=12, top_ins=10), use_container_width=True)

st.divider()

# -----------------------------
# Tabla resumen + descargas
# -----------------------------
st.subheader("Tabla resumen")
pivot = model["make_pivot"](d)
st.dataframe(pivot, use_container_width=True)

st.markdown("### Descargas")
dl1, dl2 = st.columns(2)

with dl1:
    csv_fact = f.to_csv(index=False).encode("utf-8")
    st.download_button("⬇️ Descargar datos filtrados (zona)", data=csv_fact, file_name="datos_filtrados_zona.csv", mime="text/csv")

with dl2:
    csv_pivot = pivot.to_csv(index=False).encode("utf-8")
    st.download_button("⬇️ Descargar resumen (pivot) CSV", data=csv_pivot, file_name="resumen_pivot.csv", mime="text/csv")

st.caption("Hecho para publicación profesional: filtros simples, KPIs claros, gráficos rápidos de interpretar, y estandarización de categorías.")


st.divider()

with st.expander("📚 Metodología y Fuente Oficial", expanded=False):
    st.markdown("""
**Autor:** Oscar González Frutos  

**Fuente:** Instituto Nacional de Estadística (INE).  
*Encuesta Permanente de Hogares Continua 2022–2024 (Anual).*  
Factores de ponderación ajustados a las nuevas estimaciones y proyecciones (revisión 2025).

### Notas metodológicas
1/ No incluye los departamentos **Boquerón** y **Alto Paraguay**, comunidades indígenas ni viviendas colectivas.  
2/ “Seguro privado” incluye: seguro privado individual, laboral y familiar.  
3/ “Otro tipo de seguro médico” incluye: sanidad militar, policial y otro seguro.  

**Nota técnica:** ( ) Estimación basada en menos de 30 casos muestrales; puede considerarse con insuficiencia muestral.
""")

st.caption("Créditos y notas metodológicas integradas para transparencia y rigor. Desarrollado en Python (Streamlit + Plotly).")
