# Herramientas Ya — Informe del proyecto

**Programación IV · Tecnicatura Universitaria en Programación · UTN · 2026**

Integrantes: Federico Saenz, Santiago Ansa, Manuel Almarante y Eric Alan Vinzón.

Repositorio: <https://github.com/Alanv3514/HerramientasYa-ProgIV-TPFinal> · Demo: <https://herramientas-ya.vercel.app>

---

## 1. Problema

Los estudiantes de carreras técnicas necesitan herramientas para sus trabajos prácticos: multímetros, soldadores, osciloscopios, calibres o taladros. Muchos las usan solo durante una materia o para una entrega, y comprarlas es caro. Al mismo tiempo, otros estudiantes y egresados tienen esos equipos guardados y sin uso.

## 2. Solución

Herramientas Ya es un sistema web para alquilar herramientas por día entre estudiantes y egresados de la UTN:

- quien tiene una herramienta la publica con su precio por día, el depósito en garantía y las carreras para las que sirve;
- quien la necesita la busca por categoría, carrera, precio, palabra clave y fechas, y pide el alquiler;
- el sistema controla la disponibilidad, calcula el costo y el recargo por atraso, y registra cada operación;
- al terminar, las dos partes se califican, y la reputación queda a la vista en las publicaciones y las solicitudes;
- un administrador valida que cada usuario sea de la comunidad UTN, con la constancia que sube al registrarse, y modera usuarios y publicaciones.

El sistema registra montos y depósitos, pero el cobro y la entrega se acuerdan entre las partes, por ejemplo en la facultad. No tiene pasarela de pagos.

## 3. Alcance

Coincide con la [propuesta aprobada](propuesta.txt). Tres roles, y un mismo usuario puede ser cliente y propietario:

| Rol | Qué hace |
| --- | --- |
| ADMIN | Valida o suspende usuarios con su constancia, gestiona categorías y carreras, y oculta publicaciones |
| PROPIETARIO | Publica herramientas con fotos, confirma o rechaza solicitudes, y registra la entrega y la devolución |
| CLIENTE | Busca, pide alquileres por rango de fechas, cancela antes de retirar y califica |

