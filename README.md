# Estacionalidad y composición del delito en la Región de Valparaíso

Proyecto del curso **EIN092B Visualización** (USM, 2026-2). Producto de datos incremental que transforma las estadísticas de Casos Policiales del CEAD en una narrativa visual sobre qué tipos de delito predominan en la Región de Valparaíso y cómo varían mes a mes y año a año.

**Stack:** Python, pandas, Plotly, scikit-learn, Streamlit y Power BI. **Datos:** CEAD, 2.520 registros mensuales, 8 familias y 20 subtipos de delito, 2019 a 2026.

![Análisis de la pregunta: evolución mensual por familia de delito](figures/app/analisis.png)

| Contexto y datos | Análisis exploratorio |
|---|---|
| ![Página de contexto](figures/app/contexto.png) | ![Página de análisis exploratorio](figures/app/eda.png) |

## Integrantes
- Juan Domenech
- Sebastian Miranda

## Problema
La seguridad pública se gestiona mejor cuando se entiende la **composición** del delito (qué tipos pesan más) y su **estacionalidad** (cuándo aumentan). Estas dos dimensiones no siempre son visibles en las cifras crudas del CEAD, que se publican como tablas extensas y poco legibles.

## Motivación
Visibilizar patrones estacionales y de composición permite focalizar prevención y patrullaje en los meses y tipos de delito de mayor carga. Es información directamente útil para decisiones municipales de seguridad.

## Pregunta inicial
¿Qué familias y tipos de delito predominan en la Región de Valparaíso y cómo evoluciona su frecuencia mes a mes y año a año durante el período 2019-2025?

## Alcance
- **Región / contexto**: Región de Valparaíso (nivel regional agregado, no comunal).
- **Unidad de observación**: registro mensual por tipo de delito (año x mes x tipo de delito).
- **Periodo**: 2019-2026 (2026 parcial, hasta junio; las comparaciones anuales usan 2019-2025).
- **Medida**: Casos Policiales (frecuencia). No incluye la cifra negra (delitos no denunciados).
- **Fuera de alcance**: desglose por comuna y análisis causal.

## Estructura X, Y, T
- **X (variables disponibles)**: familia de delito, tipo de delito, mes, año.
- **Y (objetivo)**: casos policiales; indicadores derivados como participación porcentual por familia, variación interanual e índice estacional.
- **T (contexto temporal)**: 2019-2026 (2026 parcial, hasta junio), granularidad mensual.

## Fuente del dataset
Centro de Estudios y Análisis del Delito (CEAD), Subsecretaría de Prevención del Delito. Portal: https://data.cead.spd.gob.cl
Reporte: Casos Policiales, Región de Valparaíso, temporalidad mensual.

## Descripción de los datos
Cada fila corresponde a la cantidad de casos policiales registrados para un tipo de delito en un mes y año dados, en la Región de Valparaíso. Variables principales: año, mes, familia de delito, tipo de delito, casos. El archivo crudo del CEAD incluye un bloque de metadatos en la parte superior que debe descartarse durante la limpieza (ver `src/data_prep.py`).

## Estructura del repositorio
```
proyecto-viz-delitos/
├── data/
│   ├── raw/          export original del CEAD (no versionado por peso)
│   └── processed/    datasets limpios (mensual y anual, formato largo)
├── notebooks/
│   ├── 01_exploracion.ipynb   primeras vistas (Avance 1)
│   ├── 02_eda.ipynb           EDA completo (Avance 2)
│   └── 03_modelos.ipynb       modelos predictivos y SHAP (Avance 3)
├── src/
│   ├── data_prep.py  limpieza y transformación del export CEAD
│   ├── viz.py        funciones de gráficos reutilizables (notebook + app)
│   ├── modeling.py   features, partición temporal, métricas y referencias
│   ├── entrenar.py   entrena el modelo final y lo compara con las referencias
│   └── exportar_powerbi.py  tablas del reporte de Power BI y números de control
├── models/           modelo final (joblib), métricas y predicciones en prueba
├── powerbi/          reporte .pbix, sus tablas (datos/) y el traspaso
├── app/
│   ├── app.py                 punto de entrada y menú de navegación
│   ├── comun.py               carga del modelo y de los resultados
│   └── pages/
│       ├── 4_Modelo.py        Modelo y métricas
│       ├── 5_Prediccion.py    Predicción en vivo
│       ├── 1_Contexto.py      Contexto y datos
│       ├── 2_EDA.py           Análisis exploratorio
│       └── 3_Analisis.py      Análisis de la pregunta
├── figures/          gráficos exportados
├── .streamlit/       tema de la app (color de los controles)
├── requirements.txt
├── README.md
└── .gitignore
```

## Gráficos

Algunos de los gráficos del análisis (exportados en `figures/deck/`):

| Composición por familia | Índice estacional |
|---|---|
| ![Composición por familia de delito](figures/deck/composicion.png) | ![Índice estacional por mes](figures/deck/indice.png) |
| **Serie mensual** | **Casos por familia y mes** |
| ![Serie mensual de casos](figures/deck/serie.png) | ![Heatmap de casos por familia y mes](figures/deck/heatmap.png) |

## El notebook

El análisis exploratorio está en [notebooks/02_eda.ipynb](notebooks/02_eda.ipynb), guardado con sus resultados para que se vea directo en GitHub. Dos celdas como ejemplo:

![Celda del notebook: casos promedio por familia y mes](figures/notebook/heatmap.png)

