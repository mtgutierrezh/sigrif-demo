# SIGRIF — Sistema de diseño
> Terminal topográfico de riesgo de incendios al atardecer. Una superficie oscura de comando donde la tipografía editorial y un único acento lima marcan el riesgo sobre imágenes satelitales de los cerros de Valparaíso. Cada dato, coordenada y marca temporal se lee en mono, como si fuera telemetría de campo.

**Tema:** dark
**Referencia de estilo:** INVERSA (`docs/DESIGN_INVERSA.md`). Mantenemos su esencia —canvas casi negro con subtono oliva, tipografía humanista a gran escala, mono para interfaz, acento lima único, superficies planas sin sombras y radios de 3,6 px— y la adaptamos a un producto de consulta y monitoreo de riesgo.

---

## 1. Concepto

SIGRIF no es un tablero corporativo ni una landing de marketing. Es una **herramienta de consulta territorial**: un mapa que se lee como una carta topográfica y un panel que se lee como una bitácora de misión. La interfaz debe responder tres preguntas en menos de cinco segundos:

1. ¿Qué zona estoy mirando?
2. ¿Cuál es su nivel de riesgo y desde cuándo?
3. ¿Qué variable explica ese nivel?

El mapa es la superficie principal. El texto y los datos lo acompañan; no compiten con él. La estética es sobria, técnica y humana: fondo oscuro, imagen satelital real, cifras en mono y un acento lima que solo aparece cuando hay algo que señalar.

### Principios

- **Mapa primero.** La geografía manda. El resto de la interfaz se organiza alrededor del mapa, no al revés.
- **Un solo acento.** El lima es la voz de SIGRIF. Se usa para la acción principal, la zona seleccionada y el riesgo bajo. El riesgo alto tiene una excepción funcional controlada (ver §5).
- **Tipografía editorial.** Los titulares grandes explican; el mono anota. No se usan dos sans distintas ni se mezclan roles.
- **Componentes de instrumento.** Bordes finos, radios mínimos, cero sombras. La profundidad se logra con contraste y escala, no con elevación.
- **Honestidad de datos.** Toda cifra muestra unidad, fuente y marca temporal. La demo declara que los datos son sintéticos.

---

## 2. Tokens — Color

| Nombre | Valor | Token | Rol |
|---|---|---|---|
| Obsidian Loam | `#13140e` | `--color-obsidian-loam` | Lienzo, fondo del mapa, superficies. Casi negro con subtono oliva. |
| Bone Vellum | `#f4f3e8` | `--color-bone-vellum` | Texto principal, titulares, iconos, bordes sobre oscuro. Blanco cálido, no LCD. |
| Iron Filings | `#404040` | `--color-iron-filings` | Bordes finos, separadores, reglas de baja énfasis. |
| Drift Ash | `#84837b` | `--color-drift-ash` | Texto secundario, placeholders, “sin dato”. |
| Lime Surveyor | `#ebfc72` | `--color-lime-surveyor` | Acento de marca y acción principal. Riesgo bajo. |
| Marsh Olive | `#bacd31` | `--color-marsh-olive` | Transición del lima; riesgo medio. |
| Ember Alert | `#e2664a` | `--color-ember-alert` | **Excepción funcional:** solo riesgo alto, en mapa y badges. Nunca en navegación, botones ni marca. |
| Bone Muted | `#d8d7cc` | `--color-bone-muted` | Texto sobre superficies elevadas o imágenes. |

### Reglas de uso

- El **lima** es el único acento de marca. Si un elemento no es acción principal, zona seleccionada o riesgo bajo, no va en lima.
- El **ember** es un color de dato, no de marca. Aparece únicamente en el mapa, la leyenda y los badges de riesgo alto. No se usa para botones, links, foco ni decoración.
- El **verde oliva** solo aparece en la escala de riesgo y en degradados del lima. No se usa como color de texto.
- No se usa `#000000`. El subtono oliva de `#13140e` es lo que hace que el oscuro se sienta orgánico.
- No se agregan colores nuevos. Si hace falta un estado, se resuelve con borde, opacidad, patrón o tipografía.

