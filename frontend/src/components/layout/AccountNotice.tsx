// Aviso arriba de una pantalla que una cuenta PENDIENTE o SUSPENDIDO puede ver pero no operar (#103).
// Con una cuenta VALIDADO no dibuja nada.
import { useAuth } from '../../context/useAuth'
import { Icon } from '../icons/Icon'
import { textosDeCuenta } from './accountTexts'

export function AccountNotice({ accion }: { accion: string }) {
  const { user } = useAuth()
  if (!user || user.estado === 'VALIDADO') return null
  const { titulo, detalle } = textosDeCuenta(user.estado, accion)
  return (
    <div className="note" role="status">
      <Icon name="shield" size={18} />
      <p><strong>{titulo}.</strong> {detalle}</p>
    </div>
  )
}
