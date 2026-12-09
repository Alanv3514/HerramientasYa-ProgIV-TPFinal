// Marco común de todas las pantallas: barra, el contenido de la ruta y el pie.
import { Outlet } from 'react-router-dom'
import { useAuth } from '../../context/useAuth'
import { ErrorMessage } from '../feedback/ErrorMessage'
import { Footer } from './Footer'
import { Navbar } from './Navbar'

export function Layout() {
  const { sessionMessage } = useAuth()

  return (
    <>
      {/* Con teclado, el primer Tab ofrece saltear el menú (RNF-10). tabIndex deja que main reciba el foco. */}
      <a href="#contenido" className="skip-link">Saltar al contenido</a>
      <Navbar />
      <main id="contenido" tabIndex={-1}>
        {/* "Tu sesión venció": se ve en cualquier pantalla, también en las públicas. Se borra al volver a ingresar. */}
        {sessionMessage && (
          <div className="aviso-sesion">
            <ErrorMessage message={sessionMessage} />
          </div>
        )}
        <Outlet /> {/* acá se dibuja la ruta hija */}
      </main>
      <Footer />
    </>
  )
}
