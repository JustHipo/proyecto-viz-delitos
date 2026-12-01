# Power BI de la presentación final: traspaso para la sesión de Windows

Escrito el 2026-11-30 desde la sesión del Mac («Visualización · Delitos Presentación final (Power BI y Streamlit)»), que no tiene Power BI. **Léelo entero antes de abrir Power BI.**

## Qué es esto
- Ramo EIN092B Visualización (USM), prof. Jesús A. Parra. Grupo: Juan Domenech y Sebastián Miranda.
- Proyecto: casos policiales del CEAD en la Región de Valparaíso, por mes y familia de delito, 2019 a junio de 2026.
- Pauta: `Proyecto/Presentacion_VisD.pdf` (fuera del repo). Lo que importa para Power BI:
  - El reporte se navega en vivo y cuenta la historia en este orden: motivación, problemática, datos/EDA, hallazgos, conclusiones.
  - Contexto breve: pregunta, relevancia, fuente, variables X e Y.
  - Solo los hallazgos importantes, no todos los gráficos.
  - Segmentadores, filtros o selección cruzada **que cambien lo que se ve** y enriquezcan la explicación.
  - El cierre conecta con el modelo predictivo que se muestra después en Streamlit.
  - Se evalúa: narrativa, pertinencia de los gráficos, diseño visual y utilidad real de la interacción.
- Exposición: 7 minutos en total. Power BI tiene unos 3 minutos y medio. Cinco páginas, una idea por página.

## Lo que hace esta sesión y lo que no
- **Hace:** arma el reporte en Power BI Desktop con las tablas de `powerbi/datos/`, lo verifica contra `powerbi/numeros_de_control.md`, lo guarda como `powerbi/delitos_valparaiso.pbix`, exporta una captura por página y sube todo a la rama `final`.
- **No hace:** tocar `src/`, `app/`, `models/` ni los CSV (si un número no calza, avisa, no corrige los datos); merge a `main`; push a otra rama que no sea `final`; `push --force`.
- **Git:** commits con el autor de Juan (el que ya tiene configurado el repo en Windows), sin ninguna mención a Claude ni coautoría. Mensaje sugerido: `Reporte de Power BI de la presentación final`.

## Antes de empezar
1. `git fetch origin` y `git switch final` (o `git pull` si ya está en `final`).
2. **Configuración regional, aquí se pierden puntos.** Los CSV usan punto decimal y fechas `AAAA-MM-DD`. Con la configuración chilena, Power BI lee `0.9876` como 9.876. Antes de importar: Archivo → Opciones y configuración → Opciones → **Archivo actual → Configuración regional → Inglés (Estados Unidos)**. Lo mismo pasó en el Taller 6 con las fechas.
3. Estilo del ramo (correcciones de Juan): sin emojis, sin títulos en forma de pregunta, sin textos que expliquen el propio reporte («En esta página verás…», «Usa los filtros para…»). Los títulos de los gráficos afirman lo que se ve.

## Datos (Obtener datos → Texto/CSV, uno por uno, **Cargar**)
| Tabla | Filas | Columnas y tipo |
|---|---|---|
| `dim_calendario` | 90 | `fecha` Fecha · `anio` Número entero · `mes` Número entero · `mes_nombre` Texto (Ene…Dic) · `mes_largo` Texto · `anio_completo` Texto (Sí/No; 2026 es parcial) · `periodo` Texto (Pandemia / Fuera de pandemia; pandemia = mar-2020 a dic-2021) |
| `dim_familia` | 8 | `familia` Texto · `orden` Número entero (1 = más casos) · `color` Texto (hex) · `nombre_cead` Texto |
| `hechos_familia` | 720 | `fecha` Fecha · `familia` Texto · `casos` Número entero · `promedio_12m_previos` Decimal · `casos_mes_anterior` Número entero · `indice_mes_anterior` Decimal · `indice_relativo` Decimal (vacíos en 2019: no hay 12 meses previos) |
| `hechos_subtipo` | 1.800 | `fecha` Fecha · `familia` Texto · `subtipo` Texto · `casos` Número entero |

Comprueba en Power Query que `indice_relativo` queda cerca de 1 (casi todo entre 0,5 y 1,7; hay seis meses fuera, de 0,39 en Incivilidades abr-2020 a 3,40 en Armas may-2024, y son reales). Si ves miles, la configuración regional quedó mal.

Otros delitos o faltas, Violencia intrafamiliar y Drogas no tienen subtipos en el CEAD: en la página 2 su gráfico de subtipos queda vacío.

## Modelo (vista de modelo)
Relaciones de varios a uno, dirección de filtro única:
- `hechos_familia[fecha]` → `dim_calendario[fecha]`
- `hechos_familia[familia]` → `dim_familia[familia]`
- `hechos_subtipo[fecha]` → `dim_calendario[fecha]`
- `hechos_subtipo[familia]` → `dim_familia[familia]`