---

## 3. Tokens — Tipografía

### Display y cuerpo — `--font-sigrif-sans`
Sustituto de NB International Pro: **Inter**, **Söhne** o `system-ui`. Es la voz editorial. Titulares a 58–72 px, cuerpo a 18 px, etiquetas de interfaz a 13–14 px. Tracking de `-0.03em` en toda la familia.

- Pesos: 400, 500
- Tamaños: 13, 14, 18, 29, 58, 72 px
- Alturas de línea: 0.90, 1.06, 1.20, 1.25, 1.62

### Interfaz y datos — `--font-sigrif-mono`
**JetBrains Mono**, **IBM Plex Mono** o **Space Mono**. Se usa en etiquetas, coordenadas, cifras, badges, botones, timestamps y notas al pie. La geometría mono comunica instrumento, no decoración.

- Pesos: 300, 400, 700
- Tamaños: 13, 14, 18, 29, 65 px
- Alturas de línea: 1.20, 1.25, 1.28

### Escala

| Rol | Familia | Peso | Tamaño | Altura | Tracking | Token |
|---|---|---|---|---|---|---|
| caption | mono | 400 | 13 px | 1.20 | 0 | `--text-caption` |
| body | sans | 400 | 18 px | 1.62 | -0.54 px | `--text-body` |
| subheading | sans | 400 | 29 px | 1.28 | 0 | `--text-subheading` |
| heading | sans | 400 | 58 px | 1.06 | -1.74 px | `--text-heading` |
| display | sans | 400 | 72 px | 0.90 | -2.16 px | `--text-display` |
| data-xl | mono | 300 | 65 px | 1.20 | 0 | `--text-data-xl` |
| data-md | mono | 400 | 29 px | 1.25 | 0 | `--text-data-md` |

No se usa cuerpo bajo 18 px en la sans. No se centra el cuerpo de texto: la lectura es de bitácora, alineada a la izquierda.

---

## 4. Espaciado, radios y layout

**Densidad:** cómoda, con mucho aire.

### Escala de espaciado

| Nombre | Valor | Token |
|---|---|---|
| 5 | 5 px | `--spacing-5` |
| 7 | 7 px | `--spacing-7` |
| 14 | 14 px | `--spacing-14` |
| 18 | 18 px | `--spacing-18` |
| 21 | 21 px | `--spacing-21` |
| 29 | 29 px | `--spacing-29` |
| 59 | 59 px | `--spacing-59` |
| 86 | 86 px | `--spacing-86` |
| 104 | 104 px | `--spacing-104` |
| 119 | 119 px | `--spacing-119` |

### Radios

| Elemento | Valor |
|---|---|
| badges y tags | 3,6 px |
| inputs | 3,6 px |
| botones | 3,6 px |
| tarjetas y paneles | 0 px |
| mapa | 0 px |

### Layout

- Ancho máximo de contenido: **1200 px**.
- Separación entre secciones: **86–104 px**.
- Padding de panel: **14–18 px**.
- Separación entre elementos: **18 px**.
- El mapa y las imágenes satelitales van a sangre (`100vw`), sin radio, borde ni overlay.
- La retícula de contenido es de **2–3 columnas máximo**. No es un dashboard denso.

---

## 5. Codificación de riesgo

El riesgo es el dato central. Para que el mapa sea legible sin romper el sistema, definimos una **escala funcional de tres pasos** que vive solo dentro del mapa, la leyenda y los badges.

| Nivel | Color | Token | Uso |
|---|---|---|---|
| Bajo | `#ebfc72` | `--risk-low` | Relleno del polígono, badge, leyenda. |
| Medio | `#bacd31` | `--risk-medium` | Relleno del polígono, badge, leyenda. |
| Alto | `#e2664a` | `--risk-high` | Relleno del polígono, badge, leyenda. Excepción funcional. |
| Sin dato | `#84837b` | `--risk-none` | Zona sin lectura o fuera de cobertura. |

### Reglas

