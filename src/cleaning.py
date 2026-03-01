from __future__ import annotations

import re
import unicodedata
from typing import Dict, Any, List

import pandas as pd

from .config import INSURANCE_MAP, ZONE_MAP, DEPT_MAP


def _norm_text(x: Any) -> str:
    if x is None or (isinstance(x, float) and pd.isna(x)):
        return ""
    s = str(x).strip()
    s = re.sub(r"\s+", " ", s)
    return s


def _fold(s: str) -> str:
    """Minúsculas + sin tildes para mapear categorías."""
    s = s.lower()
    s = "".join(
        ch for ch in unicodedata.normalize("NFKD", s)
        if not unicodedata.combining(ch)
    )
    s = re.sub(r"\s+", " ", s).strip()
    return s


def _std_insurance(raw: Any) -> str:
    s = _fold(_norm_text(raw))
    if not s:
        return "No disponible"
    if s in INSURANCE_MAP:
        return INSURANCE_MAP[s]
    # Heurística: si contiene "ips" como palabra, también es IPS
    if re.search(r"\bips\b", s):
        return "IPS"
    # Normalizar capitalización básica
    return _norm_text(raw).strip()


def _std_zone(raw: Any) -> str:
    s = _fold(_norm_text(raw))
    if not s:
        return "Desconocido"
    return ZONE_MAP.get(s, _norm_text(raw).strip().title())


def _std_dept(raw: Any) -> str:
    s = _fold(_norm_text(raw))
    if not s:
        return "No disponible"
    if s in DEPT_MAP:
        return DEPT_MAP[s]
    # title-case manteniendo Ñ/á si venía en la fuente
    return _norm_text(raw).strip()


def _detect_year_column(df: pd.DataFrame) -> str | None:
    cols = [c.lower() for c in df.columns]
    candidates = ["año", "anio", "anho", "year"]
    for cand in candidates:
        if cand in cols:
            return df.columns[cols.index(cand)]
    return None


