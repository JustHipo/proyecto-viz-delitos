"""
Exporta las tablas del reporte de Power BI y calcula sus numeros de control.

Ejecutar desde la raiz del repo: python src/exportar_powerbi.py

Modelo en estrella (powerbi/datos/):
- dim_calendario.csv: un mes por fila (fecha = primer dia del mes).
- dim_familia.csv: las 8 familias con su color y su orden por volumen.
- hechos_familia.csv: casos por mes y familia, con el indice relativo que usa el modelo.
- hechos_subtipo.csv: casos por mes, familia y subtipo.
Los numeros de control quedan en powerbi/numeros_de_control.md.
"""

from pathlib import Path
import sys

import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "src"))

import modeling as m  # noqa: E402
import viz  # noqa: E402

SALIDA = RAIZ / "powerbi" / "datos"
MESES_LARGOS = ["Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio", "Julio",
                "Agosto", "Septiembre", "Octubre", "Noviembre", "Diciembre"]


def miles(x, dec=0):
    return f"{x:,.{dec}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def main():
    df = viz.load_data(RAIZ / "data/processed/delitos_valparaiso_mensual.csv")
    fam = viz.familias(df)
    sub = viz.subtipos(df)

    cal = pd.DataFrame({"fecha": sorted(df.fecha.unique())})
    cal["anio"] = cal.fecha.dt.year
    cal["mes"] = cal.fecha.dt.month
    cal["mes_nombre"] = cal.mes.map(lambda x: viz.MESES[x - 1])
    cal["mes_largo"] = cal.mes.map(lambda x: MESES_LARGOS[x - 1])
    cal["anio_completo"] = (cal.anio <= 2025).map({True: "Sí", False: "No"})
    cal["periodo"] = cal.fecha.between(*m.PANDEMIA).map({True: "Pandemia", False: "Fuera de pandemia"})

    volumen = fam.groupby("Familia")["casos"].sum().sort_values(ascending=False)
    dim_fam = pd.DataFrame({
        "familia": volumen.index,
        "orden": range(1, len(volumen) + 1),
        "color": [viz.FAMILIA_COLORS[f] for f in volumen.index],
        "nombre_cead": [fam.loc[fam.Familia == f, "familia"].iloc[0] for f in volumen.index],
    })

    feats = m.construir_features(fam)[["fecha", "Familia", "base_12m", "casos_mes_anterior",
                                        "rel_mes_anterior", "indice"]]
    hf = fam[["fecha", "Familia", "casos"]].merge(feats, on=["fecha", "Familia"], how="left")
    hf = hf.rename(columns={"Familia": "familia", "base_12m": "promedio_12m_previos",
                            "rel_mes_anterior": "indice_mes_anterior", "indice": "indice_relativo"})
    hf["promedio_12m_previos"] = hf["promedio_12m_previos"].round(2)
    hf["indice_relativo"] = hf["indice_relativo"].round(4)
    hf["indice_mes_anterior"] = hf["indice_mes_anterior"].round(4)

    hs = sub[["fecha", "Familia", "delito", "casos"]].rename(columns={"Familia": "familia",
                                                                       "delito": "subtipo"})

    SALIDA.mkdir(parents=True, exist_ok=True)
    for nombre, tabla in [("dim_calendario", cal), ("dim_familia", dim_fam),
                          ("hechos_familia", hf), ("hechos_subtipo", hs)]:
        t = tabla.copy()
        if "fecha" in t:
            t["fecha"] = t["fecha"].dt.strftime("%Y-%m-%d")
        t.to_csv(SALIDA / f"{nombre}.csv", index=False, encoding="utf-8")

    escribir_control(fam, hf)


def escribir_control(fam, hf):
    completos = fam[fam.anio <= 2025]
    por_anio = completos.groupby("anio")["casos"].sum()
    fam25 = fam[fam.anio == 2025].groupby("Familia")["casos"].sum().sort_values(ascending=False)
    fam24 = fam[fam.anio == 2024].groupby("Familia")["casos"].sum()
    var = ((fam25 / fam24 - 1) * 100).reindex(fam25.index)
    prom = completos.groupby(["Familia", "mes"])["casos"].mean()
    indice = (prom / prom.groupby(level=0).transform("mean") * 100).unstack()
    total_mes = completos.groupby("mes")["casos"].mean()
    indice_total = total_mes / total_mes.mean() * 100
    con = hf.dropna(subset=["indice_relativo"])
    corr = con["indice_relativo"].corr(con["indice_mes_anterior"])
    s26 = fam[fam.anio == 2026]["casos"].sum()
    s25 = fam[(fam.anio == 2025) & (fam.mes <= 6)]["casos"].sum()

    lineas = [
        "# Números de control del reporte de Power BI",
        "",
        "Generado por `src/exportar_powerbi.py` con los mismos CSV que lee Power BI. "
        "Si una tarjeta o un gráfico no da esto, hay un error en el modelo o en un filtro.",
        "",
        "## Filas de cada tabla",
        f"- dim_calendario: {fam.fecha.nunique()} meses (ene-2019 a jun-2026)",
        f"- dim_familia: {fam.Familia.nunique()} familias",
        f"- hechos_familia: {len(hf)} filas",
        f"- hechos_subtipo: {len(viz.subtipos(viz.load_data(RAIZ / 'data/processed/delitos_valparaiso_mensual.csv')))} filas",
        "",
        "## Total de casos por año (solo años completos)",
        "| Año | Casos |", "|---|---|",
        *[f"| {a} | {miles(v)} |" for a, v in por_anio.items()],
        "",
        f"- Total 2025 contra 2024: {miles((por_anio[2025] / por_anio[2024] - 1) * 100, 1)} %",
        f"- Primer semestre 2026 contra primer semestre 2025: {miles(s26)} contra {miles(s25)} "
        f"({miles((s26 / s25 - 1) * 100, 1)} %)",
        "",
        "## Casos 2025 por familia y variación contra 2024",
        "| Familia | Casos 2025 | % del total 2025 | Variación contra 2024 |", "|---|---|---|---|",
        *[f"| {f} | {miles(v)} | {miles(v / fam25.sum() * 100, 1)} % | {miles(var[f], 1)} % |"
          for f, v in fam25.items()],
        "",
        "## Índice estacional (2019-2025, 100 = mes promedio de la familia)",
        "| Familia | Mes más alto | Mes más bajo |", "|---|---|---|",
        *[f"| {f} | {viz.MESES[indice.loc[f].idxmax() - 1]} ({miles(indice.loc[f].max(), 1)}) | "
          f"{viz.MESES[indice.loc[f].idxmin() - 1]} ({miles(indice.loc[f].min(), 1)}) |"
          for f in fam25.index],
        f"| Todas las familias | {viz.MESES[indice_total.idxmax() - 1]} ({miles(indice_total.max(), 1)}) | "
        f"{viz.MESES[indice_total.idxmin() - 1]} ({miles(indice_total.min(), 1)}) |",
        "",
        "## Inercia (puente al modelo)",
        f"- Correlación entre el índice relativo de un mes y el del mes anterior, todas las familias, "
        f"2020 a 2026: {miles(corr, 2)} ({len(con)} meses-familia).",
    ]
    (RAIZ / "powerbi" / "numeros_de_control.md").write_text("\n".join(lineas) + "\n", encoding="utf-8")
    print("\n".join(lineas))


if __name__ == "__main__":
    main()