- El relleno del polígono usa el color de riesgo al **24 % de opacidad**; el borde, al **100 %** y 1,5 px.
- La zona seleccionada usa un contorno **lima de 2 px** y un halo de 4 px al 18 %. El color de riesgo no cambia al seleccionar.
- El nivel siempre se acompaña de **texto** (“Bajo”, “Medio”, “Alto”) y del **score** (`0,00–1,00`). Nunca se comunica solo con color.
- Bandas de presentación: `0,00–0,39` Bajo, `0,40–0,69` Medio, `0,70–1,00` Alto. Son bandas de interfaz; el nivel final lo define el modelo y se muestra tal como llega.
- La leyenda es obligatoria y visible, en mono de 13 px, con los cuatro estados.
- El ember no se usa fuera de esta escala. Si el riesgo alto necesita una acción, la acción sigue siendo lima o ghost.

---

## 6. Componentes

### 6.1 Barra superior (app shell)
Transparente sobre el mapa o el hero. Altura 59 px. A la izquierda, wordmark **SIGRIF** en sans 14 px, `Bone Vellum`, tracking `-0.03em`. Al centro o derecha, navegación en mono 13 px: **Mapa**, **Zonas**, **Metodología**. A la derecha, un estado de demo en mono 13 px: `● DEMO · DATOS SINTÉTICOS` con punto lima. Sin fondo, sin borde, sin sombra; si el fondo es una imagen, se permite un degradado vertical sutil de `#13140e` al 0 % → 60 % para asegurar contraste.

### 6.2 Hero
Imagen satelital a sangre de los cerros y quebradas de Valparaíso, sin radio ni borde. Contenido alineado abajo a la izquierda, dentro de 1200 px. Titular en sans 72 px, `Bone Vellum`, línea 0.90, tracking `-2.16px`: **“El riesgo de incendio, cerro por cerro.”** Bajada en sans 18 px, máximo 52 caracteres por línea. Debajo, botón lima **“Explorar mapa”** y botón ghost **“Ver metodología”**. En la esquina inferior derecha, un bloque mono de 13 px con coordenadas y última actualización.

### 6.3 Superficie del mapa
Leaflet a pantalla completa, sin radio. Basemap oscuro (CARTO Dark Matter o equivalente) con atribución visible. Controles de zoom en la esquina inferior derecha, cuadrados de 29 × 29 px, borde `Iron Filings`, fondo `Obsidian Loam` al 80 %, icono `Bone Vellum`. Escala gráfica en mono 13 px. Los polígonos de zona se dibujan según §5. Hover: borde 2 px `Bone Vellum` y tooltip mono con nombre, nivel y score. Click: selecciona la zona y abre el panel. El mapa nunca se cubre con tarjetas flotantes grandes; el panel es la única superficie de detalle.

### 6.4 Panel de zona
Panel lateral de 360–420 px, fondo `Obsidian Loam`, borde izquierdo 1 px `Iron Filings`, sin sombra. Contenido:
- Nombre de la zona en sans 29 px y comuna en mono 13 px `Drift Ash`.
- Badge de riesgo (ver 6.5) y score en mono 65 px, peso 300, alineado a la izquierda.
- “Actualizado” en mono 13 px con timestamp ISO 8601 y zona horaria.
- Lista de variables en mono 13 px: temperatura (°C), humedad (%), viento (km/h), vegetación (0–1), pendiente (°). Cada fila con etiqueta a la izquierda y valor a la derecha, separadas por una línea de 1 px `Iron Filings`.
- Fuente del dato y enlace a la metodología.
- Acción principal lima: **“Simular lectura”** (solo demo) o **“Actualizar”**. Acción secundaria ghost: **“Ver historial”**.
- En móvil, el panel se convierte en bottom sheet con handle de 3,6 px y altura 60 %.

### 6.5 Badge de riesgo
Mono 13 px, mayúsculas, padding 5 × 7 px, radio 3,6 px. Fondo del color de riesgo, texto `Obsidian Loam`. Para “Sin dato”, fondo transparente, borde 1 px `Drift Ash`, texto `Drift Ash`. El badge nunca se usa como botón.

