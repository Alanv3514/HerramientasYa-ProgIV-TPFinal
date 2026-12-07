# Defensa de HerramientasYa

## Guion de diez minutos

Usar una base de demostración con SEED_DEMO=true. Preparar sesiones independientes para cliente1, propietario1 y admin (cuentas @example.com del seed). Abrir el catálogo, las solicitudes y la documentación interactiva de FastAPI en /docs. Usar la API administrativa si la pantalla de administración aún está pendiente. Reparto propuesto para el ensayo:

| Tiempo | Presenta | Acción y resultado que tiene que ver la mesa |
|---|---|---|
| 0:00–1:00 | Alan | Presentar el problema con una herramienta del catálogo. Identificar al dueño y explicar los tres roles. |
| 1:00–3:00 | Fefe | Como cliente1, elegir una herramienta de propietario1 y fechas libres. Solicitar el alquiler, abrir el detalle y mostrar costo, depósito y estado SOLICITADO. Anotar el ID. |
| 3:00–5:30 | Manuel | Como propietario1, buscar el mismo ID en solicitudes. Confirmar, entregar y registrar la devolución. Mostrar el importe devuelto y el estado final. |
| 5:30–7:30 | Santiago | Con la sesión de cliente consultar GET /usuarios y mostrar el 403. Como admin listar pendientes y validar uno con PATCH /usuarios/{id}/estado. Volver a filtrar para verificar el cambio. |
| 7:30–9:00 | Santiago y Manuel | Seguir la confirmación desde el router hasta la consulta SQLModel. Mostrar la prueba que verifica qué pasa con solicitudes superpuestas. |
| 9:00–10:00 | Fefe y Alan | Mostrar cómo el cliente ve el alquiler finalizado y cerrar con el resultado para los tres usuarios. Reservar los últimos 20 segundos para preguntas. |

## Preguntas para la mesa

| Pregunta | Respuesta y archivo que conviene abrir |
|---|---|
| ¿Cómo llega una confirmación a la base? | El router recibe el ID y las dependencias. El servicio valida dueño y transición. El repositorio persiste los cambios con la sesión. Seguir backend/api/transiciones.py, backend/services/transiciones.py y backend/repositories/transiciones.py. |
| ¿Cuándo aparece 401 y cuándo 403? | Sin una identidad autenticada, una ruta privada devuelve 401. Con identidad válida y permiso insuficiente devuelve 403. Ver backend/api/middlewares/auth.py y backend/tests/api/test_alquileres.py. |
| ¿Qué impide editar la herramienta de otra persona? | Además de verificar el permiso del rol, se compara el propietario del recurso con la identidad autenticada. Mostrar test_otro_propietario_no_edita_devuelve_403 en backend/tests/api/test_herramientas.py. |
| ¿Dónde está la relación N-N? | Una herramienta sirve para varias carreras y una carrera admite varias herramientas. HerramientaCarrera guarda las parejas de claves en backend/model/herramientas.py. |
| ¿El día de devolución está ocupado? | Sí. Con fechas inclusivas hay cruce cuando el inicio de cada intervalo es anterior o igual al fin del otro. Ver backend/services/reglas_alquileres.py y backend/tests/api/test_disponibilidad.py. |
| ¿Cómo detectan el N+1? | Se cuentan los SELECT al cargar un catálogo con varias herramientas. La carga de las relaciones en lote evita una consulta adicional por fila. Abrir backend/repositories/herramientas.py y buscar n_plus_1 en backend/tests/api/test_disponibilidad.py. |
| ¿Alcanza con ocultar el botón de administración? | Un cliente puede llamar directamente al endpoint. GET /usuarios exige permiso en el servidor y devuelve 403 con la sesión de cliente. Ver backend/api/administracion.py. |
| ¿Cómo sabe el backend quién está llamando? | El login emite un JWT firmado con el correo en sub. La dependencia de autenticación verifica el token antes de resolver el usuario y sus permisos. Ver backend/api/login.py y backend/services/jwt.py. |

## Evidencia y plan B

El 7/12 se ejecutó un recorrido técnico con FastAPI, el seed de demostración y una base SQLite temporal. Tomó 17 segundos, incluida la generación de las capturas. Las imágenes muestran respuestas reales de la API. Si Docker falla en la mesa, abrirlas en este orden y usar el mismo guion.

1. [Cliente · solicitud creada y acceso administrativo denegado](defensa/cliente.png)
2. [Propietario · confirmación, entrega y devolución del mismo alquiler](defensa/propietario.png)
3. [Administración · listado de pendientes y validación](defensa/administracion.png)

El equipo tiene pendiente el ensayo oral completo. Cuando estén integradas #47 y #49, recorrer el guion entre los cuatro, medir desde la presentación hasta el cierre y registrar aquí la duración real, los desvíos por bloque y los ajustes acordados.
