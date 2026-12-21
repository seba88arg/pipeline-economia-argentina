{# Tests genéricos propios. Cada uno devuelve las filas que fallan: si devuelve 0, pasa. #}

{% test rango(model, column_name, min=none, max=none) %}
select * from {{ model }}
where {{ column_name }} is not null
  and ( {% if min is not none %} {{ column_name }} < {{ min }} {% else %} false {% endif %}
     or {% if max is not none %} {{ column_name }} > {{ max }} {% else %} false {% endif %} )
{% endtest %}

{% test unique_combination(model, columnas) %}
select {{ columnas | join(', ') }}, count(*) as repeticiones
from {{ model }}
group by {{ columnas | join(', ') }}
having count(*) > 1
{% endtest %}

{# Falla si el dato más reciente es más viejo que max_dias: detecta una fuente que dejó de publicar #}
{% test dato_reciente(model, column_name, max_dias) %}
select max({{ column_name }}) as ultimo
from {{ model }}
having max({{ column_name }}) < current_date - interval '{{ max_dias }} days'
{% endtest %}