### 6.6 Tabla de zonas
Tabla de 2–3 columnas: Zona, Nivel, Score, Actualizado. Encabezado mono 13 px en `Drift Ash`, filas con borde inferior 1 px `Iron Filings`, sin zebra. Números alineados a la derecha en mono. La fila seleccionada se marca con borde izquierdo lima de 2 px, no con fondo. En móvil, la tabla se convierte en lista de tarjetas sin radio, con el badge a la derecha.

### 6.7 Tira de telemetría
Franja horizontal de 59 px, borde superior e inferior 1 px `Iron Filings`, sin fondo. Cuatro métricas en mono 13 px: zonas monitoreadas, última ingesta, versión del modelo, latencia p95. Etiqueta en `Drift Ash`, valor en `Bone Vellum`. En móvil se muestra en dos columnas.

### 6.8 Botones
- **Primario lima:** fondo `Lime Surveyor`, texto `Obsidian Loam`, mono 14 px, padding 14 × 18 px, radio 3,6 px, mayúsculas. Único elemento de alta saturación de la pantalla.
- **Ghost:** fondo transparente, texto `Bone Vellum`, borde 1 px `Iron Filings`, mono 14 px, padding 14 × 18 px. Para navegación y acciones secundarias.
- **Texto:** sin borde, mono 13 px, subrayado solo en hover.
- Altura mínima táctil: 44 px. Foco visible: contorno lima de 2 px con offset 2 px.

### 6.9 Búsqueda e inputs
Input de búsqueda de zona: fondo transparente, solo borde inferior 1 px `Iron Filings`, texto sans 14 px `Bone Vellum`, placeholder `Drift Ash`. Sin radio en el campo. Al enfocar, el borde inferior pasa a lima. Selector de comuna con el mismo tratamiento.

### 6.10 Estados
- **Cargando:** línea lima de 2 px que recorre el borde superior del panel; esqueletos de texto en `Iron Filings` al 40 %. Sin spinners circulares.
- **Vacío:** titular sans 29 px “Sin datos para esta zona” y texto mono 13 px con la fecha de la última búsqueda. Acción ghost “Reintentar”.
- **Error:** borde izquierdo de 2 px `Ember Alert` en el panel, titular “No pudimos actualizar el riesgo”, texto mono con el código de error y acción lima “Reintentar”. El error no usa fondo rojo.
- **Actualización en vivo:** el timestamp parpadea una vez en lima; no se usan animaciones de pulso continuas.

### 6.11 Footer
Franja `Obsidian Loam` con borde superior 1 px `Iron Filings`, padding superior 86 px. Tres columnas en mono 13 px: fuentes (IDE Chile, CONAF, DMC, BCN SIIT), aviso (“Datos sintéticos para demo; no reemplaza alertas oficiales”), y versión + timestamp. Sin redes sociales, sin newsletter.

### 6.12 Leyenda del mapa
Bloque de 180 px de ancho, fondo `Obsidian Loam` al 90 %, borde 1 px `Iron Filings`, padding 14 px. Título mono 13 px “Nivel de riesgo”. Cuatro filas con muestra de 14 × 14 px, etiqueta y rango de score. Se puede colapsar; en móvil inicia colapsada.

---

## 7. Layout y responsive

### Escritorio (≥ 1024 px)
- Mapa a sangre ocupando el 100 % del viewport bajo la barra superior.
- Panel de zona a la derecha, 380 px, superpuesto al mapa con borde izquierdo.
- Hero solo en la portada; en la vista de mapa no hay hero.
- Contenido editorial (metodología, fuentes) en columna de 1200 px, 2 columnas máximo.

### Tablet (640–1023 px)
- Panel de 320 px.
- La tira de telemetría pasa a 2 × 2.
- El hero baja el titular a 58 px.

