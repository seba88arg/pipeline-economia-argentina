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
