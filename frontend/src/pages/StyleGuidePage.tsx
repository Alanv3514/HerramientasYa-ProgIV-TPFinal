// Muestra de diseño (#15): todos los estilos y componentes en un lugar, con la clase o el componente que los arma,
// para copiarlos al hacer una pantalla. Solo existe en desarrollo (ver App.tsx): no llega al build de producción.
// Los valores de los ejemplos están escritos acá a propósito: son ejemplos de la guía, no datos del sistema.
import { useState } from 'react'
import { getHealth } from '../api/health'
import type { AlquilerListado, Resena } from '../api/types'
import { CertificateInput } from '../components/certificates/CertificateInput'
import { textosDeCuenta } from '../components/layout/accountTexts'
import { EmptyState } from '../components/feedback/EmptyState'
import { ErrorMessage } from '../components/feedback/ErrorMessage'
import { Loading } from '../components/feedback/Loading'
import { Icon } from '../components/icons/Icon'
import { RentalDetailModal } from '../components/rentals/RentalDetailModal'
import { RentalRequestModal } from '../components/rentals/RentalRequestModal'
import { RatingModal } from '../components/reviews/RatingModal'
import { RatingSummary } from '../components/reviews/RatingSummary'
import { ReviewList } from '../components/reviews/ReviewList'
import { ToolCard, type ToolCardData } from '../components/tools/ToolCard'
import { ConfirmButton } from '../components/ui/ConfirmButton'
import { DocumentModal } from '../components/ui/DocumentModal'
import { StatusChip } from '../components/ui/StatusChip'
import { useFetch } from '../hooks/useFetch'
import { formatearFecha, formatearMonto } from '../utils/formato'

const COLORES = [
  ['--bg-app', 'Fondo'],
  ['--bg-card', 'Tarjetas'],
  ['--bg-subtle', 'Fondo suave'],
  ['--border-subtle', 'Borde de tarjeta'],
  ['--border-input', 'Borde de campo'],
  ['--text-primary', 'Texto'],
  ['--text-secondary', 'Texto secundario'],
  ['--brand-primary', 'Azul técnico'],
  ['--brand-primary-soft', 'Azul suave'],
  ['--accent-cta', 'Naranja cobre (acción principal)'],
  ['--accent-soft', 'Naranja suave'],
  ['--status-available-bg', 'Disponible / aprobado'],
  ['--status-pending-bg', 'Pendiente'],
  ['--status-late-bg', 'Atraso / rechazado'],
  ['--status-inuse-bg', 'En uso / inactivo'],
  ['--hero-bg', 'Hero'],
  ['--footer-bg', 'Pie (sigue el tema)'],
]

// Reseñas de ejemplo para ReviewList: escritas acá, no vienen de la API.
const RESENAS_EJEMPLO: Resena[] = [
  { puntaje: 5, comentario: 'Impecable y puntual.', fecha: '2026-12-05T15:00:00Z', rol_calificado: 'PROPIETARIO', autor: 'Cliente de ejemplo' },
  { puntaje: 4, comentario: null, fecha: '2026-11-28T18:30:00Z', rol_calificado: 'CLIENTE', autor: 'Propietario de ejemplo' },
]

const ESTADOS = [
  'PENDIENTE', 'VALIDADO', 'SUSPENDIDO',
  'ACTIVA', 'INACTIVA', 'FUERA_DE_SERVICIO',
  'SOLICITADO', 'CONFIRMADO', 'EN_CURSO', 'FINALIZADO', 'RECHAZADO', 'CANCELADO',
]

const EJEMPLO_DISPONIBLE: ToolCardData = {
  nombre: 'Osciloscopio digital (ejemplo)',
  descripcion: '100 MHz, 2 canales',
  categoria: 'Electrónica',
  carreras: ['Ing. Electrónica'],
  conservacion: 'MUY_BUENA',
  precio_dia: '8500.00',
  deposito: '42000.00',
  estado: 'ACTIVA',
  propietario: { nombre: 'Propietario de ejemplo', reputacion: 4.9, calificaciones: 18 },
}

