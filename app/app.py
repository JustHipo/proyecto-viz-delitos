"""Punto de entrada de la app. Ejecutar con: streamlit run app/app.py"""
import streamlit as st

pg = st.navigation({
    "Modelo predictivo": [
        st.Page("pages/4_Modelo.py", title="Modelo y métricas", default=True),
        st.Page("pages/5_Prediccion.py", title="Predicción"),
    ],
    "Análisis exploratorio (avances 1 y 2)": [
        st.Page("pages/1_Contexto.py", title="Contexto y datos"),
        st.Page("pages/2_EDA.py", title="Análisis exploratorio"),
        st.Page("pages/3_Analisis.py", title="Análisis de la pregunta"),
    ],
})
pg.run()
