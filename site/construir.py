"""Genera el tablero estático (site/public) a partir de las tablas finales de DuckDB
y del resultado de los tests de dbt."""
from __future__ import annotations

import datetime as dt
import json
import os
from pathlib import Path

import duckdb

RAIZ = Path(__file__).resolve().parent
DB = os.environ.get("DB_PATH", str(RAIZ.parent / "economia.duckdb"))
RESULTADOS = RAIZ.parent / "transform" / "target" / "run_results.json"
SALIDA = RAIZ / "public"
REPO = os.environ.get("GITHUB_REPOSITORY", "seba88arg/pipeline-economia-argentina")

NOMBRES = {"ipc": "IPC (INDEC)", "salarios": "Índice de salarios (INDEC)",
           "dolar_mayorista": "Dólar mayorista A3500 (BCRA)", "reservas": "Reservas internacionales (BCRA)"}


def a_registros(con, sql):
    cur = con.execute(sql)
    cols = [c[0] for c in cur.description]
    filas = []
    for fila in cur.fetchall():
        filas.append({c: (v.isoformat() if isinstance(v, (dt.date, dt.datetime)) else v) for c, v in zip(cols, fila)})
    return filas


def estado_tests():
    if not RESULTADOS.exists():
        return {"total": 0, "pasaron": 0, "fallaron": []}
    res = json.loads(RESULTADOS.read_text())["results"]
    tests = [r for r in res if r["unique_id"].startswith("test.")]
    fallaron = [r["unique_id"].split(".")[2] for r in tests if r["status"] not in ("pass", "success")]
    modelos = [r for r in res if r["unique_id"].startswith("model.")]
    return {"total": len(tests), "pasaron": len(tests) - len(fallaron), "fallaron": fallaron, "modelos": len(modelos)}


def main():
    con = duckdb.connect(DB, read_only=True)
    mensual = a_registros(con, "select * from main.fct_indicadores_mensuales order by mes")
    ultimos = a_registros(con, "select * from main.fct_ultimos_datos order by serie")
    filas_raw = con.execute("select (select count(*) from raw.series_datos_gob) + (select count(*) from raw.reservas_bcra)").fetchone()[0]
    SALIDA.mkdir(parents=True, exist_ok=True)
    (SALIDA / "datos").mkdir(exist_ok=True)
    con.execute(f"copy (select * from main.fct_indicadores_mensuales order by mes) to '{SALIDA / 'datos' / 'indicadores_mensuales.csv'}' (header)")
    con.close()

    for u in ultimos:
        u["nombre"] = NOMBRES.get(u["serie"], u["serie"])
    datos = {
        "mensual": mensual,
        "ultimos": ultimos,
        "tests": estado_tests(),
        "filas_raw": filas_raw,
        "actualizado": dt.datetime.now(dt.timezone(dt.timedelta(hours=-3))).strftime("%d/%m/%Y %H:%M"),
        "repo": REPO,
    }
    plantilla = (RAIZ / "plantilla.html").read_text(encoding="utf-8")
    html = plantilla.replace("/*__DATOS__*/null", json.dumps(datos, ensure_ascii=False))
    (SALIDA / "index.html").write_text(html, encoding="utf-8")
    (SALIDA / "estado.json").write_text(json.dumps({k: datos[k] for k in ("tests", "ultimos", "actualizado")}, ensure_ascii=False, indent=2))
    print(f"Tablero generado: {len(mensual)} meses · tests {datos['tests']['pasaron']}/{datos['tests']['total']}")


if __name__ == "__main__":
    main()
