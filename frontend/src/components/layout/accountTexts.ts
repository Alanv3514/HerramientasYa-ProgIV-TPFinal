// Los textos del aviso a una cuenta que todavía no puede operar (RN-10). Los usan ValidatedRoute (#31),
// que reemplaza toda la pantalla, y AccountNotice (#103), que avisa arriba de una lista que sí se puede ver.
import type { EstadoUsuario } from '../../api/types'

export function textosDeCuenta(estado: EstadoUsuario, accion: string) {
  const pendiente = estado === 'PENDIENTE'
  return {
    titulo: pendiente ? 'Tu cuenta todavía no está validada' : 'Tu cuenta está suspendida',
    detalle: pendiente
      ? `Un administrador tiene que verificar tu carrera y tu legajo. Cuando la valide, vas a poder ${accion}.`
      : `Mientras esté suspendida no podés ${accion}.`,
  }
}