const EJEMPLO_EN_USO: ToolCardData = {
  nombre: 'Multímetro True RMS (ejemplo)',
  descripcion: 'Con puntas de prueba',
  categoria: 'Medición',
  carreras: ['Ing. Eléctrica'],
  conservacion: 'CON_DETALLES',
  precio_dia: '2700.00',
  deposito: '12000.00',
  estado: 'EN_CURSO',
  ocupada_hasta: '2026-12-18',
  propietario: { nombre: 'Otro propietario', reputacion: null, calificaciones: 0 },
}

// En «Mis herramientas» la tarjeta va sin propietario: es quien mira.
const EJEMPLO_MIA: ToolCardData = {
  nombre: 'Taladro percutor (ejemplo)',
  descripcion: '750 W, con juego de mechas',
  categoria: 'Mecánica',
  carreras: ['Ing. Mecánica', 'Ing. Civil'],
  conservacion: 'BUENA',
  precio_dia: '1800.00',
  deposito: '9000.00',
  estado: 'INACTIVA',
}

function Code({ children }: { children: string }) {
  return <pre className="muestra-codigo"><code>{children}</code></pre>
}

// Un documento de ejemplo para el visor: un SVG sin colores propios (#130).
const DOCUMENTO_EJEMPLO = '<svg xmlns="http://www.w3.org/2000/svg" width="600" height="300">'
  + '<text x="40" y="80" font-size="28" font-family="sans-serif">Constancia (ejemplo)</text>'
  + '<text x="40" y="130" font-size="18" font-family="sans-serif">Alumno regular · Legajo 40105</text></svg>'

const EJEMPLO_ALQUILER: AlquilerListado = {
  id: 1, estado: 'FINALIZADO', fecha_inicio: '2026-12-03', fecha_fin: '2026-12-05', dias: 3, costo: '4500.00',
  deposito: '3000.00', herramienta: { id: 1, nombre: 'Multímetro (ejemplo)' }, otra_parte: { id: 2, nombre: 'Cliente de ejemplo' },
  calificado: false, reputacion_otra_parte: { promedio: 4.5, cantidad: 2 },
}

