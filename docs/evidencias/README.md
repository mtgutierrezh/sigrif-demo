# Evidencias de producto · SIGRIF

Selección de capturas reales del sistema desplegado, tomadas entre el **16 y el
29 de noviembre de 2026**. No se copió el ZIP completo: se eligieron las imágenes
que respaldan las afirmaciones del README, la cápsula y la presentación.

**Origen:** `EA3/EP3/evidencias/2026-11-16-final/screenshots/`, recapturas de
producción del 29-11-2026 (E2E y OCR) y re-render del reporte del 16-11-2026.
**Sitio:** <https://sigrif-valparaiso.duckdns.org>
**Verificación de URLs:** [`salidas/verificacion_2026-11-29.txt`](salidas/verificacion_2026-11-29.txt)

> Las capturas son evidencia histórica. Algunos contadores (alertas,
> evaluaciones, frescura) cambian con el uso; las cifras de la entrega se
> verifican en vivo con `/api/v1/status` y `/operaciones`.

## `mapa/`

| Archivo | Qué evidencia |
|---|---|
| [`02_mapa_riesgo.png`](mapa/02_mapa_riesgo.png) | Mapa de riesgo por zona, sin malla H3; niveles Bajo/Medio/Alto y panel de zona. |
| [`03_mapa_combustible.png`](mapa/03_mapa_combustible.png) | Capa de combustible derivada de CONAF 2019, con malla H3 res 8. |
| [`04_mapa_probabilidad.png`](mapa/04_mapa_probabilidad.png) | Capa de probabilidad histórica marcada como **experimental/no operativa**. |
| [`08_mapa_alto.png`](mapa/08_mapa_alto.png) | Zona 51 (Sector Tranque de la Luz) en nivel **Alto**, P(Alto) 1,00 y variables de la lectura. Es un **escenario simulado** con entrada manual, no una predicción real. |
| [`14_mapa_paleta.png`](mapa/14_mapa_paleta.png) | Paleta final de riesgo y leyenda compacta. |
| [`24_mapa_cerca_de_mi.png`](mapa/24_mapa_cerca_de_mi.png) | Botón "Cerca de mí": geolocalización del navegador y selección de la zona más cercana; las coordenadas no se envían ni se guardan. |

## `operacion/`

| Archivo | Qué evidencia |
|---|---|
| [`06_swagger.png`](operacion/06_swagger.png) | OpenAPI/Swagger publicado en `/docs`, con los endpoints reales. |
| [`09_grafana_dashboard.png`](operacion/09_grafana_dashboard.png) | Dashboard **SIGRIF · Operación** con sesión: requests, p95, mensajes IA, servicios, cola SQS, frescura, alertas y drift PSI. |
| [`11_operaciones.png`](operacion/11_operaciones.png) | Panel `/operaciones` con sesión de operador: frescura, distribución y estado. |
| [`12_mapa_operador_ocr.png`](operacion/12_mapa_operador_ocr.png) | Mapa con sesión de operador y panel OCR expandido: imagen cargada, texto extraído (`PTCL-23 CHILE`), modelo y latencia. |
| [`16_simulador_alto.png`](operacion/16_simulador_alto.png) | Simulador con preset Alto: P(Alto) 1,00, variables y alerta visual. |
| [`17_alertas_limpio.png`](operacion/17_alertas_limpio.png) | Centro de alertas con tabla, comuna, nivel, P(Alto), estado y responsable. |
| [`reporte_alto-1.png`](operacion/reporte_alto-1.png) | Página 1 del reporte PDF de una zona en Alto: nivel, probabilidad, factores y escenario. |
| [`reporte_alto-2.png`](operacion/reporte_alto-2.png) | Continuación del reporte (acciones 4–5 y disclaimer), recortada al contenido para que no quede 80 % vacía. |
| [`reporte_alto_completo.png`](operacion/reporte_alto_completo.png) | Reporte completo en una sola imagen: páginas 1 y 2 unidas, con las cinco acciones y el disclaimer. |

