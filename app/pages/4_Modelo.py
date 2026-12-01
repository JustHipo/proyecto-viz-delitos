"""Modelo y métricas: el Random Forest final contra referencias simples, en el mismo conjunto de prueba."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import plotly.graph_objects as go
import streamlit as st

import comun as c
import viz

st.set_page_config(page_title="Modelo y métricas", layout="wide")

info = c.modelo()
met = c.metricas()
pred = c.predicciones()
err = c.error_por_familia()
ini_tr, fin_tr, n_tr = info["entrenamiento"]
ini_te, fin_te, n_te = info["prueba"]
hp = info["hiperparametros"]

st.title("Modelo predictivo de casos policiales por familia")
st.markdown(
    f"**Tarea.** Regresión: estimar los casos policiales de un mes para una familia de delito. "
    f"El modelo predice el índice relativo (casos del mes dividido por el promedio de los 12 meses "
    f"anteriores de esa familia) y se lleva a casos multiplicando por ese promedio.\n\n"
    f"**Modelo final.** Random Forest (profundidad máxima {hp['modelo__max_depth']}, "
    f"mínimo {hp['modelo__min_samples_leaf']} observaciones por hoja), elegido por validación "
    f"cruzada temporal en el Avance 3.\n\n"
    f"**Entrenamiento:** {c.mes_texto(ini_tr)} a {c.mes_texto(fin_tr)}, {n_tr} meses-familia. "
    f"**Prueba:** {c.mes_texto(ini_te)} a {c.mes_texto(fin_te)}, {n_te} meses-familia "
    f"(8 familias × 18 meses). Todas las filas de la tabla se evalúan sobre esas mismas {n_te} observaciones."
)

rf = met[met.clave == "rf"].iloc[0]
una = met[met.clave == "una_variable"].iloc[0]
media = met[met.clave == "media"].iloc[0]
k1, k2, k3, k4 = st.columns(4)
k1.metric("MAE del modelo (casos/mes)", c.miles(rf.MAE, 1))
k2.metric("MAPE del modelo", f"{c.miles(rf.MAPE, 1)} %")
k3.metric("Menos MAE que la media de y", f"{c.miles(media['mejora_MAE_del_modelo_%'], 0)} %")
k4.metric("Menos MAE que una variable", f"{c.miles(una['mejora_MAE_del_modelo_%'], 0)} %")

st.subheader("Métricas en el conjunto de prueba")
tabla = met.assign(
    MAE=met.MAE.map(lambda v: c.miles(v, 1)),
    RMSE=met.RMSE.map(lambda v: c.miles(v, 1)),
    MAPE=met.MAPE.map(lambda v: f"{c.miles(v, 1)} %"),
    R2=met.R2.map(lambda v: c.miles(v, 3)),
    Mejora=met["mejora_MAE_del_modelo_%"].map(lambda v: "" if v != v else f"{c.miles(v, 1)} %"),
)[["modelo", "MAE", "RMSE", "MAPE", "R2", "Mejora"]]
tabla.columns = ["Modelo", "MAE (casos/mes)", "RMSE (casos/mes)", "MAPE", "R²",
                 "Mejora del modelo final en MAE"]
st.dataframe(tabla, hide_index=True, width="stretch")
st.markdown(
    "- **Media de y en entrenamiento:** predice siempre el índice promedio de 2020-2024 (1,02), "
    "que en casos es casi repetir el promedio de los últimos 12 meses de cada familia. El modelo baja su error en "
    f"{c.miles(media['mejora_MAE_del_modelo_%'], 0)} %.\n"
    "- **Regresión con una variable:** usa solo el mes anterior (la variable que más pesa según SHAP). "
    f"Llega cerca del modelo: el Random Forest le gana por {c.miles(una['mejora_MAE_del_modelo_%'], 0)} % en MAE "
    "y queda igual en RMSE. Casi todo lo predecible es la inercia del mes anterior; la estacionalidad "
    "y la familia agregan el resto.\n"
    "- **Mismo mes del año anterior** fue el criterio de éxito del Avance 3: el modelo lo supera en "
    f"{c.miles(met[met.clave == 'anio_anterior']['mejora_MAE_del_modelo_%'].item(), 0)} %.\n"
    "- **Media de casos** es un solo número para familias de 150 y de 7.500 casos al mes: R² negativo. "
    "Por eso el modelo trabaja con el índice relativo.\n"
    "- El R² es 0,95 o más en todas las filas salvo la media de casos, porque las familias tienen "
    "escalas muy distintas y basta acertar el tamaño de cada una; para comparar se usa el MAE."
)

st.subheader("Real y predicho por familia")
orden = err.index.tolist()
fam_sel = st.selectbox("Familia", orden, index=0)
d = pred[pred.Familia == fam_sel].sort_values("fecha")
eje = [c.mes_texto(f) for f in d.fecha]
fig = go.Figure()
fig.add_scatter(x=eje, y=d.casos, name="Real", mode="lines+markers",
                line=dict(color=viz.FAMILIA_COLORS.get(fam_sel, viz.TEAL), width=3))
fig.add_scatter(x=eje, y=d.pred_rf, name="Random Forest", mode="lines+markers",
                line=dict(color="#1E2A32", dash="dash"))
fig.add_scatter(x=eje, y=d.pred_una_variable, name="Una variable (mes anterior)",
                mode="lines", line=dict(color=viz.GREY))
fig.update_layout(title=f"{fam_sel}: casos reales y predichos en prueba",
                  xaxis_title="Mes", yaxis_title="Casos policiales", legend_title="",
                  margin=dict(l=10, r=10, t=60, b=10), separators=",.", yaxis_separatethousands=True)
st.plotly_chart(fig, width="stretch")
e = err.loc[fam_sel]
st.markdown(
    f"En {fam_sel} el modelo se equivoca en promedio {c.miles(e.MAE)} casos por mes, "
    f"un {c.miles(e['MAE_%'], 1)} % de su promedio mensual ({c.miles(e.casos_promedio)} casos)."
)

st.subheader("Error por familia")
t = err.assign(
    MAE=err.MAE.map(lambda v: c.miles(v)),
    casos_promedio=err.casos_promedio.map(lambda v: c.miles(v)),
    pct=err["MAE_%"].map(lambda v: f"{c.miles(v, 1)} %"),
)[["casos_promedio", "MAE", "pct"]]
t.columns = ["Casos promedio por mes (prueba)", "MAE (casos/mes)", "MAE como % del promedio"]
st.dataframe(t, width="stretch")
st.markdown(
    f"El sesgo medio (real menos predicho) es {c.miles(pred.sesgo_rf.mean(), 1)} casos por mes: "
    "el modelo tiende a predecir algo de más. Las familias chicas (Armas y Drogas) tienen el mayor "
    "error relativo, porque pocos casos hacen que cada diferencia pese más en porcentaje."
)
