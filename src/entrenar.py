"""
Entrena el modelo final (Random Forest) y lo compara con las referencias simples.

Ejecutar desde la raiz del repo: python src/entrenar.py

Guarda en models/:
- rf_final.joblib: el pipeline entrenado con 2020-2024 y sus hiperparametros.
- metricas.csv: MAE, RMSE, MAPE y R2 en prueba (ene-2025 a jun-2026) para el modelo y las referencias.
- predicciones_prueba.csv: real y predicho por mes y familia en prueba.
- error_por_familia.csv: MAE del modelo en prueba por familia, en casos y en % del promedio.
"""

from pathlib import Path
import sys

import joblib
import numpy as np
import pandas as pd
from sklearn.model_selection import GridSearchCV

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "src"))

import modeling as m  # noqa: E402
import viz  # noqa: E402

SALIDA = RAIZ / "models"

NOMBRES = {
    "rf": "Random Forest (modelo final)",
    "ridge": "Ridge",
    "una_variable": "Regresión lineal con una variable (mes anterior)",
    "media": "Media de y en entrenamiento",
    "anio_anterior": "Mismo mes del año anterior",
    "media_casos": "Media de casos en entrenamiento (un valor para todas las familias)",
}


def main():
    df = viz.load_data(RAIZ / "data/processed/delitos_valparaiso_mensual.csv")
    fam = viz.familias(df)
    d = m.construir_features(fam)
    train, test = m.particion(d)
    folds = m.folds_temporales(train, n_splits=5)
    X_tr, y_tr = train[m.FEATURES], train[m.OBJETIVO]

    rf = GridSearchCV(m.modelo_rf(), {"modelo__max_depth": [4, 8, None],
                                      "modelo__min_samples_leaf": [1, 3, 5]},
                      cv=folds, scoring="neg_mean_absolute_error").fit(X_tr, y_tr)
    ridge = GridSearchCV(m.modelo_ridge(), {"modelo__alpha": [0.1, 1, 10, 100]},
                         cv=folds, scoring="neg_mean_absolute_error").fit(X_tr, y_tr)

    pred = {
        "rf": m.a_casos(rf.best_estimator_, test),
        "ridge": m.a_casos(ridge.best_estimator_, test),
        "una_variable": m.referencia_una_variable(train, test),
        "media": m.referencia_media(train, test),
        "anio_anterior": test["casos_mismo_mes_anio_ant"].values,
        "media_casos": m.referencia_media_casos(train, test),
    }

    filas = []
    for clave, yhat in pred.items():
        fila = {"clave": clave, "modelo": NOMBRES[clave]}
        fila.update(m.metricas(test["casos"].values, yhat))
        filas.append(fila)
    metricas = pd.DataFrame(filas)
    mae_rf = metricas.loc[metricas.clave == "rf", "MAE"].item()
    metricas["mejora_MAE_del_modelo_%"] = np.where(
        metricas.clave == "rf", np.nan, (1 - mae_rf / metricas["MAE"]) * 100)

    prueba = test[["fecha", "Familia", "casos", "base_12m"]].copy()
    for clave, yhat in pred.items():
        prueba[f"pred_{clave}"] = yhat
    prueba["sesgo_rf"] = prueba["casos"] - prueba["pred_rf"]

    por_familia = (prueba.assign(error=(prueba.casos - prueba.pred_rf).abs())
                   .groupby("Familia")
                   .agg(MAE=("error", "mean"), casos_promedio=("casos", "mean")))
    por_familia["MAE_%"] = por_familia["MAE"] / por_familia["casos_promedio"] * 100
    por_familia = por_familia.sort_values("casos_promedio", ascending=False)

    SALIDA.mkdir(exist_ok=True)
    joblib.dump({
        "pipeline": rf.best_estimator_,
        "hiperparametros": rf.best_params_,
        "entrenamiento": (train.fecha.min(), train.fecha.max(), len(train)),
        "prueba": (test.fecha.min(), test.fecha.max(), len(test)),
        "features": m.FEATURES,
    }, SALIDA / "rf_final.joblib")
    metricas.to_csv(SALIDA / "metricas.csv", index=False)
    prueba.to_csv(SALIDA / "predicciones_prueba.csv", index=False)
    por_familia.to_csv(SALIDA / "error_por_familia.csv")

    print(f"Entrenamiento: {len(train)} filas ({train.fecha.min():%Y-%m} a {train.fecha.max():%Y-%m})")
    print(f"Prueba: {len(test)} filas ({test.fecha.min():%Y-%m} a {test.fecha.max():%Y-%m})")
    print("Random Forest:", rf.best_params_, "| Ridge:", ridge.best_params_)
    print(metricas.drop(columns="clave").round(3).to_string(index=False))
    print(f"Sesgo medio (y - ŷ) del RF: {prueba.sesgo_rf.mean():.1f} casos/mes "
          "(negativo: el modelo predice de más)")
    print(por_familia.round(1).to_string())


if __name__ == "__main__":
    main()
