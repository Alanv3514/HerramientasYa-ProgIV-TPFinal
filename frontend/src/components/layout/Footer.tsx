// Pie oscuro con la marca, igual en todas las pantallas.
import { Icon } from '../icons/Icon'

export function Footer() {
  return (
    <footer className="footer">
      <div className="footer-brand">
        <span className="brand-mark"><Icon name="tool" size={20} /></span>
        <div>
          <b>herramientas ya</b>
          <small>Proyecto final · Programación IV · UTN 2026</small>
        </div>
      </div>
      <p>Una comunidad técnica que comparte mejor.</p>
    </footer>
  )
}