Ordenar por columna: `dim_calendario[mes_nombre]` y `[mes_largo]` por `[mes]`; `dim_familia[familia]` por `[orden]`.
Oculta en la vista de informe las columnas `fecha` y `familia` de las tablas de hechos (se usan las de las dimensiones).

## Medidas DAX (en una tabla de medidas o en `hechos_familia`)
```DAX
Casos = SUM ( hechos_familia[casos] )

Casos subtipo = SUM ( hechos_subtipo[casos] )

Casos año anterior =
VAR a = MAX ( dim_calendario[anio] )
RETURN CALCULATE ( [Casos], REMOVEFILTERS ( dim_calendario ), dim_calendario[anio] = a - 1 )

Variación anual % = DIVIDE ( [Casos] - [Casos año anterior], [Casos año anterior] )

% del total = DIVIDE ( [Casos], CALCULATE ( [Casos], REMOVEFILTERS ( dim_familia ) ) )

Índice estacional =
VAR prom_mes = AVERAGE ( hechos_familia[casos] )
VAR prom_familia =
    CALCULATE (
        AVERAGE ( hechos_familia[casos] ),
        REMOVEFILTERS ( dim_calendario[mes], dim_calendario[mes_nombre], dim_calendario[mes_largo], dim_calendario[fecha] )
    )
RETURN DIVIDE ( prom_mes, prom_familia ) * 100

Familia con más casos =
CONCATENATEX ( TOPN ( 1, VALUES ( dim_familia[familia] ), [Casos] ), dim_familia[familia] )
```
Formato: `Casos` con separador de miles y 0 decimales; `Variación anual %` y `% del total` como porcentaje con 1 decimal; `Índice estacional` con 1 decimal.

## Colores
Paleta del proyecto (la misma de la app Streamlit y las láminas): acento teal `#2C6E75`, terracota `#B25B3E` para destacar, gris `#B8BEC6` para contexto, texto `#1E2A32`, fondo de página `#F5F6F4`.
Cada familia lleva siempre su color (`dim_familia[color]`): en cada gráfico con familias, Formato → Columnas o Líneas → Colores, uno por familia.

| Familia | Color |
|---|---|
| Otros delitos o faltas | `#C99A2E` |
| Incivilidades | `#35617D` |
| Propiedad no violentos | `#2C6E75` |
| Vida e integridad | `#5C8A6A` |
| Violencia intrafamiliar | `#8A6DAE` |
| Robos violentos | `#B25B3E` |
| Armas | `#A85751` |
| Drogas | `#4C7A8C` |

Para la matriz de estacionalidad: formato condicional de fondo con escala de tres colores sobre `Índice estacional`: mínimo `#2C6E75`, centro **número 100** `#F0EEE9`, máximo `#B25B3E`.

## Las cinco páginas
Lienzo 16:9. En todas: título de página arriba a la izquierda, segmentadores en una franja a la izquierda o arriba, y los botones de navegación de página (Insertar → Botones → Navegador → Navegador de páginas) para pasar de una a otra en la exposición.

### 1 · Delitos en la Región de Valparaíso (motivación y pregunta)
- Cuadro de texto, 3 líneas:
  - **Problema.** Las cifras del CEAD se publican como tablas largas; no muestran qué tipos de delito pesan más ni cuándo suben.
  - **Pregunta.** ¿Qué familias de delito predominan en la Región de Valparaíso, cómo varían mes a mes y año a año, y se puede anticipar el mes siguiente?
  - **Fuente.** CEAD, Subsecretaría de Prevención del Delito. Casos policiales, mensual, enero 2019 a junio 2026. No incluye delitos no denunciados.
- Tres tarjetas, con filtro de objeto `anio = 2025`: `Casos` (220.012), `Variación anual %` (8,7 %), `Familia con más casos` (Otros delitos o faltas).
- Dos tarjetas de texto pequeñas: **X:** familia de delito, mes, año, casos del mes anterior y del mismo mes del año anterior. **Y:** casos policiales del mes por familia.
- Columnas: eje `dim_calendario[anio]`, valor `Casos`, leyenda `periodo` (Pandemia en `#B25B3E`, el resto en `#B8BEC6`), filtro de objeto `anio_completo = Sí`. Título: «Los casos cayeron en pandemia y en 2025 volvieron al nivel de 2019».
- Segmentador `dim_familia[familia]` (lista desplegable): cambia las tarjetas y las columnas. Ejemplo para la exposición: con Armas, la variación pasa a -14,1 %.

### 2 · Composición
- Segmentador `dim_calendario[anio]` en mosaico, selección única, 2019 a 2026. Valor inicial: 2025.
- Barras horizontales: eje `dim_familia[familia]`, valor `Casos`, orden descendente, etiquetas de datos. Título: «Casos por familia en el año seleccionado». (Dato para decir en voz alta: Otros delitos e Incivilidades suman 57,9 % en 2025 y más de la mitad en todos los años salvo 2023, con 49,1 %.)
- Barras horizontales al lado: eje `hechos_subtipo[subtipo]`, valor `Casos subtipo`, orden descendente. Título: «Subtipos de la familia seleccionada».
- Interacción clave: al hacer clic en una barra de familia, el gráfico de subtipos muestra solo esa familia (selección cruzada; revisa en Formato → Editar interacciones que el gráfico de familias **filtre** al de subtipos).
- Tarjeta `% del total` que reacciona al clic (con 2025 y Otros delitos o faltas: 42,0 %).

