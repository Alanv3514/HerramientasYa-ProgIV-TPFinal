---
name: diseno-frontend
description: Lineamientos visuales de Herramientas Ya para que las pantallas de los cuatro desarrolladores se vean como un solo sistema. Estructura de la referencia de Figma (barra, hero oscuro con cuadrícula, tarjetas ilustradas, modal) con la paleta slate, azul técnico y naranja cobre, tipografía DM Sans y Space Mono, clases de index.css (btn-cta, btn-primary, icon-button, field, card, tool-card, lista, summary, chip, empty-state, pagina), los componentes de components/ (ui, layout, feedback, icons, tools, rentals) con sus nombres en inglés, tema claro/oscuro, responsive a 375 px y accesibilidad AA. Usala siempre que una tarea cree o cambie algo que se ve en frontend/ (una pantalla, un formulario, un botón, una tarjeta, un listado, un modal, un mensaje, un color, un estilo, un ícono o un componente nuevo), junto con /react-frontend, aunque el pedido no diga "diseño" (por ejemplo "hacé la pantalla de mis alquileres", "agregá un botón para cancelar", "mostrá el estado del alquiler", "que se vea bien en el celular").
---

# Diseño frontend de Herramientas Ya

Cuatro personas hacen pantallas en paralelo. Para que el sistema parezca hecho por una sola, todas usan **las mismas variables, clases y componentes**. La skill `/react-frontend` dice cómo se estructura una pantalla (capas, `apiFetch`, `useFetch`, `can()`); esta dice **cómo se ve y con qué piezas se arma**. Se usan juntas.

La fuente de verdad es el código, no esta skill:

