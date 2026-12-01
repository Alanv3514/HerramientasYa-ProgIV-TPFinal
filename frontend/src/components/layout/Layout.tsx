// Marco común de todas las pantallas: barra, el contenido de la ruta y el pie.
import { Outlet } from 'react-router-dom'
import { Footer } from './Footer'
import { Navbar } from './Navbar'

export function Layout() {
  return (
    <>
      <Navbar />
      <main>
        <Outlet /> {/* acá se dibuja la ruta hija */}
      </main>
      <Footer />
    </>
  )
}
