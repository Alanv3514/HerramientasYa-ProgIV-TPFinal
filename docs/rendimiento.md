# Medición del catálogo · RNF-07 a RNF-09

## Consultas por página

El test `backend/tests/api/test_catalogo.py::test_catalogo_no_tiene_n_plus_1` cuenta los SELECT de una petición completa con el evento before_cursor_execute de SQLAlchemy. Se cuentan también las relaciones que necesita la respuesta. Una página de una herramienta y otra de veinte ejecutan siete SELECT cada una: el total (un `COUNT`), catálogo, categoría, carreras, propietario, fotos (sin sus bytes, solo id y nombre) y la reputación de los propietarios de la página (un `GROUP BY`). El contador se quita al terminar cada medición.

## Plan medido en PostgreSQL 16.16

Sobre una base local aislada con el seed de demo se añadieron 20 000 herramientas activas. Se asignó una de cada 500 a una categoría exclusiva de la prueba (40 coincidencias), se actualizaron estadísticas con ANALYZE y se pidió la primera página de 20 de esa categoría. Se capturó la consulta real de HerramientaRepository.get_catalogo y se ejecutó EXPLAIN (ANALYZE, BUFFERS) con sus mismos parámetros, sin deshabilitar el escaneo secuencial.

El índice ix_herramienta_categoria_id localizó las 40 filas. El plan aplicó visibilidad y estado, verificó el estado del propietario mediante hash join y ordenó los candidatos antes del límite. La tabla de usuarios del seed tenía seis filas y PostgreSQL eligió leerla secuencialmente. Tiempo medido para la consulta principal: 0,133 ms con buffers calientes. Es una observación local, no una garantía para producción.

```text
Limit (actual rows=20)
  Sort (quicksort, 30 kB)
    Hash Join (actual rows=40)
      Index Scan using ix_herramienta_categoria_id on herramienta
        Index Cond: (categoria_id = 6)
        Filter: ((oculta IS FALSE) AND (estado = 'ACTIVA'::estadoherramienta))
      Hash
        Seq Scan on usuario (actual rows=5, rows removed by filter=1)
Planning Time: 0.221 ms
Execution Time: 0.133 ms
```

## Paginación

Carreras, categorías, catálogo público, herramientas propias, usuarios, alquileres e historiales de usuario y de herramienta usan offset desde cero y limit de 1 a 100 (20 por defecto). El alias /users comparte el handler de /usuarios. El resumen de reputación devuelve promedios y una selección limitada de reseñas. Los tests de contrato comprueban los límites y los del catálogo verifican el tamaño real de las páginas.
