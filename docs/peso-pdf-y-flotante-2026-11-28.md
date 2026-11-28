# Peso en PDF y aviso flotante — 28 de noviembre de 2026

Los PDF de materiales con precios y sin precios incluyen Peso de la estructura, con los cinco artículos del alcance actual: TP50, TP37, columnas C/E y vigabloques. Cada fila muestra cantidad, kg por unidad y peso de esa cantidad. El pie destaca el total de esos materiales o el subtotal conocido con total pendiente; no suma mortero, acero, rellenos u otros artículos.

La ruta de exportación recalcula cantidades en el servidor y consulta el mismo servicio de peso neto del catálogo que usa el panel. Ignora totales o tablas de peso enviados por el navegador. La copia sin precios consulta pesos, pero no llama al servicio de precios. Se mantienen validaciones de cantidades, columnas pendientes, familia de 10 cm, fuente no disponible y caché de 60 segundos. No se altera el cálculo de materiales ni se guardan proyectos al exportar.

El bloque de peso se mantiene junto en una página para no separar el encabezado, las cinco filas y el total. Las tablas usan márgenes internos más compactos. El cálculo de bloques, vigabloques, varillas y mortero continúa en una sola tabla de cálculo, con sus encabezados repetidos si el documento requiere varias páginas.

Dentro del área de dibujo aparece una tarjeta en la esquina inferior derecha con el total o subtotal pendiente. Es una superposición HTML de tamaño fijo, no forma parte de las coordenadas del plano ni cambia al acercar, girar o centrar. No intercepta clics o arrastres. Se actualiza al terminar el cálculo; mientras se calcula, se edita altura/columnas o falla la solicitud, muestra el estado correspondiente y retira el número anterior. Se oculta en un dibujo sin estructura. No se incluye en PNG/PDF del dibujo ni en la impresión del navegador; el desglose se agrega a los PDF de materiales pedidos en esta actualización.

## Verificación

179 pruebas Django y 92 JavaScript aprobadas (271). Las pruebas nuevas comprueban ambas exportaciones, consulta independiente de precios, pesos recalculados e ignorar totales del navegador, cinco productos y total/subtotal pendiente. Se conservan las pruebas de paginación del cálculo largo.

Se generaron ambos PDF con consultas reales: tapia de 13 m, altura 2,70 m, preferencia 2 m y 8 columnas C, peso 5784,50 kg. Se renderizaron con Poppler y se revisaron visualmente: ambos ejemplos caben en una página A4 sin cortes ni superposiciones, con el desglose y el cálculo completo de materiales.

En el navegador local se verificaron indicador calculando, subtotal 4329 kg con columnas pendientes, total 5329 kg para el ejemplo con 6 C y 4 E, y cambio inmediato a Peso pendiente de recalcular al editar las columnas. No se guardaron las pruebas sobre proyectos del usuario.

Desplegado y verificado en producción: `2639a3dbc584`, unidad terminada con éxito y código 0. Pasaron las 179 pruebas Django en PostgreSQL y Blender Linux produjo el PNG de prueba 1280 × 960. Conservados: 4 artículos, 5 atenciones, 1 plantilla de objetos y 22 croquis. Respaldo previo: `/data/projects/croquis3r/backup-staging/update-20261128T175510Z`.

Comprobación autenticada por HTTP: indicador presente en el HTML y editor.js/editor.css idénticos por SHA-256 al commit publicado. Se descargaron los PDF reales con precios, sin precios y con columnas pendientes; se extrajo el texto con pypdf y se renderizaron con Poppler. Los tres se revisaron visualmente, cada uno en una página A4: cinco artículos, desglose legible, total 5784,50 kg en los dos completos y subtotal 4984,50 kg con total pendiente en el tercero. El PDF sin precios no contiene encabezados de precio. Salud OK; no se guardaron croquis de prueba.
