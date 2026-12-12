# Publicaciones de DC Servicio Técnico

Este repositorio guarda las imágenes y el registro de las publicaciones automáticas de **DC Servicio Técnico** (Dorian Contreras), que se programan en Buffer para Instagram, Facebook y TikTok. Es público solo para que Buffer pueda descargar las imágenes: no guardar aquí nada privado.

## El negocio

- Técnico a domicilio en **El Monte y alrededores** (Talagante, Isla de Maipo, Peñaflor, Padre Hurtado).
- Dorian Contreras, técnico eléctrico titulado e **instalador eléctrico autorizado SEC clase B**, con experiencia en redes de fibra y cobre.
- WhatsApp: **+56 9 3696 0695** · Web: **dcserviciotecnico.netlify.app** · Instagram: @dc.servtec.contacto · TikTok: @dc_servicio_tecnico
- Garantía de 30 días · Cotización sin compromiso · Visita sin costo si contrata.

## Los 7 servicios (rotan en este orden)

| # | `servicio` | Servicio | Ángulos posibles (variar; no repetir el mismo ángulo dentro de 4 semanas) |
|---|---|---|---|
| 1 | `electricidad` | Servicios eléctricos: enchufes, interruptores, puntos de luz, tableros, diferenciales, TE1 | automático que salta; enchufes tibios; zapatillas sobrecargadas; tablero antiguo sin diferencial; luces que parpadean; casa nueva o ampliación |
| 2 | `wifi` | Mejora de WiFi: repetidores, access points, mesh | piezas sin señal; se corta en videollamadas; lento de noche; teletrabajo; muchos equipos conectados; router mal ubicado |
| 3 | `camaras` | Cámaras de seguridad con vista en el celular | graban cuando importa; vacaciones; cámaras que se desconectan; imagen borrosa de noche; ver la casa desde el trabajo |
| 4 | `red` | Puntos de red con cable UTP | consola o TV que se traba; teletrabajo estable; WiFi saturado; cable mal hecho |
| 5 | `cable` | Retiro de cable en desuso (coaxial, telefónico, cámaras) para liberar ductos para la fibra | no pudieron instalar la fibra; ductos tapados; cables viejos a la vista; condominios |
| 6 | `equipos` | Configuración de equipos: PC, Smart TV, decodificadores, impresoras | Smart TV sin apps; impresora que no imprime por WiFi; equipo nuevo sin configurar |
| 7 | `domotica` | Domótica básica: luces y enchufes controlados desde el celular | luces que se apagan solas al salir; simular que hay gente en casa; encender la estufa antes de llegar |

Temas de temporada que pueden reemplazar el ángulo (no el servicio): diciembre luces de Navidad (electricidad); enero–febrero aire acondicionado y vacaciones (electricidad, cámaras); junio–agosto estufas y calefactores (electricidad); septiembre Fiestas Patrias.

## Estilo de cada publicación

