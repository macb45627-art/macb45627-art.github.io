# Pit y Diamante: sitio de noticias de F1, MotoGP y MLB

Sitio estático generado con `build.py`. Cada noticia tiene su propia dirección (`/noticias/<identificador>/`), hay portada, secciones de MLB, MotoGP y Fórmula 1, análisis, buscador con filtros, favoritos, modo claro y oscuro, SEO (títulos, descripciones, Open Graph, datos estructurados NewsArticle, sitemap y robots) y un panel de edición opcional.

## Carpetas
- `dist/`: el sitio ya generado, listo para subir.
- `data/articles.json`: noticias. `data/results.json`: tablas de resultados de F1 y MotoGP.
- `site.json`: nombre, dirección web, correo, formularios y redes sociales.
- `build.py`: generador (necesita Python 3 y `pip install pillow`).
- `admin/` y `.github/workflows/build.yml`: panel de edición y publicación automática.

## Antes de publicar: pon tu dirección web
`dist/` está generado con la dirección de ejemplo `https://TU-DOMINIO.com`. Con ella, el mapa del sitio, las etiquetas canónicas y las imágenes para redes apuntan a un sitio que no existe. Cámbiala y regenera:

    SITE_URL=https://tu-dominio.com python3 build.py

Si no tienes Python, dime tu dirección y te entrego `dist/` ya regenerado.

## Publicar gratis
- **Más sencillo:** sube el **contenido** de `dist/` (no la carpeta) a GitHub Pages o Cloudflare Pages.
- **Con publicación automática:** sube todo este proyecto a un repositorio de GitHub, activa GitHub Pages con la fuente "GitHub Actions" y define la variable de repositorio `SITE_URL`. Cada cambio en `main` regenera y publica el sitio.

## Panel de administración (opcional, sin probar)
`admin/` usa Decap CMS y edita `data/articles.json` en tu repositorio. Para que funcione tienes que cambiar `repo` en `admin/config.yml` y configurar el inicio de sesión con GitHub siguiendo la documentación de Decap CMS (hace falta un servicio de autenticación OAuth). No he podido probar este flujo desde aquí. La protección real es el inicio de sesión de GitHub: quien no tenga permiso de escritura en el repositorio no puede publicar. Los cambios pasan por revisión (`editorial_workflow`) antes de publicarse.

## Añadir una noticia a mano
Añade un objeto a `data/articles.json` con `id`, `sport` (`f1`, `moto` o `mlb`), `iso` (AAAA-MM-DD), `title`, `lede`, `badge`, `facts` (`"Etiqueta|Valor"`), `body` (secciones con `h` y `p`), `source`, `tags`, `author` y, si quieres, `image` (archivo dentro de `assets/img/`) y `credit`. Después ejecuta `build.py`.

## Imágenes
Las ilustraciones son gráficos vectoriales generados, no fotografías. Para usar fotos reales, guárdalas en `assets/img/`, indica su nombre en `image` y su crédito en `credit`, y asegúrate de tener licencia para publicarlas. No copies fotos de otras webs sin permiso.

## Qué no incluye
- **Fotografías de agencia:** requieren una licencia.
- **Datos automáticos desde APIs deportivas:** el sitio es estático. Los datos se actualizan editando los JSON (a mano, con el panel o pidiéndoselo a Claude).
- **Estadísticas de visitas y "más leídas":** hace falta un servicio de analítica (por ejemplo Cloudflare Web Analytics o GoatCounter). Hoy la portada muestra "Destacadas de la redacción".
- **Programación de publicaciones:** no hay. Una fecha futura no oculta la noticia.
- **Boletín, formulario de contacto y redes sociales:** se activan rellenando `newsletter_action`, `contact_form_action`, `email` y `social` en `site.json` con tu servicio (Buttondown, Formspree, etc.). Mientras estén vacíos, el sitio muestra "próximamente".
- **Artículos de opinión, entrevistas, calendario de 2027 y clasificaciones de MLB:** no hay datos verificados para esas secciones.

## Probar en local
    cd dist && python3 -m http.server 8000

y abre http://localhost:8000. El buscador necesita un servidor, no funciona abriendo los archivos directamente.

## Aviso editorial
Los textos están elaborados con asistencia de IA a partir de las fuentes enlazadas. Revísalos antes de publicarlos como medio. La plantilla de privacidad y cookies es orientativa y debe revisarse si añades analítica, publicidad o suscripciones.
