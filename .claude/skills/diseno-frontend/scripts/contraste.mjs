// Mide el contraste WCAG entre dos colores y dice si llega a AA.
// Uso: node .claude/skills/diseno-frontend/scripts/contraste.mjs "#c2410c" "#ffffff"
// AA pide 4,5:1 para texto y 3:1 para bordes de controles, foco y texto grande.

function luminancia(hex) {
  const limpio = hex.replace('#', '')
  if (!/^[0-9a-fA-F]{6}$/.test(limpio)) throw new Error(`Color inválido: ${hex} (usá #rrggbb)`)
  const [r, g, b] = limpio.match(/../g).map((par) => {
    const v = parseInt(par, 16) / 255
    return v <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4
  })
  return 0.2126 * r + 0.7152 * g + 0.0722 * b
}

const [colorA, colorB] = process.argv.slice(2)
if (!colorA || !colorB) {
  console.error('Uso: node contraste.mjs "#texto" "#fondo"')
  process.exit(1)
}

const [claro, oscuro] = [luminancia(colorA), luminancia(colorB)].sort((x, y) => y - x)
const ratio = (claro + 0.05) / (oscuro + 0.05)

console.log(`${colorA} sobre ${colorB}: ${ratio.toFixed(2)}:1`)
console.log(`  Texto normal (4,5:1): ${ratio >= 4.5 ? 'cumple AA' : 'NO cumple'}`)
console.log(`  Bordes, foco y texto grande (3:1): ${ratio >= 3 ? 'cumple AA' : 'NO cumple'}`)