![Celda del notebook: dispersión de casos mensuales por familia, con su interpretación](figures/notebook/boxplot.png)

## Cómo obtener los datos
En https://data.cead.spd.gob.cl, sección Casos Policiales: filtrar **Región de Valparaíso**, años **2019-2026**, temporalidad por **Mes**, con los tipos de delito desagregados, y exportar. El CEAD entrega un `.xls` que en realidad es HTML; `src/data_prep.py` lo parsea (maneja el formato numérico chileno y el bloque de metadatos).

## Cómo reproducir
1. `pip install -r requirements.txt`
2. Colocar el export del CEAD en `data/raw/reportes_mensual.xls`.
3. Ejecutar `python src/data_prep.py` para generar los datasets limpios en `data/processed/` (mensual y anual).
4. EDA: abrir `notebooks/02_eda.ipynb`.
5. Modelos: abrir `notebooks/03_modelos.ipynb` (genera las figuras `figures/a3_*.png`).
6. Modelo final: `python src/entrenar.py` (guarda `models/` e imprime la tabla de métricas).
7. Tablas de Power BI: `python src/exportar_powerbi.py` (escribe `powerbi/datos/` y `powerbi/numeros_de_control.md`).
8. Aplicación: `streamlit run app/app.py` desde la raíz del repo.

## Modelo final
Regresión de los casos policiales de un mes por familia. El Random Forest predice el índice relativo (casos del mes dividido por el promedio de los 12 meses anteriores) y la predicción se lleva a casos. Entrenamiento: enero 2020 a diciembre 2024 (480 meses-familia). Prueba: enero 2025 a junio 2026 (144 meses-familia), las mismas observaciones para todas las filas.

| Modelo | MAE (casos/mes) | RMSE | MAPE | R² |
|---|---|---|---|---|
| Random Forest (final) | 145,5 | 253,7 | 9,8 % | 0,988 |
| Regresión lineal con una variable (mes anterior) | 154,6 | 251,4 | 10,1 % | 0,988 |
| Ridge | 170,1 | 276,5 | 11,0 % | 0,985 |
| Media de y en entrenamiento | 178,0 | 294,6 | 11,1 % | 0,983 |
| Mismo mes del año anterior | 227,7 | 502,3 | 12,0 % | 0,952 |
| Media de casos en entrenamiento | 1.709,4 | 2.315,8 | 266,1 % | -0,02 |

El modelo reduce el MAE en 18 % frente a la media de y y en 6 % frente a la regresión que usa solo el mes anterior: la mayor parte de lo predecible es la inercia de cada familia, y la estacionalidad y la familia agregan el resto. El error es mayor en las familias chicas (Armas 23 % de su promedio mensual) y en meses fuera del patrón histórico.

## Reporte de Power BI
`powerbi/delitos_valparaiso.pbix`, cinco páginas: motivación y pregunta, composición por familia y subtipo, estacionalidad, tendencia mensual, y hallazgos y conclusiones. Modelo en estrella con `dim_calendario`, `dim_familia`, `hechos_familia` y `hechos_subtipo` (`powerbi/datos/`). El diseño y las medidas DAX están en `powerbi/TRASPASO.md`.

| Motivación y pregunta | Estacionalidad |
|---|---|
| ![Página 1 del reporte](figures/powerbi/1_motivacion.png) | ![Página 3 del reporte](figures/powerbi/3_estacionalidad.png) |
| **Composición** | **Hallazgos y conclusiones** |
| ![Página 2 del reporte](figures/powerbi/2_composicion.png) | ![Página 5 del reporte](figures/powerbi/5_conclusiones.png) |

## Aplicación (Streamlit)
Dos páginas para el modelo:
- **Modelo y métricas**: conjunto de evaluación, tabla de métricas contra las referencias, real y predicho por familia y error por familia.
- **Predicción**: se elige familia y mes, se ajustan los casos del mes anterior, del mismo mes del año anterior y el promedio de 12 meses, y la app entrega los casos estimados con su rango.

| Modelo y métricas | Predicción |
|---|---|
| ![Página del modelo](figures/app/modelo.png) | ![Página de predicción](figures/app/prediccion.png) |

Y las tres páginas de los avances anteriores:
1. **Contexto y Datos**: problema, pregunta, X/Y/T, tamaño y calidad del dataset.
2. **Análisis Exploratorio**: composición, estacionalidad (heatmap), dispersión (boxplot) y estadísticas por familia (media, mediana, desviación, asimetría y meses atípicos por regla IQR), con filtros de año y familia.
3. **Análisis de la Pregunta**: evolución mensual, tendencia interanual, índice estacional, variación, tipos de delito (subtipos) de la familia elegida y correlación entre familias, con selección de familia.

Visualizaciones interactivas hechas con Plotly (barras, líneas, heatmap, boxplot). Cada gráfico se acompaña de su interpretación.

## Estado
- **Avance 1**: formulación del problema, pregunta, datos y repositorio.
- **Avance 2**: EDA (`notebooks/02_eda.ipynb`) y aplicación interactiva en Streamlit (`app/`).
- **Avance 3**: predicción de casos mensuales por familia con regresión Ridge y Random Forest, partición temporal (entrenamiento 2020-2024, prueba ene-2025 a jun-2026), métricas MAE, RMSE y R², y explicabilidad con SHAP (`notebooks/03_modelos.ipynb`).
- **Presentación final**: modelo final comparado con la media de y y con una regresión de una variable (MAE, RMSE, MAPE y R²), predicción en vivo en Streamlit y reporte de Power BI.
