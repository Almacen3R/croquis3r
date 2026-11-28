# Herramientas, etiquetas y paredes existentes — 28 de noviembre de 2026

Dibujar pasa al inicio del panel izquierdo (01); Tu espacio de trabajo baja a continuación (02). Biblioteca permanece al final (03). Se conservan los botones e identificadores de guardado y descarga. La explicación del largo sugerido aparece al poner el puntero o enfocar el botón circular de información. También se abre al tocarlo y se oculta al pasar a otro control.

Las etiquetas de puertas y las medidas de la abertura seleccionada se dibujan después de las cotas, sobre fondo blanco. Su posición se busca usando los tamaños reales del texto SVG, obstáculos del dibujo y cotas transformadas al mismo sistema de coordenadas, incluyendo textos rotados y otras etiquetas. En un plano muy denso la alternativa queda a la derecha de los obstáculos. La posición es automática y no cambia las medidas ni las cantidades del proyecto. Las cotas generales pueden ocultarse y la identificación de la puerta se mantiene.

## Pared existente

1. Pulsa Pared existente en Dibujar.
2. Marca inicio y final, como una pared normal. El primer trazo es horizontal o vertical y utiliza el ajuste a cuadrícula de 0,50 m cuando está activado.
3. Puedes seguir trazando o pulsar Esc para seleccionar.
4. Arrastra el cuerpo para moverla; las bolitas cambian sus extremos. El panel derecho permite editar las coordenadas. También admite duplicar, eliminar, deshacer/rehacer y girar el croquis.

Se muestra como línea discontinua, identificada como existente y con su largo en metros. Es una referencia de lo ya construido, sin bloques, vigas, columnas, precio ni superficie nueva. No admite aberturas de cálculo ni se convierte en una pared 3D en esta etapa. Las nuevas paredes siguen usando la herramienta Pared habitual. Ambos tipos pueden ajustar sus extremos a referencias existentes.

Se guarda como anotación `existing_wall` con dos extremos, dentro del documento JSON del proyecto. Comparte el límite de 100 anotaciones, el largo mínimo de 0,10 m y los límites de coordenadas de ±100 m. No necesita migraciones ni dependencias. Se conserva en croquis, plantillas y archivos portátiles. Aparece en PNG y PDF por el mismo SVG del plano; sus controles de edición se retiran al descargar.

## Verificación

168 pruebas Django y 91 JavaScript aprobadas (259 en total). Incluyen validación de coordenadas y mínimos, invariancia del cálculo completo, guardado/plantilla/importación, línea discontinua sin punta de flecha, movimiento/extremos, archivo portátil, giro y exclusión de la escena 3D, y colocación de etiquetas sin colisión incluso en el caso denso.

Verificación manual en el navegador local: orden 01/02, ayuda mediante botón circular, trazo, movimiento, duplicado y estiramiento de una pared existente de 4,50 a 5,50 m dejando fijo el inicio. Cálculo sin materiales para esa línea. Se descargó y revisó visualmente el PNG, sin cuadrícula ni controles de edición. La etiqueta de una puerta en la casa de ejemplo quedó separada de las cotas.

Desplegado y verificado en producción con `033c40d043b3`: unidad terminada con éxito y código 0. Las 168 pruebas Django pasaron sobre PostgreSQL y Blender Linux produjo el PNG de prueba de 1280 × 960. Conservados: 4 artículos, 5 atenciones, 1 plantilla de objetos y 22 croquis. Respaldo previo: `/data/projects/croquis3r/backup-staging/update-20261128T145946Z`.

Verificación HTTP autenticada sin guardar proyectos: orden 01/02 y controles nuevos presentes; editor.js, editor.css, annotations.mjs y opening-labels.mjs coinciden por SHA-256 con los bytes LF del commit desplegado. La API acepta la pared existente, mantiene las cantidades originales y rechaza líneas de largo cero. Salud OK.
