# Enlaces del proyecto SIGRIF

**Última verificación:** lunes 01-12-2026
**Commit de producción verificado:** `cf15259` (imagen desplegada)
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

## 2. Repositorio

| Recurso | Enlace |
|---|---|
| Repositorio GitHub | <https://github.com/mtgutierrezh/sigrif-demo> · **200** |
| README | [`README.md`](README.md) |
| Model card | [`ml/MODEL_CARD.md`](ml/MODEL_CARD.md) |
| Dataset card | [`ml/DATASET_CARD.md`](ml/DATASET_CARD.md) |
| Despliegue free-tier | [`infra/free-tier/README.md`](infra/free-tier/README.md) |

## 3. Entregas de la evaluación

El informe técnico y las láminas de apoyo se entregan en AVA. Las tres cápsulas
están publicadas en YouTube y también se suben a AVA. El repositorio no versiona
los archivos de video.

| Entrega | Formato | Duración o alcance | Enlace |
|---|---|---|---|
| Informe Técnico Final Integrado | PDF y DOCX | Documento único | AVA |
| Cápsula Técnica Integrada | Video | 9:44 | <https://youtu.be/11ZbRAhliiY> |
| Pitch ejecutivo | Video | 1:20 | <https://youtu.be/M4j6aqr1FIM> |
| Manual de Usuario | Video | 3:19 | <https://youtu.be/VIVIwgfet7w> |
| Láminas de la cápsula | PDF y PPTX | 14 láminas | AVA |

### 3.1 Cápsulas

| Cápsula | Enlace |
|---|---|
| Explicación Técnica Integrada | <https://youtu.be/11ZbRAhliiY> |
| Pitch | <https://youtu.be/M4j6aqr1FIM> |
| Manual de Usuario | <https://youtu.be/VIVIwgfet7w> |

## 4. Verificación reproducible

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
- YouTube: las tres cápsulas responden **200** (verificado el 01-12-2026).

## 5. Notas

- El repositorio puede ser privado para terceros; la verificación **200** se
  hizo desde la sesión del equipo.
- El dominio es DuckDNS y el certificado es Let's Encrypt. Si la IP elástica
  cambia, el timer de DuckDNS la actualiza cada 5 minutos.
- No se incluyen contraseñas, tokens, cookies ni claves en este archivo.
- Si producción no responde, el equipo usa su runbook interno de demostración.
