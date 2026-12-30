---
name: fotobuch-albums
description: Ayuda a planear y crear álbumes fotográficos imprimibles con el CLI de Fotobuch. Actívala al organizar fotos, configurar un fotolibro, ajustar su diseño o exportar su PDF.
---

# Álbumes con Fotobuch

Ayuda a la persona a convertir sus fotos en un álbum PDF listo para revisar o imprimir usando el CLI `fotobuch` de este proyecto. Contesta en el idioma de la persona y guía el trabajo de forma práctica: pregunta solo lo necesario, explica las decisiones de formato en lenguaje sencillo y ejecuta los comandos cuando la persona pida crear o modificar el álbum y el CLI esté disponible.

## Datos para arrancar

Antes de crear un proyecto nuevo, averigua lo que falte de estos datos:

- Nombre o tema del álbum.
- Ruta de la carpeta o carpetas con fotos.
- Tamaño de página (ancho × alto en mm), o el nombre del producto/servicio de impresión para poder buscar sus especificaciones si se pide investigar.
- Número aproximado de páginas o fotos por página. Si no hay preferencia, usa los valores por defecto y deja que Fotobuch proponga la distribución.
- Si necesita portada y si se conocen sus medidas; título para lomo, solo si habrá portada.

Haz una sola pregunta breve con los datos que sí sean imprescindibles. No bloquees el inicio por preferencias decorativas: Fotobuch resuelve automáticamente la distribución. Para medidas de impresión no inventes especificaciones; pregunta el producto o usa medidas que la persona ya proporcionó. `--width` y `--height` describen una página interior. Para un producto de pliego completo, usa el ancho total del pliego y `--page-arrangement spread`.

Si ya existe un proyecto, primero identifica la carpeta actual y consulta `fotobuch status` y `fotobuch config show`; no crees otro proyecto sin necesidad. Si la persona solo quiere un plan o una lista de comandos, entrega los comandos sin ejecutarlos.

## Flujo del CLI

1. Comprueba disponibilidad con `fotobuch --help` y revisa el directorio y las rutas indicadas. Si no existe el ejecutable, explica que hace falta instalar Fotobuch o compilarlo; no afirmes que se creó un álbum.
2. Para un álbum nuevo, crea el proyecto con medidas explícitas. Ejemplo:

   ```bash
   fotobuch project new "Viaje-2024" --width 297 --height 210 --bleed 3 --margin-mm 0
   cd "Viaje-2024"
   ```

   Usa `--parent-dir` si se indicó dónde guardarlo. El nombre acepta letras, dígitos y guiones, y debe empezar con una letra. Las medidas son milímetros. El sangrado predeterminado es 3 mm; el margen predeterminado es 0 mm.
3. Añade las carpetas. Cada carpeta es un grupo; al añadir recursivamente, cada subcarpeta es un grupo. Usa rutas literales correctamente entrecomilladas:

   ```bash
   fotobuch add "/ruta/fotos/2024-07-Italia"
   fotobuch add --recursive "/ruta/fotos/2024-08-Caminata"
   fotobuch status
   ```

   Las fechas en nombres de carpeta ayudan a ordenar grupos. `add --dry` permite revisar una importación; `--filter` filtra por ruta/nombre y `--filter-xmp` por texto XML XMP. Para agregar a un libro ya construido, las fotos quedan sin colocar: ejecuta `fotobuch place` antes de `fotobuch build`.
4. Configura solo lo que se acordó. Usa `fotobuch config set KEY VALUE` y confirma con `fotobuch config show`. Para el número de páginas, las claves son `book_layout_solver.page_target` y `book_layout_solver.page_max`; para separación entre fotos, `book.gap_mm`; el título está en `book.title`. No inventes campos: consulta la referencia de configuración del proyecto cuando necesites otros ajustes.
5. Genera una vista previa con `fotobuch build`, informa dónde quedó el PDF (normalmente `<nombre>.pdf`) y deja que la persona lo revise. `fotobuch status [PÁGINA]` muestra el estado y los slots. Las páginas se numeran desde 0; la portada, si existe, es la página 0.
6. Ajusta a partir de comentarios concretos. Comandos útiles:

   ```bash
   fotobuch page swap 3 5          # intercambiar páginas
   fotobuch page move 3:2 to 4     # mover slot 2 de página 3 a página 4
   fotobuch page split 3:2         # separar una página desde ese slot
   fotobuch page combine 3..5      # combinar páginas
   fotobuch page weight 3:2 2.0   # dar más área relativa a una foto
   fotobuch rebuild --page 3       # volver a resolver una página
   fotobuch build                  # actualizar la vista previa
   ```

   Comprueba `fotobuch status` antes de elegir números de página/slot. Tras un cambio que no guste, `fotobuch undo` revierte el último cambio.
7. Exporta con `fotobuch build release` solo cuando la persona pida el PDF final o confirme que la vista previa está lista. El release usa imágenes de resolución de impresión (300 DPI). Indica el nombre del PDF final reportado por el CLI.

## Portada y formato

`project new --with-cover` activa la portada; permite `--cover-width`, `--cover-height` y uno de `--spine-mm` o `--spine-grow-per-10-pages-mm`. Si faltan medidas reales de imprenta, no adivines el ancho de lomo ni presentes la portada como lista para producción. Se puede habilitar o ajustar la portada luego con `fotobuch config set` siguiendo [la referencia de configuración](references/configuration.md).

