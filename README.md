# Herramientas Ya

[![CI](https://github.com/Alanv3514/HerramientasYa-ProgIV-TPFinal/actions/workflows/ci.yml/badge.svg)](https://github.com/Alanv3514/HerramientasYa-ProgIV-TPFinal/actions/workflows/ci.yml)

Sistema de gestión de alquiler de herramientas para prácticas de estudiantes. Proyecto final de Programación IV (UTN, Tecnicatura Universitaria en Programación, 2026).

Los estudiantes de carreras técnicas necesitan herramientas y equipos para sus trabajos prácticos (multímetros, soldadores, osciloscopios, kits de Arduino, calibres, taladros), muchas veces solo para una materia o una entrega. Otros estudiantes y egresados ya tienen esos equipos guardados y sin uso. En Herramientas Ya los publican para alquilarlos por día, y quien los necesita para una práctica los alquila a menor costo que comprarlos.

El sistema gestiona las publicaciones, las reservas por fecha, el cálculo del costo y del depósito, el recargo por atraso, las calificaciones y el registro de cada operación. El cobro y la entrega se acuerdan entre las partes por fuera de la plataforma (por ejemplo, en la facultad); no hay pasarela de pagos.

### Usuarios

- **ADMIN:** valida que quienes se registran sean estudiantes o egresados (carrera y legajo), gestiona categorías y carreras, y modera publicaciones y usuarios.
- **PROPIETARIO:** publica sus herramientas con precio por día y las carreras o materias para las que sirven, acepta o rechaza solicitudes y registra la entrega y la devolución.
- **CLIENTE:** busca herramientas disponibles para su práctica, solicita alquileres por rango de fechas y consulta su historial.

Un mismo usuario puede ser propietario y cliente. Solo los usuarios validados por el ADMIN pueden publicar o alquilar.

### Dónde está cada cosa

| Qué | Dónde |
| --- | --- |
| La aplicación publicada (sin datos de demo: hay que registrarse) | <https://herramientas-ya.vercel.app> |
| Documentación de la API (Swagger) | <http://localhost:8000/docs>, con el proyecto levantado |
| Propuesta aprobada | [`docs/propuesta.txt`](docs/propuesta.txt) |
| Requisitos, reglas de negocio, modelo de datos y API | [`docs/requisitos.md`](docs/requisitos.md) |
| Qué test cubre cada regla de negocio | [`docs/tests.md`](docs/tests.md) |
| Consultas del catálogo y paginación | [`docs/rendimiento.md`](docs/rendimiento.md) |
| Revisión de usabilidad, accesibilidad y responsive | [`docs/usabilidad.md`](docs/usabilidad.md) |
| Auditoría de la estructura según la cátedra | [`docs/auditoria-catedra.md`](docs/auditoria-catedra.md) |
| Manual de usuario, por rol y con capturas | [`docs/manual-usuario.md`](docs/manual-usuario.md) |
| Informe del proyecto | [`docs/informe.md`](docs/informe.md) |
| Guion de la defensa | [`docs/defensa.md`](docs/defensa.md) |
| Presentación de la defensa: abrir en el navegador, ← → para avanzar, F para pantalla completa y Ctrl+P para exportarla a PDF | [`docs/presentacion/index.html`](docs/presentacion/index.html) |
| Documentación de estudio: cada archivo, el recorrido de un pedido y los temas de la cátedra | [`docs/estudio.md`](docs/estudio.md) |
| Cómo desplegarla | [`docs/despliegue-vercel.md`](docs/despliegue-vercel.md) |

## Integrantes

- Federico Saenz
- Santiago Ansa
- Manuel Almarante
- Eric Alan Vinzón

## Cómo se levanta

Con [Docker Desktop](https://www.docker.com/products/docker-desktop/) abierto, desde la raíz del repo:

```bash
cp .env.example .env
# Completá JWT_SECRET_KEY en .env con una clave larga, y si querés un ADMIN propio, ADMIN_EMAIL y ADMIN_PASSWORD.
# Una clave larga se genera, por ejemplo, con:
#   python -c "import secrets; print(secrets.token_hex(32))"
docker compose up --build
```

| Servicio | Qué es | Dirección |
| --- | --- | --- |
| `web` | Frontend (build de Vite servido con nginx) | <http://localhost:5174> |
| `api` | Backend FastAPI | <http://localhost:8000/docs> |
| `mailpit` | Atrapa los emails que manda la API, como el de restablecer la contraseña | <http://localhost:8025> |
| `db` | PostgreSQL 16 | Solo dentro de Docker: `docker compose exec db psql -U herramientas` |

### Usuarios de prueba

Con `SEED_DEMO=true` (así viene en `.env.example`), la primera vez se cargan 22 herramientas, alquileres en todos los estados y calificaciones. El catálogo muestra 21: la última está inactiva y solo la ve su dueño, `propietario2`. La contraseña de todos es **`demo1234`**:

| Email | Quién es | Para mostrar |
| --- | --- | --- |
| `admin@example.com` | ADMIN | En Administración: abrir la constancia de `pendiente` y validarlo o pedirle otra, suspender usuarios, ocultar publicaciones, y categorías y carreras |
| `propietario1@example.com` | Propietaria | Un alquiler atrasado para devolver con recargo |
| `propietario2@example.com` | Propietario | Dos solicitudes superpuestas: al confirmar una, la otra se rechaza |
| `cliente1@example.com` | Cliente | Un alquiler para calificar y otro para cancelar |
| `cliente2@example.com` | Cliente | Una devolución con recargo en el historial |
| `pendiente@example.com` | Cliente sin validar | Puede buscar, pero no alquilar. Tiene una constancia ficticia; si el ADMIN pide otra, la sube desde Mi perfil |

Las herramientas de la demo no traen fotos: se ven con una ilustración. Para mostrar las fotos, como `propietario1` entrá a Mis publicaciones → Editar y subí hasta tres (JPG, PNG o WEBP, de 10 MB como máximo).

Si la base ya existía, `docker compose down -v` la vacía y los datos se cargan de nuevo. **No lo actives en un sitio público:** la contraseña del ADMIN está a la vista.

### Comandos útiles

- **Apagar:** `docker compose down`. Los datos quedan en el volumen `pgdata`.
- **Empezar con la base vacía:** `docker compose down -v`. Hace falta cuando una tarjeta cambia columnas de una tabla que ya existe, porque las tablas se crean al iniciar pero no se modifican.
- **Desarrollar sin Docker:** ver [`backend/README.md`](backend/README.md) y [`frontend/README.md`](frontend/README.md).
- **Puerto 8000 o 5174 ocupado:** si otra app usa el puerto, el navegador le habla a ella y el error que aparece es de CORS. Cerrala antes de levantar.

### Pantallas

| Pantalla | Ruta | Quién |
| --- | --- | --- |
| Inicio, catálogo con filtros y detalle con disponibilidad | `/`, `/herramientas`, `/herramientas/:id` | Cualquiera |
| Perfil público de un usuario: reputación y publicaciones | `/usuarios/:id` | Cualquiera |
| Ingresar y registrarse | `/login`, `/registro` | Sin sesión |
| Restablecer la contraseña: pedir el link y elegir una nueva | `/recuperar-contrasena`, `/restablecer` | Sin sesión |
| Mis alquileres: cancelar, ver el detalle y calificar | `/mis-alquileres` | Cliente |
| Mis publicaciones: publicar, editar, fotos y estado | `/mis-herramientas` | Propietario |
| Solicitudes: confirmar, rechazar, entregar y devolver | `/solicitudes` | Propietario |
| Historial e ingresos | `/historial` | Cliente y propietario |
| Mi perfil: datos, constancia, sumar un rol, cambiar la contraseña y mi reputación | `/perfil` | Con sesión |
| Administración: usuarios, categorías, carreras y publicaciones | `/admin` | ADMIN |

Un usuario sin validar puede buscar y ver, pero en lugar de los botones para alquilar o publicar ve un aviso.

## Arquitectura

Cada capa usa solo la de abajo. El frontend repite la misma idea que el backend.

```
FRONTEND (React + TypeScript)

  pages/  components/       lo que se ve: datos, formularios y botones
        │
  context/  hooks/          quién ingresó y qué puede hacer; cargando, error y datos
        │
  api/<recurso>.ts          una función por cada ruta de la API
        │
  api/client.ts             el único fetch: dirección, token y errores
        │
        │  HTTP + JSON, con el token JWT
        ▼
BACKEND (FastAPI + SQLModel)

  api/<recurso>.py          recibe el pedido y controla token y permisos
        │
  services/                 reglas de negocio y de quién es cada cosa
        │
  repositories/             consultas a la base
        │
  model/                    tablas
        │
        ▼
  PostgreSQL
```

Por ejemplo, para pedir un alquiler: `ToolDetailPage` llama a `solicitarAlquiler()`, que hace `POST /alquileres`. El router controla el permiso, `AlquilerService` aplica las reglas (fechas, disponibilidad, costo) y `AlquilerRepository` lo guarda.

- **Seguridad:** la interfaz oculta lo que un usuario no puede hacer, pero eso es comodidad. El control lo hace siempre la API: token, permiso del rol y dueño del recurso.
- **Pruebas:** el backend tiene tests de cada ruta y de cada regla de negocio ([`docs/tests.md`](docs/tests.md)). En cada pull request, GitHub Actions corre los tests, el lint y el build.

## Decisiones y diferencias con el código de la cátedra

Seguimos la forma en que se dio cada tecnología. Donde nos apartamos, fue por esto:

| En la cátedra | En este proyecto | Por qué |
| --- | --- | --- |
| Las reglas están en el router | Están en `services/`, y las de fechas y montos son funciones sin base de datos | Se prueban solas, y son muchas |
| La clave del JWT está en el código | Sale de `.env`, que no se sube | Con la clave, cualquiera podría firmar un token |
| Cualquier sitio puede llamar a la API | Solo el frontend | Otras páginas no pueden leer sus respuestas desde el navegador |
| Los montos son `int` | Son `Decimal` | Hay centavos, y `float` redondea mal |
| La sesión se arma con varios pedidos | Con uno solo, `GET /me` | Menos espera al entrar |
| Los permisos son textos sueltos | Son constantes, iguales en los dos lados | Un error de tipeo se detecta al compilar |
| Mensajes en inglés | En español | Los lee quien usa el sistema |
| Toda ruta privada lleva `permission_check` | Las de los datos propios (`/me…`, mis alquileres) solo piden sesión | Son de cualquier usuario; el servicio filtra por el usuario del token (`RNF-03`), y un test controla la lista |
| Reglas y validaciones fuera del router | El router valida `desde` y `hasta` juntos y aplica el límite de intentos | Lo primero es validación de entrada (422); lo segundo depende de la IP, que solo conoce la capa HTTP |

El detalle de cada desvío, corregido o mantenido, está en [`docs/auditoria-catedra.md`](docs/auditoria-catedra.md).

Otras decisiones:

- **No hay pagos.** El sistema calcula y registra los montos, pero el cobro se acuerda entre las partes.
- **Nada se borra del historial.** Una herramienta se da de baja pasándola a inactiva.
- **«Hoy» es el día de Argentina,** aunque el servidor esté en otro huso horario. Si no, una devolución a la noche pagaría un día de recargo.
- **Las tablas se crean al iniciar, sin migraciones.** Alcanza para este trabajo; si cambia una tabla, hay que recrear la base.

## Cómo trabajamos

Cada tarea es una tarjeta del tablero de GitHub, con su rama y su pull request. Las reglas están en [`docs/gestion/como-trabajamos.md`](docs/gestion/como-trabajamos.md).

### Uso de IA

Usamos [Claude Code](https://claude.com/claude-code) para planificar, escribir y revisar código, correr las pruebas y mantener el tablero. Trabaja con instrucciones que están en el repo:

- [`CLAUDE.md`](CLAUDE.md): las reglas del proyecto (arquitectura, seguridad, estilo y forma de trabajo).
- [`.claude/skills/`](.claude/skills/): una guía por tecnología, armada a partir del material de la cátedra, para que el código salga como se enseñó. Otras ordenan el ciclo de cada tarjeta.

La regla del equipo es que quien entrega una tarjeta entiende el código y puede explicarlo.