### Móvil (< 640 px)
- Mapa a pantalla completa.
- Panel como bottom sheet al 60 %, arrastrable, con handle.
- Barra superior de 59 px con wordmark y menú; la navegación se abre en un sheet.
- Titular del hero a 44 px (excepción de la escala, solo móvil).
- La tabla de zonas se convierte en lista.
- Los controles del mapa se reducen a zoom y leyenda.

---

## 8. Movimiento

- Transiciones de 120–180 ms, `ease-out`. Sin rebotes, sin elasticidad.
- `flyTo` del mapa: 600 ms, `easeLinearity`.
- Aparición del panel: 180 ms, opacidad + desplazamiento de 8 px.
- Cambio de riesgo: cross-fade de 200 ms en el relleno del polígono.
- Respetar `prefers-reduced-motion`: sin `flyTo`, sin desplazamientos; solo cambios de opacidad.

---

## 9. Accesibilidad

- Contraste mínimo 4,5:1 para texto y 3:1 para elementos gráficos. `Bone Vellum` sobre `Obsidian Loam` cumple; el lima se usa con texto oscuro.
- El riesgo nunca se comunica solo por color: siempre hay etiqueta y score.
- Foco visible en todos los interactivos: contorno lima de 2 px, offset 2 px.
- Navegación completa por teclado: barra, mapa (zonas como botones), panel, tabla.
- El mapa tiene una alternativa textual: la tabla de zonas y el panel son la fuente accesible.
- `aria-live="polite"` para el timestamp y el nivel cuando se actualizan.
- Imágenes satelitales con `alt` descriptivo; las decorativas, `alt=""`.
- No se usa texto sobre imagen sin degradado o fondo que garantice contraste.

---

## 10. Contenido y formato de datos

- **Niveles:** `Bajo`, `Medio`, `Alto`, `Sin dato`. Se muestran capitalizados; en código, `low`, `medium`, `high`, `none`.
- **Score:** número entre `0,00` y `1,00`, con coma decimal en la interfaz y punto en la API.
- **Fechas:** ISO 8601 en API; en interfaz, `19 oct 2026 · 21:40 CLT` en mono.
- **Unidades:** siempre visibles: °C, %, km/h, mm, 0–1, °.
- **Coordenadas:** latitud y longitud con 4 decimales, formato `-33,0470 / -71,6120`.
- **Fuentes:** toda cifra muestra fuente y fecha de consulta. La demo declara “datos sintéticos”.
- **Voz:** español neutro, frases cortas, sin marketing. “Riesgo alto en Quilpué”, no “¡Alerta máxima!”.
- **Errores:** explican qué pasó y qué hacer; no culpan al usuario.

---

## 11. Do's and Don'ts

### Do
- Usa titulares sans de 58–72 px, peso 400, línea 0.90 y tracking `-0.03em`.
- Usa el lima para la acción principal, la zona seleccionada y el riesgo bajo.
- Deja que las imágenes satelitales sangren a los cuatro bordes, sin radio, borde ni overlay.
- Usa mono para etiquetas, cifras, coordenadas, badges y timestamps.
- Mantén radios de 3,6 px en botones, inputs y badges; 0 px en paneles y mapa.
- Separa secciones con 86–104 px de aire, no con divisores ni cambios de fondo.
- Muestra siempre nivel + score + timestamp.
- Usa el ember solo para riesgo alto, dentro del mapa y los badges.

### Don't
- No agregues sombras. La profundidad viene del contraste y la escala.
- No introduzcas un segundo acento de marca. El ember es funcional y restringido.
- No uses cuerpo sans bajo 18 px.
- No uses `#000000` como fondo.
- No redondees más de 3,6 px en componentes.
- No uses fondos de color en tarjetas o paneles.
- No centres el cuerpo de texto.
- No uses semáforos de tres colores fuera del mapa y la leyenda.
- No uses emojis, ilustraciones, gradientes decorativos ni glassmorphism.
- No muestres datos sin fuente, unidad o fecha.

---

## 12. Agent Prompt Guide

**Colores rápidos**
- fondo: `#13140e`
- texto: `#f4f3e8`
- borde: `#404040`
- acento: `#ebfc72`
- texto secundario: `#84837b`
- riesgo alto: `#e2664a` (solo dato)

