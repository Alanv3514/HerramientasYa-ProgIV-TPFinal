# Despliegue en Vercel

La demo pública es un proyecto de Vercel con dos servicios, definidos en [`vercel.json`](../vercel.json). La base es PostgreSQL en [Neon](https://neon.tech). Docker Compose sigue siendo la forma de trabajar en local.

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
   | `ADMIN_EMAIL` | El email del ADMIN de producción |
   | `ADMIN_PASSWORD` | Su contraseña, como secreto (`--sensitive`). Cambiarla en la variable no cambia la de un ADMIN que ya existe |
   | `WEB_URL` | `https://<proyecto>.vercel.app`: arma el link del email para restablecer la contraseña |
   | `SMTP_HOST`, `SMTP_PORT`, `SMTP_USER`, `SMTP_FROM` | El servidor de email. Con Gmail: `smtp.gmail.com`, `587`, la cuenta y `Herramientas Ya <la cuenta>` |
   | `SMTP_PASSWORD` | Con Gmail, una contraseña de aplicación (no la de la cuenta), como secreto (`--sensitive`) |

   Sin `SMTP_HOST`, la API no manda el email de restablecer la contraseña y lo avisa en el log.

   `CORS_ORIGIN` no hace falta: la web y la API comparten dominio.
4. `vercel deploy`. Ojo: el **primer** deploy de un proyecto nuevo va a producción. Al iniciar, la API crea las tablas, carga roles, permisos y carreras, y crea el ADMIN de `ADMIN_EMAIL` si todavía no existe. **No configures `SEED_DEMO`:** crearía un ADMIN con una contraseña conocida.
5. Probar `https://<proyecto>.vercel.app/api/health` y la web.

**Después:** con el repo conectado, cada push a una rama genera una vista previa, protegida con login de Vercel, y cada merge a `main` publica en producción. `.vercelignore` evita que `vercel deploy` suba el `.env`.

**Dependencias de Python:** Vercel instala desde `backend/requirements.txt`. No agregues un `pyproject.toml` en `backend/`: Vercel le daría prioridad y, sin dependencias listadas, la API no arrancaría. La configuración de ruff está en `ruff.toml`, la de pytest en `pytest.ini` y la versión de Python en `.python-version`.

**Limitaciones de la demo**

- **Fotos:** las funciones de Vercel no tienen disco persistente, por eso las fotos se guardan en la base (#42) y la API las sirve en `GET /fotos/{archivo}`.
- **Swagger:** `/api/docs` no carga, porque busca `/openapi.json` fuera de `/api`. Para ver la documentación de la API, usá Docker.