- `frontend/src/index.css`: variables (sección 1) y clases (secciones 2 a 17, con índice arriba).
- `frontend/src/components/`: los componentes reutilizables (tabla de abajo).
- `http://localhost:5174/muestra` (con `npm run dev`): cada componente funcionando, con la clase o el componente que lo arma. Antes de inventar algo, mirá si ya está ahí.
- El diseño lo define Federico (tarjeta #15). Un estilo o componente nuevo se agrega en su lugar y en la muestra (`pages/StyleGuidePage.tsx`), y se avisa en el grupo.

## Reglas de base

1. **Nada de colores, tamaños ni espaciados sueltos.** En los `.tsx` no van hex (`#c2410c`), `px` mágicos ni `style={{ ... }}`: van clases de `index.css`, y en `index.css` van variables (`var(--space-4)`). Así un cambio de paleta se hace en un solo lugar y el tema oscuro funciona solo. La única excepción es la muestra, que pinta los colores de la paleta.
2. **Sin frameworks de CSS ni librerías de componentes.** No se usa Bootstrap ni Tailwind ni shadcn: las clases propias alcanzan y se explican línea por línea en la defensa. Sumar uno lo decide el grupo en una tarjeta.
3. **Reusar antes de crear.** Si un componente o una clase ya existe, se usa. Si hace falta uno nuevo y se va a repetir en más de una pantalla, va a `components/` (en la carpeta que corresponde) y a la muestra. Si es exclusivo de una pantalla, queda en la página, igual con las clases y variables.

## Componentes y carpetas

```
src/components/
├── ui/         piezas reutilizables por cualquier pantalla: ConfirmButton, Modal, DocumentModal, Dropzone, StatusChip
├── layout/     estructura de la app: Layout (barra + <main> + pie), Navbar, Footer
├── feedback/   estados de una pantalla: Loading, ErrorMessage, EmptyState
├── icons/      Icon (SVG dibujados a mano, sin librería)
├── tools/      del dominio herramientas: ToolCard, ToolArt
├── rentals/    del dominio alquileres: RentalRequestModal, RentalDetailModal
└── reviews/    de las calificaciones: RatingModal
```

| Componente | Para qué | Uso |
| --- | --- | --- |
| `ui/ConfirmButton` | Acciones irreversibles: pide un segundo clic (`RNF-11`) | `<ConfirmButton label="Rechazar" onConfirm={...} />` |
| `ui/Modal` | Toda ventana modal. Ya resuelve Escape, clic afuera, la X, `role="dialog"` y devolver el foco al cerrar | `<Modal titleId="x-titulo" onClose={...}>…<h2 id="x-titulo">` |
| `ui/DocumentModal` | Ver un archivo privado de la API (PDF o imagen), como una constancia. Lo pide con el token y lo muestra en un `Modal` ancho | `<DocumentModal title="Constancia" load={() => getConstancia(id)} onClose={...} />` |
| `ui/Dropzone` | Elegir archivos arrastrándolos o con un clic. Avisa tipo, tamaño y cantidad antes de enviar; por dentro es un `<input type="file">`, así que anda con teclado y con `required` (#143) | `<Dropzone id label help accept typeError maxBytes onFiles={...} />` |
| `ui/StatusChip` | El estado de un usuario, herramienta o alquiler, con su color | `<StatusChip estado={a.estado} />` |
| `feedback/Loading` | «Cargando…» con su indicador | `{loading && <Loading />}` |
| `feedback/ErrorMessage` | El error de la API, tal cual | `<ErrorMessage message={error} />` |
| `feedback/EmptyState` | Listado vacío: qué pasa y cómo salir | `<EmptyState title="…" action={<button…/>}>texto</EmptyState>` |
| `icons/Icon` | Íconos (`search`, `star`, `calendar`, `cap`, `shield`…) | `<Icon name="star" size={15} filled />` |
| `tools/ToolCard` | Una herramienta en un listado | `<ToolCard herramienta={...} actionLabel="Solicitar" onAction={...} />` |
| `tools/ToolArt` | Ilustración mientras la herramienta no tiene foto | `<ToolArt drawing="multimeter" tone="blue" />` |
| `rentals/RentalRequestModal` | Pedir una herramienta con vista previa del costo | `<RentalRequestModal herramienta={...} onSubmit={...} onClose={...} />` |
| `rentals/RentalDetailModal` | El detalle de un alquiler, para el cliente o el propietario | `<RentalDetailModal alquiler={a} detalle={data} error={error} otraParte="Cliente" onClose={...} />` |
| `reviews/RatingModal` | Calificar a la otra parte de un alquiler | `<RatingModal nombre="Clara" onSubmit={...} onClose={...} />` |

**Dónde va uno nuevo:** si sirve en cualquier pantalla y no sabe del dominio, `ui/`; si es un estado (cargando, vacío, error), `feedback/`; si es de un dominio, la carpeta del dominio (`tools/`, `rentals/`, y la que haga falta: `users/`, `reviews/`). No hace falta un `index.ts` por carpeta: se importa el archivo directo.

**Los componentes no saben de la API.** Reciben los datos por props y avisan con callbacks (`onAction`, `onSubmit`). La página es la que llama a `api/` con `useFetch` y le pasa lo que hace falta. Así el mismo `ToolCard` sirve en el catálogo y en «Mis herramientas».

## Nombres

- **Componentes, sus archivos, hooks y props técnicas, en inglés:** `ToolCard.tsx`, `useTheme`, `onClose`, `actionLabel`, `titleId`. Las páginas también: `HomePage`, `NotFoundPage`.
- **Los datos del dominio, en español**, igual que en la API y en `docs/requisitos.md` §6: `herramienta`, `estado`, `precio_dia`, `fecha_inicio`. Por eso `<StatusChip estado="EN_CURSO" />` y `<ToolCard herramienta={h} />`.
- **Los textos que ve el usuario, en español** (ver «Textos»). Las clases de CSS y las URL (`/mis-herramientas`) siguen como están.

## Paleta: 70 / 20 / 10

| Uso | Variable | Para qué |
| --- | --- | --- |
| Superficies (70 %) | `--bg-app`, `--bg-card`, `--bg-subtle`, `--border-subtle`, `--border-input` | Fondo slate claro, tarjetas blancas con borde sutil, bordes de campos |
| Texto | `--text-primary`, `--text-secondary`, `--text-muted` | Principal, metadatos y ayudas. `--text-muted` solo sobre blanco: sobre `--bg-subtle` no llega a AA |
| Marca (20 %) | `--brand-primary` (fondos), `--brand-text` (texto y links), `--brand-primary-soft` | Categoría activa, links, botones normales, foco |
| Acento (10 %) | `--accent-cta`, `--accent-soft` | **Solo** la acción principal de la pantalla |
| Estados | `--status-available-*`, `--status-pending-*`, `--status-late-*`, `--status-inuse-*` | Chips y mensajes |
| Hero | `--hero-*` | Siempre oscuro, en los dos temas |
| Pie | `--footer-bg`, `--footer-border`, `--footer-text`, `--footer-title` | Sigue el tema (#141): blanco con borde en el claro, casi negro en el oscuro |

El tema oscuro redefine estas variables en `:root[data-theme='dark']`, y lo activa el botón de la luna (`hooks/useTheme.ts`). Un script corto en `index.html` aplica el tema guardado antes de que React dibuje, para que el modo oscuro no destelle en claro al recargar (#141). Por eso un componente que usa variables funciona en los dos temas sin hacer nada extra.

**Por qué el naranja es tan escaso:** es la señal de «esto es lo que venís a hacer acá» (Publicar herramienta, Solicitar alquiler). Si hay tres botones naranjas, ninguno se destaca. Una acción naranja por pantalla, o una por tarjeta en una grilla cuando cada tarjeta es independiente.

El naranja de los botones es `#C2410C` (5,18:1 con texto blanco); `--accent-vivid` (`#EA580C`) no lleva texto blanco encima. El borde de los campos es `#64748B`, porque el `#94A3B8` de la paleta da 2,56:1 y un campo necesita 3:1.

## Estados

El color de cada estado sale de `ui/StatusChip.tsx`, así el mismo estado se ve igual en todas las pantallas. Si aparece un estado nuevo, se suma a la tabla de ese componente. Un chip a mano (`<span className="chip chip-late">`) es solo para marcas que no son un estado, como «Recargo por atraso».

| Tono | Clase | Estados |
| --- | --- | --- |
| Verde | `chip-available` | `VALIDADO`, `ACTIVA` («Disponible»), `FINALIZADO` |
| Ámbar | `chip-pending` | `PENDIENTE`, `SOLICITADO`, `CONFIRMADO` («Pendiente de entrega») |
| Rojo | `chip-late` | `SUSPENDIDO`, `RECHAZADO`, y los recargos o la deuda por atraso (`RN-07`) |
| Gris | `chip-inuse` | `INACTIVA`, `FUERA_DE_SERVICIO`, `EN_CURSO` («En uso»), `CANCELADO` |

Para precisar el texto sin cambiar el color: `<StatusChip estado="EN_CURSO" label="En uso hasta 18/12/2026" />`. El chip lleva siempre texto: el color solo no alcanza (daltonismo, lector de pantalla).

## Tipografía

- **DM Sans** para todo; **Space Mono** (`.monto`, `.kicker`, `code`) para montos, rótulos y datos técnicos. Es lo que le da el aire de «instrumento de laboratorio».
- Títulos grandes y apretados (`letter-spacing` negativo), como en la referencia. Un solo `h1` por pantalla; `h2` para secciones, `h3` para el título de una tarjeta.
- Arriba de un título puede ir un `.kicker` (categoría o contexto, en mayúsculas mono).

## Botones: jerarquía

| Clase | Cuándo |
| --- | --- |
| `btn-cta` (naranja) | La acción principal. Una por pantalla |
| `btn-primary` (azul lleno) | Acciones normales: Guardar, Confirmar una solicitud |
| sin clase (borde azul) | Secundarias: Volver, Anterior/Siguiente, Cancelar edición |
| `danger` (borde rojo) | Irreversibles. Siempre a través de `ConfirmButton` (`RNF-11`) |
| `icon-button` (redondo) | Solo un ícono: cerrar, tema. Siempre con `aria-label` |
| `btn-block` | Se suma a otra clase para ocupar todo el ancho (el botón final de un modal) |

- Grupos de botones dentro de `<div className="row">`, que baja de línea en el celular.
- Mientras se envía: `disabled={enviando}` y el texto cambia («Guardando…»). Evita el doble envío.
- Un link que parece botón: `<Link className="btn btn-primary">`.
- Un ícono va con texto o con `aria-label` en el botón. Si falta un ícono, se suma a `icons/Icon.tsx` con un trazo de 24 × 24.

## Formularios

Cada campo es un `.field` con su `label` (`htmlFor`), su `input` con `placeholder` y, si hace falta, ayuda o error. El patrón completo está en [references/patrones.md](references/patrones.md#formulario).

- Error de un campo: `aria-invalid` en el input y `<span className="field-error">` enlazado con `aria-describedby`.
- Error de la API: `<ErrorMessage message={error} />` arriba del botón, con el `detail` tal cual.
- Checkbox o radio con su texto: `<label className="check">`. Un grupo de opciones va en `<fieldset>` con su pregunta en `<legend>`; si cada opción lleva una explicación, `<label className="check opcion">` la muestra como tarjeta clickeable (ver `pages/RegisterPage.tsx`).
- Dos campos cortos por fila (nombre y apellido): `<div className="form-grid">`. En el celular quedan uno abajo del otro.
- Formularios largos, dentro de una `.card`. Una pantalla que es solo un formulario (ingreso, registro) usa `<section className="pagina pagina-angosta">` y, abajo, `<p className="pie-formulario">` para el link alternativo («¿Ya tenés cuenta? Ingresá»).

## Listados, montos y modales

- **Herramientas** (catálogo, mis herramientas): `<div className="tool-grid">` con `<ToolCard>`: 4 columnas en escritorio, 2 en tablet y 1 en el celular. Mientras no haya foto, la tarjeta muestra la ilustración de `ToolArt` sobre papel cuadriculado.
- **Otras grillas**: `<ul className="lista-tarjetas">` con `<li className="card">`, que se acomoda sola.
- **Filas** (solicitudes, historial, usuarios pendientes): `<ul className="lista">`. En el celular cada fila baja de línea; no usar `<table>` para listas que se ven en el celular.
- **Montos** (costo, depósito, recargo): `<dl className="summary">`, con la etiqueta a la izquierda y el monto en mono a la derecha. La última fila lleva `className="total"`.
- **Modales**: siempre con `ui/Modal`. Ya trae la accesibilidad (Escape, foco, `aria-modal`); vos ponés el contenido con un título cuyo `id` coincide con `titleId`.

## Los cuatro estados de toda pantalla

| Estado | Cómo se ve |
| --- | --- |
| Cargando | `<Loading />` |
| Error | `<ErrorMessage message={error} />` |
| Vacío | `<EmptyState title="…" action={…}>` con qué pasa y, si se puede, la acción para salir (Publicar, Limpiar filtros) |
| Éxito de una acción | `<p className="success" role="status">` |

Nunca una pantalla en blanco ni un listado vacío sin explicación.

## Layout y responsive

- Toda pantalla se dibuja dentro de `layout/Layout` (barra, `<main>` y pie). La página no lleva su propio `<main>`.
- Las pantallas internas van dentro de `<section className="pagina">`, que da el mismo ancho y márgenes que el resto. El inicio es la excepción: sus secciones (`.hero`, `.management`) ocupan todo el ancho.
- Los links del menú están en `layout/Navbar.tsx`. La tarjeta #16 los filtra con `can()` y suma Ingresar o Salir.
- Cortes de la referencia: **1100 px** (el menú pasa a desplegable y las tarjetas a 2 columnas), **820 px** (hero y gestión a 1 columna) y **590 px** (celular). Usá esos mismos.
- CSS nuevo, mobile-first: los estilos sin `@media` son los del celular y los `@media (min-width: 591px | 821px | 1101px)` suman lo que entra en pantallas más anchas. El ejemplo es la barra superior (sección 8 de `index.css`), que a 375 px queda en una línea: marca sin el nombre y botones solo con ícono, cada uno con su `aria-label`. Las secciones viejas con `max-width` se pasan a mobile-first cuando se tocan, no todas de una vez.
- Prueba obligatoria: DevTools, modo dispositivo a **375 px**. No puede haber scroll horizontal; los bloques anchos (código, categorías) scrollean dentro de su contenedor.

## Accesibilidad (`RNF-10`)

- Contraste AA: 4,5:1 en texto y 3:1 en bordes de controles y foco. Un color nuevo se mide con `node .claude/skills/diseno-frontend/scripts/contraste.mjs "#texto" "#fondo"`, en tema claro **y** oscuro.
- Foco visible: ya está en `:focus-visible`. No se pone `outline: none` sin otra marca de foco.
- Todo se usa con teclado: acciones con `<button>` o `<Link>`, nunca un `div` con `onClick`.
- `role="alert"` para errores (lo hace `ErrorMessage`) y `role="status"` para cargando y éxitos.
- Íconos decorativos con `aria-hidden` (ya lo hace `Icon`). Un texto solo para lectores de pantalla: `className="sr-only"`.
- Las animaciones se apagan solas si el sistema pide menos movimiento (`prefers-reduced-motion`).

## Datos de prueba

Si una pantalla necesita datos antes de que exista su endpoint, van en `src/mocks/`, con un aviso arriba para borrarlos antes de la entrega, y respetan la forma del modelo (`docs/requisitos.md` §6, por ejemplo los montos como texto: `"8500.00"`). Nunca se escriben datos inventados dentro de una página o un componente: así, cuando llega el endpoint, se cambia el import por la función de `api/` con `useFetch` y se borra el mock. La muestra es la excepción: sus ejemplos están escritos en la página, marcados como «(ejemplo)», porque solo existe en desarrollo.

## Textos

- En español rioplatense, con voseo, como el resto del sistema: «Publicá tu primera herramienta», «Elegí una categoría».
- Botones con verbo: «Solicitar alquiler», no «OK» ni «Enviar».
- Mayúscula solo al principio («Mis herramientas», no «Mis Herramientas»). Las mayúsculas completas, solo en `.kicker`.
- Montos con `formatearMonto` y fechas con `formatearFecha` (`utils/formato.ts`), nunca a mano.
- Placeholders con un ejemplo real del dominio: «Ej.: Multímetro UNI-T UT61E+».
- Nada que el sistema no haga: no hay chat, pagos, mapas ni favoritos (`docs/requisitos.md` §1).

## Antes de terminar una pantalla

- [ ] Sin hex, `px` sueltos ni `style={{}}` en el `.tsx` (`grep -n "style={{\|#[0-9a-fA-F]\{6\}" src/pages/*.tsx`).
- [ ] Como mucho una acción `btn-cta` por pantalla.
- [ ] Los estados con `StatusChip`, los montos con `formatearMonto`, las fechas con `formatearFecha`.
- [ ] Cargando, error y vacío con `Loading`, `ErrorMessage` y `EmptyState`.
- [ ] Modales con `ui/Modal`; acciones irreversibles con `ConfirmButton`.
- [ ] A 375 px sin scroll horizontal, y navegable con Tab con el foco a la vista, en tema claro y oscuro.
- [ ] Si sumaste un componente o una clase, también está en la muestra y su contraste está medido.
