"""Carga compartida por las páginas del modelo: datos, modelo entrenado y tablas de resultados."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import joblib
import pandas as pd
import streamlit as st

import modeling as m
import viz

MODELOS = ROOT / "models"


@st.cache_data
def familias():
    return viz.familias(viz.load_data(ROOT / "data" / "processed" / "delitos_valparaiso_mensual.csv"))


@st.cache_resource
def modelo():
    return joblib.load(MODELOS / "rf_final.joblib")


@st.cache_data
def metricas():
    return pd.read_csv(MODELOS / "metricas.csv")


@st.cache_data
def predicciones():
    return pd.read_csv(MODELOS / "predicciones_prueba.csv", parse_dates=["fecha"])


@st.cache_data
def error_por_familia():
    return pd.read_csv(MODELOS / "error_por_familia.csv", index_col="Familia")


def miles(x, dec=0):
    return f"{x:,.{dec}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def mes_texto(fecha):
    fecha = pd.Timestamp(fecha)
    return f"{viz.MESES[fecha.month - 1]} {fecha.year}"


def predecir(familia, fecha, casos_mes_anterior, casos_mismo_mes_anio_ant, base_12m):
    """Devuelve (casos estimados, indice estimado) para una fila escrita a mano."""
    fila = m.fila_prediccion(familia, fecha, casos_mes_anterior, casos_mismo_mes_anio_ant, base_12m)
    indice = float(modelo()["pipeline"].predict(fila[m.FEATURES])[0])
    return indice * base_12m, indice
