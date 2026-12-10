// Barra superior: marca, menú, tema claro/oscuro, la acción principal y la sesión.
// La parte visual es de la #15; la #16 filtra los links con can() y suma Ingresar o Salir y el avatar.
import { useState } from 'react'
import { Link, NavLink, useLocation, useNavigate } from 'react-router-dom'
import { P } from '../../api/permisos'
import { useAuth } from '../../context/useAuth'
import { useTheme } from '../../hooks/useTheme'
import { Icon } from '../icons/Icon'

// La ruta del formulario de publicar: el login la usa para explicar por qué pide ingresar (#142).
export const RUTA_PUBLICAR = '/mis-herramientas/nueva'

// "Ana Paz" → "AP", para el avatar.
function iniciales(nombre: string, apellido: string) {
  return `${nombre.charAt(0)}${apellido.charAt(0)}`.toUpperCase()
}

export function Navbar() {
  const { theme, toggleTheme } = useTheme()
  const { user, isAuthenticated, can, logout, showAllButtons, setShowAllButtons } = useAuth()
  const navigate = useNavigate()
  // #142: un botón que lleva a la pantalla en la que ya estás no hace nada; en esa pantalla no se muestra.
  const { pathname } = useLocation()
  // Por debajo de 1100 px el menú no entra en la barra y pasa a un desplegable (RNF-12).
  const [menuOpen, setMenuOpen] = useState(false)
  const closeMenu = () => setMenuOpen(false)

  function salir() {
    closeMenu()
    logout()
    navigate('/')
  }

  return (
    <header className="topbar">
      <Link to="/" className="brand" aria-label="Herramientas Ya, inicio" onClick={closeMenu}>
        <span className="brand-mark"><Icon name="tool" size={22} /></span>
        <span className="brand-name"><strong>herramientas</strong><b>ya</b></span>
      </Link>

      {/* Cada link usa el mismo permiso que pide el backend. Ocultar no es proteger: la API responde 403 igual. */}
      <nav id="menu-principal" className={menuOpen ? 'main-nav abierto' : 'main-nav'} aria-label="Principal">
        {/* NavLink le pone la clase "active" al link de la ruta actual. Cada pantalla llega con su tarjeta. */}
        <NavLink to="/herramientas" onClick={closeMenu}>Explorar</NavLink>
        {can(P.SOLICITAR_ALQUILERES) && <NavLink to="/mis-alquileres" onClick={closeMenu}>Mis alquileres</NavLink>}
        {can(P.PUBLICAR_HERRAMIENTAS) && (
          <NavLink to="/mis-herramientas" onClick={closeMenu}>Mis publicaciones</NavLink>
        )}
        {can(P.GESTIONAR_SOLICITUDES) && <NavLink to="/solicitudes" onClick={closeMenu}>Solicitudes</NavLink>}
        {/* RF-22: cualquiera con sesión ve su historial; el ADMIN no alquila, así que no lo necesita. */}
        {(can(P.SOLICITAR_ALQUILERES) || can(P.PUBLICAR_HERRAMIENTAS)) && (
          <NavLink to="/historial" onClick={closeMenu}>Historial</NavLink>
        )}
        {can(P.VALIDAR_USUARIOS) && <NavLink to="/admin" onClick={closeMenu}>Administración</NavLink>}
        {/* En el celular el avatar no se ve: Mi perfil también va en el menú (#36). */}
        {isAuthenticated && <NavLink to="/perfil" onClick={closeMenu}>Mi perfil</NavLink>}
        {import.meta.env.DEV && <NavLink to="/muestra" onClick={closeMenu}>Muestra de diseño</NavLink>}
        {/* Paso 12: muestra todos los botones para comprobar en la mesa que el backend responde 403. Solo en desarrollo. */}
        {import.meta.env.DEV && isAuthenticated && (
          <label className="check">
            <input
              type="checkbox"
              checked={showAllButtons}
              onChange={(event) => setShowAllButtons(event.target.checked)}
            />
            Mostrar todos los botones
          </label>
        )}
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
        {/* Sin sesión también se muestra: invita a publicar, y la ruta privada lleva al login, que explica por qué. */}
        {(!isAuthenticated || can(P.PUBLICAR_HERRAMIENTAS)) && pathname !== RUTA_PUBLICAR && (
          <Link to={RUTA_PUBLICAR} className="btn btn-cta publish-button" aria-label="Publicar herramienta">
            <span>Publicar herramienta</span><Icon name="arrow" size={17} />
          </Link>
        )}
        {isAuthenticated ? (
          <>
            {user && (
              // El avatar lleva a Mi perfil (#36).
              <Link to="/perfil" className="avatar" title={`Mi perfil: ${user.nombre} ${user.apellido}`} onClick={closeMenu}>
                <span aria-hidden="true">{iniciales(user.nombre, user.apellido)}</span>
                <span className="sr-only">Mi perfil ({user.nombre} {user.apellido})</span>
              </Link>
            )}
            <button type="button" className="btn" onClick={salir}>Salir</button>
          </>
        ) : (
          pathname !== '/login' && <Link to="/login" className="btn btn-primary" onClick={closeMenu}>Ingresar</Link>
        )}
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
