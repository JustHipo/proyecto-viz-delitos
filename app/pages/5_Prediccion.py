"""Predicción en vivo: casos de un mes para una familia, con entradas editables."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

import comun as c
import modeling as m
import viz

st.set_page_config(page_title="Predicción", layout="wide")

fam = c.familias()
err = c.error_por_familia()
ultimo = fam.fecha.max()
meses = pd.date_range("2025-01-01", ultimo + pd.DateOffset(months=1), freq="MS")

st.title("Predicción de casos policiales del mes")

col1, col2 = st.columns(2)
familia = col1.selectbox("Familia de delito", err.index.tolist(), index=0)
fecha = col2.selectbox("Mes a predecir", list(meses), index=len(meses) - 1, format_func=c.mes_texto)

h = m.entradas_historicas(fam, familia, fecha)
clave = f"{familia}-{fecha:%Y-%m}"

with st.form("entradas"):
    st.markdown(f"Valores registrados por el CEAD antes de {c.mes_texto(fecha)}. Se pueden cambiar para "
                "probar otro escenario.")
    e1, e2, e3 = st.columns(3)
    casos_ant = e1.number_input(
        f"Casos en {c.mes_texto(fecha - pd.DateOffset(months=1))}", min_value=1, step=10,
        value=int(h["casos_mes_anterior"]), key=f"ant-{clave}")
    casos_anio = e2.number_input(
        f"Casos en {c.mes_texto(fecha - pd.DateOffset(months=12))}", min_value=1, step=10,
        value=int(h["casos_mismo_mes_anio_ant"]), key=f"anio-{clave}")
    base = e3.number_input(
        "Promedio mensual de los 12 meses previos", min_value=1.0, step=10.0,
        value=float(round(h["base_12m"], 1)), format="%.1f", key=f"base-{clave}")
    listo = st.form_submit_button("Predecir", type="primary")

if listo or f"res-{clave}" in st.session_state:
    casos, indice = c.predecir(familia, fecha, casos_ant, casos_anio, base)
    st.session_state[f"res-{clave}"] = True
    mae = err.loc[familia, "MAE"]

    r1, r2, r3 = st.columns(3)
    r1.metric(f"Casos estimados en {c.mes_texto(fecha)}", f"{c.miles(casos)} casos")
    r2.metric("Índice relativo", c.miles(indice, 2),
              help="Casos estimados divididos por el promedio de los 12 meses previos. 1,00 es un mes promedio.")
    if h["casos_reales"] is not None and pd.notna(h["casos_reales"]):
        real = h["casos_reales"]
        r3.metric("Casos reales registrados", f"{c.miles(real)} casos")
        r3.caption(f"El modelo se {'pasó' if casos > real else 'quedó corto'} en "
                   f"{c.miles(abs(casos - real))} casos ({c.miles(abs(casos - real) / real * 100, 1)} %).")
    else:
        r3.metric("Casos reales registrados", "Sin dato")

    sentido = "sobre" if indice >= 1 else "bajo"
    st.markdown(
        f"El modelo espera **{c.miles(casos)} casos policiales** de {familia.lower()} en la Región de "
        f"Valparaíso en {c.mes_texto(fecha)}, {c.miles(abs(indice - 1) * 100, 1)} % {sentido} el promedio "
        f"de los últimos 12 meses. Con el error medio de esta familia en prueba ({c.miles(mae)} casos), "
        f"lo razonable es esperar entre {c.miles(casos - mae)} y {c.miles(casos + mae)}. "
        f"Con esa cifra, el municipio puede anticipar la carga del mes y ajustar con tiempo la prevención "
        f"y los turnos de patrullaje{' frente a un mes más alto que lo habitual' if indice > 1.03 else ''}."
    )

    s = fam[fam.Familia == familia].set_index("fecha")["casos"].sort_index()
    previos = s[(s.index < fecha) & (s.index >= fecha - pd.DateOffset(months=13))]
    color = viz.FAMILIA_COLORS.get(familia, viz.TEAL)
    fig = go.Figure()
    eje = [c.mes_texto(f) for f in previos.index]
    x_pred = c.mes_texto(fecha)
    fig.add_scatter(x=eje, y=previos.values, name="Registrado", mode="lines+markers",
                    line=dict(color=color, width=3))
    fig.add_scatter(x=[x_pred, x_pred], y=[casos - mae, casos + mae], mode="lines",
                    line=dict(color=viz.CLAY, width=8), opacity=0.25, name="Rango (± error medio)")
    fig.add_scatter(x=[x_pred], y=[casos], name="Predicción", mode="markers",
                    marker=dict(color=viz.CLAY, size=14, symbol="diamond"))
    if h["casos_reales"] is not None and pd.notna(h["casos_reales"]):
        fig.add_scatter(x=[x_pred], y=[h["casos_reales"]], name="Real", mode="markers",
                        marker=dict(color="#1E2A32", size=10))
    fig.update_layout(title=f"{familia}: últimos 13 meses y predicción para {c.mes_texto(fecha)}",
                      xaxis_title="Mes", yaxis_title="Casos policiales", legend_title="",
                      margin=dict(l=10, r=10, t=60, b=10), separators=",.", yaxis_separatethousands=True)
    st.plotly_chart(fig, width="stretch")

    st.caption(
        "El modelo sigue la inercia del mes anterior y la estacionalidad. No anticipa saltos fuera del "
        "patrón histórico (en enero 2025, Otros delitos subió 25,5 % sobre su promedio y el modelo se quedó "
        "corto), y en familias chicas el error relativo es mayor. Mide casos policiales, no los delitos "
        "que no se denuncian."
    )
