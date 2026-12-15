# Documentación de estudio para la defensa

Sirve para que cada integrante pueda explicar el código línea por línea. Complementa el guion y las preguntas de [`defensa.md`](defensa.md) sin repetirlas: allá está qué mostrar en la mesa; acá, cómo funciona por dentro.

**Cómo estudiarlo:**
1. Leé el [recorrido de un pedido](#1-recorrido-completo-de-un-pedido) con el código abierto al lado.
2. Después, la tabla de tu módulo.
3. Por último, los [temas de la cátedra](#4-temas-de-la-cátedra-con-el-código-del-proyecto).

Para cada pregunta de las tablas, intentá responder antes de mirar el archivo.

---

## 1. Recorrido completo de un pedido

Ejemplo: **cliente1 pide el «Calibre digital» del 10 al 12**. Es el flujo con más capas y reglas.

### Ida: del botón a la base

| Paso | Archivo | Qué pasa |
| --- | --- | --- |
| 1 | `frontend/src/pages/ToolDetailPage.tsx` | Si `can(P.SOLICITAR_ALQUILERES)` da falso, el botón «Solicitar alquiler» ni se dibuja. Es solo experiencia de usuario: el control real viene en el paso 6 |
| 2 | `components/rentals/RentalRequestModal.tsx` | La ventana pide las fechas, muestra días × precio y el depósito, y al enviar llama a `onSubmit(fechaInicio, fechaFin)`. No conoce la API: se la pasa la página |
| 3 | `api/alquileres.ts` → `solicitarAlquiler()` | Una función por endpoint: `apiFetch<CreatedResponse>('/alquileres', { method: 'POST', body: {...} })` |
| 4 | `api/client.ts` → `responder()` | El único `fetch` del frontend. Pone `Content-Type: application/json` y `Authorization: Bearer <token>` (el token sale de `localStorage`), y hace el `POST` a `VITE_API_URL` |
| 5 | Navegador | Como la API está en otro origen (`:8000`), el navegador controla CORS: la API solo acepta el origen del frontend (`main.py`, `CORSMiddleware`) |
| 6 | `backend/api/middlewares/auth.py` → `JWTAuthMW.check_jwt` | Dependencia global. Como la ruta tiene `@protected`, exige el encabezado y decodifica el token. Sin token o vencido: **401** |
| 7 | `api/alquileres.py` → `cliente_habilitado` | `permission_check(P.SOLICITAR_ALQUILERES)` mira los permisos de los roles del usuario (**403** si no lo tiene). `usuario_habilitado` exige cuenta `VALIDADO` (**403**, RN-10) |
| 8 | `api/model/alquileres.py` → `CreateAlquilerRequest` | Pydantic valida el cuerpo: `herramienta_id: int` y las fechas como `date`. Si falta algo: **422** |
| 9 | `api/alquileres.py` → `solicitar()` | El router no tiene reglas: llama a `servicio.solicitar(...)` con el id del usuario (`CurrentUserIdDep`) |
| 10 | `dependencies.py` | `AlquilerServiceDep` arma `AlquilerService` con su `AlquilerRepository`, y este con la sesión de la base (`get_session`) |
| 11 | `services/alquileres.py` → `solicitar()` | Aplica las reglas en orden. RN-01: no es su herramienta. RN-02: activa, no oculta y con propietario validado. RN-03: `validar_fechas`. RN-04: `superpuestos`. RN-05: `calcular_costo`. Cada falla lanza un error del dominio |
| 12 | `services/reglas_alquileres.py` | `validar_fechas(inicio, fin, hoy)` y `calcular_costo(inicio, fin, precio_dia)` son funciones puras: reciben datos y devuelven un resultado, sin base ni HTTP. «Hoy» lo pasa el servicio con `fecha_de_hoy()` (`utils/fechas.py`), el día de Argentina |
| 13 | `repositories/alquileres.py` | `herramienta_para_operar` lee la herramienta con `FOR UPDATE`: dos pedidos a la vez para la misma herramienta se ordenan en PostgreSQL, y el segundo ve la reserva del primero. `superpuestos` resuelve el cruce de fechas en SQL. `crear` guarda el alquiler y su primer registro de historial (RF-17) en un solo `commit` |
| 14 | `model/alquileres.py` | La tabla `alquiler` guarda `precio_dia`, `costo` y `deposito` copiados: si el propietario cambia el precio después, el alquiler no cambia (RN-05) |

### Vuelta: de la base a la pantalla

| Paso | Archivo | Qué pasa |
| --- | --- | --- |
| 15 | `api/alquileres.py` | `response_model=CreateAlquilerResponse` filtra la respuesta a `{"id": ...}` con **201** |
| 16 | `main.py` → `CODIGOS` | Si el servicio lanzó un error, un solo manejador lo traduce: `ReglaDeNegocioError` 400, `NoEsDuenioError` 403, `ConflictoError` 409, `NoEncontradoError` 404, con `{"detail": "mensaje en español"}` |
| 17 | `api/client.ts` → `readDetail()` | Si no es 2xx, lee `detail` y lanza un `ApiError` con el mensaje. Un 401 con token cierra la sesión («Tu sesión venció») |
| 18 | `RentalRequestModal.tsx` | Si hubo error, muestra el mensaje de la API («La herramienta ya está reservada para esas fechas»). Si salió bien, la página cierra la ventana y avisa |

**Para practicar:** hacé el mismo recorrido con **confirmar** (`api/transiciones.py` → `services/transiciones.py` → `repositories/transiciones.py`), que además rechaza las solicitudes superpuestas (RN-06).

---

## 2. Qué hace cada archivo y qué podrían preguntar

### Base del backend

| Archivo | Qué hace | Pregunta probable |
| --- | --- | --- |
| `main.py` | Carga `.env`, crea la app con `JWTAuthMW` como dependencia global, CORS, traduce errores del dominio a HTTP, registra los routers y, al iniciar (`lifespan`), crea tablas, el ADMIN por defecto y el seed de demo | ¿Por qué `load_dotenv()` va antes de importar la base? (`database.py` lee las variables al importarse) |
| `config.py` | `Settings` de pydantic-settings: lee el `.env` y falla al iniciar si falta `JWT_SECRET_KEY` | ¿Qué pasa si no está la clave? ¿Por qué `SecretStr`? |
| `dependencies.py` | Une las capas con `Annotated[..., Depends(...)]`. Los imports de repositorios y servicios van abajo con `# noqa: E402` | ¿Por qué los imports están al final? (ciclo: los repositorios importan `SessionDep` de este archivo) |
| `repositories/database.py` | Elige SQLite o PostgreSQL con `DB_ENGINE`, crea el `engine`, `create_all` y `get_session` | ¿Qué diferencia hay entre `create_all` y una migración? |
| `repositories/seed.py` | Roles, permisos, carreras y el ADMIN por defecto (#132). Es idempotente: no duplica si ya existen | ¿Qué pasa si cambio `ADMIN_PASSWORD` con el ADMIN ya creado? (nada: no lo toca) |
| `seed_demo.py` | Usuarios, herramientas, alquileres en todos los estados y calificaciones para la mesa. Solo con `SEED_DEMO=true` | ¿Por qué nunca en producción? (crea un ADMIN con contraseña pública) |
| `services/errores.py` | Las excepciones del dominio. Los servicios no conocen HTTP | ¿Por qué no lanzar `HTTPException` en el servicio? |
| `utils/fechas.py` | `fecha_de_hoy()` en Argentina (UTC−3 fijo) | ¿Qué pasaba con `date.today()` en un servidor en UTC? |

### Usuarios, login y permisos

| Archivo | Qué hace | Pregunta probable |
| --- | --- | --- |
| `model/usuarios.py` | `UsuarioBase` (negocio) y `Usuario` (tabla, con `password_hash`, `estado` y relaciones). `CambioEstadoUsuario` guarda quién validó o suspendió y por qué | ¿Por qué dos clases? ¿Dónde se ve el historial de una suspensión? |
| `model/roles.py`, `model/permisos.py` | `Role`, `Permission` y las tablas de vínculo `UsuarioRol` y `RolPermiso`. Los nombres de permisos son constantes | ¿Cómo sabe el sistema qué puede hacer un CLIENTE? |
| `api/login.py`, `services/login.py` | Verifica email y contraseña con bcrypt. Un SUSPENDIDO da 403. Devuelve el JWT | ¿Por qué el mismo mensaje si falla el email o la contraseña? |
| `services/jwt.py` | `create_access_token` agrega `exp` y firma con HS256. `decode_token` exige `sub` y `exp` | ¿Qué hay adentro del token? ¿Se puede leer sin la clave? (sí, se lee; lo que no se puede es falsificarlo) |
| `services/intentos_login.py` | Ventana móvil por IP: 5 fallos en 15 minutos → 429 | ¿Qué pasa si la API corre en varios procesos? (cada uno cuenta aparte: es una limitación conocida) |
| `api/middlewares/protected.py`, `auth.py` | `@protected` marca la función; `JWTAuthMW` lee esa marca después del ruteo y exige el token | ¿Por qué es una dependencia y no un middleware de Starlette? (necesita saber a qué endpoint se llegó) |
| `api/permisos.py` | `permission_check(permiso)` devuelve una dependencia que da 403 si ningún rol del usuario tiene ese permiso. `usuario_habilitado` exige `VALIDADO` | ¿Qué diferencia hay entre permiso y estado de la cuenta? |
| `api/registro.py`, `services/registro.py`, `repositories/registro.py` | Registro multipart con la constancia. El usuario y su constancia se guardan en una sola transacción; el email repetido lo detecta la restricción única de la base | ¿Qué pasa si dos personas se registran con el mismo email a la vez? |
| `api/rutas.py` | `RutaSinEco`: en un 422 no devuelve lo que llegó, para no repetir una contraseña | ¿Por qué un error de validación podría filtrar la contraseña? |
| `api/perfil.py`, `services/perfil.py` | `GET /me` con permisos y constancia, editar datos, sumar un rol y cambiar la contraseña con la actual | ¿Por qué no se puede editar el legajo? (lo verificó el ADMIN) |
| `constancias` (model, repositorio, servicio, api) y `services/reglas_constancias.py` | La constancia del registro: PDF o imagen detectada por los primeros bytes (`services/archivos.py`), hasta 10 MB, solo para el dueño y el ADMIN | ¿Cómo saben que un `.pdf` es de verdad un PDF? |
| `restablecimientos` (model, repositorio, servicio, api), `reglas_restablecimiento.py` y `utils/email.py` | Link por email con token de un solo uso, que vence a los 30 minutos y se guarda hasheado | ¿Por qué SHA-256 y no bcrypt para el token? ¿Cómo evitan que dos pedidos usen el mismo link? |

### Herramientas y catálogo

| Archivo | Qué hace | Pregunta probable |
| --- | --- | --- |
| `model/herramientas.py` | `Herramienta`, la N-N `HerramientaCarrera` y `FotoHerramienta` (bytes en la base). Montos `Decimal` con 2 decimales | ¿Por qué las fotos van en la base y no en una carpeta? (Vercel no tiene disco persistente) |
| `services/herramientas.py` | Publicar, editar y cambiar de estado. Solo el dueño (403); RN-11 impide pausar con alquileres activos | ¿Dónde se controla que solo el dueño edite? |
| `repositories/herramientas.py` | El catálogo en una consulta: filtros, texto con `%` y `_` escapados, fechas libres con `NOT EXISTS` y paginación. `selectinload` para categoría, carreras, propietario y fotos sin bytes | ¿Cómo filtran por fechas libres sin traer todos los alquileres? |
| `api/herramientas.py` | Catálogo y detalle públicos (`X-Total-Count` con el total), y publicar y editar con permiso y cuenta validada | ¿Por qué el total va en un encabezado? |
| `fotos` (servicio, repositorio, api) | Hasta 3 fotos de 10 MB, validadas por contenido, con nombre generado (`uuid`). `GET /fotos/{archivo}` es público | ¿Qué pasa si subo un `.exe` renombrado a `.jpg`? |
| `moderacion` (servicio, api) | El ADMIN oculta con motivo; el dueño la sigue viendo | ¿Por qué no se borra? |
| `categorias`, `carreras` | ABM del ADMIN. No se borra si tiene herramientas o usuarios (el conteo lo hace la base) | ¿Qué devuelve borrar una categoría con herramientas? (400) |

### Alquileres, calificaciones e historial

| Archivo | Qué hace | Pregunta probable |
| --- | --- | --- |
| `model/alquileres.py` | `Alquiler`, sus estados, `OCUPADOS` (CONFIRMADO y EN_CURSO) y `HistorialEstadoAlquiler` | ¿Por qué un SOLICITADO no ocupa la herramienta? |
| `services/reglas_alquileres.py` | `validar_fechas`, `se_superponen`, `calcular_costo` y `calcular_recargo`: las reglas puras | ¿Cómo prueban el recargo sin base de datos? |
| `services/transiciones.py` | `ORIGENES` dice desde qué estados se llega a cada uno. Solo el propietario confirma, rechaza, entrega y devuelve; solo el cliente cancela. Confirmar rechaza los superpuestos (RN-06); devolver calcula el recargo | ¿Qué pasa si intento entregar un alquiler SOLICITADO? (400) |
| `repositories/transiciones.py` | Lee alquiler y herramienta con bloqueo, en el mismo orden que al solicitar, para no trabarse | ¿Qué es un deadlock y cómo lo evitan? |
| `calificaciones` (servicio, repositorio, api) | Cada parte califica una vez, de 1 a 5, con el alquiler FINALIZADO. La restricción única la controla la base (409) | ¿Cómo se separa la reputación como propietario y como cliente? |
| `historial` (servicio, repositorio, api) | Alquileres finalizados con total de ingresos o gastos (costo más recargo), sumado en SQL | ¿Por qué no se suma el depósito? (se devuelve) |
| `administracion` (servicio, repositorio, api) | Validar, suspender y reactivar con motivo. Al suspender a un propietario, sus SOLICITADO pasan a RECHAZADO (RN-10) | ¿Puede un ADMIN suspenderse a sí mismo? (no) |

### Frontend

| Archivo | Qué hace | Pregunta probable |
| --- | --- | --- |
| `main.tsx`, `App.tsx` | Arranca React y declara las rutas: públicas, `ProtectedRoute` (pide sesión) y `ValidatedRoute` (pide cuenta validada) | ¿Qué pasa si escribo `/admin` en la barra siendo cliente? (la pantalla muestra «No tenés acceso a la administración»; y si llamara a la API igual, respondería 403) |
| `api/client.ts` | El único `fetch`: URL, token, JSON o FormData, errores y sesión vencida. También `apiFetchPagina` (lee `X-Total-Count`) y `apiFetchArchivo` (Blob) | ¿Por qué un solo lugar con `fetch`? |
| `api/<recurso>.ts`, `api/types.ts`, `api/permisos.ts` | Una función tipada por endpoint; los tipos de las respuestas; los permisos como constantes iguales a las del backend | ¿Qué gana TypeScript acá? |
| `context/AuthContext.tsx`, `useAuth.ts` | Token en `localStorage`, `GET /me` al iniciar, `login`, `loginWithToken`, `logout`, `refreshSession` y `can()` | ¿Por qué no basta con `can()` para la seguridad? |
| `hooks/useFetch.ts` | `{ data, error, loading }` para cada pantalla. Con `ignore` descarta la respuesta de un pedido viejo si cambian los filtros o se cierra la pantalla | ¿Qué problema resuelve frente a un `useEffect` a mano? |
| `hooks/useTheme.ts` | Tema claro u oscuro, guardado en `localStorage` | — |
| `components/layout/` | `Layout`, `Navbar` (los ítems según `can()`), `Footer`, `ProtectedRoute`, `ValidatedRoute` y `AccountNotice` | ¿Dónde vuelve el usuario después de ingresar? (a la ruta que lo mandó al login) |
| `components/ui/` | `Modal` (foco, Escape, `aria-modal`), `ConfirmButton` (segundo clic, RNF-11), `StatusChip` y `DocumentModal` | ¿Cómo muestran un PDF privado si `<img src>` no manda el token? |
| `components/feedback/` | `Loading`, `ErrorMessage` y `EmptyState` | — |
| `components/tools/`, `rentals/`, `reviews/`, `admin/`, `certificates/`, `account/` | Las piezas de cada dominio | — |
| `pages/` | Una pantalla por ruta | Elegí una y explicala de arriba a abajo |
| `index.css` | Paleta, tipografía y componentes visuales; tema oscuro con variables CSS | ¿Por qué no hay estilos en línea? |

---

## 3. Reglas de negocio: dónde están y qué test las prueba

| Regla | Dónde está | Test |
| --- | --- | --- |
| RN-01 No alquilar lo propio | `services/alquileres.py` → `solicitar` | `test_alquileres.py` · `test_rechaza_solicitud` |
| RN-02 Solo herramientas disponibles | `services/alquileres.py` → `solicitar`; catálogo en `repositories/herramientas.py` | `test_alquileres.py` · `test_rechaza_solicitud` |
| RN-03 Fechas y máximo de 30 días | `services/reglas_alquileres.py` → `validar_fechas` | `test_reglas_alquileres.py`, `test_alquileres.py` · `test_rechaza_solicitud` |
| RN-04 Sin superposición, fechas inclusivas | `reglas_alquileres.py` → `se_superponen`; en SQL en `repositories/alquileres.py` → `superpuestos` | `test_alquileres.py` · `test_superposicion_inclusiva` |
| RN-05 Días, costo y montos congelados | `reglas_alquileres.py` → `calcular_costo`; se copian en `Alquiler` | `test_reglas_alquileres.py`, `test_alquileres.py` · `test_solicitud_y_detalle` |
| RN-06 Rechazo automático al confirmar | `services/transiciones.py` → `cambiar_estado` | `test_transiciones.py` · `test_confirmar_y_entregar` |
| RN-07 Recargo, depósito y deuda | `reglas_alquileres.py` → `calcular_recargo`; `services/transiciones.py` → `devolver` | `test_reglas_alquileres.py`, `test_transiciones.py` · `test_devolucion` |
| RN-08 Cancelar antes de EN_CURSO | `services/transiciones.py` → `ORIGENES` | `test_transiciones.py` · `test_estados_invalidos` |
| RN-09 Calificar un FINALIZADO, una vez | `services/calificaciones.py`; restricción única en la tabla | `test_calificaciones.py` |
| RN-10 Pendiente o suspendido no opera | `api/permisos.py` → `usuario_habilitado`; `services/administracion.py` | `test_administracion.py`, `test_alquileres.py` · `test_permisos_solicitar` |
| RN-11 No pausar con alquileres activos | `services/herramientas.py`; `repositories/alquileres.py` → `tiene_activos` | `test_disponibilidad.py` · `test_rn11_bloquea_pausar_con_alquiler_activo` |

La tabla completa con cada caso está en [`tests.md`](tests.md).

---

## 4. Temas de la cátedra, con el código del proyecto

### JWT

El login (`api/login.py`) llama a `JWTService.create_access_token({"sub": email})`, que agrega `exp` (30 minutos por defecto, `JWT_EXPIRE_MINUTES`) y firma con HS256 y la clave de `.env`.

El frontend guarda el token y lo manda en `Authorization: Bearer`. En cada ruta `@protected`, `JWTAuthMW` lo decodifica. Si la firma no coincide o venció, da 401. Si es válido, `get_current_user` busca al usuario por `sub`.

**Para explicar:** el token no está cifrado, está firmado. Cualquiera lo lee (es base64), pero sin la clave no se puede cambiar el `sub` sin que falle la firma.

### Roles y permisos

Como en `jwt-guide.md`:
- un usuario tiene roles (`usuario_rol`);
- un rol tiene permisos (`rol_permiso`);
- cada ruta pide un permiso, no un rol: `permission_check(P.PUBLICAR_HERRAMIENTAS)`.

Así, sumar un rol nuevo no obliga a tocar las rutas, solo el seed. Un usuario con los roles CLIENTE y PROPIETARIO tiene la unión de los permisos.

### 401 contra 403

| Código | Significa | Dónde nace |
| --- | --- | --- |
| 401 | No sé quién sos: falta el token, o es inválido o venció | `JWTAuthMW.check_jwt` |
| 403 | Sé quién sos, pero no podés: falta el permiso, la cuenta no está validada o el recurso no es tuyo | `permission_check`, `usuario_habilitado` y `NoEsDuenioError` en los servicios |

En el frontend, un 401 con token cierra la sesión; un 403 muestra el mensaje.

### Propiedad del recurso (RNF-03)

El permiso dice «los propietarios pueden editar herramientas»; la propiedad dice «esta herramienta es tuya». Se controla en el servicio, comparando con el id del token, nunca con un dato que mande el cliente.

Ejemplos:
- `services/herramientas.py`: `herramienta.propietario_id != usuario_id` → `NoEsDuenioError`;
- `services/transiciones.py`: solo el propietario confirma y solo el cliente cancela.

### Relaciones 1-N y N-N

- **1-N:** `Herramienta.propietario_id` con `Relationship(back_populates="herramientas")` en los dos lados. Un usuario tiene muchas herramientas.
- **N-N pura:** `HerramientaCarrera` solo tiene las dos claves, como `UserRole` de la cátedra. Se usa con `link_model`.
- **N-N con datos:** el alquiler une cliente y herramienta, pero tiene fechas, montos y estado. Por eso es una entidad propia, como `Membership` en `guia-nn-group-membership.md`.

### N+1

Listar 20 herramientas y, para cada una, pedir su categoría, sus carreras y su propietario serían 1 + 20 × 3 consultas.

`repositories/herramientas.py` usa `selectinload`: una consulta para las herramientas y una por relación, con `IN (...)`. Las fotos se cargan sin los bytes (`load_only`). La reputación de los propietarios de la página sale en una sola consulta más (`CalificacionRepository.promedios_de`), no en una por herramienta.

El test que cuenta los `SELECT` está en `test_disponibilidad.py` (buscá `n_plus_1`).

### CORS

El navegador bloquea que una página lea respuestas de otro origen si la API no lo autoriza. `main.py` autoriza solo `CORS_ORIGIN` (el frontend) y expone `X-Total-Count`.

No protege contra `curl` o Postman, que no son navegadores. Por eso igual hace falta el JWT.

### Decimal

`0.1 + 0.2` en `float` da `0.30000000000000004`. Los montos son `Decimal` con `max_digits=10, decimal_places=2` en el modelo, y se calculan con `Decimal` en `reglas_alquileres.py`. En el JSON viajan como texto (`"2800.00"`) y el frontend los formatea.

### Docker y PostgreSQL

`docker-compose.yml` levanta cuatro servicios:
- `db`: `postgres:16` con un volumen y un `healthcheck`;
- `api`: espera a que la base esté sana (`condition: service_healthy`);
- `web`: el build de Vite servido por nginx;
- `mailpit`: atrapa los emails.

`DB_ENGINE` y `DATABASE_URL` eligen la base. Los tests usan SQLite en memoria, por eso el código usa siempre el `select` de SQLModel y nunca SQL propio de un motor.

`docker compose down -v` borra el volumen y la base vuelve a cero.

---

## 5. Preguntas extra (no están en `defensa.md`)

| Pregunta | Dónde mirar |
| --- | --- |
| ¿Qué pasa si dos clientes piden la misma herramienta y las mismas fechas en el mismo segundo? | `repositories/alquileres.py` → `herramienta_para_operar` (`FOR UPDATE`) |
| ¿Por qué el costo se guarda en el alquiler si se puede calcular? | RN-05: el precio puede cambiar después |
| ¿Qué pasa si se devuelve 3 días tarde y el recargo supera el depósito? | `calcular_recargo`: `deposito_devuelto = 0` y la diferencia queda en `deuda` |
| ¿Cómo prueban un endpoint sin levantar la API ni PostgreSQL? | `tests/conftest.py`: `TestClient`, SQLite en memoria con `StaticPool` y `dependency_overrides[get_session]` |
| ¿Qué controla el CI y qué pasa si falla? | `.github/workflows/ci.yml`: ruff, pytest con 70 % de cobertura mínima, oxlint y build. Sin verde, no se integra |
| ¿Cómo sabe el frontend el total de páginas del catálogo? | `X-Total-Count`, leído por `apiFetchPagina` |
| ¿Qué pasa si el token vence mientras uso la app? | `client.ts`: un 401 con token llama a `onUnauthorized` y `AuthContext` cierra la sesión con «Tu sesión venció» |
| ¿Por qué restablecer la contraseña responde igual exista o no el email? | Para no revelar quién está registrado (RF-25) |
| ¿Dónde está la clave del JWT en producción? | En las variables de entorno de Vercel, nunca en el repo (`.env` está en `.gitignore`) |
