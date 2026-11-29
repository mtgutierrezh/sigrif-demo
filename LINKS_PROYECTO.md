# Enlaces del proyecto SIGRIF

**Última verificación:** domingo 29-11-2026, 03:48 CLT
**Commit de producción verificado:** `cf15259` (imagen desplegada)
**HEAD del repositorio:** `07ee9c0` (documentación y pruebas; no desplegado)
**Responsable:** Equipo 7 · Matías Gutiérrez, David Larenas, Víctor Mena

## 1. Sistema desplegado (producción demostrativa)

| Recurso | URL | Verificación |
|---|---|---|
| Aplicación | <https://sigrif-valparaiso.duckdns.org> | **200** `text/html` |
| Mapa | <https://sigrif-valparaiso.duckdns.org/mapa> | **200** `text/html` |
| Swagger / API docs | <https://sigrif-valparaiso.duckdns.org/docs> | **200** `text/html` |
| OpenAPI JSON | <https://sigrif-valparaiso.duckdns.org/openapi.json> | **200** `application/json` |
| Health | <https://sigrif-valparaiso.duckdns.org/health> | **200** `{"status":"ok"}` |
| Versión | <https://sigrif-valparaiso.duckdns.org/api/v1/version> | **200** · API `0.2.0`, modelo `random-forest-0.2.0`, color `blue` |
| Estado | <https://sigrif-valparaiso.duckdns.org/api/v1/status> | **200** · 563 zonas, fuente DMC, frescura vigente |
| Zonas | <https://sigrif-valparaiso.duckdns.org/api/v1/zones> | **200** `application/json` |
| Grafana | <https://sigrif-valparaiso.duckdns.org/grafana/> | **302** a `/grafana/login` (esperado sin sesión) |

**Credenciales:** están en `EA3/EP3/ACCESOS_SISTEMA.txt`, fuera del repositorio.
No se copian aquí. Grafana usa usuario administrador y contraseña gestionada por
SSM; no se publica.

## 2. Repositorio y documentación

| Recurso | Enlace |
|---|---|
| Repositorio GitHub | <https://github.com/mtgutierrezh/sigrif-demo> · **200** |
| README | [`README.md`](README.md) |
| Arquitectura arc42 | [`docs/arquitectura/ARQUITECTURA.md`](docs/arquitectura/ARQUITECTURA.md) |
| Diagramas C4 (6 vistas) | [`docs/diagramas/README.md`](docs/diagramas/README.md) |
| Evidencias de producto | [`docs/evidencias/README.md`](docs/evidencias/README.md) |
| Informe de pruebas (10 pasos) | [`docs/pruebas/INFORME_PRUEBAS.md`](docs/pruebas/INFORME_PRUEBAS.md) |
| Guiones de video | [`videos/README.md`](videos/README.md) |
| Presentación 6 láminas | [`presentacion_capsula/README.md`](presentacion_capsula/README.md) |
| Model card | [`ml/MODEL_CARD.md`](ml/MODEL_CARD.md) |
| Dataset card | [`ml/DATASET_CARD.md`](ml/DATASET_CARD.md) |
| Despliegue free-tier | [`infra/free-tier/README.md`](infra/free-tier/README.md) |

## 3. Informes y entregas

El informe final integrado queda versionado dentro del repositorio, en
`docs/informe/`. Los documentos de etapas anteriores se mantienen como
referencia local de la carpeta de trabajo.

| Entrega | Archivo | Ruta |
|---|---|---|
| **Informe Final EFT** | `Informe_Final_EFT_SIGRIF_Equipo7.pdf` | [`docs/informe/Informe_Final_EFT_SIGRIF_Equipo7.pdf`](docs/informe/Informe_Final_EFT_SIGRIF_Equipo7.pdf) |
| Informe Final EFT (editable) | `Informe_Final_EFT_SIGRIF_Equipo7.docx` | [`docs/informe/Informe_Final_EFT_SIGRIF_Equipo7.docx`](docs/informe/Informe_Final_EFT_SIGRIF_Equipo7.docx) |
| Informe EP3 (referencia) | `Informe_EP3_SIGRIF_Equipo7.docx` | [`../../EA3/EP3/Informe_EP3_SIGRIF_Equipo7.docx`](../../EA3/EP3/Informe_EP3_SIGRIF_Equipo7.docx) |
| Dimensionamiento EP2 (referencia) | `EP2_Equipo7_Gutierrez_Larenas_Mena_v6.0.docx` | [`../../EA2/EV2/documento/EP2_arc42_SIGRIF_Equipo7_Gutierrez_Larenas_Mena_v6.0.docx`](../../EA2/EV2/documento/EP2_arc42_SIGRIF_Equipo7_Gutierrez_Larenas_Mena_v6.0.docx) |
| EP1 (referencia) | `EP1_contenido_maestro.md` | [`../../EA1/EV1/EP1_contenido_maestro.md`](../../EA1/EV1/EP1_contenido_maestro.md) |

