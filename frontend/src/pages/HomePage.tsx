// Pantalla de inicio, como la referencia de diseño: hero con el buscador y la sección «cómo funciona».
// No muestra datos de la API: el buscador lleva al catálogo (#29), que es el que lista las herramientas.
import { type SubmitEvent, useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { Icon } from '../components/icons/Icon'

const BUSQUEDAS_FRECUENTES = ['Multímetro', 'Arduino', 'Osciloscopio']

export function HomePage() {
  const navigate = useNavigate()
  const [busqueda, setBusqueda] = useState('')

  // El texto va en la URL del catálogo (?q=), como los demás filtros (RF-13).
  const buscar = (texto: string) => {
    const q = texto.trim()
    navigate(q ? `/herramientas?${new URLSearchParams({ q })}` : '/herramientas')
  }

  function handleSubmit(event: SubmitEvent<HTMLFormElement>) {
    event.preventDefault()
    buscar(busqueda)
  }

  return (
    <>
      <section className="hero">
        <div className="hero-copy">
          <span className="eyebrow"><span className="eyebrow-dot" /> COMUNIDAD UTN</span>
          <h1>La herramienta que necesitás,<br /><em>sin tener que comprarla.</em></h1>
          <p>
            Alquilá equipos a estudiantes y egresados validados. Ahorrá en tu próxima práctica y dale uso a lo
            que ya tenés.
          </p>
          <form className="search-box" role="search" onSubmit={handleSubmit}>
            <Icon name="search" size={21} />
            <label htmlFor="buscar" className="sr-only">Buscar herramientas</label>
            <input
              id="buscar"
              type="search"
              value={busqueda}
              onChange={(event) => setBusqueda(event.target.value)}
              placeholder="¿Qué necesitás para tu práctica?"
            />
            <button type="submit" className="btn-cta">Buscar</button>
          </form>
          <div className="quick-searches">
            <span>Búsquedas frecuentes:</span>
            {BUSQUEDAS_FRECUENTES.map((item) => (
              <button key={item} type="button" onClick={() => buscar(item)}>{item}</button>
            ))}
          </div>
        </div>

        {/* Ilustración: un osciloscopio con dos datos del sistema. Las etiquetas resumen por qué es confiable. */}
        <div className="hero-panel">
          <div className="panel-orbit orbit-one" />
          <div className="panel-orbit orbit-two" />
          <div className="hero-device">
            <div className="device-top">
              <span>HY/01</span>
              <span className="live-dot">DISPONIBLE</span>
            </div>
            <div className="waveform">
              <svg viewBox="0 0 330 100" preserveAspectRatio="none" aria-hidden="true">
                <path d="M0 57h35l12-25 15 50 18-40 15 15h28l10-25 14 50 19-40 15 15h28l12-25 15 50 18-40 15 15h61" />
              </svg>
            </div>
            <div className="device-stats">
              <div><b>1 a 30</b><span>días por alquiler</span></div>
              <div><b>1 a 5</b><span>estrellas de reputación</span></div>
            </div>
          </div>
          <div className="trust-chip chip-top">
            <Icon name="shield" size={18} /><span><b>Usuarios validados</b>por carrera y legajo</span>
          </div>
          <div className="trust-chip chip-bottom">
            <Icon name="check" size={18} /><span><b>Depósito en garantía</b>se devuelve al terminar</span>
          </div>
        </div>
      </section>

      <section className="management" aria-labelledby="titulo-gestion">
        <div className="management-intro">
          <span className="kicker">Gestión sin vueltas</span>
          <h2 id="titulo-gestion">Todo bajo control,<br />de la solicitud a la devolución.</h2>
          <p>
            Fechas, depósitos, estados y calificaciones en un solo lugar. El pago y la entrega se acuerdan
            directamente entre las partes.
          </p>
          <div className="feature-list">
            <span><Icon name="calendar" size={19} />Disponibilidad por fecha</span>
            <span><Icon name="shield" size={19} />Depósito transparente</span>
            <span><Icon name="clock" size={19} />Recargo por atraso claro</span>
          </div>
          <Link to="/herramientas" className="btn btn-primary management-link">
            Explorar el catálogo <Icon name="arrow" size={17} />
          </Link>
        </div>

        <div className="management-card">
          <div className="management-head">
            <div><span>Cómo funciona</span><h3>Un alquiler, en tres pasos</h3></div>
          </div>
          {/* Los pasos del ciclo de vida que ve el cliente (RF-16). */}
          <div className="timeline">
            <div className="timeline-track" aria-hidden="true"><span /><span /><span /></div>
            <ol className="timeline-labels">
              <li><b>01</b>Solicitás</li>
              <li><b>02</b>Retirás</li>
              <li><b>03</b>Devolvés</li>
            </ol>
          </div>
          <dl className="summary">
            <div><dt>Costo (RN-05)</dt><dd>días × precio por día</dd></div>
            <div><dt>Depósito en garantía</dt><dd>se devuelve al terminar</dd></div>
            <div>
              <dt><span className="chip chip-late">Recargo por atraso</span></dt>
              <dd>días de atraso × precio por día</dd>
            </div>
            <div className="total"><dt>Lo que se acuerda</dt><dd>costo + depósito</dd></div>
          </dl>
          <div className="note">
            <Icon name="shield" size={18} />
            <p>
              <b>Sin pagos dentro de la plataforma.</b> Acordá el pago y el punto de encuentro con el propietario,
              por ejemplo en la facultad.
            </p>
          </div>
        </div>
      </section>
    </>
  )
}
