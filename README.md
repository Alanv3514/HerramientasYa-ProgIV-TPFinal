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

## Integrantes

- Federico Saenz
- Santiago Ansa
- Manuel Almarante
- Eric Alan Vinzón

## Propuesta

La propuesta enviada a la cátedra está en [`docs/propuesta.txt`](docs/propuesta.txt): problema que resuelve, usuarios, funcionalidades principales y reglas de negocio.

El detalle técnico (requisitos, reglas de negocio, modelo de datos, API, pantallas y gestión) está en [`docs/requisitos.md`](docs/requisitos.md).

## Cómo se levanta

Con [Docker Desktop](https://www.docker.com/products/docker-desktop/) abierto, desde la raíz del repo:

```bash
cp .env.example .env
# Completá JWT_SECRET_KEY en .env con una clave larga, por ejemplo:
#   python -c "import secrets; print(secrets.token_hex(32))"
docker compose up --build
```

| Servicio | Qué es | Dirección |
| --- | --- | --- |
| `web` | Frontend (build de Vite servido con nginx) | <http://localhost:5174> |
| `api` | Backend FastAPI | <http://localhost:8000/docs> |
| `db` | PostgreSQL 16 | Solo dentro de Docker: `docker compose exec db psql -U herramientas` |

### Usuarios de prueba

Con `SEED_DEMO=true` (así viene en `.env.example`), la primera vez se cargan 22 herramientas, alquileres en todos los estados y calificaciones. La contraseña de todos es **`demo1234`**:

| Email | Quién es | Para mostrar |
| --- | --- | --- |
| `admin@example.com` | ADMIN | Validar a `pendiente`, categorías y carreras |
| `propietario1@example.com` | Propietaria | Un alquiler atrasado para devolver con recargo |
| `propietario2@example.com` | Propietario | Dos solicitudes superpuestas: al confirmar una, la otra se rechaza |
| `cliente1@example.com` | Cliente | Un alquiler para calificar y otro para cancelar |
| `cliente2@example.com` | Cliente | Una devolución con recargo en el historial |
| `pendiente@example.com` | Cliente sin validar | Puede buscar, pero no alquilar |

Si la base ya existía, `docker compose down -v` la vacía y los datos se cargan de nuevo. **No lo actives en un sitio público:** la contraseña del ADMIN está a la vista.

### Comandos útiles

- **Apagar:** `docker compose down`. Los datos quedan en el volumen `pgdata`.
- **Empezar con la base vacía:** `docker compose down -v`. Hace falta cuando una tarjeta cambia columnas de una tabla que ya existe, porque las tablas se crean al iniciar pero no se modifican.
- **Desarrollar sin Docker:** ver [`backend/README.md`](backend/README.md) y [`frontend/README.md`](frontend/README.md).
- **Puerto 8000 o 5174 ocupado:** si otra app usa el puerto, el navegador le habla a ella y el error que aparece es de CORS. Cerrala antes de levantar.

## Demo en Vercel

La demo pública es un proyecto de Vercel con dos servicios, definidos en [`vercel.json`](vercel.json). La base es PostgreSQL en [Neon](https://neon.tech). Docker Compose sigue siendo la forma de trabajar en local.

| Ruta pública | Servicio | Qué recibe |
| --- | --- | --- |
| `/api/...` | `backend` (FastAPI, desde `backend/`) | La ruta sin `/api`: `/api/health` llega como `/health`, igual que en Docker |
| Todo lo demás | `frontend` (Vite, desde `frontend/`) | Los archivos del build. Cualquier otra ruta devuelve `index.html` para React Router |

El navegador llama a la API en el mismo dominio, así que no hay CORS entre servicios.

**Primera vez** (con la [CLI de Vercel](https://vercel.com/docs/cli), 48.1.8 o más nueva):

1. `vercel login` y, desde la raíz, `vercel link`. Crea el proyecto y lo conecta al repo de GitHub.
2. `vercel integration add neon --meta region=iad1 --meta auth=false`: crea la base y carga `DATABASE_URL`. No hace falta cambiarle el esquema, porque el backend pasa `postgresql://` a `postgresql+psycopg://`.
3. Cargá estas variables en Production y en Preview (`vercel env add <NOMBRE> -e production`):

   | Variable | Valor |
   | --- | --- |
   | `DB_ENGINE` | `postgresql` |
   | `JWT_SECRET_KEY` | Una clave nueva, distinta de la de tu `.env`, como secreto (`--sensitive`) |
   | `VITE_API_URL` | `/api` (se usa al compilar el frontend) |

   `CORS_ORIGIN` no hace falta: la web y la API comparten dominio.
4. `vercel deploy`. Ojo: el **primer** deploy de un proyecto nuevo va a producción. Al iniciar, la API crea las tablas y carga roles y permisos.
5. Probar `https://<proyecto>.vercel.app/api/health` y la web.

**Después:** con el repo conectado, cada push a una rama genera una vista previa, protegida con login de Vercel, y cada merge a `main` publica en producción. `.vercelignore` evita que `vercel deploy` suba el `.env`.

**Dependencias de Python:** Vercel instala desde `backend/requirements.txt`. No agregues un `pyproject.toml` en `backend/`: Vercel le daría prioridad y, sin dependencias listadas, la API no arrancaría. La configuración de ruff está en `ruff.toml`, la de pytest en `pytest.ini` y la versión de Python en `.python-version`.

**Limitaciones de la demo**

- **Fotos:** las funciones de Vercel no tienen disco persistente, así que las fotos no se pueden guardar en la demo. Dónde guardarlas se decide con la #42.
- **Swagger:** `/api/docs` no carga, porque busca `/openapi.json` fuera de `/api`. Para ver la documentación de la API, usá Docker.

## Cómo trabajamos

- Tablero: GitHub Project «Herramientas Ya». Cada tarjeta es un issue; la guía está fijada en el issue #1 y en [`docs/gestion/como-trabajamos.md`](docs/gestion/como-trabajamos.md).
- Claude Code: [`CLAUDE.md`](CLAUDE.md) y las skills de [`.claude/skills/`](.claude/skills/). Hay una por cada tecnología que dio la cátedra y otras para el ciclo de cada tarjeta.

## Tecnologías

- **Backend:** FastAPI, SQLModel, autenticación con JWT, roles y permisos, tests con pytest.
- **Frontend:** React, TypeScript y Vite.
