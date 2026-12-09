// La contraseña nueva y su repetición (#129). La usan restablecer la contraseña y Mi perfil.
// El mínimo de 8 caracteres es el de RF-01; la API lo vuelve a controlar.
interface Props {
  idPrefix: string
  password: string
  confirmation: string
  onPasswordChange: (valor: string) => void
  onConfirmationChange: (valor: string) => void
}

export function NewPasswordFields({ idPrefix, password, confirmation, onPasswordChange, onConfirmationChange }: Props) {
  const distintas = confirmation !== '' && confirmation !== password

  return (
    <>
      <div className="field">
        <label htmlFor={`${idPrefix}-nueva`}>Contraseña nueva</label>
        <input id={`${idPrefix}-nueva`} type="password" value={password} onChange={(e) => onPasswordChange(e.target.value)}
          placeholder="Mínimo 8 caracteres" autoComplete="new-password" minLength={8} maxLength={72} required
          aria-describedby={`${idPrefix}-nueva-ayuda`} />
        <span id={`${idPrefix}-nueva-ayuda`} className="field-help">Al menos 8 caracteres.</span>
      </div>
      <div className="field">
        <label htmlFor={`${idPrefix}-repetir`}>Repetí la contraseña nueva</label>
        <input id={`${idPrefix}-repetir`} type="password" value={confirmation}
          onChange={(e) => onConfirmationChange(e.target.value)} placeholder="La misma de arriba"
          autoComplete="new-password" required aria-invalid={distintas || undefined}
          aria-describedby={distintas ? `${idPrefix}-repetir-error` : undefined} />
        {distintas && <span id={`${idPrefix}-repetir-error`} className="field-error">Las contraseñas no coinciden.</span>}
      </div>
    </>
  )
}