**Ejemplos de prompt**

1. **Hero SIGRIF:** imagen satelital a sangre de los cerros de Valparaíso, contenedor de 1200 px, titular Inter 72 px peso 400 color `#f4f3e8`, línea 0.90, tracking `-2.16px`, alineado abajo a la izquierda. Botón lima `#ebfc72` con texto `#13140e`, JetBrains Mono 14 px, radio 3,6 px, padding 14 × 18 px. Botón ghost con borde `#404040`.

2. **Mapa de riesgo:** Leaflet a pantalla completa, basemap oscuro, polígonos de zona con relleno al 24 % y borde 1,5 px del color de riesgo. Zona seleccionada con contorno lima de 2 px. Tooltip mono 13 px con nombre, nivel y score. Leyenda de cuatro estados en la esquina inferior izquierda.

3. **Panel de zona:** panel de 380 px, fondo `#13140e`, borde izquierdo `#404040`, sin sombra. Nombre en Inter 29 px, comuna en mono 13 px `#84837b`, badge de riesgo, score en JetBrains Mono 65 px peso 300, timestamp ISO, lista de variables con separadores de 1 px y botón lima “Simular lectura”.

4. **Tabla de zonas:** tabla de 3 columnas (Zona, Nivel, Score, Actualizado), encabezado mono 13 px `#84837b`, filas con borde inferior `#404040`, números en mono alineados a la derecha, fila seleccionada con borde izquierdo lima de 2 px.

5. **Footer:** franja `#13140e` con borde superior `#404040`, padding superior 86 px, tres columnas en mono 13 px: fuentes, aviso de datos sintéticos y versión + timestamp.

---

## 13. Marcas de referencia

- **Planet Labs** — imagen satelital a sangre, canvas oscuro y anotación de datos en un solo color.
- **Sentinel Hub** — mapa como héroe, texto mínimo y cromo utilitario.
- **Radiant Earth** — estética dark de conservación y observación de la Tierra, tipografía editorial y acento restringido.
- **Stripe Press** — uso editorial de una humanista a gran escala sobre fondo oscuro, tratado como publicación.
- **Vercel** — actitud tipográfica: canvas oscuro, mono para interfaz, sans humanista para titulares, botones casi sin radio y superficies planas.

---

## 14. Quick Start

### CSS Custom Properties

```css
:root {
  --color-obsidian-loam: #13140e;
  --color-bone-vellum: #f4f3e8;
  --color-bone-muted: #d8d7cc;
  --color-iron-filings: #404040;
  --color-drift-ash: #84837b;
  --color-lime-surveyor: #ebfc72;
  --color-marsh-olive: #bacd31;
  --color-ember-alert: #e2664a;

  --risk-low: #ebfc72;
  --risk-medium: #bacd31;
  --risk-high: #e2664a;
  --risk-none: #84837b;

  --font-sigrif-sans: 'Inter', 'Söhne', ui-sans-serif, system-ui, -apple-system, 'Segoe UI', Roboto, sans-serif;
  --font-sigrif-mono: 'JetBrains Mono', ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;

  --text-caption: 13px;
  --leading-caption: 1.2;
  --text-body: 18px;
  --leading-body: 1.62;
  --tracking-body: -0.54px;
  --text-subheading: 29px;
  --leading-subheading: 1.28;
  --text-heading: 58px;
  --leading-heading: 1.06;
  --tracking-heading: -1.74px;
  --text-display: 72px;
  --leading-display: 0.9;
  --tracking-display: -2.16px;
  --text-data-xl: 65px;
  --text-data-md: 29px;

  --spacing-5: 5px;
  --spacing-7: 7px;
  --spacing-14: 14px;
  --spacing-18: 18px;
  --spacing-21: 21px;
  --spacing-29: 29px;
  --spacing-59: 59px;
  --spacing-86: 86px;
  --spacing-104: 104px;
  --spacing-119: 119px;

  --radius-md: 3.6px;
  --page-max-width: 1200px;
  --element-gap: 18px;
  --section-gap: 86px;
}
```

