# Economía argentina, actualizada sola

Pipeline de datos automático que todos los días descarga datos oficiales del INDEC y el BCRA, los transforma con SQL, verifica su calidad con tests y publica un tablero.

**[Ver el tablero →](https://seba88arg.github.io/pipeline-economia-argentina/)**

![pipeline](https://github.com/seba88arg/pipeline-economia-argentina/actions/workflows/pipeline.yml/badge.svg)

## Qué muestra

- **Inflación** mensual e interanual (IPC, INDEC).
- **Salario real**: el índice de salarios del INDEC deflactado por IPC.
- **Dólar mayorista** (Com. A3500, BCRA), nominal y a precios de hoy.
- **Reservas internacionales** del BCRA.

## Cómo funciona

```
APIs públicas ──► DuckDB (raw) ──► dbt: staging ──► dbt: marts ──► tablero estático
datos.gob.ar       extraer.py        series            indicadores     GitHub Pages
API del BCRA                         mensuales         mensuales
                                         └──── tests de calidad ────┘
                    GitHub Actions lo corre todos los días a las 9:23
```

1. **Extracción** (`extract/extraer.py`): consulta la API de Series de Tiempo de datos.gob.ar y la API de Estadísticas Monetarias del BCRA, con reintentos ante errores de las APIs, y guarda los datos crudos en DuckDB.
2. **Transformación** (`transform/`, proyecto dbt): unifica las series, las lleva a frecuencia mensual y calcula inflación, salario real y dólar real.
3. **Tests de calidad** (dbt): sin duplicados ni nulos, valores en rangos posibles, sin meses faltantes en el IPC, sin saltos imposibles en el dólar y cada fuente con datos recientes (detecta si una fuente deja de publicar).
4. **Publicación** (`site/construir.py`): genera el tablero y un CSV descargable. Si algún test falla, no se publica nada y queda la versión anterior, así nunca se muestran datos rotos.

## Correrlo en tu computadora

```bash
pip install -r requirements.txt
python extract/extraer.py
cd transform && dbt build --profiles-dir . && cd ..
python site/construir.py      # el tablero queda en site/public/index.html
```

**Stack:** Python · DuckDB · dbt · SQL · GitHub Actions · GitHub Pages · Chart.js

Hecho por Sebastián López.
