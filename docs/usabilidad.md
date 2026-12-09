# Revisión de usabilidad, accesibilidad y responsive · RNF-10 a RNF-12

Revisión de la #47, hecha el 9/12 sobre `main` con el seed de demo. Cada pantalla se recorrió con el rol que la usa, a 375 px y a 1280 px, en tema claro y oscuro.

## Cómo se verificó

- **Auditoría automática por pantalla:** un script en el navegador revisa que cada campo tenga su `label`, que cada botón y cada enlace tenga nombre, que las imágenes tengan `alt`, que haya un solo `h1`, que no se repitan los `id`, que no aparezca «undefined», «NaN» ni «null» y que no haya scroll horizontal. Antes de usarlo se le inyectaron fallas de cada tipo, y las detectó todas.
- **Teclado con teclas reales:** Tab, Shift+Tab, Enter y Escape enviados al navegador, no simulados con `click()`.
- **Contraste AA:** un escaneo de todo el texto visible contra su fondo, en los dos temas.
- **Lectura del código:** estados de carga, vacío y error, confirmaciones y botones deshabilitados durante el envío.

## Checklist por pantalla

| Pantalla | Labels | Placeholders | Cargando | Vacío | Error | Confirmación | Deshabilitado al enviar |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Inicio | ✅ | ✅ | — | — | — | — | — |
| Catálogo | ✅ | ✅ | ✅ | ✅ | ✅ | — | — |
| Detalle y solicitud | ✅ | — (fechas) | ✅ | ✅ | ✅ | — | ✅ |
| Reputación pública | — | — | ✅ | ✅ | ✅ | — | — |
| Ingresar | ✅ | ✅ | — | — | ✅ | — | ✅ |
| Registro | ✅ | ✅ | ✅ (carreras) | — | ✅ | — | ✅ |
| Mis alquileres y Solicitudes | ✅ | — (filtro) | ✅ | ✅ | ✅ | ✅ | ✅ |
| Calificar | ✅ | ✅ | — | — | ✅ | — | ✅ |
| Mis publicaciones | — | — | ✅ | ✅ | ✅ | ✅ | ✅ |
| Publicar y editar herramienta | ✅ | ✅ | ✅ | ✅ | ✅ | — | ✅ |
| Fotos | ✅ | — (archivo) | — | — | ✅ | ✅ | ✅ |
| Historial | — | — | ✅ | ✅ | ✅ | — | — |
| Mi perfil | ✅ | ✅ | ✅ | — | ✅ | ✅ | ✅ |
| Administración | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ (con motivo) | ✅ |
| Página no encontrada | — | — | — | ✅ | — | — | — |

«—» quiere decir que la pantalla no tiene ese elemento. Todos los textos y los mensajes de error están en español: los de la API llegan tal cual (RNF-10).

## Qué se arregló

- **Modales:** el foco entra a la ventana al abrirse (antes quedaba detrás del fondo en el detalle de un alquiler y al calificar), Tab y Shift+Tab no salen de ella, y Escape la cierra y devuelve el foco al botón que la abrió.
- **Confirmaciones:** al pedir la confirmación, el foco pasa a «Volver»; antes se perdía porque el botón desaparecía. «Volver» lo devuelve al botón original. En las acciones con motivo del ADMIN, el foco va al campo «Motivo».
- **Saltar al contenido:** el primer Tab de cada pantalla ofrece saltear el menú.
- **Envíos dobles:** «Sumar rol» en Mi perfil y «Borrar» en las fotos se deshabilitan mientras se envían.
- **Placeholders** con ejemplos en el ABM de categorías y carreras, la búsqueda de moderación, el motivo y el teléfono del perfil.

## Resultado

- Sin scroll horizontal a 375 px en las 19 combinaciones de pantalla y rol revisadas.
- Navegación con teclado completa y foco siempre visible (`:focus-visible` con 3 px de marco).
- Contraste AA en inicio, catálogo, detalle, muestra, historial y perfil, en los dos temas.
- Sin errores en la consola del navegador.