- Español de Chile, cercano y directo, de tú.
- **Objetivo: que la persona se preocupe o se identifique y escriba por WhatsApp.** Mostrar el problema y dejar la duda. **No dar la solución ni consejos paso a paso** (eso lo resuelve Dorian en la visita).
- Sin precios, sin estadísticas ni cifras inventadas, sin testimonios ni clientes inventados, sin prometer resultados.
- Texto (caption) de 500 a 900 caracteres: primera línea con gancho (pregunta o alerta, se ve antes del "más"); 2–4 líneas del problema; 3 señales de alerta con emoji; cierre con llamado a escribir; firma con nombre, "instalador eléctrico autorizado SEC", zona, WhatsApp y web; 8 a 12 hashtags locales y del servicio (#ElMonte #Talagante #IslaDeMaipo #Peñaflor #ServicioTecnico …).
- La web **dcserviciotecnico.netlify.app** va siempre: en Instagram como "dcserviciotecnico.netlify.app (link en la bio)"; en Facebook y en el aviso de WhatsApp tal cual (ahí se puede tocar); la imagen y el reel ya la muestran.

## Aviso para grupos de Facebook

Cada publicación lleva también un texto para que Dorian lo comparta a mano (con la imagen) en grupos de Facebook de vecinos y compraventa de El Monte, Talagante, Isla de Maipo, Peñaflor y Padre Hurtado. Se guarda en `publicaciones/AAAA-MM-DD-grupos.txt`.
- Mismo tema y enfoque (preocupar o identificar y llevar a escribir por WhatsApp, sin dar la solución, sin precios, cifras ni testimonios inventados).
- Tono de vecino de la zona que comenta algo, no de aviso publicitario: empezar con un saludo o pregunta a los vecinos; 3 a 4 párrafos cortos; 2 a 4 emojis; **sin asteriscos** (Facebook no los pone en negrita) y **sin hashtags**.
- Variar el comienzo y la redacción respecto del aviso de WhatsApp y del caption, para que no se vea copiado en varios grupos.
- Terminar con: "Dorian Contreras · Instalador eléctrico autorizado SEC · El Monte y alrededores", "📲 +56 9 3696 0695" y "🌐 dcserviciotecnico.netlify.app".

## Imagen

`python3 herramientas/generar.py publicaciones/AAAA-MM-DD.json imagenes/AAAA-MM-DD-servicio.jpg`
El JSON tiene `servicio`, `etiqueta` (2–3 palabras), `titulo` (2 líneas; la parte clave entre `*asteriscos*` sale en naranja; máx. ~20 caracteres por línea), `frase` (una línea, máx. ~45 caracteres), `preguntas` (3 preguntas cortas, máx. ~22 caracteres cada una) y `llamado` (máx. ~32 caracteres). Mirar la imagen generada antes de publicar: si algo se corta o se monta, acortar el texto y volver a generar.

## Reel (video)

`python3 herramientas/video.py publicaciones/AAAA-MM-DD.json videos/AAAA-MM-DD-servicio.mp4`
Usa el mismo JSON de la imagen y genera un video vertical de 13 s con música propia (herramientas/musica_reel.m4a): gancho con título y dibujo, "¿Te pasa esto?" con las 3 preguntas, y llamado con logo y WhatsApp. Para revisar antes, `... videos/x.mp4 --cuadros` guarda 3 cuadros clave como PNG: mirarlos y acortar textos si algo se corta.

## Historia de Instagram (lleva visitas a la web)

`python3 herramientas/video.py publicaciones/AAAA-MM-DD.json imagenes/AAAA-MM-DD-servicio-historia.jpg --historia` genera la imagen vertical del cierre (logo, llamado, WhatsApp y web). Se publica como historia con **sticker de enlace** a la web, 15 minutos después del reel. Es la única forma de que en Instagram la web se pueda tocar.

URL pública de cada imagen: `https://raw.githubusercontent.com/dcservteccontacto-debug/contenido-dc/main/imagenes/<archivo>`

## Buffer

- Organización: `6b1577ceed78690832f64f6e` (zona horaria America/Santiago)
- **Revisión obligatoria antes de todo:** al empezar, llamar a `get_account` y confirmar que `email` sea **dc.servtec.contacto@gmail.com** y que la organización `6b1577ceed78690832f64f6e` aparezca, y con `list_channels` que estén los 3 canales de abajo. Si no, avisar a Dorian de inmediato con una notificación ("Buffer está conectado con otra cuenta: reconecta el conector de Buffer en Claude con dc.servtec.contacto@gmail.com"), igual generar imagen, reel, historia y aviso, dejar los textos en `publicaciones/AAAA-MM-DD-textos.txt` y anotar en el registro que no se programó.
- Los archivos se suben primero con `upload_asset` (url pública de raw.githubusercontent.com) y se adjuntan en `create_post` por el `id` que devuelve.
- Instagram (empresa): canal `6b1579015ead0a865d332b9b` → **reel**: asset `{video: {url, metadata: {title, thumbnailOffset: 2500}}}` y `metadata.instagram = {type: "reel", shouldShareToFeed: true}`
- Facebook (página DC Servicio Técnico): canal `6b157a255ead0a865d335564` → **imagen**: asset `{image: {url, metadata: {altText}}}` y `metadata.facebook = {type: "post"}`
- TikTok (@dc_servicio_tecnico): canal `6b15897b5ead0a865d344a12` → `metadata.tiktok = {title: "<título corto de la imagen>"}`; se publica el **reel** como video (asset `{video: {url, metadata: {title}}}`). Texto más corto que en Instagram (300 a 450 caracteres), sin web, 6 a 8 hashtags.
- `schedulingType: "automatic"`, `mode: "customScheduled"`, `dueAt` = ese día a las **18:30** hora de Chile (offset tomado de `get_account.currentTime`).
- Historia de Instagram: mismo canal de Instagram, asset `{image: {url de la imagen -historia.jpg, metadata: {altText}}}`, `metadata.instagram = {type: "story", shouldShareToFeed: false, link: "https://dcserviciotecnico.netlify.app/"}`, texto corto (una línea), dueAt 15 minutos después del reel.
- URL pública de cada video: `https://raw.githubusercontent.com/dcservteccontacto-debug/contenido-dc/main/videos/<archivo>`

## Registro

`registro.json` lleva una entrada por publicación: fecha, servicio, ángulo, título, archivo de imagen e IDs de Buffer. Leerlo antes de elegir el tema para seguir la rotación y no repetir ángulos.
