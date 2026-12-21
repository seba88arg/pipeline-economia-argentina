-- Detecta una fuente que dejó de publicar. Cada serie tiene su propio margen según su calendario:
-- las diarias del BCRA, unos días; el IPC sale a mediados del mes siguiente (fecha = primer día del mes)
-- y el índice de salarios del INDEC se publica con unos tres meses de rezago.
with limites(serie, max_dias) as (
    values ('dolar_mayorista', 10), ('reservas', 10), ('ipc', 100), ('salarios', 200)
)
select u.serie, u.ultima_fecha, u.dias_desde_ultimo_dato, l.max_dias
from {{ ref('fct_ultimos_datos') }} u
join limites l using (serie)
where u.dias_desde_ultimo_dato > l.max_dias
