# Guía breve de edición — Raúl Torres (v1, para revisión)

## Qué pude y qué no pude revisar
- **REEL 54: no se pudo abrir.** Está en privado en Drive (el conector devuelve el archivo vacío y la descarga pide inicio de sesión). Lo mismo pasa con los demás reels de la carpeta de referencias. **Esta guía NO está basada en REEL 54.** Los puntos que dependen de él están marcados «pendiente REEL 54».
- **Sí revisé:**
  - **REEL 40** (17.8 s): el único reel original de la carpeta que tengo en mi equipo (coincide byte a byte en tamaño con el de Drive, 12 861 154 bytes).
  - **REEL 56, 57 y 58** (24.1 s, 35.2 s y 42.5 s): coinciden en tamaño exacto con mis propios renders (V6B, DINERO V1B, EMPIEZA V1B), así que los conozco al detalle. Reflejan tu feedback, pero no son una referencia independiente: son ediciones mías.
  - **Tu feedback** de esta conversación (V1 a V5 de «5 hábitos»).
  - **La captura de tu ranking de tarjetas de crédito** (IMG_2071).
- **Qué cambia si me compartes REEL 54:** tipografía exacta, color y tamaño de títulos y subtítulos. Mientras tanto, uso Poppins (la fuente de tus reels 56–58).

## 1. Tipografía y tratamiento de texto
| Elemento | Decisión | Dónde se ve |
|---|---|---|
| Subtítulos | Poppins Bold 56 px, **amarillo #FFD721**, MAYÚSCULAS, sombra negra suave (60–70 %), máx. 2 líneas, centrados a la altura de las manos (y ≈ 1195–1290 de 1920) | REEL 56 (0:03, 0:12), REEL 57 (0:08), REEL 58 (0:30) |
| Títulos | Poppins ExtraBold, blanco, **sombra suave y sin trazo**; abajo en la zona de subtítulos al inicio y arriba cuando hay listado | 5 hábitos V4/V5 (no está en la carpeta); tu feedback |
| Rótulos de personaje | Poppins ExtraBold ~106 px, POBRE rojo #FF3838 / RICO verde #32D74B, misma altura, centrados sobre cada personaje | REEL 56 (0:02 a 0:24) |
| Listado | Números en círculos negros con borde blanco fino; nombres Poppins Bold blanco 30–33 px, sombra suave, **máx. 2 renglones**, aparecen cuando él lo dice y se quedan | REEL 40 (2.0 s a 17 s) para el comportamiento; tu captura IMG_2071 para los círculos |
- **Ojo con REEL 40:** sus encabezados «NECESITAS / SI QUIERES» (0:00 a 0:17) usan una tipografía condensada gruesa **con contorno** en rojo/verde/blanco. Eso choca con tu regla «títulos sin trazo»; copio la estructura, no el contorno.
- Los textos nunca cubren la cara. Márgenes seguros: ~250 px arriba y ~380 px abajo libres para la interfaz de Instagram y TikTok.

## 2. Encuadre y zooms
- **Se repite:** plano fijo, sin zoom constante. En REEL 40 la cara no se mueve en 17.8 s; en REEL 56–58 Raúl va a 1.2× con la cabeza a y ≈ 835.
- **Depende del formato:** el zoom es un evento, no un estado. Solo lo usé al arrancar un listado (de 1.0× a 1.25× en 0.7 s, reencuadrando a Raúl a la izquierda para dar espacio a los números; V4 de 5 hábitos).

## 3. Ritmo de cortes
- **Se repite:** cortes secos dentro de los silencios, sin transiciones; pausa entre frases ≈ 0.3 s; nunca se corta la última sílaba. Cada corte deja ~0.12 s antes y ~0.22 s después de la voz.
- **Depende del formato:**
  - En diálogos se cambia de personaje cada 2–5 s y la velocidad es de 1.1× (REEL 56–58).
  - En monólogo emotivo propongo 1.0×.
  - En listado, cada nombre se sincroniza con la palabra (REEL 40: cada fila entra en el momento en que dice la frase).

## 4. Música
- **Vigente:** instrumental elegante y tranquila (piano suave + pad, ~66 BPM, sin batería), unos 10 dB bajo la voz y ducking del 60 % mientras habla. Es la de «5 hábitos» tras tu feedback.
- **REEL 56–58** llevan la pista anterior (92 BPM con pulso). No es la vigente.
- **REEL 40:** no pude confirmar si lleva música de fondo (las pausas quedan ~24 dB bajo la voz); pendiente de oírlo.

## 5. Efectos de sonido
- **Se repite:** pocos y puntuales, a −22 a −27 dB, siempre pegados a un evento visible. Voz siempre por encima.
- **Eventos con sonido:** nombre nuevo en un listado (susurro corto con tintineo), aparición de una imagen (pop), tarjeta de Follow (pop y clic).
- **Riser inicial:** era parte de la serie en diálogo (REEL 56–58, 0 a 1.45 s). En monólogos y listados se retiró por feedback: **no abrir con sonido**. Un riser solo vale si desemboca en un momento clave.

## 6. Cierre
- **Se repite:** tarjeta de Follow de Raúl (versión limpia, sin la marca «Creado con VideoEffects.com», que el original sí trae) durante los últimos 1.85 s, con animación «Seguir» y luego «Siguiendo». El video termina justo tras la última frase.
- **Posición vigente:** debajo de los subtítulos, centrada, ~800 px de ancho (feedback V5). En REEL 56–58 iba arriba, a 22.2 s, 33.4 s y 40.7 s respectivamente.

## 7. Voz y color (se repiten)
- Voz: filtro de graves a 85 Hz, reducción de ruido, EQ correctiva, de-esser, compresión 2:1 y nivelación por toma; −14 a −15 LUFS y pico ≤ −2 dBTP.
- Color: el material de Raúl llega en Rec.709; no se aplica conversión desde S-Log3.

## 8. Resumen: lo que se repite vs lo que cambia por formato
- **Siempre:** Poppins, subtítulos amarillos a la altura de las manos, texto fuera de la cara, cortes secos en silencios, voz sobre la música, efectos puntuales, cierre con Follow limpio.
- **Según el formato:** rótulos POBRE/RICO (diálogo), círculos y nombres (listado), zoom y reencuadre (listado), velocidad 1.1× (diálogo), riser (solo si lleva a un momento clave).
