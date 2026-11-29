# Runbook de demo · SIGRIF EFT

**Fecha objetivo:** martes 01-12-2026
**Duración:** 10 minutos de demo + 5 de preguntas
**URL:** <https://sigrif-valparaiso.duckdns.org>
**Estado esperado:** `app_color: blue`, modelo `random-forest-0.2.0`, 563 zonas,
`stale: false`.

> **Credenciales:** están en `EA3/EP3/ACCESOS_SISTEMA.txt`, fuera del
> repositorio. Abrirlo en el editor, nunca en la pantalla proyectada. No pegar
> contraseñas en la terminal ni en el chat de la videollamada.

## 1. Pestañas preparadas (en este orden)

| # | Pestaña | URL | Uso |
|---|---|---|---|
| 1 | Landing | `/` | Gancho y alcance. |
| 2 | Mapa | `/mapa` | Capas, búsqueda, zona y simulador. |
| 3 | Operaciones | `/operaciones` | Frescura, distribución, cola y drift. |
| 4 | Alertas | `/alertas` | Alerta, responsable y estado. |
| 5 | Prioridad | `/prioridad` | Ranking explicable. |
| 6 | Swagger | `/docs` | Endpoints reales. |
| 7 | Grafana | `/grafana/` | Dashboard `SIGRIF · Operación`. |
| 8 | Diagrama | `docs/diagramas/04_despliegue_c4.png` | Arquitectura real. |

Pestañas de respaldo (no abrir salvo necesidad):

- `docs/diagramas/02_contenedores_c4.png`
- `docs/evidencias/operacion/09_grafana_dashboard.png`
- `docs/evidencias/operacion/reporte_alto-1.png`
- `docs/evidencias/fase2/26_prioridad_territorial.png`
- `docs/evidencias/salidas/verificacion_2026-11-29.txt`

## 2. Orden de la demo (10 min)

| Tiempo | Acción | Qué decir |
|---|---|---|
| 0:00 | Landing | Problema, 563 zonas/38 comunas y alcance académico. |
| 0:40 | `/mapa` | Capas Riesgo/Combustible/Probabilidad; malla H3 desde zoom 12. |
| 1:40 | Buscar zona | Abrir panel: nivel, P(Alto), variables, combustible y fuente. |
| 2:30 | Simulador | Preset Alto → evaluar; mostrar factores y acciones. |
| 3:40 | `/alertas` | Alerta creada, responsable, estado e historial. |
| 4:40 | `/notificaciones` | Cambio de nivel y filtro de no leídos. |
| 5:20 | `/prioridad` | Ranking y límite de población 51/563. |
| 6:00 | `/acciones` | Acción preventiva con responsable y vencimiento. |
| 6:40 | `/operaciones` | Frescura, distribución, cola SQS, drift y fuentes. |
| 7:30 | Grafana | 10 paneles; explicar que requiere sesión. |
| 8:20 | `/docs` | API real y roles 401/403. |
| 8:50 | Diagrama 04 | EC2 + Compose + blue-green; aclarar que no es ECS. |
| 9:30 | Cierre | Límites y evolución; URL y repo. |

**Regla:** si una acción en vivo falla, no repetirla más de una vez. Pasar a la
captura de respaldo y seguir. No improvisar cifras.

## 3. Checklist

### T-24 h

- [ ] `curl -fsS https://sigrif-valparaiso.duckdns.org/health` → `{"status":"ok"}`.
- [ ] `/api/v1/version` → `app_color: blue`, modelo `random-forest-0.2.0`.
- [ ] `/api/v1/status` → 563 zonas, `stale: false`, `last_source: dmc`.
- [ ] Login de operador y de usuario funciona.
- [ ] Grafana abre con sesión y el dashboard tiene datos.
- [ ] PDF de reporte descarga y abre.
- [ ] `docs/evidencias/` está completo.
- [ ] Video de respaldo grabado y descargado en local.

### T-1 h

- [ ] Probar audio y compartir pantalla.
- [ ] Cerrar notificaciones, correo y chat.
- [ ] Abrir solo las pestañas del runbook.
- [ ] Verificar que `ACCESOS_SISTEMA.txt` no esté en una pestaña visible.
- [ ] Descargar el PDF de la presentación y los diagramas por si falla el repo.

