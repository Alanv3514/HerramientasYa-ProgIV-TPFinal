// Estado vacío: un listado sin resultados nunca queda en blanco (RNF-10).
// Dice qué pasa y, si se puede, ofrece la acción para salir (Publicar, Limpiar filtros).
import type { ReactNode } from 'react'
import { Icon, type IconName } from '../icons/Icon'

interface Props {
  title: string
  children?: ReactNode // explicación corta
  action?: ReactNode // un botón o un link
  icon?: IconName
  headingLevel?: 'h1' | 'h2' | 'h3' // h1 si es lo único de la pantalla (por ejemplo, la página no encontrada)
}

export function EmptyState({ title, children, action, icon = 'search', headingLevel: Heading = 'h2' }: Props) {
  return (
    <div className="empty-state">
      <Icon name={icon} size={30} />
      <Heading>{title}</Heading>
      {children && <p>{children}</p>}
      {action}
    </div>
  )
}
