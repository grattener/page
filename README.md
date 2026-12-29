# Páginas

La portada del sitio genera automáticamente el índice con todas las carpetas que contienen su propio `index.html`.

Para agregar una página, crea una carpeta en la raíz del repositorio y coloca ahí su `index.html` junto con los recursos que necesite. Al publicarse en `main`, aparecerá en el índice automáticamente.

El índice público está en la portada del sitio; la presentación de ética vive en [`etica-yazaki/`](./etica-yazaki/).

## Skills para IA

El catálogo de skills está en [`skills/`](./skills/). La página [`skills/index.html`](./skills/index.html) detecta automáticamente cada carpeta directa bajo `skills/` que contenga un `SKILL.md` y enlaza a su archivo en GitHub. Para agregar o actualizar uno, crea o modifica `skills/<nombre>/SKILL.md` y sus referencias dentro de esa carpeta; al publicarlo en `main`, aparecerá en el catálogo.