### 3 · Estacionalidad
- Filtro de página: `anio_completo = Sí` (2026 es parcial y deformaría los meses).
- Matriz: filas `dim_familia[familia]`, columnas `dim_calendario[mes_nombre]`, valor `Índice estacional`, formato condicional de fondo (ver Colores). Título: «Estacionalidad por familia, 2019 a 2025 (100 = mes promedio de la familia)».
- Columnas: eje `mes_nombre`, valor `Índice estacional`, línea de referencia constante en 100 (panel Analytics). Título: «Índice estacional de la familia seleccionada».
- Segmentador `dim_familia[familia]`, selección única: filtra el gráfico de columnas. Para la matriz, que **no** la filtre (Editar interacciones → Ninguno), así la matriz queda como mapa completo.
- Ejemplo para la exposición: Incivilidades tiene enero en 119,1 y abril en 86,3; Armas y Drogas no siguen el patrón (máximos en mayo y marzo).

### 4 · Tendencia
- Línea: eje `dim_calendario[fecha]` (jerarquía desactivada, mensual continuo), valor `Casos`, leyenda `dim_familia[familia]`. Título: «Casos mensuales por familia, enero 2019 a junio 2026».
- Segmentador `dim_familia[familia]`, selección múltiple. Con todas, se ven las escalas muy distintas; al dejar una o dos, aparece su estacionalidad y el bache de pandemia.
- Columnas agrupadas: eje `anio` (filtro `anio_completo = Sí`), valor `Variación anual %`, con el mismo segmentador. Título: «Variación respecto del año anterior».
- Segmentador `dim_calendario[periodo]` opcional, para aislar la pandemia.

### 5 · Hallazgos y conclusiones
- Dispersión: eje X `hechos_familia[indice_mes_anterior]` (sin resumir), eje Y `hechos_familia[indice_relativo]` (sin resumir), detalles `dim_calendario[fecha]` y `dim_familia[familia]`, leyenda `familia`, línea de tendencia activada. Excluye filas vacías (filtro de objeto: `indice_relativo` no está en blanco). Título: «Un mes alto suele venir después de otro mes alto». Ejes: «Casos del mes anterior / promedio de 12 meses» y «Casos del mes / promedio de 12 meses».
- Segmentador `dim_familia[familia]`: con una sola familia se ve la nube y la pendiente de esa familia.
- Cuadro de texto con tres conclusiones:
  1. En 2025 los casos subieron 8,7 % y volvieron al nivel de 2019, impulsados por Otros delitos o faltas (+18,6 %) e Incivilidades (+13,2 %); robos violentos y armas bajaron.
  2. Hay estacionalidad: en el total, enero es el mes más alto (107,7) y junio el más bajo (94,6), y cuatro familias tienen su máximo en enero. Armas y drogas siguen otro calendario.
  3. Cada familia arrastra su nivel del mes anterior (correlación 0,62). Esa inercia y la estacionalidad son las entradas del modelo que predice el mes siguiente, en la aplicación Streamlit.

## Verificación (obligatoria antes de subir)
Compara con `powerbi/numeros_de_control.md` y anota en el commit o en un mensaje a Juan si algo no calza:
1. Página 1 sin segmentador: tarjetas 220.012 · 8,7 % · Otros delitos o faltas. Columnas: 2019 = 220.104 y 2024 = 202.440.
2. Página 1 con Armas: variación -14,1 %. Con Drogas: +16,3 %.
3. Página 2 con 2025: Otros delitos o faltas 92.360, Propiedad no violentos 37.352. Clic en una familia: cambian los subtipos.
4. Página 3: Incivilidades Ene 119,1 · Abr 86,3; Armas May 129,7 · Feb 67,2.
5. Página 5: unos 624 puntos con todas las familias.
6. Mueve cada segmentador y comprueba que el gráfico de al lado cambia (en el Avance 2 un control no hacía nada y se notó en la demo).

## Entrega desde Windows
1. Guarda como `powerbi/delitos_valparaiso.pbix`.
2. Exporta una captura de cada página (PNG, ancho 1600 aprox.) a `figures/powerbi/1_motivacion.png`, `2_composicion.png`, `3_estacionalidad.png`, `4_tendencia.png`, `5_conclusiones.png`.
3. `git add powerbi/delitos_valparaiso.pbix figures/powerbi` y commit en `final`; `git push origin final`.
4. Avísale a Juan (o a la sesión del Mac) qué cuadró, qué no y cualquier decisión que hayas tomado sola.
