from __future__ import annotations

from typing import List, Optional
import pandas as pd


def kpi_total(fact_filtered: pd.DataFrame) -> float:
    if fact_filtered.empty:
        return 0.0
    return float(fact_filtered["value"].sum())


def kpi_shares_by_insurance(fact_all: pd.DataFrame, year: int | None, zone: str) -> tuple[float, float]:
    """
    Calcula share Top1 y Top3 por tipo de seguro, para el año/zona actual.
    Se calcula sobre todos los seguros (ignora el filtro manual de seguro) para que sea informativo.
    """
    df = fact_all.copy()
    if year is not None:
        df = df[df["year"] == year]
    if zone != "Todas":
        df = df[df["zona_std"] == zone]
    if df.empty:
        return 0.0, 0.0

    g = df.groupby("seguro_std", as_index=False)["value"].sum().sort_values("value", ascending=False)
    total = g["value"].sum()
    if total == 0:
        return 0.0, 0.0
    top1 = float(g.iloc[0]["value"] / total) if len(g) >= 1 else 0.0
    top3 = float(g.head(3)["value"].sum() / total)
    return top1, top3


def kpi_top_departments(dept_filtered: pd.DataFrame, n: int = 5):
    if dept_filtered.empty:
        return []
    g = dept_filtered.groupby("departamento_std", as_index=False)["value"].sum().sort_values("value", ascending=False)
    return g.head(n).to_dict(orient="records")


def kpi_yoy_change(fact_all: pd.DataFrame, year: int | None, zone: str, insurance_sel: List[str] | None):
    if year is None:
        return None
    prev = year - 1
    df_cur = fact_all[fact_all["year"] == year].copy()
    df_prev = fact_all[fact_all["year"] == prev].copy()

    if zone != "Todas":
        df_cur = df_cur[df_cur["zona_std"] == zone]
        df_prev = df_prev[df_prev["zona_std"] == zone]

    if insurance_sel:
        df_cur = df_cur[df_cur["seguro_std"].isin(insurance_sel)]
        df_prev = df_prev[df_prev["seguro_std"].isin(insurance_sel)]

    if df_prev.empty:
        return None

    cur_total = df_cur["value"].sum()
    prev_total = df_prev["value"].sum()
    if prev_total == 0:
        return None
    return float((cur_total - prev_total) / prev_total)
