-- Lleva todo a frecuencia mensual: promedio del mes para las series diarias
-- y último dato del mes para las reservas (stock a fin de mes)
with base as (
    select serie, date_trunc('month', fecha)::date as mes, fecha, valor
    from {{ ref('stg_series') }}
)
select
    serie,
    mes,
    case when serie = 'reservas' then arg_max(valor, fecha) else avg(valor) end as valor,
    count(*) as observaciones
from base
group by serie, mes
