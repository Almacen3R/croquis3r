# Peso del catálogo y ajustes del croquis — 28 de noviembre de 2026

## Texto de puertas y capas

El texto de cada puerta se coloca en el centroide del cuarto de círculo de su apertura, calculado con bisagra, hoja cerrada y hoja abierta. Sigue los cuatro sentidos de apertura, paredes invertidas, verticales y diagonales. El nombre se divide en renglones y el tamaño se adapta a puertas pequeñas. Las medidas de la puerta seleccionada se muestran en otro renglón mientras Medidas esté activado. Ya no busca espacio fuera del arco. El fondo blanco conserva la lectura en pantalla y al descargar PNG/PDF.

Las referencias de pared existente se dibujan antes que paredes, aberturas y columnas, quedando al fondo del plano. Textos y flechas mantienen su capa de anotaciones. Las líneas existentes siguen sin sumar materiales ni peso.

## Peso de la estructura en el panel derecho

Entre Lista de materiales y Precios de 3R se muestra cantidad, peso unitario neto y peso por material. Solo suma estos cinco productos, como solicitó el usuario:

| Producto del croquis | Código 3R | PESO_NETO consultado (kg/pieza) |
| --- | --- | --- |
| TP50 | 44648 | 16 |
| TP37 | 44649 | 11 |
| Columna C lineal | 44647 | 100 |
| Columna E esquina/cruz, comercial tipo T | 51234 | 100 |
| Vigabloque | 45245 | 12,5 |

Consulta SELECT del 28-11-2026 sobre ARTICULO: PESO_NETO y PESO_BRUTO coinciden en los cinco productos, y unidades de venta y almacén son UND. Se usa PESO_NETO. La consulta no depende de precios, impuestos o vigencias de precio. El total es suma de cantidad calculada en el servidor × peso neto unitario, sin redondear productos intermedios; la interfaz presenta dos decimales.

Los datos se consultan con la conexión existente de solo lectura, cifrada y con comprobación de permisos; códigos permitidos y parámetros SQL acotados. Caché de 60 segundos independiente de precios. Recalcular vuelve a consultar al vencer la caché. No se escribe en la base comercial ni se importan pesos constantes a las recetas.

Si falta un peso, cambia la descripción homologada, la unidad no es pieza, el peso está en cero/no es positivo, la conexión falla o quedan columnas por confirmar, el total queda pendiente. Se puede mostrar el subtotal conocido sin llamarlo total. Una cantidad cero aporta cero; una cantidad pendiente no se convierte en cero.

No incluye mortero, acero, rellenos, puertas/ventanas, techo, cimentación ni otros productos. Los TP48/TP40 no se sustituyen por TP50/TP37: los proyectos de 10 cm muestran alcance incompleto y total pendiente. En la exploración también se encontraron PESO_NETO 12,8 kg para TP48 y 12 kg para TP40; quedan fuera de los cinco artículos pedidos en esta etapa. Mortero/acero de 10 cm siguen pendientes de confirmar.

El antiguo peso parcial del Excel (con columnas de 108 kg y mortero) ya no se presenta en el panel del croquis. Se conserva el dato heredado en las recetas y resultados históricos para compatibilidad. El nuevo campo calculado de la API es structure_weight; no requiere migraciones. Esta etapa agrega el desglose en pantalla; la lista PDF de cantidades conserva su formato vigente.

## Verificación

177 pruebas Django y 92 JavaScript aprobadas (269). Cubren cálculo, precisión, cuenta solo lectura, cifrado, parámetros, límites de códigos y filas, caché, pesos ausentes/cero/negativos/no finitos, cantidades pendientes, cambio de descripción, fuente caída, alcance de 10 cm y rechazo de totales enviados por navegador.

Consulta real con SqlWeightProvider: cinco pesos recuperados correctamente. Revisión visual local: texto dentro del arco, paredes existentes antes de columnas en el SVG, tabla legible entre materiales y precios. Ejemplo con 173 TP50, 101 TP37, 6 C, 4 E y 36 vigabloques: 2768 + 1111 + 600 + 400 + 450 = 5329 kg. Antes de confirmar columnas muestra 4329 kg de subtotal y total pendiente.

Desplegado y verificado en producción: `abba059978ed`, unidad terminada con éxito y código 0. Pasaron 177 pruebas Django en PostgreSQL y el render de prueba Blender Linux (PNG 1280 × 960). Conservados: 4 artículos, 5 atenciones, 1 plantilla de objetos y 22 croquis. Respaldo previo: `/data/projects/croquis3r/backup-staging/update-20261128T174321Z`.

Verificación HTTP autenticada: editor.js, editor.css y opening-labels.mjs coinciden por SHA-256 con los bytes LF del commit desplegado. La tabla está entre materiales y precios. La API recupera los cinco pesos reales y verifica cantidad × peso; la tapia de prueba de 13 m, 2,70 m de altura, preferencia 2 m y 8 columnas C produjo 5784,5 kg (228 TP50, 84 TP37, 8 C y 33 vigabloques). Al retirar la confirmación de columnas, el total queda pendiente. Salud OK; no se guardaron proyectos de prueba.

Actualización posterior del 28-11-2026: [los dos PDF de materiales incluyen el desglose de peso y el croquis muestra un indicador flotante](peso-pdf-y-flotante-2026-11-28.md).
