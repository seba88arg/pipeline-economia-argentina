-- Todas las series en formato largo: una fila por serie y fecha
select serie, cast(fecha as date) as fecha, cast(valor as double) as valor
from {{ source('raw', 'series_datos_gob') }}
union all
select serie, cast(fecha as date), cast(valor as double)
from {{ source('raw', 'reservas_bcra') }}