### T-5 min

- [ ] Zoom del navegador 110 %.
- [ ] Modo "No molestar".
- [ ] Cursor visible; resaltar clics.
- [ ] Cronómetro en 10:00.
- [ ] Tener a mano el plan B.

## 4. Plan B

| Falla | Señal | Plan |
|---|---|---|
| Producción caída | `/health` no responde o 5xx | Usar el video grabado o el stack local (`make demo-local`). Mostrar capturas y explicar. No reiniciar la EC2 en vivo. |
| Login/Cognito falla | redirect o 401 | Mostrar mapa público y las capturas de operador. Decir que es una limitación de la sesión, no del producto. |
| IA no responde | 503 al evaluar | Explicar reintentos/circuit breaker; mostrar `16_simulador_alto.png` y una evaluación guardada. |
| OCR falla | 503 en `/field-reports/ocr` | Mostrar el flujo y el texto de respaldo; aclarar que la imagen no se guarda. |
| Grafana caído | 502/302 en loop | Usar `09_grafana_dashboard.png` y el panel `/operaciones`. |
| Internet inestable | cortes | Video descargado + PDF de la presentación + capturas locales. |
| Proyector 720p | texto pequeño | Aumentar zoom a 125 % y usar las tomas de mapa. |
| Pregunta sobre ECS | — | "ECS está en `infra/` como arquitectura objetivo; lo desplegado es EC2 + Compose." |
| Pregunta sobre métricas | — | Leer `ml/metrics.json`; no sumar ni redondear de memoria. |

## 5. Diagnóstico rápido (solo lectura)

```bash
curl -sS https://sigrif-valparaiso.duckdns.org/health
curl -sS https://sigrif-valparaiso.duckdns.org/api/v1/version
curl -sS https://sigrif-valparaiso.duckdns.org/api/v1/status
```

Si hay acceso SSM y hace falta diagnóstico:

```bash
aws ssm start-session --target <instance-id>
sudo docker compose -f /opt/sigrif/release/docker-compose.prod.yml ps
sudo docker compose -f /opt/sigrif/release/docker-compose.prod.yml logs --tail=100 api-blue
```

No ejecutar `terraform destroy`, `docker compose down`, cambios de `AUTH_ENABLED`
ni despliegues durante la demo. Cualquier cambio deja el sistema en un estado
que no se alcanzó a probar.

## 6. Preguntas previsibles

| Pregunta | Respuesta corta |
|---|---|
| ¿Por qué no ECS? | Costo y simplicidad para una sola instancia; ECS queda como arquitectura objetivo, no desplegada. |
| ¿Alta disponibilidad? | No. Una EC2 y PostGIS en el host; el blue-green protege el deploy, no la caída. |
| ¿Backups? | No hay backup automático de PostGIS; S3 guarda modelo y bundles. Es una brecha declarada. |
| ¿Qué tan bueno es el modelo? | Accuracy 0,875, macro F1 0,8644; etiquetas académicas, no riesgo oficial. |
| ¿Datos reales? | DMC cada 15 min, Open-Meteo de respaldo, CONAF 2019, incendios 2010–2025 y SRTM. |
| ¿Cobertura? | 563 zonas, 38 comunas, 24.596 celdas H3; población en 51/563. |
| ¿Seguridad? | Cognito + roles, TLS/HSTS, rate limit, SSM sin SSH, IAM acotado, secretos en SSM. |
| ¿Deploy automático? | Preparado, pero OIDC bloqueado por SCP; se despliega por SSM. |
| ¿Modelo CRISP-DM? | Experimental, no operativo; no reemplaza a `random-forest-0.2.0`. |

## 7. Después de la demo

- [ ] Cerrar sesión en el navegador.
- [ ] Cerrar `ACCESOS_SISTEMA.txt`.
- [ ] No dejar tokens en el historial de la terminal.
- [ ] Guardar el video y actualizar `LINKS_PROYECTO.md`.
- [ ] Verificar que no se haya creado un commit accidental.
