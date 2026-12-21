-- Detecta errores de carga en el dólar mayorista: un salto de un día a otro mayor que el de la
-- devaluación del 13/12/2023 (de $366,5 a $800, +118 %) o una baja de más del 40 % es casi seguro un dato mal cargado
with d as (
    select fecha, valor, lag(valor) over (order by fecha) as anterior
    from {{ ref('stg_series') }}
    where serie = 'dolar_mayorista'
)
select * from d where anterior is not null and (valor / anterior > 2.5 or valor / anterior < 0.6)
