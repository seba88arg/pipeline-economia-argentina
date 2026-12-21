"""Descarga las series oficiales y las guarda en DuckDB (esquema raw).

Fuentes:
- API de Series de Tiempo de datos.gob.ar (INDEC, BCRA, Secretaría de Trabajo)
- API de Estadísticas Monetarias del BCRA
"""
from __future__ import annotations

import datetime as dt
import io
import os
import sys
import time

import duckdb
import pandas as pd
import requests

DB = os.environ.get("DB_PATH", "economia.duckdb")
DESDE = "2017-01-01"

# id de la serie en datos.gob.ar -> nombre corto
SERIES = {
    "148.3_INIVELNAL_DICI_M_26": "ipc",               # IPC nacional, nivel general (INDEC, base dic-2016)
    "149.1_TL_INDIIOS_OCTU_0_21": "salarios",         # Índice de salarios, total registrado y no registrado (INDEC)
    "168.1_T_CAMBIOR_D_0_0_26": "dolar_mayorista",    # Tipo de cambio de referencia Com. A3500 (BCRA), diario
}
BCRA_RESERVAS = 1  # id de variable: reservas internacionales del BCRA (millones de USD)

SESION = requests.Session()
SESION.headers["User-Agent"] = "pipeline-economia-argentina (github.com/seba88arg)"


def pedir(url: str, **kw) -> requests.Response:
    """GET con reintentos: las APIs públicas a veces responden lento o con 5xx."""
    for intento in range(4):
        try:
            r = SESION.get(url, timeout=60, **kw)
            if r.status_code < 500:
                r.raise_for_status()
                return r
        except requests.RequestException as e:
            if intento == 3:
                raise
            print(f"  reintento {intento + 1}: {e}", file=sys.stderr)
        time.sleep(5 * (intento + 1))
    r.raise_for_status()
    return r


def series_datos_gob() -> pd.DataFrame:
    r = pedir(
        "https://apis.datos.gob.ar/series/api/series/",
        params={"ids": ",".join(SERIES), "start_date": DESDE, "limit": 5000, "format": "csv"},
    )
    ancho = pd.read_csv(io.StringIO(r.text))
    fecha = ancho.columns[0]
    largo = ancho.melt(id_vars=fecha, var_name="columna", value_name="valor").dropna()
    # la API nombra las columnas con un título; las mapeamos al id en el mismo orden pedido
    columnas = [c for c in ancho.columns if c != fecha]
    nombres = dict(zip(columnas, SERIES.values()))
    largo["serie"] = largo["columna"].map(nombres)
    largo = largo.rename(columns={fecha: "fecha"})[["serie", "fecha", "valor"]]
    largo["fecha"] = pd.to_datetime(largo["fecha"]).dt.date
    return largo


def reservas_bcra() -> pd.DataFrame:
    hoy = dt.date.today()
    partes, desde = [], dt.date.fromisoformat(DESDE)
    while desde <= hoy:  # la API devuelve como máximo un año por pedido
        hasta = min(desde.replace(year=desde.year + 1) - dt.timedelta(days=1), hoy)
        r = pedir(
            f"https://api.bcra.gob.ar/estadisticas/v4.0/monetarias/{BCRA_RESERVAS}",
            params={"desde": desde.isoformat(), "hasta": hasta.isoformat(), "limit": 3000},
        )
        resultados = r.json()["results"]
        detalle = resultados[0]["detalle"] if resultados and "detalle" in resultados[0] else resultados
        partes.append(pd.DataFrame(detalle))
        desde = hasta + dt.timedelta(days=1)
    df = pd.concat(partes, ignore_index=True)
    df = df.rename(columns={"valor": "valor", "fecha": "fecha"})[["fecha", "valor"]]
    df["fecha"] = pd.to_datetime(df["fecha"]).dt.date
    df.insert(0, "serie", "reservas")
    return df


def main() -> None:
    extraido = dt.datetime.now(dt.timezone.utc)
    tablas = {"series_datos_gob": series_datos_gob(), "reservas_bcra": reservas_bcra()}
    con = duckdb.connect(DB)
    con.execute("create schema if not exists raw")
    for nombre, df in tablas.items():
        df["extraido_en"] = extraido
        con.register("df", df)
        con.execute(f"create or replace table raw.{nombre} as select * from df")
        print(f"raw.{nombre}: {len(df):,} filas · {df['fecha'].min()} → {df['fecha'].max()}")
    con.close()


if __name__ == "__main__":
    main()
