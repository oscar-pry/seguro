from __future__ import annotations

import os
from typing import Union, IO, Any

# Raíz del proyecto (…/seguro_dashboard)
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Path por defecto (portable): ./data/Seguro_medico_2022_2024.csv
DEFAULT_REL_PATH = os.path.join("data", "Seguro_medico_2022_2024.csv")
DATA_PATH_DEFAULT = os.path.join(BASE_DIR, DEFAULT_REL_PATH)

# Permite sobreescribir por variable de entorno (útil en servidores)
ENV_VAR = "SEGURO_CSV_PATH"


def _read_csv_semicolon(source: Union[str, Any]):
    import pandas as pd
    # source puede ser: path (str) o archivo subido (UploadedFile con .read)
    if hasattr(source, "read"):
        return pd.read_csv(source, sep=";")
    return pd.read_csv(source, sep=";")


def load_raw_data(source: Union[str, Any, None] = None):
    """
    Carga el CSV separado por ';' de forma portable.
    - Si source es None: usa ENV_VAR si existe; si no, usa ./data/Seguro_medico_2022_2024.csv
    - Si source es un UploadedFile (Streamlit file_uploader), lo lee directamente.
    """
    if source is None:
        source = os.getenv(ENV_VAR, DATA_PATH_DEFAULT)

    # Si es archivo subido, no hay chequeo de path
    if not hasattr(source, "read"):
        if not os.path.exists(source):
            raise FileNotFoundError(
                "No se encontró el archivo: "
                f"{source}\n\n"
                "Solución rápida:\n"
                f"1) Crear carpeta 'data' en la raíz del proyecto\n"
                f"2) Copiar el CSV como: {DEFAULT_REL_PATH}\n"
                "   (o definir la variable de entorno SEGURO_CSV_PATH con la ruta completa)\n"
            )

    # Cache opcional si Streamlit está disponible
    try:
        import streamlit as st  # type: ignore

        @st.cache_data(show_spinner=False)
        def _cached(src):
            df = _read_csv_semicolon(src)
            df.columns = [c.strip() for c in df.columns]
            return df

        return _cached(source)
    except Exception:
        df = _read_csv_semicolon(source)
        df.columns = [c.strip() for c in df.columns]
        return df
