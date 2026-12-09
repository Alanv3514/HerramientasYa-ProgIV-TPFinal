# Auditoría de la estructura según la cátedra (#124)

Comparamos el backend y el frontend con la forma en que la cátedra dio cada tecnología: la API `clase-1-sqlmodel`, `guia-nn-group-membership.md`, `jwt-guide.md`, `testing-guide.md`, `postgresql-guide.md` y `guia-react-frontend.pdf`. Las skills de `.claude/skills/` resumen ese material.

Cada desvío quedó **corregido** o **mantenido**. Los mantenidos tienen su porqué en la tabla «Decisiones y diferencias con el código de la cátedra» del [README](../README.md).

## Qué se revisó

| Punto | Cómo se revisó | Resultado |
| --- | --- | --- |
| Capas del backend: modelo → repositorio → servicio (ABC + implementación) → `dependencies.py` → `api/model` → router | Archivo por archivo, y una búsqueda de `select(` y `session.` fuera de `repositories/` | Se cumple. Las consultas están solo en `repositories/`. Los servicios tienen su `Interface(ABC)`. Lo que no tiene ABC son las funciones puras (`reglas_*.py`, `archivos.py`) y piezas técnicas (`jwt.py`, `intentos_login.py`, `errores.py`) |
| Reglas fuera de los routers | Búsqueda de `if` y `raise` en `api/` | Se cumple. Los routers solo hacen HTTP: 404, validar parámetros de consulta y el límite de intentos |
| `@protected` y `permission_check` | Recorriendo las rutas de la app (test `test_seguridad.py`) | Las privadas llevan `@protected`. Las que no llevan `permission_check` son las de los datos propios, ahora fijadas por un test |
| Propiedad del recurso (`RNF-03`) | Servicios de herramientas, alquileres, fotos, historial y constancias | Se cumple: `NoEsDuenioError` (403) en el servicio |
| Frontend: `apiFetch` único, una función por endpoint con su tipo, `useFetch`, `ProtectedRoute`, sin estilos sueltos | Búsqueda de `fetch(`, `style={{`, `useEffect` con llamadas a la API y rutas de `App.tsx` | Se cumple. El único `fetch` está en `api/client.ts`. Las pantallas cargan con `useFetch` y las privadas cuelgan de `ProtectedRoute` |
| Tests: `conftest`, fixtures por rol y `parametrize` | Archivo por archivo | Se cumple, salvo dos archivos que armaban su propia base (corregido) |

## Desvíos

| # | Desvío | Dónde | Decisión |
| --- | --- | --- | --- |
| 1 | Modelos de la API sin el sufijo de la cátedra (`XRequest`, `CreateXResponse`, `GetXsResponse`): `SolicitudAlquiler`, `AlquilerCreado`, `AlquilerListado`, `UsuarioListado`, `EditarPerfil`, `AgregarRol`, `PedirRestablecimiento`, `Restablecer`, `CambiarPassword` | `backend/api/model/` | **Corregido:** `CreateAlquilerRequest`, `CreateAlquilerResponse`, `GetAlquileresResponse`, `GetUsuariosResponse`, `EditarPerfilRequest`, `AgregarRolRequest`, `PedirRestablecimientoRequest`, `RestablecerRequest`, `CambiarPasswordRequest`. `Login` y `LoginResponse` quedan como en `jwt-guide.md`. Las piezas que van adentro de una respuesta (`CategoriaResumen`, `UsuarioPublico`, `RangoOcupado`) no son request ni response: conservan su nombre |
| 2 | Modelos sin los comentarios `# Nivel de negocio` y `# Nivel de base de datos` | `model/usuarios.py`, `model/constancias.py`, `model/restablecimientos.py` | **Corregido.** `Constancia` y `TokenRestablecimiento` no tienen clase `Base`: nunca llegan desde la API, las arma el servicio |
| 3 | Dos archivos de tests armaban su propia base en memoria en vez de usar la fixture `session` del `conftest` | `tests/api/test_login.py`, `tests/api/test_registro.py` | **Corregido:** usan `session` y `client` del `conftest`. `tests/test_usuarios.py` mantiene su motor porque prueba el arranque de la API (el lifespan) |
| 4 | Rutas privadas sin `permission_check`: `/me`, `/me/roles`, `/me/password`, `/me/constancia`, `/me/historial`, `GET /alquileres` y `GET /alquileres/{id}` | `backend/api/` | **Mantenido.** Operan sobre los datos de quien llama y valen para cualquier usuario con sesión (en `requisitos.md` §7 figuran como «autenticado»). El servicio filtra por el usuario del token y el detalle de un alquiler da 403 si no es una de las partes. Un test nuevo (`test_rutas_privadas_sin_permiso_son_las_de_datos_propios`) falla si aparece otra |
| 5 | Rutas públicas que no estaban en la lista de `CLAUDE.md`: `/health`, `GET /usuarios/{id}/reputacion`, `GET /fotos/{archivo}`, `POST /auth/password/olvido` y `/restablecer` | `backend/api/` | **Mantenido**, y se actualizó la lista de `CLAUDE.md`. La reputación y las fotos se ven en el catálogo público (`RF-21`); quien restablece la contraseña no tiene sesión (`RF-25`); `/health` lo usa el despliegue |
| 6 | Validación combinada de `desde` y `hasta` en el router del catálogo | `backend/api/herramientas.py` | **Mantenido.** Es validación de entrada (422), no una regla de negocio. Pydantic valida cada parámetro por separado, no la combinación |
| 7 | El límite de intentos (429) se aplica en el router | `backend/api/login.py`, `backend/api/restablecimientos.py` | **Mantenido.** Depende de la IP del pedido, que solo conoce la capa HTTP. El contador está en `services/intentos_login.py` y tiene su test |
| 8 | Un `style` en línea | `frontend/src/pages/StyleGuidePage.tsx` (`/muestra`) | **Mantenido.** Pinta cada muestra con su variable de color (`var(--…)`), que cambia en cada vuelta del listado. La pantalla solo existe en desarrollo |

## Comprobación

Las correcciones no cambian el comportamiento: la suite completa, `ruff`, `oxlint` y el build siguen en verde.
