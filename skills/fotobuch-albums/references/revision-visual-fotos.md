# Revisión visual de fotos en miniatura

Este flujo sirve para revisar una colección grande sin abrir cada archivo por separado. Las miniaturas ayudan a comparar escenas y detectar tomas repetidas; las fotos originales se conservan intactas.

## Herramientas para las hojas

- Activar este flujo solo cuando la persona pida revisar, comparar, seleccionar o curar fotos. Recibir una carpeta por sí solo no autoriza ni requiere una revisión visual.
- Método preferido: usar el script [make_contact_sheets.py](../scripts/make_contact_sheets.py), que genera hojas con Python y Pillow; después abrir e inspeccionar visualmente cada hoja.
- Ejemplo, una vez solicitada la revisión: `python skills/fotobuch-albums/scripts/make_contact_sheets.py "SESION CASUAL" "RECEPCION" --output-dir /tmp/fotobuch-review`. El script separa los grupos, crea lotes de hasta 72 imágenes y deja al lado de cada hoja una lista exacta de nombres.
- Si Python o Pillow no están disponibles, usar una herramienta de imágenes equivalente que pueda crear una cuadrícula con los nombres de archivo.
- Mantener las hojas en una carpeta temporal o de vista previa; no alterar las fotos originales.
- La selección requiere revisión visual. Una lista de nombres, metadatos o un orden automático no sustituye mirar las miniaturas.
- Procesar una imagen original a la vez y guardar solo su miniatura en la hoja; no crear copias grandes de toda la colección para revisarla.

## Paquete para revisión con otra IA

Si la persona quiere que otro modelo haga la revisión, generar un paquete para que ella lo suba donde prefiera, en vez de pedirle al modelo actual que evalúe las imágenes. Antes de generarlo, resumir en un archivo de contexto solo las instrucciones del usuario que puedan afectar la selección: objetivo del álbum, orden de secciones, número de páginas, preferencias de tamaño o protagonismo por sección/página, asignaciones explícitas, fotos que desea incluir y exclusiones. No añadir configuraciones de impresión que no influyan en la selección ni inventar restricciones. Si la persona no indicó criterios, dejar que el prompt lo diga claramente.

Usar el mismo script con `--review-pack --context-file contexto_album.txt`. El resultado es `paquete_revision_ia.pdf`: primera página con el contexto y el prompt de revisión, y las páginas siguientes con todas las hojas, cada una rotulada con su grupo y número. El script también deja `prompt.txt` para copiar y pegar el mismo contenido si el servicio externo lo necesita aparte.

Si la persona indica que no se debe quitar ninguna foto y solo busca orden o prioridad visual, añadir `--preserve-all`. El modo cambia las categorías y exige asignar todas las fotos una vez al presupuesto de páginas; el prompt normal permite reservas y descartes, aunque el contexto diga que se conserven todas.

En el modo normal, el prompt pide una clasificación concisa por archivo, prioridad, función visual, motivo breve y referencias a tomas parecidas. Distingue candidatas de la selección final. Si el contexto contiene un presupuesto de páginas o densidad, la selección final debe caber en él; las opciones extra se separan como reservas. También pide una selección ordenada por grupo, respetando el contexto del usuario, y que marque las candidatas que requieren inspección a resolución completa. Con `--preserve-all`, exige incluir cada foto exactamente una vez. El paquete incluye miniaturas; no debe usarse para afirmar que se verificó nitidez o calidad de impresión de los originales.

El script solo prepara archivos locales; no sube fotos ni se conecta a servicios externos. La persona elige el servicio y realiza la carga.

