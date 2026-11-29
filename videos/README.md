# Videos del EFT · SIGRIF

Guiones y material para tres piezas. **Los MP4 aún no están grabados**; esta
carpeta deja el plan exacto, los tiempos, las tomas y los datos verificables.

| Pieza | Duración | Archivo esperado | Estado |
|---|---|---|---|
| Cápsula técnica | 8–10 min | `SIGRIF_capsula_tecnica_EFT.mp4` | **PENDIENTE DE GRABACIÓN** |
| Pitch | 2 min | `SIGRIF_pitch_EFT.mp4` | **PENDIENTE DE GRABACIÓN** |
| Manual de usuario | 3–5 min | `SIGRIF_manual_usuario_EFT.mp4` | **PENDIENTE DE GRABACIÓN** |

## Guiones

- [`GUION_CAPSULA_TECNICA.md`](GUION_CAPSULA_TECNICA.md) · 8–10 min · problema,
  arquitectura, IA/datos, demo, operación/seguridad, resultados y límites.
- [`GUION_PITCH.md`](GUION_PITCH.md) · 2 min · gancho, problema, solución,
  evidencia y cierre.
- [`GUION_MANUAL_USUARIO.md`](GUION_MANUAL_USUARIO.md) · 3–5 min · acceso, mapa,
  zona, simulador, alertas, reportes y errores frecuentes.
- [`RUNBOOK_DEMO.md`](RUNBOOK_DEMO.md) · pestañas, credenciales por referencia,
  orden de la demo y plan B.

## Especificaciones de grabación

| Aspecto | Recomendación |
|---|---|
| Resolución | 1920×1080, 16:9, 30 fps |
| Audio | Micrófono de solapa o audífono con micrófono; 48 kHz; sin eco |
| Formato | MP4 H.264 + AAC; audio normalizado a −16 LUFS aproximado |
| Navegador | Chrome/Edge, zoom 110 %, barra de marcadores oculta |
| Notificaciones | Modo "No molestar"; cerrar correo, chat y Slack |
| Cursor | Resaltar clics; evitar movimientos rápidos |
| Ventanas | Solo pestañas de SIGRIF, diagramas y informe; nada de correo |
| Credenciales | Nunca en pantalla; tener `EA3/EP3/ACCESOS_SISTEMA.txt` abierto aparte |
| Cifras | Decir solo las verificadas al 29-11-2026; no inventar usuarios ni métricas |

## Orden de producción sugerido

1. Grabar la **cápsula** con la demo en vivo y las tomas de respaldo.
2. Grabar el **pitch** con las mejores tomas de mapa y una sola idea por frase.
3. Grabar el **manual** con ritmo lento, sin cortes bruscos y con el cursor visible.
4. Revisar que ningún fotograma muestre contraseñas, tokens, correo personal,
   consola AWS con claves ni archivos `.env`.

## Tomas de respaldo

Si producción falla el día de la grabación, usar las capturas de
[`../docs/evidencias/`](../docs/evidencias/README.md):

- `mapa/14_mapa_paleta.png` y `mapa/08_mapa_alto.png` para el valor visual;
- `operacion/16_simulador_alto.png` para el simulador;
- `fase1/21_operaciones_fase1.png` para operación;
- `operacion/09_grafana_dashboard.png` para observabilidad;
- `operacion/reporte_alto_completo.png` para el reporte completo (o
  `reporte_alto-1.png` y `reporte_alto-2.png` por página);
- `fase2/26_prioridad_territorial.png` para priorización.

No se deben presentar capturas como si fueran una demo en vivo. Si se usa una
captura, decirlo: "esta es una captura de la sesión del 25-11-2026".

## Postproducción

- Insertar el diagrama de contenedores entre 1:35 y 3:15 de la cápsula.
- Subtítulos en español (SRT) para todas las piezas.
- Evitar música con licencia dudosa; si se usa, que sea instrumental y baja.
- Exportar una copia a 1080p y otra a 720p para subir.
- Guardar los MP4 fuera de Git si superan 100 MB; dejar enlace en
  `LINKS_PROYECTO.md`.

## Criterio de honestidad

Las tres piezas deben decir, sin rodeos:

- el despliegue real es **EC2 `t3.small` + Docker Compose**, no ECS/Fargate;
- el modelo operativo es **`random-forest-0.2.0`**, con etiquetas académicas;
- el modelo **CRISP-DM es experimental y no operativo**;
- el sistema **no reemplaza a CONAF ni SENAPRED**;
- el deploy automático está **bloqueado por SCP**; se despliega por SSM.
