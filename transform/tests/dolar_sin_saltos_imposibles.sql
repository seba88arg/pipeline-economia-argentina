-- Un salto diario de más del 80 % en el dólar mayorista es casi seguro un error de carga
-- (la devaluación de diciembre de 2023 fue de alrededor del 54 %)
with d as (
    select fecha, valor, lag(valor) over (order by fecha) as anterior
    from {{ ref('stg_series') }}
    where serie = 'dolar_mayorista'
)
select * from d where anterior is not null and abs(valor / anterior - 1) > 0.8