Si el modelo externo devuelve nombres en `DETALLE_PARA_SEGUNDA_REVISION`, guardar una referencia exacta por línea con el formato `GRUPO/nombre-de-archivo.jpg` y ejecutar el script con `--detail-list` más el mismo `--context-file`. El segundo PDF incluye una página de prompt con el contexto y una foto grande por página, manteniendo el encuadre completo para que el modelo pueda ampliar y comparar detalles. Por defecto, se ajusta la compresión para mantener el PDF por debajo de 48 MB, sin reducir las dimensiones en píxeles; `--max-pdf-mb` permite cambiar ese tope. Si una referencia no coincide con un único archivo, resolver esa ambigüedad antes de generar el paquete.

## 1. Revisar por secciones

- Mantener separadas las carpetas o grupos que describen las etapas del álbum.
- Contar las fotos de cada grupo antes de revisar, para saber si hace falta dividirlo en varias hojas.
- Crear una hoja de miniaturas por grupo. Si hay muchas fotos, dividirlo en lotes numerados para que las imágenes y sus nombres sigan siendo legibles.
- Usar miniaturas con proporción conservada y mostrar el nombre de archivo junto a cada una. No recortar la miniatura para que todas tengan el mismo formato: la orientación y el encuadre ayudan a entender la foto.
- Como punto de partida, usar una cuadrícula de unas 8 columnas, con miniaturas de alrededor de 120 px y un límite aproximado de 60 a 80 fotos por hoja. Reducir el lote si los nombres o los detalles quedan demasiado pequeños; aumentarlo solo si siguen siendo legibles.
- Numerar las hojas dentro de cada grupo y mantener un orden natural de nombres o de captura para que se puedan recorrer sin perder la secuencia.

## 2. Hacer una primera pasada

Mirar cada hoja completa para encontrar rápidamente:

- escenas y fondos que se repiten;
- secuencias de fotos casi iguales;
- cambios de lugar, ropa, personas o actividad;
- retratos, fotos amplias, detalles y momentos espontáneos que den variedad.

En esta pasada conviene marcar posibles favoritas y posibles duplicados, sin decidir todavía cada ubicación en página. El nombre del archivo sirve para volver a la foto exacta; no basta por sí solo para deducir qué está pasando en una imagen.

## 3. Formar una selección variada

Dentro de cada grupo, comparar fotos cercanas entre sí y preferir las que aporten algo distinto. Revisar que la persona principal se vea bien, que el enfoque y la expresión funcionen y que la imagen no esté repetida por una toma casi idéntica. Alternar retratos, planos amplios y detalles cuando el grupo los tenga.

Registrar cada elegida con su nombre exacto y su grupo. Si la decisión depende de un detalle que no se aprecia en miniatura, abrir solo esas candidatas en tamaño mayor. Así se reserva la revisión detallada para un conjunto pequeño.

Usar una lista breve por grupo con el nombre de archivo y una nota corta, por ejemplo: “plano amplio”, “retrato favorito” o “parecida a otra”. Esto permite volver a la selección sin reabrir todas las hojas.

## 4. Ordenar para contar la historia

- Respetar el orden de secciones que indicó la persona.
- Dentro de cada sección, usar la secuencia de captura o de nombres cuando sea coherente; ajustar si una transición visual queda más clara con otra toma.
- Evitar colocar varias fotos de una misma ráfaga una junto a otra, salvo que la repetición tenga intención narrativa.
- Revisar el conjunto seleccionado en orden para detectar saltos, repeticiones o momentos importantes que falten.

La selección se documenta como una lista de nombres de archivo por sección. No se renombran, mueven ni eliminan los originales durante la revisión.

Antes de pasar al diseño, comprobar que cada nombre elegido corresponda a un archivo existente, que no haya selecciones duplicadas y que todas las secciones solicitadas tengan fotos. Si una hoja no se pudo inspeccionar visualmente, indicarlo en vez de afirmar que hubo selección manual.

## 5. Elegir portada

Revisar las candidatas del grupo que la persona indique para la portada. Elegir una foto que se entienda con rapidez, tenga al sujeto bien visible y tolere el recorte del formato de portada. Si el encuadre es dudoso, comprobar esa candidata a mayor tamaño antes de decidir.
