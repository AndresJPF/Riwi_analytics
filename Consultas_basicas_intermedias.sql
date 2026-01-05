set search_path to riwi_analytics;

select * from factura_ventas;

-- Listar el total de ventas por región

select p.nombre_pais, sum(fv.total_venta) total_ventas
from factura_ventas fv
join ciudad c on fv.ciudad_id = c.ciudad_id
join paises p on c.pais_id = p.pais_id
group by p.nombre_pais
order by total_ventas desc;

-- Obtener el top 5 de productos por monto vendido.

select pr.nombre_producto, sum(fv.cantidad * fv.precio_unitario) monto
from factura_ventas fv
join producto pr on fv.producto_id = pr.producto_id
group by pr.nombre_producto
order by monto desc
limit 5;

-- Calcular el ticket promedio por cliente.

select tc.tipo_cliente, avg(fv.total_venta) as ticket_promedio
from factura_ventas fv
join tipo_cliente tc on fv.tipo_cliente_id = tc.tipo_cliente_id
group by tc.tipo_cliente
order by ticket_promedio desc;

-- Identificar clientes sin ventas asociadas.
select tc.tipo_cliente_id, tc.tipo_cliente
from tipo_cliente tc
left join factura_ventas fv on tc.tipo_cliente_id = fv.tipo_cliente_id
where fv.venta_id is null;	


---------------------------------------------------
-- Intermedias


-- ventas totales por categoría y región
select  tp.tipo_producto as categoria, p.nombre_pais as region, 
sum(fv.total_venta) as ventas_totales

from factura_ventas fv
join producto pr on fv.producto_id = pr.producto_id
join tipo_producto tp on pr.tipo_producto_id = tp.tipo_producto_id
join ciudad c on fv.ciudad_id = c.ciudad_id
join paises p on c.pais_id = p.pais_id

group by tp.tipo_producto, p.nombre_pais
order by ventas_totales desc;


-- ranking de clientes por ventas usando dense_rank()
select tc.tipo_cliente, sum(fv.total_venta) as ventas_totales,
       dense_rank() over (order by sum(fv.total_venta) desc) as ranking
from factura_ventas fv
join tipo_cliente tc on fv.tipo_cliente_id = tc.tipo_cliente_id
group by tc.tipo_cliente
order by ventas_totales desc;

-- comparación de ventas por año yoy
with ventas_anuales as (
    select extract(year from fecha) as año, sum(total_venta) as ventas_año
    from factura_ventas
    group by extract(year from fecha)
)
select 
    año, ventas_año, lag(ventas_año) over (order by año) as ventas_año_anterior,
    case 
        when lag(ventas_año) over (order by año) is null then null
        else round(((ventas_año - lag(ventas_año) over (order by año)) / lag(ventas_año) over (order by año)) * 100, 2)
    end as crecimiento_yoy
from ventas_anuales
order by año;


-- porcentaje de participación de cada categoría sobre el total
select  tp.tipo_producto as categoria,sum(fv.total_venta) as ventas_categoria,
    	round((sum(fv.total_venta) * 100.0 / sum(sum(fv.total_venta)) over ()), 2) as porcentaje_total
from factura_ventas fv
join producto pr on fv.producto_id = pr.producto_id
join tipo_producto tp on pr.tipo_producto_id = tp.tipo_producto_id
group by tp.tipo_producto
order by porcentaje_total desc;
