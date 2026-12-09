import { BrowserRouter, Route, Routes } from 'react-router-dom'
import { Layout } from './components/layout/Layout'
import { ProtectedRoute } from './components/layout/ProtectedRoute'
import { ValidatedRoute } from './components/layout/ValidatedRoute'
import { AuthProvider } from './context/AuthContext'
import { AdminPage } from './pages/AdminPage'
import { CatalogPage } from './pages/CatalogPage'
import { ForgotPasswordPage } from './pages/ForgotPasswordPage'
import { HistoryPage } from './pages/HistoryPage'
import { HomePage } from './pages/HomePage'
import { LoginPage } from './pages/LoginPage'
import { MyToolsPage } from './pages/MyToolsPage'
import { NotFoundPage } from './pages/NotFoundPage'
import { ProfilePage } from './pages/ProfilePage'
import { RegisterPage } from './pages/RegisterPage'
import { RentalsPage } from './pages/RentalsPage'
import { ResetPasswordPage } from './pages/ResetPasswordPage'
import { StyleGuidePage } from './pages/StyleGuidePage'
import { ToolFormPage } from './pages/ToolFormPage'
import { ToolDetailPage } from './pages/ToolDetailPage'
import { UserReputationPage } from './pages/UserReputationPage'

// Qué pantalla va en cada URL. Las tarjetas de cada módulo suman sus rutas acá.
export default function App() {
  return (
    <BrowserRouter>
      {/* AuthProvider va dentro del router porque la barra navega al salir. */}
      <AuthProvider>
        <Routes>
          {/* Todas las pantallas con barra y pie van dentro de Layout. */}
          <Route element={<Layout />}>
            <Route path="/" element={<HomePage />} />
            {/* Público (RF-12): el catálogo lo ve cualquiera, con o sin sesión. */}
            <Route path="/herramientas" element={<CatalogPage />} />
            {/* Público (RF-14): el detalle también, para que el link se pueda compartir. */}
            <Route path="/herramientas/:id" element={<ToolDetailPage />} />
            {/* Pública como GET /usuarios/{id}/reputacion (RF-21). */}
            <Route path="/usuarios/:id" element={<UserReputationPage />} />
            {/* Dentro de Layout para que se vea el aviso «Tu sesión venció» al volver a ingresar. */}
            <Route path="/login" element={<LoginPage />} />
            <Route path="/registro" element={<RegisterPage />} />
            {/* #129: restablecer la contraseña. /restablecer es la ruta del link del email. */}
            <Route path="/recuperar-contrasena" element={<ForgotPasswordPage />} />
            <Route path="/restablecer" element={<ResetPasswordPage />} />
            {/* La muestra de diseño es para el equipo: no llega al build de producción. */}
            {import.meta.env.DEV && <Route path="/muestra" element={<StyleGuidePage />} />}

            {/* Privadas: sin sesión llevan al login. Cada tarjeta cambia NotFoundPage por su pantalla. */}
            <Route element={<ProtectedRoute />}>
              {/* La misma pantalla para las dos partes. key: al pasar de una a otra, arranca de cero. */}
              <Route path="/mis-alquileres" element={<RentalsPage key="cliente" como="cliente" />} />
              {/* RN-10: solo una cuenta VALIDADO publica; el resto ve un aviso en lugar de la pantalla (#31). */}
              <Route element={<ValidatedRoute accion="publicar herramientas" />}>
                <Route path="/mis-herramientas" element={<MyToolsPage />} />
                {/* Un solo formulario para publicar y editar, como UserFormPage de la cátedra. */}
                <Route path="/mis-herramientas/nueva" element={<ToolFormPage />} />
                <Route path="/mis-herramientas/:id/editar" element={<ToolFormPage />} />
              </Route>
              <Route path="/solicitudes" element={<RentalsPage key="propietario" como="propietario" />} />
              <Route path="/admin" element={<AdminPage />} />
              <Route path="/perfil" element={<ProfilePage />} />
              <Route path="/historial" element={<HistoryPage />} />
            </Route>

            <Route path="*" element={<NotFoundPage />} />
          </Route>
        </Routes>
      </AuthProvider>
    </BrowserRouter>
  )
}
