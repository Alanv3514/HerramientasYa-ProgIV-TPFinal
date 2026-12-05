// Detalle de un alquiler: fechas, montos y, si terminó, cómo se liquidó el depósito (RF-18, RN-07).
// Sirve para las dos partes. No sabe de la API: la pantalla que lo abre le pasa los datos.
import type { AlquilerDetalle, AlquilerListado } from '../../api/types'
import { formatearFecha, formatearMonto } from '../../utils/formato'
import { ErrorMessage } from '../feedback/ErrorMessage'
import { Loading } from '../feedback/Loading'
import { Modal } from '../ui/Modal'
import { StatusChip } from '../ui/StatusChip'

interface Props {
  alquiler: AlquilerListado // la fila del listado: se ve al instante, mientras llega el detalle
  detalle: AlquilerDetalle | null
  error: string | null
  otraParte: string // «Cliente» o «Propietario», según quién mira
  onClose: () => void
}

export function RentalDetailModal({ alquiler, detalle, error, otraParte, onClose }: Props) {
  return (
    <Modal titleId="alquiler-titulo" onClose={onClose}>
      <span className="kicker">Alquiler #{alquiler.id}</span>
      <h2 id="alquiler-titulo">{alquiler.herramienta.nombre}</h2>
      <p className="modal-subtitle">
        {otraParte}: {alquiler.otra_parte.nombre} · {formatearFecha(alquiler.fecha_inicio)} al{' '}
        {formatearFecha(alquiler.fecha_fin)}
      </p>

      <ErrorMessage message={error} />
      {!detalle && !error && <Loading />}
      {detalle && (
        <>
          <StatusChip estado={detalle.estado} />
          <dl className="summary">
            <div>
              <dt>{detalle.dias} {detalle.dias === 1 ? 'día' : 'días'} × {formatearMonto(detalle.precio_dia)}</dt>
              <dd>{formatearMonto(detalle.costo)}</dd>
            </div>
            <div><dt>Depósito en garantía</dt><dd>{formatearMonto(detalle.deposito)}</dd></div>
            {detalle.fecha_devolucion && (
              <>
                <div><dt>Devuelta el</dt><dd>{formatearFecha(detalle.fecha_devolucion)}</dd></div>
                <div>
                  <dt>Recargo por atraso ({detalle.dias_atraso} {detalle.dias_atraso === 1 ? 'día' : 'días'})</dt>
                  <dd>{formatearMonto(detalle.recargo ?? 0)}</dd>
                </div>
                <div><dt>Deuda del cliente</dt><dd>{formatearMonto(detalle.deuda ?? 0)}</dd></div>
                <div className="total">
                  <dt>Depósito a devolver</dt><dd>{formatearMonto(detalle.deposito_devuelto ?? 0)}</dd>
                </div>
              </>
            )}
          </dl>
        </>
      )}
    </Modal>
  )
}
