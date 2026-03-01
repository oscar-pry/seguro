from __future__ import annotations

import pandas as pd
import plotly.express as px


AUTHOR_SOURCE_HTML = (
    "Autor: Oscar González Frutos<br>"
    "Fuente: INE – Encuesta Permanente de Hogares Continua 2022–2024 (Anual). "
    "Factores de ponderación ajustados a revisión 2025"
)


def _add_author_source(fig, y=-0.20):
    """Agrega autor y fuente como nota al pie del gráfico (estilo informe)."""
    fig.add_annotation(
        #text=AUTHOR_SOURCE_HTML,
        xref="paper",
        yref="paper",
        x=0,
        y=y,
        showarrow=False,
        align="left",
        font=dict(size=11),
    )
    return fig


def chart_insurance_distribution(
    fact_all: pd.DataFrame,
    year: int | None,
    zone: str,
    insurance_sel: list[str],
):
    """
    Barras horizontales:
    - Orden mayor → menor (mayor arriba)
    - Etiqueta % por barra
    - Nota al pie (autor/fuente)
    """
    df = fact_all.copy()
    if year is not None:
        df = df[df["year"] == year]
    if zone != "Todas":
        df = df[df["zona_std"] == zone]
    if insurance_sel:
        df = df[df["seguro_std"].isin(insurance_sel)]

    g = (
        df.groupby("seguro_std", as_index=False)["value"]
        .sum()
        .sort_values("value", ascending=False)
    )

    total = g["value"].sum()
    if total == 0:
        total = 1
    g["pct"] = g["value"] / total
    g["label"] = g["pct"].apply(lambda x: f"{x:.1%}")

    # Top N + Otros (manteniendo % correcto)
    top_n = 10
    if len(g) > top_n:
        top = g.head(top_n).copy()
        other_value = g.iloc[top_n:]["value"].sum()
        other_pct = other_value / total
        other = pd.DataFrame([{"seguro_std": "Otros", "value": other_value, "pct": other_pct, "label": f"{other_pct:.1%}"}])
        g = pd.concat([top, other], ignore_index=True)
        g = g.sort_values("value", ascending=False)

    fig = px.bar(
        g,
        x="value",
        y="seguro_std",
        orientation="h",
        text="label",
        labels={"value": "Cantidad", "seguro_std": "Tipo de seguro"},
        title="Distribución por tipo de seguro",
    )

    # Orden correcto (mayor arriba)
    fig.update_yaxes(
        categoryorder="array",
        categoryarray=g["seguro_std"][::-1].tolist(),
    )
    fig.update_traces(textposition="outside", cliponaxis=False)
    fig.update_layout(margin=dict(l=10, r=10, t=60, b=90), height=450)

    _add_author_source(fig, y=-0.22)
    return fig


def chart_zone_by_insurance(
    fact_all: pd.DataFrame,
    year: int | None,
    insurance_sel: list[str],
):
    """
    Barras apiladas:
    - Orden de seguros por total (mayor → menor)
    - Etiqueta % dentro de cada stack (por seguro)
    - Nota al pie (autor/fuente)
    """
    df = fact_all.copy()
    if year is not None:
        df = df[df["year"] == year]
    if insurance_sel:
        df = df[df["seguro_std"].isin(insurance_sel)]

    g = df.groupby(["seguro_std", "zona_std"], as_index=False)["value"].sum()

    # % dentro de cada seguro
    totals = g.groupby("seguro_std")["value"].transform("sum")
    totals = totals.replace(0, 1)
    g["pct"] = g["value"] / totals
    g["label"] = g["pct"].apply(lambda x: f"{x:.1%}")

    # Orden por total desc
    order = (
        g.groupby("seguro_std", as_index=False)["value"]
        .sum()
        .sort_values("value", ascending=False)["seguro_std"]
        .tolist()
    )

    fig = px.bar(
        g,
        x="seguro_std",
        y="value",
        color="zona_std",
        text="label",
        barmode="stack",
        labels={"seguro_std": "Tipo de seguro", "value": "Cantidad", "zona_std": "Zona"},
        title="Rural vs Urbana por seguro",
    )
    fig.update_xaxes(categoryorder="array", categoryarray=order, tickangle=-25)
    fig.update_traces(textposition="inside")
    fig.update_layout(margin=dict(l=10, r=10, t=60, b=90), height=450)

    _add_author_source(fig, y=-0.22)
    return fig


def chart_top_departments(dept_filtered: pd.DataFrame, n: int = 10):
    """
    Barras horizontales:
    - Orden mayor → menor (mayor arriba)
    - Etiqueta % (sobre total filtrado, no solo top N)
    - Nota al pie (autor/fuente)
    """
    if dept_filtered.empty:
        fig = px.bar(title="Sin datos para mostrar")
        return fig

    total_all = dept_filtered["value"].sum()
    if total_all == 0:
        total_all = 1

    g_all = (
        dept_filtered.groupby("departamento_std", as_index=False)["value"]
        .sum()
        .sort_values("value", ascending=False)
    )

    g = g_all.head(n).copy()
    g["pct"] = g["value"] / total_all
    g["label"] = g["pct"].apply(lambda x: f"{x:.1%}")

    fig = px.bar(
        g,
        x="value",
        y="departamento_std",
        orientation="h",
        text="label",
        labels={"value": "Cantidad", "departamento_std": "Departamento"},
        title="Top departamentos (total, no desagregado por zona)",
    )

    fig.update_yaxes(
        categoryorder="array",
        categoryarray=g["departamento_std"][::-1].tolist(),
    )
    fig.update_traces(textposition="outside", cliponaxis=False)
    fig.update_layout(margin=dict(l=10, r=10, t=60, b=90), height=450)

    _add_author_source(fig, y=-0.22)
    return fig


def chart_heatmap_dept_insurance(dept_filtered: pd.DataFrame, top_depts: int = 12, top_ins: int = 10):
    """
    Heatmap: departamento × seguro (top por volumen)
    - Nota al pie (autor/fuente)
    """
    if dept_filtered.empty:
        fig = px.imshow([[0]], labels=dict(x="Seguro", y="Departamento", color="Cantidad"))
        fig.update_layout(title="Sin datos para mostrar")
        return fig

    g_dept = (
        dept_filtered.groupby("departamento_std", as_index=False)["value"]
        .sum()
        .sort_values("value", ascending=False)
        .head(top_depts)
    )
    g_ins = (
        dept_filtered.groupby("seguro_std", as_index=False)["value"]
        .sum()
        .sort_values("value", ascending=False)
        .head(top_ins)
    )

    df = dept_filtered[
        dept_filtered["departamento_std"].isin(g_dept["departamento_std"])
        & dept_filtered["seguro_std"].isin(g_ins["seguro_std"])
    ]

    pivot = df.pivot_table(
        index="departamento_std",
        columns="seguro_std",
        values="value",
        aggfunc="sum",
        fill_value=0,
    )

    fig = px.imshow(
        pivot,
        labels=dict(x="Tipo de seguro", y="Departamento", color="Cantidad"),
        aspect="auto",
        title="Heatmap: departamento × seguro",
    )
    fig.update_layout(margin=dict(l=10, r=10, t=60, b=90), height=450)

    _add_author_source(fig, y=-0.22)
    return fig