export function StyleGuidePage() {
  const [nombre, setNombre] = useState('')
  const [enviando, setEnviando] = useState(false)
  const [confirmado, setConfirmado] = useState(false)
  const [modalAbierto, setModalAbierto] = useState(false)
  const [detalleAbierto, setDetalleAbierto] = useState(false)
  const [calificarAbierto, setCalificarAbierto] = useState(false)
  const [documentoAbierto, setDocumentoAbierto] = useState(false)
  const nombreInvalido = nombre.length > 0 && nombre.length < 3
  // Comprueba que el frontend llega a la API (apiFetch + CORS).
  const salud = useFetch(getHealth, [])

  return (
    <section className="pagina">
      <span className="kicker">Diseño base · #15</span>
      <h1>Muestra de componentes</h1>
      <p className="text-secondary">
        Cada bloque indica la clase o el componente que lo arma. El tema oscuro se prueba con el botón de la luna.
        Las reglas para usarlos están en la skill <code>/diseno-frontend</code>.
      </p>
      {salud.loading && <Loading text="Probando la conexión con la API…" />}
      <ErrorMessage message={salud.error} />
      {salud.data && <p className="success" role="status">API conectada.</p>}

      <section className="muestra-seccion" aria-labelledby="m-colores">
        <h2 id="m-colores">Colores</h2>
        <ul className="muestra-colores">
          {COLORES.map(([variable, uso]) => (
            <li key={variable}>
              <div className="muestra-color" style={{ background: `var(${variable})` }} />
              <strong>{uso}</strong>
              <div className="text-secondary"><code>{variable}</code></div>
            </li>
          ))}
        </ul>
      </section>

      <section className="muestra-seccion" aria-labelledby="m-tipografia">
        <h2 id="m-tipografia">Tipografía</h2>
        <span className="kicker">Kicker · categoría</span>
        <h3>Título de tarjeta</h3>
        <p>Texto en DM Sans. Los montos van en Space Mono: <span className="monto">{formatearMonto('8500.00')}</span>.</p>
        <p className="text-secondary">Texto secundario para carreras, descripciones y fechas: {formatearFecha('2026-12-05')}.</p>
        <Code>{'<span className="kicker"> · <p className="text-secondary"> · <span className="monto">'}</Code>
      </section>

      <section className="muestra-seccion" aria-labelledby="m-botones">
        <h2 id="m-botones">Botones</h2>
        <div className="row">
          <button type="button" className="btn-cta">Publicar herramienta <Icon name="arrow" size={16} /></button>
          <button type="button" className="btn-primary">Guardar</button>
          <button type="button">Secundario</button>
          <button type="button" className="danger">Peligro</button>
          <button type="button" disabled>Deshabilitado</button>
          <button type="button" className="icon-button" aria-label="Cerrar"><Icon name="close" /></button>
        </div>
        <Code>{'"btn-cta" (una por pantalla) · "btn-primary" · sin clase · "danger" · disabled · "icon-button" + aria-label'}</Code>
        <Code>{'Acciones de la cabecera, separadas del listado: <div className="row pagina-acciones">'}</Code>

        <h3>Confirmación antes de una acción irreversible (RNF-11)</h3>
        <div className="row">
          <ConfirmButton label="Cancelar alquiler" onConfirm={() => setConfirmado(true)} />
        </div>
        {confirmado && <p className="success" role="status">Acción confirmada.</p>}
        <Code>{'<ConfirmButton label="Cancelar alquiler" onConfirm={...} />  (components/ui)'}</Code>
        <Code>{'Varios en pantalla: confirmLabel="Confirmar pausa" + confirming y onConfirmingChange, así la página deja uno solo abierto'}</Code>
      </section>

      <section className="muestra-seccion" aria-labelledby="m-campos">
        <h2 id="m-campos">Campos con label</h2>
        <form
          className="card"
          onSubmit={(event) => {
            event.preventDefault()
            setEnviando(true)
            setTimeout(() => setEnviando(false), 1500)
          }}
        >
          <div className="field">
            <label htmlFor="m-nombre">Nombre de la herramienta</label>
            <input
              id="m-nombre"
              value={nombre}
              onChange={(event) => setNombre(event.target.value)}
              placeholder="Ej.: Multímetro UNI-T UT61E+"
              aria-invalid={nombreInvalido}
              aria-describedby="m-nombre-ayuda"
            />
            {nombreInvalido
              ? <span id="m-nombre-ayuda" className="field-error">Escribí al menos 3 caracteres.</span>
              : <span id="m-nombre-ayuda" className="field-help">Escribí 2 letras o menos para ver el error.</span>}
          </div>
          <div className="field">
            <label htmlFor="m-categoria">Categoría</label>
            <select id="m-categoria" defaultValue="">
              <option value="" disabled>Elegí una categoría</option>
              <option>Electrónica</option>
              <option>Medición</option>
            </select>
          </div>
          <div className="field">
            <label htmlFor="m-materias">Materias</label>
            <textarea id="m-materias" placeholder="Ej.: Electrónica I, Taller de soldadura" />
          </div>
          <div className="form-grid">
            <div className="field">
              <label htmlFor="m-precio">Precio por día</label>
              <input id="m-precio" type="number" placeholder="Ej.: 2500" />
            </div>
            <div className="field">
              <label htmlFor="m-deposito">Depósito</label>
              <input id="m-deposito" type="number" placeholder="Ej.: 15000" />
            </div>
          </div>
          <fieldset>
            <legend>¿Qué querés hacer?</legend>
            <label className="check opcion">
              <input type="checkbox" />
              <span><strong>Quiero alquilar herramientas</strong><br /><span className="text-secondary">Rol CLIENTE</span></span>
            </label>
            <label className="check opcion">
              <input type="checkbox" />
              <span><strong>Quiero publicar herramientas</strong><br /><span className="text-secondary">Rol PROPIETARIO</span></span>
            </label>
          </fieldset>
          <button type="submit" className="btn-primary" disabled={enviando}>
            {enviando ? 'Guardando…' : 'Guardar'}
          </button>
        </form>
        <Code>{'<div className="field"><label htmlFor> + <input placeholder aria-invalid aria-describedby> + <span className="field-help | field-error">'}</Code>
        <Code>{'<div className="form-grid"> (2 campos por fila en pantallas anchas) · <fieldset><legend> + <label className="check opcion"> · formulario solo: <section className="pagina pagina-angosta">'}</Code>
      </section>

      <section className="muestra-seccion" aria-labelledby="m-chips">
        <h2 id="m-chips">Chips de estado</h2>
        <div className="row">
          {ESTADOS.map((estado) => <StatusChip key={estado} estado={estado} />)}
          <span className="chip chip-late">Recargo por atraso</span>
        </div>
        <Code>{'<StatusChip estado="SOLICITADO" />  (components/ui)  →  <span className="chip chip-pending">'}</Code>
      </section>

      <section className="muestra-seccion" aria-labelledby="m-tarjetas">
        <h2 id="m-tarjetas">Tarjeta de herramienta</h2>
        <div className="tool-grid">
          <ToolCard herramienta={EJEMPLO_DISPONIBLE} actionLabel="Solicitar" onAction={() => setModalAbierto(true)}
            drawing="oscilloscope" tone="blue" />
          <ToolCard herramienta={EJEMPLO_EN_USO} actionLabel="Ver fechas" onAction={() => undefined}
            drawing="multimeter" tone="slate" />
          <ToolCard herramienta={EJEMPLO_MIA} drawing="drill" tone="slate">
            <p className="text-secondary">2 solicitudes pendientes</p>
            <div className="row">
              <button type="button" className="btn-primary">Editar</button>
              <button type="button">Activar</button>
            </div>
          </ToolCard>
        </div>
        <Code>{'<div className="tool-grid"><ToolCard herramienta={...} actionLabel="Solicitar" onAction={...} drawing tone /></div>  (components/tools)'}</Code>
        <Code>{'Mis herramientas: <ToolCard herramienta={...sin propietario}>avisos y <div className="row">acciones</div></ToolCard>  →  .card-extra'}</Code>
        <p className="text-secondary">«Solicitar» abre el modal de solicitud de ejemplo (no llama a la API).</p>
      </section>

      <section className="muestra-seccion" aria-labelledby="m-lista">
        <h2 id="m-lista">Lista de filas y resumen de montos</h2>
        <ul className="lista">
          <li>
            <span><strong>Soldador (ejemplo)</strong><br /><span className="text-secondary">05/12/2026 al 07/12/2026</span></span>
            <StatusChip estado="SOLICITADO" />
          </li>
          <li>
            <span><strong>Calibre digital (ejemplo)</strong><br /><span className="text-secondary">01/12/2026 al 03/12/2026</span></span>
            <StatusChip estado="EN_CURSO" />
          </li>
        </ul>
        <h3>Resumen (RN-05, RN-07)</h3>
        <dl className="summary">
          <div><dt>3 días × {formatearMonto('2700.00')}</dt><dd>{formatearMonto('8100.00')}</dd></div>
          <div><dt>Depósito en garantía</dt><dd>{formatearMonto('12000.00')}</dd></div>
          <div><dt><span className="chip chip-late">Recargo por atraso</span></dt><dd>{formatearMonto('2700.00')}</dd></div>
          <div className="total"><dt>Depósito a devolver</dt><dd>{formatearMonto('9300.00')}</dd></div>
        </dl>
        <Code>{'<ul className="lista"><li>…</li></ul> · <dl className="summary"><div><dt/><dd/></div></dl>'}</Code>
        <button type="button" onClick={() => setDetalleAbierto(true)}>Ver el detalle de un alquiler</button>
        <Code>{'<RentalDetailModal alquiler detalle error otraParte onClose />  (components/rentals)'}</Code>
        <button type="button" onClick={() => setCalificarAbierto(true)}>Calificar</button>
        <Code>{'<RatingModal nombre onSubmit onClose />  (components/reviews)'}</Code>
      </section>

      <section className="muestra-seccion" aria-labelledby="m-reputacion">
        <h2 id="m-reputacion">Reputación y reseñas</h2>
        <p><RatingSummary promedio={4.5} cantidad={12} /> · <RatingSummary promedio={null} cantidad={0} /></p>
        <ReviewList resenas={RESENAS_EJEMPLO} mostrarRol />
        <Code>{'<RatingSummary promedio cantidad /> · <ReviewList resenas mostrarRol />  (components/reviews). La fecha va con formatearMomento'}</Code>
      </section>

      <section className="muestra-seccion" aria-labelledby="m-tabla">
        <h2 id="m-tabla">Tabla que pasa a tarjetas</h2>
        <p className="text-secondary">Desde 821 px es una tabla; en el celular cada fila es una tarjeta y cada celda lleva su data-label.</p>
        <table className="tabla">
          <thead>
            <tr><th scope="col">Herramienta</th><th scope="col">Período</th><th scope="col" className="numero">Costo</th></tr>
          </thead>
          <tbody>
            <tr>
              <td data-label="Herramienta"><strong>Soldador (ejemplo)</strong></td>
              <td data-label="Período">05/12/2026 al 07/12/2026</td>
              <td data-label="Costo" className="numero">{formatearMonto('8100.00')}</td>
            </tr>
          </tbody>
        </table>
        <Code>{'<table className="tabla"> con <td data-label="…">; montos con className="numero"'}</Code>
      </section>

      <section className="muestra-seccion" aria-labelledby="m-aviso">
        <h2 id="m-aviso">Aviso de cuenta y resultados</h2>
        <div className="note">
          <Icon name="shield" size={18} />
          <p><strong>{textosDeCuenta('PENDIENTE', 'gestionar tus alquileres').titulo}.</strong> {textosDeCuenta('PENDIENTE', 'gestionar tus alquileres').detalle}</p>
        </div>
        <Code>{'<AccountNotice accion="…" />  (components/layout): no dibuja nada si la cuenta está VALIDADO'}</Code>
        <p className="resultados">24 herramientas con estos filtros</p>
        <Code>{'<p className="resultados" role="status"> arriba de la grilla, con el total de X-Total-Count'}</Code>
      </section>

      <section className="muestra-seccion" aria-labelledby="m-constancia">
        <h2 id="m-constancia">Constancia y visor de documentos</h2>
        <CertificateInput id="muestra-constancia" label="Constancia de alumno regular o de egreso" onChange={() => {}} />
        <Code>{'<CertificateInput id label required onChange />  (components/certificates): avisa tipo y tamaño antes de enviar'}</Code>
        <button type="button" className="btn" onClick={() => setDocumentoAbierto(true)}>Ver constancia</button>
        <Code>{'<DocumentModal title load onClose />  (components/ui): un archivo privado, pedido con apiFetchArchivo'}</Code>
      </section>

      <section className="muestra-seccion" aria-labelledby="m-mensajes">
        <h2 id="m-mensajes">Cargando, error, éxito y vacío</h2>
        <Loading />
        <ErrorMessage message="Las fechas se superponen con otro alquiler confirmado." />
        <p className="success" role="status">La herramienta se publicó.</p>
        <EmptyState
          headingLevel="h3"
          title="Todavía no publicaste herramientas"
          action={<button type="button" className="btn-cta">Publicar herramienta</button>}
        >
          Publicá la primera para que otros estudiantes la puedan alquilar.
        </EmptyState>
        <Code>{'<Loading /> · <ErrorMessage message={...} /> · <p className="success" role="status"> · <EmptyState title action>  (components/feedback)'}</Code>
        <Code>{'Sesión vencida: <div className="aviso-sesion"><ErrorMessage /></div>, que ya pone layout/Layout'}</Code>
      </section>

      {documentoAbierto && (
        <DocumentModal
          title="Constancia (ejemplo)"
          load={async () => new Blob([DOCUMENTO_EJEMPLO], { type: 'image/svg+xml' })}
          onClose={() => setDocumentoAbierto(false)}
        />
      )}
      {calificarAbierto && (
        <RatingModal
          nombre="Cliente de ejemplo"
          onSubmit={async () => setCalificarAbierto(false)}
          onClose={() => setCalificarAbierto(false)}
        />
      )}
      {detalleAbierto && (
        <RentalDetailModal
          alquiler={EJEMPLO_ALQUILER}
          detalle={{
            ...EJEMPLO_ALQUILER, precio_dia: '1500.00', fecha_devolucion: '2026-12-06', dias_atraso: 1,
            recargo: '1500.00', deposito_devuelto: '1500.00', deuda: '0.00',
          }}
          error={null}
          otraParte="Cliente"
          onClose={() => setDetalleAbierto(false)}
        />
      )}
      {modalAbierto && (
        <RentalRequestModal
          herramienta={{ ...EJEMPLO_DISPONIBLE, propietario: 'Propietario de ejemplo' }}
          onSubmit={() => new Promise((resolve) => setTimeout(resolve, 600))}
          onClose={() => setModalAbierto(false)}
        />
      )}
    </section>
  )
}