## `fase1/`

| Archivo | Qué evidencia |
|---|---|
| [`21_operaciones_fase1.png`](fase1/21_operaciones_fase1.png) | Panel ejecutivo: distribución Bajo/Medio/Alto, alertas activas, variación 24 h, zonas críticas, variables y fuentes. |
| [`22_historial.png`](fase1/22_historial.png) | Historial de evaluaciones con fecha, zona, comuna, nivel, P(Alto), modelo y usuario; la ingesta aparece como "Ingesta automática". |
| [`23_notificaciones.png`](fase1/23_notificaciones.png) | Centro de avisos con cambios Bajo→Alto y Alto→Bajo, filtro de no leídas y enlace a la zona. |
| [`25_operaciones_movil.png`](fase1/25_operaciones_movil.png) | Panel ejecutivo a 390 px, sin desborde horizontal. |

## `fase2/`

| Archivo | Qué evidencia |
|---|---|
| [`26_prioridad_territorial.png`](fase2/26_prioridad_territorial.png) | Ranking de prioridad con P(Alto), vegetación, incendios, pendiente y densidad; 563 zonas evaluadas, 51 con población. |
| [`27_acciones_preventivas.png`](fase2/27_acciones_preventivas.png) | Registro de acciones e incidentes con responsable, prioridad, vencimiento y estado. |
| [`27b_acciones_tabla.png`](fase2/27b_acciones_tabla.png) | Tabla de acciones con botones para iniciar, completar o cancelar. |
| [`28_comparador_zonas.png`](fase2/28_comparador_zonas.png) | Comparación de dos zonas: nivel, P(Alto), vegetación, incendios, pendiente, combustible, población e historial. |
| [`29_historial_temporal.png`](fase2/29_historial_temporal.png) | Historial con filtros de 24 h, 7 días, 30 días o todo, además de zona y nivel. |

## `pruebas/`

Esta carpeta la mantiene la línea de pruebas del equipo. Contiene la salida de
la suite (`01_unitarias.txt`), las capturas E2E, las pruebas metamórficas
(`05_*`), las de robustez (`06_*`) y las carpetas de seguridad, rendimiento,
recuperación, sesgo y drift.

Las capturas `e2e/04_historial.png` y `e2e/05_notificaciones.png` se
recapturaron el 29-11-2026 en viewport 1440 × 1000 (antes eran full-page de
1.425 × 6.000 px y no se leían al tamaño normal).

## `salidas/`

| Archivo | Contenido |
|---|---|
| [`verificacion_2026-11-29.txt`](salidas/verificacion_2026-11-29.txt) | Códigos HTTP y respuestas de `/`, `/mapa`, `/docs`, `/openapi.json`, `/health`, `/api/v1/version`, `/api/v1/status`, `/api/v1/zones`, `/grafana/` y GitHub. |

Resultado de la verificación: la aplicación, Swagger, health, versión, estado y
zones responden **200**; Grafana responde **302** hacia `/grafana/login` (correcto
sin sesión); el repositorio de GitHub responde **200**. El estado confirma 563
zonas, modelo `random-forest-0.2.0` y color activo `blue`.

## Qué no se incluye

- El ZIP completo de evidencias (`Evidencias_EP3.zip`).
- Credenciales, tokens, cookies o capturas con contraseñas.
- Salidas con datos personales.
- Capturas de la consola AWS con identificadores de cuenta o claves.

## Cómo usar estas imágenes

- **README / informe:** las tablas de arriba indican qué afirmación respalda cada
  captura.
- **Cápsula:** `08_mapa_alto`, `21_operaciones_fase1`, `09_grafana_dashboard`,
  `26_prioridad_territorial` y `reporte_alto_completo` son las tomas principales.
- **Pitch:** `14_mapa_paleta` y `08_mapa_alto` comunican el valor en pocos
  segundos.
- **Manual de usuario:** `24_mapa_cerca_de_mi`, `16_simulador_alto`,
  `17_alertas_limpio` y `23_notificaciones`.
