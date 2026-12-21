-- Una fila por mes con los indicadores ya calculados para el tablero
with m as (
    select
        mes,
        max(valor) filter (where serie = 'ipc')             as ipc,
        max(valor) filter (where serie = 'salarios')        as salarios,
        max(valor) filter (where serie = 'dolar_mayorista') as dolar,
        max(valor) filter (where serie = 'reservas')        as reservas
    from {{ ref('stg_mensual') }}
    group by mes
),
base as (
    select
        *,
        first_value(ipc) over (order by mes)                                    as ipc_inicial,
        first_value(salarios / ipc) over (order by mes)                          as salario_real_inicial,
        last_value(ipc ignore nulls) over (order by mes rows between unbounded preceding and unbounded following) as ipc_ultimo
    from m
)
select
    mes,
    ipc,
    round(100 * (ipc / lag(ipc) over (order by mes) - 1), 2)                   as inflacion_mensual,
    round(100 * (ipc / lag(ipc, 12) over (order by mes) - 1), 2)               as inflacion_interanual,
    salarios                                                                    as salario_indice,
    round(100 * (salarios / lag(salarios, 12) over (order by mes) - 1), 2)     as salario_variacion_interanual,
    round(100 * (salarios / ipc) / salario_real_inicial, 2)                     as salario_real,
    round(100 * ((salarios / ipc) / lag(salarios / ipc, 12) over (order by mes) - 1), 2) as salario_real_variacion_interanual,
    round(dolar, 2)                                                             as dolar_mayorista,
    round(dolar * ipc_ultimo / ipc, 2)                                          as dolar_mayorista_real,
    round(reservas, 0)                                                          as reservas_musd
from base
order by mes
