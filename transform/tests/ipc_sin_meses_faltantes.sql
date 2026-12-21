-- El IPC es mensual y no debería tener huecos entre el primer y el último mes publicado
with meses as (
    select mes, lead(mes) over (order by mes) as siguiente
    from {{ ref('stg_mensual') }}
    where serie = 'ipc'
)
select * from meses
where siguiente is not null and siguiente <> mes + interval 1 month
