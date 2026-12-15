# Backend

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

Con Docker (`docker compose up --build` desde la raíz) la API usa PostgreSQL. El puerto de la base no se publica, así que fuera de Docker se desarrolla con SQLite. Antes de entregar, la prueba de integración se hace con Docker, contra PostgreSQL.

## Rutas

La lista completa, para probarlas, está en <http://localhost:8000/docs>. El contrato está en [`docs/requisitos.md`](../docs/requisitos.md), sección 7. Lo que no se deduce del nombre:

| Ruta | A tener en cuenta |
| --- | --- |
| `GET /health` | Responde `{"status": "ok"}` cuando la API está arriba |
| `GET /herramientas` | Pública. Con `propietario=<id>`, lo que publica esa persona, con las mismas reglas del catálogo (#144). El total de resultados con esos filtros va en el encabezado `X-Total-Count`, expuesto en CORS. Cada herramienta trae `reputacion_propietario` (también el detalle) |
| `POST /auth/register` | `multipart/form-data`: los datos y el archivo `constancia` (PDF, JPG, PNG o WEBP, hasta 10 MB), que es obligatorio. El usuario queda `PENDIENTE` hasta que lo valida el ADMIN |
| `GET /me/constancia`, `PUT /me/constancia` | Ver la propia constancia y, solo con la cuenta `PENDIENTE`, subir otra (campo `constancia`). Se responde con `Cache-Control: no-store` |
| `GET /usuarios/{id}/constancia`, `POST /usuarios/{id}/constancia/rechazo` | Solo ADMIN. Pedir otra lleva `{"motivo": "..."}`; la cuenta sigue `PENDIENTE` y el usuario ve el motivo en `GET /me` |
| `POST /auth/login` | Devuelve el token. En las rutas privadas va en el encabezado `Authorization: Bearer <token>` |
| `POST /auth/password/olvido`, `POST /auth/password/restablecer` | Públicas (#129). La primera siempre responde 202 con el mismo mensaje y manda el email con el link (`WEB_URL/restablecer?token=...`) por el SMTP del `.env`; 5 pedidos cada 15 minutos por IP. La segunda recibe `{"token", "password"}` y devuelve un token, como el login |
| `PUT /me/password` | `{"actual", "nueva"}`, 204. Si la actual no coincide, 400 |
| `GET /me`, `PATCH /me`, `POST /me/roles` | El perfil trae los permisos y `constancia` (fecha y motivo de rechazo, sin el archivo). Solo se editan nombre, apellido y teléfono. Se puede sumar el rol `CLIENTE` o `PROPIETARIO` |
| `GET /usuarios`, `PATCH /usuarios/{id}/estado` | Solo ADMIN. El motivo es obligatorio al suspender o reactivar. También responden en `/users` |
| `GET /alquileres?como=cliente\|propietario` | Solo los propios. `calificado` dice si quien mira ya calificó. `reputacion_otra_parte`: el cliente como cliente, o el propietario como propietario |
| `POST /alquileres/{id}/confirmar`, `/rechazar`, `/entregar`, `/devolver` | Las hace el propietario. Devolver no lleva cuerpo: usa la fecha de hoy y responde el recargo, el depósito y la deuda |
| `POST /alquileres/{id}/cancelar` | La hace el cliente, antes de retirar la herramienta |
| `POST /alquileres/{id}/calificaciones` | Una vez por parte, con el alquiler `FINALIZADO` |
| `POST /herramientas` | `multipart/form-data` (#143): los datos (una entrada `carreras` por carrera) y de 1 a 3 archivos en `fotos`. Sin fotos o con más de 3, 422; si una no es válida, 400 y no se crea nada |
| `POST /herramientas/{id}/fotos`, `DELETE /herramientas/{id}/fotos/{foto_id}` | Solo el dueño. La única foto no se borra (409). `multipart/form-data` con el campo `archivo`: JPG, PNG o WEBP (se mira el contenido), hasta 10 MB y 3 por herramienta |
| `GET /fotos/{archivo}` | Pública. Las fotos se guardan en la base; el catálogo y el detalle traen sus `url` en orden |
| `PATCH /herramientas/{id}/moderacion`, `GET /moderacion/herramientas` | Solo ADMIN. Ocultar pide motivo; al volver a mostrarla, el motivo se borra |
| `GET /usuarios/{id}/reputacion` | Pública: nombre y apellido (sin contacto), promedio por rol y las últimas 5 reseñas |
| `GET /me/historial?como=cliente\|propietario`, `GET /herramientas/{id}/historial` | El total es costo más recargo, sin el depósito |