Respecto de la propuesta, se sumaron:
- la constancia de alumno regular o de egreso (#130);
- restablecer la contraseña por email (#129);
- un ADMIN por defecto configurado desde `.env` (#132).

No están en el alcance: pagos, notificaciones en tiempo real y una app móvil. La web es responsive y se usa desde el celular.

## 4. Requisitos

El detalle completo está en [`requisitos.md`](requisitos.md). Resumen:

**Funcionales (RF-01 a RF-26)**

| Grupo | Requisitos |
| --- | --- |
| Usuarios y autenticación | Registro con constancia (RF-01), login con JWT (RF-02), perfil (RF-03), validación por el ADMIN (RF-04), suspensión (RF-05), restablecer y cambiar la contraseña (RF-25), ADMIN por defecto (RF-26) |
| Categorías y carreras | ABM de categorías (RF-06) y de carreras (RF-24) |
| Herramientas | Publicar (RF-07), fotos (RF-08), editar y cambiar estado (RF-09), baja lógica (RF-10), mis herramientas (RF-11) |
| Búsqueda | Catálogo paginado (RF-12), filtros por categoría, carrera, precio, texto y fechas (RF-13), detalle con fechas ocupadas (RF-14) |
| Alquileres | Solicitar (RF-15), ciclo de vida (RF-16), registro de cada cambio de estado (RF-17), devolución con recargo (RF-18), mis alquileres (RF-19) |
| Calificaciones | Calificar (RF-20) y reputación (RF-21) |
| Historial y moderación | Historial con ingresos o gastos (RF-22) y moderación de publicaciones (RF-23) |

**Reglas de negocio (RN-01 a RN-11)**

- No se alquila la herramienta propia, ni una inactiva, oculta o de un propietario sin validar.
- Las fechas van de hoy en adelante, con un máximo de 30 días.
- No se aceptan rangos superpuestos con un alquiler confirmado o en curso, con fechas inclusivas.
- El costo es días × precio por día, y se congela al solicitar.
- Al confirmar un alquiler, las solicitudes superpuestas se rechazan solas.
- El recargo por atraso se descuenta del depósito; si lo supera, queda como deuda.
- Solo se cancela antes de `EN_CURSO`, y solo se califica un alquiler `FINALIZADO`, una vez por parte.
- Una herramienta con alquileres vigentes no se puede desactivar.

Cada regla está en `backend/services/` y tiene su test ([`tests.md`](tests.md)).

**No funcionales (RNF-01 a RNF-14)**

| Grupo | Requisitos |
| --- | --- |
| Seguridad | bcrypt (RNF-01), JWT con la clave en `.env` (RNF-02), permiso y propiedad del recurso en el backend (RNF-03), archivos validados por su contenido (RNF-04), CORS restringido (RNF-05), límite de intentos (RNF-06) |
| Rendimiento | Paginación (RNF-07), filtros en SQL con índices (RNF-08), sin N+1 (RNF-09) |
| Usabilidad | Mensajes en español y estados de carga (RNF-10), confirmación de acciones irreversibles (RNF-11), responsive (RNF-12) |
| Calidad | Tests con 70 % o más de cobertura en `services/` (RNF-13), lint y CI que bloquea el merge (RNF-14) |

## 5. Arquitectura

Monorepo con `backend/`, `frontend/`, `docs/` y `docker-compose.yml`.

### Backend: FastAPI y SQLModel, en capas

Sigue el orden de la API `clase-1-sqlmodel` de la cátedra. Cada capa usa solo la de abajo:

| Capa | Carpeta | Qué hace |
| --- | --- | --- |
| Router | `api/` | Recibe el pedido, exige el token (`@protected`) y el permiso (`permission_check`), y traduce las excepciones a códigos HTTP |
| Modelos de la API | `api/model/` | `CreateXRequest`, `GetXResponse`… Validan la entrada (422) y filtran la salida, por ejemplo para no devolver `password_hash` |
| Servicio | `services/` | Una interfaz `ABC` y su implementación. Aplica las reglas de negocio y controla la propiedad del recurso |
| Reglas puras | `services/reglas_*.py` | Fechas, costos, recargo y archivos: funciones sin base de datos, que se prueban solas |
| Repositorio | `repositories/` | Las consultas a la base, con `select` de SQLModel. Es el único lugar con SQL |
| Modelo | `model/` | Las tablas (`XBase` de negocio y `X` de base de datos) |
| Dependencias | `dependencies.py` | Une las capas con `Depends`, como en la cátedra |

Los servicios no conocen HTTP: lanzan errores del dominio (`ReglaDeNegocioError`, `NoEsDuenioError`…), y `main.py` los traduce a 400, 403, 404 o 409 en un solo lugar.

### Frontend: React, TypeScript y Vite

Sigue los pasos 0 a 13 de la guía de React de la cátedra:

| Capa | Carpeta | Qué hace |
| --- | --- | --- |
| Cliente HTTP | `api/client.ts` | El único `fetch`: dirección de la API, token, errores y sesión vencida |
| Funciones por ruta | `api/<recurso>.ts` | Una función tipada por cada endpoint |
| Sesión | `context/` | `AuthContext`: el usuario, sus permisos y `can()` para mostrar u ocultar acciones |
| Datos | `hooks/useFetch.ts` | Cargando, error y datos de cada pantalla |
| Pantallas y componentes | `pages/`, `components/` | Lo que se ve. Las rutas privadas cuelgan de `ProtectedRoute` |

Ocultar un botón es experiencia de usuario, no seguridad: el control real lo hace la API.

### Despliegue

- **Local y mesa:** `docker compose up --build` levanta cuatro servicios:
  - `db`: PostgreSQL 16;
  - `api`: FastAPI;
  - `web`: el build de Vite con nginx;
  - `mailpit`: atrapa los emails.
- **Demo pública:** Vercel con PostgreSQL en Neon ([`despliegue-vercel.md`](despliegue-vercel.md)).
- **Tests:** SQLite en memoria.

## 6. Modelo de datos

```
usuario ──< usuario_rol >── rol ──< rol_permiso >── permiso
   ├──> carrera
   ├──── constancia (una por usuario)
   ├──< token_restablecimiento
   ├──< herramienta >── categoria
   │        ├──< herramienta_carrera >── carrera
   │        └──< foto_herramienta
   └──< alquiler (como cliente) >── herramienta
            ├──< historial_estado_alquiler
            └──< calificacion
```

| Relación | Tipo | Cómo está hecha |
| --- | --- | --- |
| usuario ↔ rol, rol ↔ permiso | N-N pura | Tablas de vínculo `usuario_rol` y `rol_permiso` con `link_model`, como `UserRole` en la cátedra |
| herramienta ↔ carrera | N-N pura | `herramienta_carrera`: una herramienta sirve para varias carreras |
| alquiler (cliente ↔ herramienta) | N-N con atributos | El alquiler es una entidad propia con fechas, montos y estado, como `Membership` en `guia-nn-group-membership.md` |
| usuario → herramienta, categoría → herramienta, herramienta → foto | 1-N | `Relationship` con `back_populates`, como en la cátedra |
| alquiler → historial de estados, alquiler → calificación | 1-N | Clave foránea; el repositorio los trae con un `join` |
| usuario → constancia | 1-1 | Clave foránea única |

Los montos son `Decimal`, nunca `float`. Las fotos y las constancias se guardan en la base (columna binaria), así funcionan igual en Docker y en Vercel, que no tiene disco persistente.

## 7. Seguridad

| Amenaza | Cómo se controla |
| --- | --- |
| Robo de contraseñas | bcrypt. Nunca se devuelven ni se registran en el log; los errores 422 de las rutas con contraseña no repiten lo recibido |
| Token falsificado | JWT firmado con una clave de `.env`, con vencimiento |
| Usuario sin permiso | `permission_check` por rol en cada ruta privada (403) |
| Operar datos ajenos cambiando el id en la URL | El servicio controla la propiedad: un propietario solo opera sus herramientas y un cliente solo sus alquileres (403) |
| Fuerza bruta | 5 intentos de login por IP cada 15 minutos; el mismo límite para pedir restablecer la contraseña |
| Otro sitio llamando a la API | CORS restringido al origen del frontend |
| Archivos maliciosos | Fotos y constancias validadas por su contenido, no por la extensión, con nombre generado y un tamaño máximo |
| Saber quién está registrado | Restablecer la contraseña responde lo mismo exista o no la cuenta |
| Robo del link de restablecimiento | Token aleatorio de un solo uso, que vence a los 30 minutos; en la base solo se guarda su hash |

## 8. Decisiones técnicas y diferencias con la cátedra

Seguimos la forma en que la cátedra dio cada tecnología. Los desvíos son a propósito:

| En la cátedra | En este proyecto | Por qué |
| --- | --- | --- |
| Las reglas están en el router | En `services/`, como funciones puras | Son once reglas y cada una se prueba sola |
| La clave del JWT está en el código | En `.env`, que no se sube | Con la clave, cualquiera firma un token |
| `allow_origins=["*"]` | Solo el frontend | RNF-05 |
| Montos `int` | `Decimal` | Hay centavos, y `float` redondea mal |
| Toda ruta privada con permiso | Las de los datos propios (`/me…`, mis alquileres) solo piden sesión | Son de cualquier usuario; el servicio filtra por el token |
| Mensajes en inglés | En español | Los lee el usuario final (RNF-10) |

Otras decisiones:

- Nada se borra del historial: una herramienta se da de baja pasándola a inactiva.
- «Hoy» es el día de Argentina, aunque el servidor corra en UTC.
- Las tablas se crean al iniciar, sin migraciones.

La auditoría de la estructura (#124) revisó cada capa contra el material de la cátedra. El detalle de cada desvío, corregido o mantenido, está en [`auditoria-catedra.md`](auditoria-catedra.md).

## 9. Pruebas

| Qué | Cómo |
| --- | --- |
| Reglas de negocio | Tests unitarios de las funciones puras (`tests/services/`): fechas, costos, recargo, constancias y tokens |
| Endpoints | Tests de integración con `TestClient` (`tests/api/`). Camino feliz y errores: 401 sin token, 403 sin permiso o sin ser el dueño, 404, 409 y 422 |
| Seguridad | Que toda ruta privada lleve `@protected`, que solo las de datos propios vayan sin permiso, CORS, límite de intentos y que ninguna respuesta lleve `password_hash` |
| Test de humo | `test_humo.py` recorre el flujo principal: registro con constancia, ingreso, alta de categoría, publicación, solicitud, confirmación, entrega, devolución y calificación |
| Base | SQLite en memoria con `StaticPool`, una base nueva por test, y fixtures con un usuario por rol, como en `testing-guide.md` |

**Resultado:** 324 tests en verde. La cobertura es del 98 % sobre `services/`, `api/` y `repositories/`, por encima del 70 % que pide RNF-13. Qué test cubre cada regla está en [`tests.md`](tests.md).

**CI:** GitHub Actions corre en cada pull request:
- en el backend, `ruff` y `pytest` con `--cov-fail-under=70`;
- en el frontend, `oxlint` y el build de TypeScript y Vite.

Si algo falla, el pull request no se integra.

Además, se revisaron a mano:
- la usabilidad, la accesibilidad y el responsive a 375 px ([`usabilidad.md`](usabilidad.md));
- el rendimiento de las consultas ([`rendimiento.md`](rendimiento.md)).

## 10. Gestión

- **Tablero:** GitHub Project «Herramientas Ya». Cada tarea es una tarjeta (issue) con área, módulo, prioridad, talle (S, M, L) e iteración. Las columnas son Backlog → Para hacer → En curso (máximo 2 por persona) → En revisión → Hecho.
- **Flujo:** una rama por tarjeta, Conventional Commits con la referencia al requisito, y pull request con CI en verde y squash merge a `main`, que está protegida. Las reglas están en [`gestion/como-trabajamos.md`](gestion/como-trabajamos.md).

### Cronograma

| Iteración | Fechas | Tarjetas | Foco |
| --- | --- | --- | --- |
| 1 | 25/11 al 30/11 | 18 | Estructura, Docker, CI, usuarios, login, tests base, diseño y despliegue |
| 2 | 1/12 al 6/12 | 21 | Catálogo, alquileres y su ciclo de vida, calificaciones, administración y pantallas principales |
| 3 | 7/12 al 11/12 | 24 | Pantallas restantes, fotos, revisiones de seguridad, rendimiento, usabilidad y cobertura, constancia, contraseña y auditoría |
| 4 | 12/12 al 16/12 | 5 | Informe, manual, documentación de estudio, presentación y ensayo de la defensa |

Se integraron 66 pull requests a `main`.

### Reparto y horas reales

Cuenta las tarjetas cerradas, según quién entregó el pull request. Las horas son las que cada integrante anotó al cerrar la tarjeta.

| Integrante | Tarjetas | Horas registradas | Principalmente |
| --- | --- | --- | --- |
| Federico Saenz | 6 | 6 h | Frontend: diseño base, ingreso y registro, catálogo, detalle y mis herramientas |
| Santiago Ansa | 14 | 5,5 h (3 tarjetas sin registrar) | Backend: usuarios, login, registro, reglas y ciclo de vida de los alquileres, validación, seguridad, rendimiento y cobertura |
| Manuel Almarante | 5 | 7 h | Backend: categorías, herramientas, catálogo con filtros, detalle y disponibilidad |
| Eric Alan Vinzón | 37 | 24 h | Estructura, Docker, CI, despliegue, sesión, calificaciones, historial, pantallas de alquileres y administración, fotos, constancia, contraseña y auditoría |

En la iteración 3, varias tarjetas asignadas a otros integrantes las terminó Alan: perfil, reputación, historial, panel de administración, fotos y usabilidad.

En esas tarjetas, las horas se registraron según el talle: S = 15 minutos, M = 30 minutos y L = 1 hora.

## 11. Uso de IA

Usamos Claude Code para planificar, escribir y revisar código, correr las pruebas y mantener el tablero. Trabaja con instrucciones que están en el repositorio:

- [`CLAUDE.md`](../CLAUDE.md) tiene las reglas del proyecto: arquitectura, reglas técnicas no negociables, estilo y forma de trabajo.
- [`.claude/skills/`](../.claude/skills/) tiene una guía por tecnología, armada a partir del material de la cátedra (FastAPI en capas, relaciones, JWT, pytest, PostgreSQL y Docker, React y diseño), para que el código salga como se enseñó. Otras skills ordenan el ciclo de cada tarjeta: iniciar, commitear, entregar y cerrar.

Las reglas del equipo:

- Los requisitos mandan sobre el código.
- La IA no inventa reglas de negocio: si algo es ambiguo, se pregunta.
- Los commits no llevan coautoría de la IA.
- Quien entrega una tarjeta entiende el código y puede explicarlo línea por línea en la defensa.

## 12. Pendientes y supuestos

- **Supuestos a confirmar por el grupo:** están en la sección 11 de `requisitos.md`:
  - recargo igual al precio por día;
  - máximo de 30 días;
  - calificación de 1 a 5.
- **También a confirmar:** el límite de 2 MB de la constancia (#130).
- **Pregunta abierta:** qué pasa con los alquileres `CONFIRMADO` o `EN_CURSO` de un propietario que se suspende. Hoy se rechazan solo sus solicitudes pendientes (RN-10).
- **Prueba integrada:** la prueba con Docker Compose y PostgreSQL de las últimas tarjetas queda para el ensayo general de la defensa (#50).

## 13. Cómo ejecutarlo

Desde la raíz, con `.env` copiado de `.env.example` y `JWT_SECRET_KEY` completa:

```bash
docker compose up --build
```

Quedan disponibles:
- la web en <http://localhost:5174>;
- la API en <http://localhost:8000/docs>;
- la bandeja de emails en <http://localhost:8025>.

Los usuarios de prueba están en el [README](../README.md#usuarios-de-prueba). El [manual de usuario](manual-usuario.md) explica cada tarea según el rol.

---

**Revisión del informe**

- [ ] Federico Saenz
- [ ] Santiago Ansa
- [ ] Manuel Almarante
- [ ] Eric Alan Vinzón
