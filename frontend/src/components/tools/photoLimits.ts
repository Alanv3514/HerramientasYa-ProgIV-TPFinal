// Límites de las fotos de una herramienta, los mismos que controla la API (RF-08, RNF-04).
// Los comparten PhotoPicker (al publicar) y PhotoManager (al editar).
export const MAX_BYTES = 10 * 1024 * 1024 // 10 MB por foto
export const MAX_FOTOS = 3
export const TIPOS_FOTO = ['image/jpeg', 'image/png', 'image/webp']