def prepare_data(df: pd.DataFrame) -> Dict[str, Any]:
    """
    Transforma el dataset (que viene en formato ancho) a:
    - fact: (year, seguro_std, zona_std, value)
    - dept_long: (year, seguro_std, departamento_std, value)  [sin zona, por limitación del archivo]
    Además genera un catálogo/metadata y notas para UX.
    """
    notes: List[str] = []

    # -----------------------------
    # Perfil básico
    # -----------------------------
    prof = {
        "n_rows": int(df.shape[0]),
        "n_cols": int(df.shape[1]),
        "columns": list(df.columns),
        "nulls_by_col": df.isna().sum().to_dict(),
        "dtypes": {c: str(t) for c, t in df.dtypes.items()},
    }

    # -----------------------------
    # Detectar columnas clave
    # -----------------------------
    year_col = _detect_year_column(df)
    if year_col is None:
        notes.append("No se detectó columna de año (año/anio/anho/year). Se ocultó filtro temporal.")
        df["year"] = pd.NA
    else:
        df["year"] = pd.to_numeric(df[year_col], errors="coerce").astype("Int64")

    # Seguro
    # En el CSV, la columna es seguro_medico
    seguro_col = None
    for c in df.columns:
        if _fold(c) in {"seguro_medico", "seguro", "tipo_seguro", "tipo seguro", "seguro medico"}:
            seguro_col = c
            break
    if seguro_col is None:
        # fallback: buscar columna que contenga 'seguro'
        for c in df.columns:
            if "seguro" in _fold(c):
                seguro_col = c
                break
    if seguro_col is None:
        raise ValueError("No se encontró columna de tipo de seguro (seguro_medico).")

    # Zonas (Urbana/Rural vienen como columnas)
    zone_cols = []
    for c in df.columns:
        if _fold(c) in {"urbana", "rural"}:
            zone_cols.append(c)
    if not zone_cols:
        notes.append("No se detectaron columnas 'Urbana'/'Rural'. Se ocultará segmentación por zona.")
    else:
        # asegurar orden consistente
        zone_cols = sorted(zone_cols, key=lambda x: 0 if _fold(x) == "urbana" else 1)

    # Departamentos: todas las columnas numéricas que no sean year/seguro/zona
    excluded = {year_col, "year", seguro_col} | set(zone_cols)
    dept_cols = [c for c in df.columns if c not in excluded]

    # -----------------------------
    # Auditoría antes/después (categorías)
    # -----------------------------
    before_ins = sorted(df[seguro_col].astype(str).unique().tolist())
    df["seguro_std"] = df[seguro_col].apply(_std_insurance)
    after_ins = sorted(df["seguro_std"].astype(str).unique().tolist())

    notes.append(
        f"Estandarización de seguro: {len(before_ins)} categorías originales → {len(after_ins)} categorías estandarizadas."
    )

    # -----------------------------
    # fact por zona: pasar de columnas Urbana/Rural a long
    # -----------------------------
    if zone_cols:
        tmp = df[["year", "seguro_std"] + zone_cols].copy()
        for c in zone_cols:
            tmp[c] = pd.to_numeric(tmp[c], errors="coerce").fillna(0)

        fact = tmp.melt(
            id_vars=["year", "seguro_std"],
            value_vars=zone_cols,
            var_name="zona_raw",
            value_name="value",
        )
        fact["zona_std"] = fact["zona_raw"].apply(_std_zone)
        fact = fact[["year", "seguro_std", "zona_std", "value"]]
    else:
        # fallback: fact sin zona
        tmp = df[["year", "seguro_std"]].copy()
        tmp["zona_std"] = "Desconocido"
        tmp["value"] = 0
        fact = tmp

    # -----------------------------
    # Departamentos a long (sin zona)
    # -----------------------------
    dept = df[["year", "seguro_std"] + dept_cols].copy()
    for c in dept_cols:
        dept[c] = pd.to_numeric(dept[c], errors="coerce").fillna(0)

    dept_long = dept.melt(
        id_vars=["year", "seguro_std"],
        value_vars=dept_cols,
        var_name="departamento_raw",
        value_name="value",
    )
    dept_long["departamento_std"] = dept_long["departamento_raw"].apply(_std_dept)
    dept_long = dept_long[["year", "seguro_std", "departamento_std", "value"]]

    notes.append(
        "Importante: el archivo trae departamentos en columnas, pero NO desagrega por zona (urbana/rural) a nivel departamento."
    )

    # -----------------------------
    # Diccionario de datos (simple)
    # -----------------------------
    data_dict = [
        {"campo": "year", "tipo": "int", "descripcion": "Año del registro", "ejemplos": "2022, 2023, 2024"},
        {"campo": "seguro_std", "tipo": "str", "descripcion": "Tipo de seguro estandarizado (incluye unificación IPS)", "ejemplos": "IPS, No tiene, Seguro privado"},
        {"campo": "zona_std", "tipo": "str", "descripcion": "Zona estandarizada", "ejemplos": "Urbana, Rural"},
        {"campo": "value", "tipo": "int/float", "descripcion": "Conteo de personas/observaciones", "ejemplos": "1038818"},
        {"campo": "departamento_std", "tipo": "str", "descripcion": "Departamento estandarizado (solo en tabla dept_long)", "ejemplos": "Central, Asunción, Itapúa"},
    ]

    def make_pivot(d: pd.DataFrame) -> pd.DataFrame:
        if d.empty:
            return pd.DataFrame()
        p = (
            d.pivot_table(
                index="departamento_std",
                columns="seguro_std",
                values="value",
                aggfunc="sum",
                fill_value=0,
            )
            .reset_index()
        )
        # orden por total desc
        numeric_cols = [c for c in p.columns if c != "departamento_std"]
        p["Total"] = p[numeric_cols].sum(axis=1)
        p = p.sort_values("Total", ascending=False)
        return p

    return {
        "fact": fact,
        "dept_long": dept_long,
        "catalog": {"profile": prof, "data_dictionary": data_dict},
        "notes": notes,
        "make_pivot": make_pivot,
    }
