// Tema claro u oscuro. Arranca con la preferencia del sistema operativo, recuerda la elección
// del usuario en este navegador y la aplica con data-theme en <html> (ver index.css).
// La primera vez la aplica un script de index.html, antes de dibujar (#141): si cambia STORAGE_KEY, cambiarla ahí.
import { useEffect, useState } from 'react'

export type Theme = 'light' | 'dark'

const STORAGE_KEY = 'herramientasya-tema'

function initialTheme(): Theme {
  try {
    const saved = localStorage.getItem(STORAGE_KEY)
    if (saved === 'light' || saved === 'dark') return saved
  } catch {
    // Sin acceso a localStorage (modo privado estricto): se usa la preferencia del sistema.
  }
  return window.matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light'
}

export function useTheme() {
  const [theme, setTheme] = useState<Theme>(initialTheme)

  useEffect(() => {
    document.documentElement.dataset.theme = theme
    try {
      localStorage.setItem(STORAGE_KEY, theme)
    } catch {
      // Si no se puede guardar, el tema igual cambia; solo no se recuerda.
    }
  }, [theme])

  const toggleTheme = () => setTheme(theme === 'light' ? 'dark' : 'light')
  return { theme, toggleTheme }
}
