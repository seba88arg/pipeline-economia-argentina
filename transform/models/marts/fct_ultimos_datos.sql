-- Último dato publicado de cada serie, para las tarjetas del tablero y el control de frescura
select
    serie,
    max(fecha)                    as ultima_fecha,
    arg_max(valor, fecha)         as ultimo_valor,
    count(*)                      as observaciones,
    current_date - max(fecha)     as dias_desde_ultimo_dato
from {{ ref('stg_series') }}
group by serie
