# Patrones de pantalla

Fragmentos listos para copiar, con las clases de `index.css` y los componentes de `components/`. La lógica (useFetch, can(), apiFetch) sigue `/react-frontend`; acá importa cómo se ve.

1. [Encabezado y estados de una pantalla](#encabezado-y-estados-de-una-pantalla)
2. [Formulario](#formulario)
3. [Grilla de herramientas](#grilla-de-herramientas)
4. [Fila de una lista](#fila-de-una-lista)
5. [Resumen de montos](#resumen-de-montos)
6. [Modal](#modal)

## Encabezado y estados de una pantalla

```tsx
import { Link } from 'react-router-dom'
import { EmptyState } from '../components/feedback/EmptyState'
import { ErrorMessage } from '../components/feedback/ErrorMessage'
import { Loading } from '../components/feedback/Loading'

<section className="pagina">
  <span className="kicker">Propietario</span>
  <h1>Mis herramientas</h1>
  <p className="text-secondary">Publicá, editá o pausá tus herramientas.</p>
  <div className="row">
    {can(P.PUBLICAR_HERRAMIENTAS) && (
      <Link to="/mis-herramientas/nueva" className="btn btn-cta">Publicar herramienta</Link>
    )}
  </div>

  {loading && <Loading />}
  <ErrorMessage message={error} />
  {data?.length === 0 && (
    <EmptyState title="Todavía no publicaste herramientas">
      Publicá la primera para que otros estudiantes la puedan alquilar.
    </EmptyState>
  )}
  {/* … listado … */}
</section>
```

## Formulario

```tsx
<form className="card" onSubmit={handleSubmit}>
  <div className="field">
    <label htmlFor="nombre">Nombre</label>
    <input
      id="nombre"
      value={nombre}
      onChange={(e) => setNombre(e.target.value)}
      placeholder="Ej.: Multímetro UNI-T UT61E+"
      required
      minLength={3}
      aria-invalid={errorNombre !== null}
      aria-describedby="nombre-ayuda"
    />
    {errorNombre
      ? <span id="nombre-ayuda" className="field-error">{errorNombre}</span>
      : <span id="nombre-ayuda" className="field-help">Como lo buscaría otro estudiante.</span>}
  </div>

  <div className="field">
    <label htmlFor="precio">Precio por día</label>
    <input id="precio" type="number" min="1" step="0.01" placeholder="Ej.: 2500" />
  </div>

  <div className="field">
    <label className="check"><input type="checkbox" /> Quiero alquilar herramientas (CLIENTE)</label>
  </div>

  <ErrorMessage message={actionError} />
  <div className="row">
    <button type="submit" className="btn-primary" disabled={enviando}>
      {enviando ? 'Guardando…' : 'Guardar'}
    </button>
    <Link to="/mis-herramientas" className="btn">Volver</Link>
  </div>
</form>
```

## Grilla de herramientas

La página trae los datos de la API y arma lo que muestra `ToolCard` (`ToolCardData`, en `components/tools/ToolCard.tsx`). Si la respuesta de la API ya trae esos campos con esos nombres, se pasa directo.

```tsx
import { ToolCard } from '../components/tools/ToolCard'

<div className="tool-grid">
  {herramientas.map((h) => (
    <ToolCard
      key={h.id}
      herramienta={h}
      actionLabel={h.estado === 'ACTIVA' ? 'Solicitar' : 'Ver fechas'}
      onAction={() => navigate(`/herramientas/${h.id}`)}
    />
  ))}
</div>
```

## Fila de una lista

```tsx
import { StatusChip } from '../components/ui/StatusChip'
import { ConfirmButton } from '../components/ui/ConfirmButton'

<ul className="lista">
  {alquileres.map((a) => (
    <li key={a.id}>
      <span>
        <strong>{a.herramienta.nombre}</strong><br />
        <span className="text-secondary">{formatearFecha(a.fecha_inicio)} al {formatearFecha(a.fecha_fin)}</span>
      </span>
      <StatusChip estado={a.estado} />
      <div className="row">
        {can(P.GESTIONAR_SOLICITUDES) && a.estado === 'SOLICITADO' && (
          <>
            <button type="button" className="btn-primary" onClick={() => accion(a.id, 'confirmar')}>Confirmar</button>
            <ConfirmButton label="Rechazar" onConfirm={() => accion(a.id, 'rechazar')} />
          </>
        )}
      </div>
    </li>
  ))}
</ul>
```

## Resumen de montos

Para el costo de un alquiler (`RN-05`) o una devolución con recargo (`RN-07`): etiqueta a la izquierda, monto a la derecha en mono, y el rojo solo para el recargo o la deuda.

```tsx
<dl className="summary">
  <div><dt>{alquiler.dias} días × {formatearMonto(alquiler.precio_dia)}</dt><dd>{formatearMonto(alquiler.costo)}</dd></div>
  <div><dt>Depósito en garantía</dt><dd>{formatearMonto(alquiler.deposito)}</dd></div>
  {Number(alquiler.recargo) > 0 && (
    <div><dt><span className="chip chip-late">Recargo por atraso</span></dt><dd>{formatearMonto(alquiler.recargo)}</dd></div>
  )}
  <div className="total"><dt>Depósito a devolver</dt><dd>{formatearMonto(alquiler.deposito_devuelto)}</dd></div>
</dl>
```

## Modal

`ui/Modal` ya resuelve Escape, clic afuera, la X, `role="dialog"` y devolver el foco al cerrar. El contenido lleva un título cuyo `id` coincide con `titleId`. Ejemplo completo: `components/rentals/RentalRequestModal.tsx`.

```tsx
import { Modal } from '../components/ui/Modal'

{abierto && (
  <Modal titleId="motivo-titulo" onClose={() => setAbierto(false)}>
    <span className="kicker">Moderación</span>
    <h2 id="motivo-titulo">Ocultar publicación</h2>
    <form onSubmit={handleSubmit}>
      <div className="field">
        <label htmlFor="motivo">Motivo</label>
        <textarea id="motivo" required placeholder="Ej.: La descripción no corresponde a la herramienta" />
      </div>
      <ErrorMessage message={actionError} />
      <button type="submit" className="btn-primary btn-block" disabled={enviando}>Ocultar</button>
    </form>
  </Modal>
)}
```
