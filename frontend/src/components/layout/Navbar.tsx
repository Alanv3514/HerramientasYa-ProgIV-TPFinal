// Barra superior: marca, menú, tema claro/oscuro y la acción principal.
// Esta tarjeta (#15) arma la parte visual. La #16 filtra los links con can() y suma Ingresar o Salir
// (y el avatar del usuario) en .header-actions.
import { useState } from 'react'
import { Link, NavLink } from 'react-router-dom'
import { useTheme } from '../../hooks/useTheme'
import { Icon } from '../icons/Icon'

export function Navbar() {
  const { theme, toggleTheme } = useTheme()
  // Por debajo de 1100 px el menú no entra en la barra y pasa a un desplegable (RNF-12).
  const [menuOpen, setMenuOpen] = useState(false)
  const closeMenu = () => setMenuOpen(false)

  return (
    <header className="topbar">
      <Link to="/" className="brand" aria-label="Herramientas Ya, inicio" onClick={closeMenu}>
        <span className="brand-mark"><Icon name="tool" size={22} /></span>
        <span><strong>herramientas</strong><b>ya</b></span>
      </Link>

      <nav id="menu-principal" className={menuOpen ? 'main-nav abierto' : 'main-nav'} aria-label="Principal">
        {/* NavLink le pone la clase "active" al link de la ruta actual. Cada pantalla llega con su tarjeta. */}
        <NavLink to="/herramientas" onClick={closeMenu}>Explorar</NavLink>
        <NavLink to="/mis-alquileres" onClick={closeMenu}>Mis alquileres</NavLink>
        <NavLink to="/mis-herramientas" onClick={closeMenu}>Mis publicaciones</NavLink>
        {import.meta.env.DEV && <NavLink to="/muestra" onClick={closeMenu}>Muestra de diseño</NavLink>}
      </nav>

      <div className="header-actions">
        <button
          type="button"
          className="icon-button"
          onClick={toggleTheme}
          aria-label={theme === 'light' ? 'Activar modo oscuro' : 'Activar modo claro'}
        >
          <Icon name={theme === 'light' ? 'moon' : 'sun'} size={18} />
        </button>
        <Link to="/mis-herramientas" className="btn btn-cta publish-button" aria-label="Publicar herramienta">
          <span>Publicar herramienta</span><Icon name="arrow" size={17} />
        </Link>
        <button
          type="button"
          className="menu-toggle"
          aria-expanded={menuOpen}
          aria-controls="menu-principal"
          aria-label="Menú"
          onClick={() => setMenuOpen(!menuOpen)}
        >
          <Icon name={menuOpen ? 'close' : 'menu'} size={18} />
          <span className="menu-texto">Menú</span>
        </button>
      </div>
    </header>
  )
}
