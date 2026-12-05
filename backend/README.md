# Backend

GET /usuarios lista estudiantes con carrera y legajo. Admite estado, offset y limit. PATCH /usuarios/{id}/estado recibe estado y motivo (obligatorio al suspender o reactivar); devuelve 204. Ambas rutas requieren los permisos de administración. Se aceptan también las rutas /users documentadas en los requisitos.

`POST /alquileres/{id}/confirmar`, `/rechazar` y `/entregar` corresponden al propietario. El cliente usa `/cancelar` desde SOLICITADO o CONFIRMADO. Devuelven 204 y registran la transición.

API de Herramientas Ya con FastAPI y SQLModel, en capas, como la API `clase-1-sqlmodel` de la cátedra.

| Carpeta | Qué va |
| --- | --- |
| `model/` | Tablas de SQLModel |
| `repositories/` | Acceso a datos y conexión a la base (`database.py`) |
| `services/` | Reglas de negocio (`RN-xx`), en funciones puras con su test |
| `api/` | Routers, y en `api/model/` los `Request` y `Response` |
| `tests/` | pytest con SQLite en memoria |

- **Cómo se escribe:** skills `/fastapi-sqlmodel`, `/sqlmodel-relaciones`, `/jwt-permisos` y `/pytest-api`.
- **Variables:** se leen del `.env` de la raíz del repo (ver `.env.example`).

## Cómo se levanta

Con Python 3.12, desde `backend/`:

```bash
python -m venv .venv
.venv\Scripts\activate          # Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
```

Sin Python instalado, [uv](https://docs.astral.sh/uv/) lo baja solo para el proyecto: `uv venv --python 3.12` y `uv pip install -r requirements.txt`.

Copiá `.env.example` (en la raíz del repo) como `.env` y completá `JWT_SECRET_KEY`. Para desarrollar sin Docker, poné `DB_ENGINE=sqlite`. Después:

```bash
uvicorn main:app --reload       # http://localhost:8000/docs
pytest --cov=services --cov=api --cov=repositories --cov-report=term-missing
ruff check .
```

`GET /health` responde `{"status": "ok"}` cuando la API está arriba.

Con Docker (`docker compose up --build` desde la raíz) la API usa PostgreSQL. El puerto de la base no se publica, así que fuera de Docker se desarrolla con SQLite. Antes de entregar, la prueba de integración se hace con Docker, contra PostgreSQL.
`POST /auth/register` registra un estudiante con nombre, apellido, email, password, telefono, carrera_id, legajo y roles. Devuelve 201 con el id. Requiere el catálogo de carreras de la #10.
`POST /auth/login` recibe un JSON con email y password. Devuelve msg y token. Para rutas protegidas, enviá el token en el encabezado Authorization como Bearer.
`GET /me` devuelve el perfil y los permisos con el token del login. `PATCH /me` acepta nombre, apellido y teléfono (campo telefono). `POST /me/roles` acepta {"rol":"CLIENTE"} o {"rol":"PROPIETARIO"}. Ambas escrituras devuelven 204.
`POST /alquileres` recibe herramienta_id, fecha_inicio y fecha_fin y devuelve el id (201). Las partes consultan el detalle en `GET /alquileres/{id}`.
`POST /alquileres/{id}/devolver` registra la devolución en la fecha del servidor, sin cuerpo. El propietario validado de la herramienta puede finalizar un alquiler EN_CURSO. Devuelve 200 con dias_atraso, recargo, deposito_devuelto y deuda, calculados con los montos guardados al solicitar.

GET /alquileres requiere token y el parámetro como=cliente o como=propietario. Admite estado, offset y limit (1 a 100). Cada fila contiene herramienta y otra_parte con id y nombre, y `calificado`: si quien mira ya calificó ese alquiler.

`POST /alquileres/{id}/calificaciones` recibe `puntaje` (1 a 5) y `comentario` opcional. Cada parte califica a la otra una sola vez, con el alquiler FINALIZADO. `GET /usuarios/{id}/reputacion` es pública: promedio y cantidad como propietario y como cliente, y las últimas 5 reseñas.

`GET /me/historial?como=propietario|cliente` devuelve los alquileres finalizados y el total de ingresos o de gastos (costo más recargo, sin el depósito). `GET /herramientas/{id}/historial` da lo mismo para una herramienta, solo a su dueño. Las dos admiten `offset` y `limit`.