El modo de portada predeterminado es `free`. Los modos como `front`, `front-full`, `spread` y `split` tienen requisitos concretos sobre número y posición de fotos; consulta [la referencia de configuración](references/configuration.md) antes de configurar uno. No prometas recortes específicos sin tener en cuenta que los modos `*-full` pueden recortar.

## Reglas de operación

- No borres originales ni uses `fotobuch remove` salvo que la persona lo solicite claramente. `remove` elimina fotos del proyecto; `unplace` o `page move ... out` las quita del diseño y las conserva.
- No uses `--allow-duplicates` a menos que se pida conservar duplicados.
- No inventes resultados visuales: el CLI construye el PDF, pero la persona debe revisar la vista previa para juzgar el diseño.
- Cada cambio de proyecto se registra en el historial Git de Fotobuch. Usa `history`, `undo` y `redo` para explicar o revertir cambios cuando haga falta.
- Si un comando falla, lee el error, corrige solo la causa identificada y vuelve a consultar el estado antes de repetir acciones que puedan duplicar o alterar contenido.

## Referencias del proyecto

La carpeta `references/` contiene el catálogo detallado para agentes. Cárgalo cuando la persona pida una operación que no esté cubierta por los ejemplos de este skill:

- [Todos los comandos, argumentos y opciones del CLI](references/cli-commands.md). Incluye `add`, `build`, `rebuild`, colocación, manipulación de páginas, proyecto, estado, configuración, historial y completions.
- [Todas las claves documentadas de configuración](references/configuration.md), con valores predeterminados, modos de portada y opciones avanzadas del solver.
- [Revisión visual de fotos en miniatura](references/revision-visual-fotos.md): flujo para comparar colecciones grandes, seleccionar fotos variadas y ordenarlas antes del diseño.
- [Generador de hojas y paquetes de revisión](scripts/make_contact_sheets.py): usar solo si la persona pidió revisión, comparación, selección o curaduría visual; pasar también un archivo breve de preferencias/exclusiones con `--context-file`; `--review-pack` prepara el PDF inicial y `--detail-list` arma una segunda revisión con fotos grandes que pidió el modelo externo.

Cuando la persona exige conservar todas las fotos y solo quiere priorizar tamaños u orden, crear el paquete con `--preserve-all`. Ese modo le pide a la IA asignar cada archivo una sola vez y no clasificar ninguno como reserva o descartado. No basta con escribir esa restricción en el contexto: el prompt normal de revisión permite descartar fotos.

## Estilos de página y exportaciones de impresión

- Opción estética guardada del álbum de Dulce María (no es predeterminada): úsala solo cuando la persona pida ese estilo o confirme que desea reutilizarlo. Conserva el archivo de fondo junto al `.typ` y aplícalo a toda la hoja con `page(background: image(..., width: 100%, height: 100%, fit: "cover"))`. En cada slot dibuja, en este orden, una sombra negra translúcida desplazada 0.8 mm, un respaldo blanco sólido del tamaño del slot y la foto insetada 1.5 mm por lado. Así queda un contorno blanco fino y una sombra discreta alrededor de cada imagen. Esto modifica el fondo y contorno de las fotos; el margen exterior de la hoja (`book.margin_mm`) es independiente y no se cambia salvo que la persona lo pida. Mantén proporciones/recortes del solver, genera una vista previa y revísala antes del release.
- Para otros fondos, grosores o sombras que Fotobuch no expone como opciones, conserva el asset junto al `.typ` del proyecto y edita la plantilla Typst existente. Usa el fondo de página para cubrir hasta el borde de la hoja y dibuja sombra, marco y foto en ese orden.
- Para exportar cada hoja de un PDF final como JPG imprimible, usa `pdftoppm -jpeg -r 300 -jpegopt quality=95 <pdf-final> <carpeta-salida>/hoja`. Comprueba las dimensiones y DPI; a 22 × 14 pulgadas, 300 DPI produce 6600 × 4200 px por hoja. Verifica el número de archivos antes de asignar nombres: un rango inclusivo 06–20 corresponde a 15 hojas.
- Usa `build release` solo cuando la persona pida el PDF final o autorice explícitamente una exportación final. Informa de las advertencias de DPI que reporte Fotobuch para imágenes colocadas grandes.

Consulta también estas fuentes del proyecto para confirmar comportamiento actualizado:

- [CLI Quickstart](https://github.com/EddyXorb/fotobuch/blob/main/docs/book/src/cli/quickstart.md): flujo de inicio a fin.
- [CLI Reference](https://github.com/EddyXorb/fotobuch/blob/main/docs/book/src/cli/reference-generated.md): flags y sintaxis generadas desde el código.
- [CLI Concepts](https://github.com/EddyXorb/fotobuch/blob/main/docs/book/src/cli/concepts.md): filtros, direcciones de slots e importación XMP.
- [Configuration](https://github.com/EddyXorb/fotobuch/blob/main/docs/book/src/general/configuration.md): configuración, tamaño, portada y solver.
- [Printing](https://github.com/EddyXorb/fotobuch/blob/main/docs/book/src/general/printing.md): preparación del PDF para impresión.
