## Autor y Fuente

**Autor:** Oscar González Frutos  
**Fuente:** INE. Encuesta Permanente de Hogares Continua 2022–2024 (Anual). Factores de ponderación ajustados (revisión 2025).  
1/ No incluye Boquerón y Alto Paraguay, comunidades indígenas y viviendas colectivas.  
2/ Seguro privado incluye: individual, laboral y familiar.  
3/ Otro seguro incluye: sanidad militar, policial y otros.  
( ) Estimación basada en < 30 casos muestrales.

---

# 📊 Dashboard Seguro Médico (2022–2024) — Python (Streamlit + Plotly)

Proyecto diseñado para publicación profesional en LinkedIn: **rápido de interpretar**, **fácil de usar**, con **segmentación por año (solo 1 a la vez)**, **zona (urbana/rural)**, **departamentos** y **tipo de seguro**.

## ✅ Qué resuelve

- Visualiza la distribución de **cobertura/condición de seguro médico** por año.
- Permite filtrar por:
  - **Año** (selección única)
  - **Zona** (Urbana / Rural)
  - **Tipo de seguro** (incluye **unificación IPS**)
  - **Departamento** (cuando aplica)
- Estandariza categorías para que el análisis sea consistente:
  - Unifica variantes a **IPS**
  - Normaliza nombres de departamentos
  - Normaliza zona a valores estándar

## 🧱 Stack

- **Streamlit** (app)
- **Plotly** (gráficos interactivos)
- **Pandas** (modelo de datos, máxima compatibilidad)
- (Opcional) **Polars** (si querés acelerar datasets grandes)

## 📁 Estructura

```
seguro_dashboard/
  app.py
  src/
    data_load.py
    cleaning.py
    metrics.py
    charts.py
    config.py
    utils.py
  requirements.txt
  assets/
```

## ▶️ Cómo correr local

1) Crear entorno
```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate
```

2) Instalar dependencias
```bash
pip install -r requirements.txt
```

3) Ejecutar Streamlit
```bash
streamlit run app.py
```

## ☁️ Publicación (Streamlit Community Cloud)

- Subí este repo a GitHub (incluyendo el CSV o apuntando a un storage).
- En Streamlit Cloud, seleccioná `app.py` como entrypoint.
- Asegurate de que el path del CSV sea accesible (o cargalo como asset).

## 🧠 Nota importante del dataset
El archivo incluye:
- Totales por **Zona** (Urbana/Rural).
- Totales por **Departamento** (en columnas).

➡️ **Pero NO desagrega departamentos por zona**, por lo que los gráficos de departamentos muestran **totales**.

## ✍️ Texto sugerido para LinkedIn (ES-PY)
*(Ver `linkedin_post.txt`)*
# seguro