### Tailwind v4

```css
@theme {
  --color-obsidian-loam: #13140e;
  --color-bone-vellum: #f4f3e8;
  --color-bone-muted: #d8d7cc;
  --color-iron-filings: #404040;
  --color-drift-ash: #84837b;
  --color-lime-surveyor: #ebfc72;
  --color-marsh-olive: #bacd31;
  --color-ember-alert: #e2664a;

  --color-risk-low: #ebfc72;
  --color-risk-medium: #bacd31;
  --color-risk-high: #e2664a;
  --color-risk-none: #84837b;

  --font-sigrif-sans: 'Inter', 'Söhne', ui-sans-serif, system-ui, sans-serif;
  --font-sigrif-mono: 'JetBrains Mono', ui-monospace, SFMono-Regular, monospace;

  --text-caption: 13px;
  --text-body: 18px;
  --text-subheading: 29px;
  --text-heading: 58px;
  --text-display: 72px;
  --text-data-xl: 65px;
  --text-data-md: 29px;

  --spacing-5: 5px;
  --spacing-7: 7px;
  --spacing-14: 14px;
  --spacing-18: 18px;
  --spacing-21: 21px;
  --spacing-29: 29px;
  --spacing-59: 59px;
  --spacing-86: 86px;
  --spacing-104: 104px;
  --spacing-119: 119px;

  --radius-md: 3.6px;
}
```

---

## 15. Implementación

- **Stack:** React + Vite, TypeScript, Leaflet (`react-leaflet`), CSS Modules o Tailwind v4 con los tokens de §14.
- **Fuentes:** Inter y JetBrains Mono desde Google Fonts o self-hosted. `font-display: swap`.
- **Mapa:** CARTO Dark Matter o Stadia Alidade Smooth Dark; atribución visible. Los polígonos vienen de `GET /api/v1/zones` (GeoJSON) y el detalle de `GET /api/v1/zones/{id}`.
- **Estado:** el mapa y el panel comparten la zona seleccionada; la tabla y el panel comparten el nivel y el score. No se duplican fuentes de verdad.
- **Datos:** la demo usa datos sintéticos; la interfaz muestra el aviso y el timestamp. No se inventan métricas de producción.
- **Sin kit de UI:** los componentes se construyen con los tokens. No se usa Material, Bootstrap ni una librería que imponga radios, sombras o colores.
- **Iconografía:** línea de 1,5 px, `Bone Vellum`; sin relleno, sin emoji. Para controles del mapa, iconos propios o Lucide con stroke 1,5.
- **Rendimiento:** el mapa se carga bajo demanda; las imágenes satelitales usan `loading="lazy"` y `srcset`; el panel no bloquea el primer render.
- **Pruebas visuales:** una captura de referencia por componente en `docs/design/` cuando se implemente el frontend.

---

## 16. Checklist de QA

- [ ] ¿El fondo es `#13140e` y no `#000000`?
- [ ] ¿El lima aparece solo en acción principal, zona seleccionada y riesgo bajo?
- [ ] ¿El ember aparece solo en riesgo alto, mapa, leyenda y badge?
- [ ] ¿Los titulares usan la sans a 58–72 px con tracking `-0.03em`?
- [ ] ¿Las etiquetas, cifras y timestamps usan mono?
- [ ] ¿Los radios son 3,6 px en botones/inputs/badges y 0 px en paneles/mapa?
- [ ] ¿No hay sombras ni gradientes decorativos?
- [ ] ¿Cada riesgo muestra etiqueta + score + timestamp?
- [ ] ¿La leyenda está visible y el riesgo no se comunica solo por color?
- [ ] ¿El foco es visible y la navegación por teclado funciona?
- [ ] ¿El layout móvil usa bottom sheet y la tabla se convierte en lista?
- [ ] ¿Se respeta `prefers-reduced-motion`?
- [ ] ¿La demo declara “datos sintéticos” y no reemplaza alertas oficiales?
- [ ] ¿Cada dato tiene fuente, unidad y fecha?