> Si el informe EFT se regenera, reemplazar ambos archivos de `docs/informe/`.
> La versión enlazada es la que existe al 29-11-2026.

## 4. Videos

Los guiones están listos; **los archivos de video aún no existen**. Nombres
exactos que se deben grabar y dejar en `videos/`:

| Video | Duración | Archivo esperado | Estado |
|---|---|---|---|
| Cápsula técnica | 8–10 min | `videos/SIGRIF_capsula_tecnica_EFT.mp4` | **PENDIENTE DE GRABACIÓN** |
| Pitch | 2 min | `videos/SIGRIF_pitch_EFT.mp4` | **PENDIENTE DE GRABACIÓN** |
| Manual de usuario | 3–5 min | `videos/SIGRIF_manual_usuario_EFT.mp4` | **PENDIENTE DE GRABACIÓN** |

Guiones:

- [`videos/GUION_CAPSULA_TECNICA.md`](videos/GUION_CAPSULA_TECNICA.md)
- [`videos/GUION_PITCH.md`](videos/GUION_PITCH.md)
- [`videos/GUION_MANUAL_USUARIO.md`](videos/GUION_MANUAL_USUARIO.md)
- [`videos/RUNBOOK_DEMO.md`](videos/RUNBOOK_DEMO.md)

## 5. Presentación de apoyo

| Recurso | Archivo | Estado |
|---|---|---|
| PDF de 6 láminas | [`presentacion_capsula/SIGRIF_Capsula_EFT.pdf`](presentacion_capsula/SIGRIF_Capsula_EFT.pdf) | Listo |
| Fuente editable | [`presentacion_capsula/SIGRIF_Capsula_EFT.pptx`](presentacion_capsula/SIGRIF_Capsula_EFT.pptx) | Listo |
| Guion y fuentes por lámina | [`presentacion_capsula/README.md`](presentacion_capsula/README.md) | Listo |

## 6. Evidencias seleccionadas

| Tema | Carpeta | Qué contiene |
|---|---|---|
| Mapa | [`docs/evidencias/mapa/`](docs/evidencias/mapa/) | Riesgo, combustible, probabilidad experimental, zona Alta, paleta y "Cerca de mí". |
| Operación | [`docs/evidencias/operacion/`](docs/evidencias/operacion/) | Swagger, Grafana, panel de operaciones, OCR, alertas, simulador y reporte. |
| Fase 1 | [`docs/evidencias/fase1/`](docs/evidencias/fase1/) | Panel ejecutivo, historial, notificaciones y móvil. |
| Fase 2 | [`docs/evidencias/fase2/`](docs/evidencias/fase2/) | Prioridad, acciones, comparador e historial temporal. |
| Pruebas | [`docs/evidencias/pruebas/`](docs/evidencias/pruebas/) | Salida de suite, E2E y carpetas de robustez/seguridad. |
| Verificación | [`docs/evidencias/salidas/`](docs/evidencias/salidas/) | Log de `curl` del 29-11-2026. |

## 7. Verificación reproducible

```bash
curl -sS -o /dev/null -w '%{http_code}\n' https://sigrif-valparaiso.duckdns.org/health
curl -sS https://sigrif-valparaiso.duckdns.org/api/v1/version
curl -sS https://sigrif-valparaiso.duckdns.org/api/v1/status
curl -sS -o /dev/null -w '%{http_code} %{redirect_url}\n' https://sigrif-valparaiso.duckdns.org/grafana/
```

Resultados del 29-11-2026 sobre la producción desplegada (`cf15259`):

- `/` y `/mapa`: **200**.
- `/docs` y `/openapi.json`: **200**.
- `/health`: **200** `{"status":"ok"}`.
- `/api/v1/version`: **200**, `app_color: blue`.
- `/api/v1/status`: **200**, 563 zonas, `last_source: dmc`, `stale: false`.
- `/grafana/`: **302** a `/grafana/login`.
- GitHub: **200**.

Log completo con códigos y cuerpos: [`docs/evidencias/salidas/verificacion_2026-11-29.txt`](docs/evidencias/salidas/verificacion_2026-11-29.txt).

## 8. Notas

- El repositorio puede ser privado para terceros; la verificación **200** se
  hizo desde la sesión del equipo.
- El dominio es DuckDNS y el certificado es Let's Encrypt. Si la IP elástica
  cambia, el timer de DuckDNS la actualiza cada 5 minutos.
- No se incluyen contraseñas, tokens, cookies ni claves en este archivo.
- Si producción no responde, el plan B está en
  [`videos/RUNBOOK_DEMO.md`](videos/RUNBOOK_DEMO.md).
