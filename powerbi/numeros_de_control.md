# Números de control del reporte de Power BI

Generado por `src/exportar_powerbi.py` con los mismos CSV que lee Power BI. Si una tarjeta o un gráfico no da esto, hay un error en el modelo o en un filtro.

## Filas de cada tabla
- dim_calendario: 90 meses (ene-2019 a jun-2026)
- dim_familia: 8 familias
- hechos_familia: 720 filas
- hechos_subtipo: 1800 filas

## Total de casos por año (solo años completos)
| Año | Casos |
|---|---|
| 2019 | 220.104 |
| 2020 | 184.757 |
| 2021 | 171.959 |
| 2022 | 182.910 |
| 2023 | 186.459 |
| 2024 | 202.440 |
| 2025 | 220.012 |

- Total 2025 contra 2024: 8,7 %
- Primer semestre 2026 contra primer semestre 2025: 106.007 contra 111.010 (-4,5 %)

## Casos 2025 por familia y variación contra 2024
| Familia | Casos 2025 | % del total 2025 | Variación contra 2024 |
|---|---|---|---|
| Otros delitos o faltas | 92.360 | 42,0 % | 18,6 % |
| Propiedad no violentos | 37.352 | 17,0 % | -1,8 % |
| Incivilidades | 34.986 | 15,9 % | 13,2 % |
| Vida e integridad | 28.317 | 12,9 % | 2,0 % |
| Violencia intrafamiliar | 13.761 | 6,3 % | 3,2 % |
| Robos violentos | 8.099 | 3,7 % | -12,4 % |
| Armas | 2.915 | 1,3 % | -14,1 % |
| Drogas | 2.222 | 1,0 % | 16,3 % |

## Índice estacional (2019-2025, 100 = mes promedio de la familia)
| Familia | Mes más alto | Mes más bajo |
|---|---|---|
| Otros delitos o faltas | Ago (107,5) | Feb (91,6) |
| Propiedad no violentos | Ene (114,2) | Jun (91,7) |
| Incivilidades | Ene (119,1) | Abr (86,3) |
| Vida e integridad | Nov (108,3) | Jun (87,8) |
| Violencia intrafamiliar | Ene (109,7) | Abr (89,4) |
| Robos violentos | Ene (110,8) | Jun (88,7) |
| Armas | May (129,7) | Feb (67,2) |
| Drogas | Mar (129,3) | Nov (74,8) |
| Todas las familias | Ene (107,7) | Jun (94,6) |

## Inercia (puente al modelo)
- Correlación entre el índice relativo de un mes y el del mes anterior, todas las familias, 2020 a 2026: 0,62 (624 meses-familia).
