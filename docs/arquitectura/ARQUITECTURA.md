# Arquitectura SIGRIF · resumen arc42

**Versión documentada:** 29-11-2026 · API 0.2.0 · modelo `random-forest-0.2.0`
**Sitio:** <https://sigrif-valparaiso.duckdns.org>
**Repositorio:** <https://github.com/mtgutierrezh/sigrif-demo>

Este documento resume la arquitectura **realmente desplegada**. La
infraestructura ECS/Fargate de `infra/` corresponde a una arquitectura objetivo
de EP2 y **no está activa**. El despliegue vigente es EC2 + Docker Compose.

---

## 1. Introducción y metas

SIGRIF es un prototipo académico de riesgo de incendios forestales para la
Región de Valparaíso. Integra meteorología, combustible, historial de incendios
y pendiente para priorizar zonas y prescribir acciones preventivas.

| Meta de calidad | Cómo se aborda |
|---|---|
| Claridad operativa | Mapa, nivel Bajo/Medio/Alto, P(Alto), factores y acciones concretas. |
| Trazabilidad | Cada evaluación guarda modelo, probabilidades, factores, usuario y fecha. |
| Honestidad de datos | Fuente y frescura visibles; el modelo no inventa una predicción si la IA falla. |
| Bajo costo | Una EC2 `t3.small`, servicios administrados mínimos y plan gratuito. |
| Reproducibilidad | Docker Compose, seed, pruebas, CI y artefacto versionado. |
| Seguridad básica | Cognito, roles, TLS, rate limit, IAM acotado y secretos en SSM. |

**No objetivos:** reemplazar CONAF/SENAPRED, predecir propagación de incendios,
operar con alta disponibilidad o validar científicamente el riesgo real.

## 2. Restricciones

- Contexto académico ITY1102, entrega EFT el 01-12-2026.
- Presupuesto de cuenta nueva: EC2 `t3.small`, 20 GB gp3 y servicios free tier.
- Región `us-east-2`; Bedrock con `amazon.nova-lite-v1:0` (Claude 3 Haiku fue
  retirado el 10-09-2026).
- Una sola instancia y una sola base de datos; no hay Multi-AZ.
- La organización bloquea `iam:CreateOpenIDConnectProvider` por SCP: el
  despliegue automático por OIDC no se puede activar.
- Las etiquetas del modelo son académicas; no hay acceso a etiquetas oficiales
  de riesgo por zona.

## 3. Contexto

Actores y sistemas externos (ver
[`01_contexto_c4.png`](../diagramas/01_contexto_c4.png)):

| Elemento | Relación |
|---|---|
| Usuario ciudadano | Consulta mapa, zonas, riesgo e historial por HTTPS. |
| Operador SIGRIF | Simula, evalúa, gestiona alertas, descarga reportes y digitaliza fichas. |
| DMC Red EMA | Fuente principal de lecturas meteorológicas cada 15 min. |
| Open-Meteo | Respaldo cuando la DMC no entrega datos utilizables. |
| CONAF / IDE Chile | Catastro 2019, incendios 2010–2025 y límites comunales. |
| Amazon Cognito | Login OIDC, JWT RS256 y grupos `usuarios`/`operadores`. |
| Amazon Bedrock | OCR de fichas con Nova Lite. |
| Amazon SNS + SQS | Evento `lectura.creada`, alertas y cola con DLQ. |

## 4. Estrategia de solución

1. **API modular** en FastAPI: routers públicos y de operación, autenticación,
   evaluación, alertas, prioridad, acciones, reportes y OCR.
2. **Servicio de IA separado**: carga el Random Forest, expone `/predict` y
   `/ocr`, y además consume SQS para evaluar lecturas de ingesta.
3. **PostGIS como fuente de verdad** para geometrías, lecturas, evaluaciones,
   alertas, acciones y fichas.
4. **Ingesta desacoplada** por SNS/SQS: la ingesta persiste y publica; la IA
   consume y evalúa sin bloquear la API.
5. **Blue-green de la API** con Nginx y un archivo de upstream, para desplegar
   sin cortar el servicio.
6. **Servicios administrados solo donde aportan**: Cognito, SNS/SQS, S3,
   Bedrock y CloudWatch; el resto corre en la instancia para controlar costo.

## 5. Bloques de construcción

Vista de contenedores:
[`02_contenedores_c4.png`](../diagramas/02_contenedores_c4.png).
Vista de componentes:
[`03_componentes_c4.png`](../diagramas/03_componentes_c4.png).

| Bloque | Responsabilidad | Tecnología |
|---|---|---|
| `frontend/` | SPA, mapa Leaflet, panel de zona, operaciones, alertas, prioridad, acciones, comparador e historial. | React 19, Vite 5, TS, TanStack Query |
| `src/sigrif/api/` | API pública, AI Gateway, auth, evaluación, alertas, notificaciones, reportes, prioridad y métricas. | FastAPI, SQLAlchemy, Pydantic |
| `src/sigrif/ia/` | Inferencia, explicación, OCR y consumidor SQS. | FastAPI, scikit-learn, boto3 |
| `src/sigrif/ingest/` | DMC/Open-Meteo cada 15 min, persistencia y publicación. | Python, httpx, boto3 |
| `src/sigrif/worker/` | Seed de zonas, celdas y datos base. | SQLAlchemy |
| `src/sigrif/models.py` | Modelo relacional y geoespacial. | PostGIS |
| `nginx/` | TLS, SPA, proxy, rate limit y upstream blue/green. | Nginx 1.27 |
| `observability/` | Scrape y dashboard. | Prometheus, Grafana |
| `infra/free-tier/` | EC2, EIP, IAM, Cognito, SNS/SQS, S3, CloudWatch. | Terraform |

Componentes internos relevantes de la API:

- **Routers públicos:** zonas, opciones, celdas H3 por bbox, estado, versión e
  historial.
- **Routers de operación:** evaluación, simulación, alertas, notificaciones,
  acciones, prioridad, reportes, fichas y OCR.
- **Autenticación:** valida JWT contra JWKS y exige `operadores`.
- **Servicio de evaluación:** llama a la IA, calcula severidad, guarda
  `Evaluation`, abre alerta si el nivel es Alto y devuelve prescripción.
- **Cliente IA:** reintentos con backoff, `X-Request-ID` y circuit breaker.
- **Alertas/notificaciones:** cooldown de 6 h por zona, estados e historial.
- **Reportes:** PDF con ReportLab y CSV con BOM para Excel.
- **Prioridad:** ranking explicable con P(Alto), vegetación, incendios,
  pendiente y densidad de población (51/563 zonas con dato).

## 6. Runtime

Secuencia completa:
[`06_secuencia_evaluacion.png`](../diagramas/06_secuencia_evaluacion.png).

**Consulta pública:** navegador → Nginx → API → PostGIS → JSON → mapa/tabla.

**Evaluación de operador:**

1. El navegador obtiene un JWT de Cognito (Authorization Code + PKCE).
2. Envía `POST /api/v1/zones/{id}/evaluate` con seis variables.
3. Nginx aplica rate limit y proxya a la API activa.
4. La API valida el token y el grupo; llama a `POST /predict` del servicio IA
   con `X-Request-ID` y timeout de 5 s.
5. El Random Forest devuelve nivel, probabilidades, factores y escenario.
6. La API calcula severidad, genera hasta cinco acciones, guarda `Evaluation` y
   `Reading`; si el nivel es Alto, abre/actualiza `Alert` y publica en SNS.
7. La respuesta incluye nivel, P(Alto), factores, escenario y prescripción.

**Ingesta:** cada 15 min el contenedor `ingest` consulta DMC (o Open-Meteo),
persiste lecturas y publica `lectura.creada` en SNS. SNS entrega a SQS; el
servicio IA consume, evalúa y guarda. Si falla tres veces, el mensaje va a la
DLQ. La API no procesa la misma observación dos veces.

**OCR:** el operador sube JPEG/PNG/WebP ≤5 MB; la API llama a Bedrock Nova Lite,
devuelve el texto y el operador lo corrige antes de guardarlo. La imagen no se
almacena.

## 7. Despliegue

Vista de despliegue:
[`04_despliegue_c4.png`](../diagramas/04_despliegue_c4.png).
Flujo CI/CD:
[`05_ci_cd_c4.png`](../diagramas/05_ci_cd_c4.png).

| Elemento | Valor |
|---|---|
| Host | EC2 `t3.small`, Amazon Linux 2023, 20 GB gp3 cifrado, `us-east-2` |
| Red | VPC default, subred pública, Elastic IP, SG 80/443, sin SSH |
| Administración | SSM Session Manager |
| DNS/TLS | DuckDNS + Certbot/Let's Encrypt |
| Orquestación | Docker Compose (`docker-compose.prod.yml`) |
| API | `api-blue` y `api-green`, upstream en `active.conf` |
| Base | `postgis/postgis:16-3.4`, volumen `pgdata` |
| Observabilidad | Prometheus, Grafana y node-exporter en el host |
| Servicios AWS | Cognito, SNS, SQS+DLQ, S3, Bedrock, CloudWatch, Budgets opcional |
| Imagen activa | `sigrif-backend:fase2` en `blue` (verificado 29-11-2026) |

No se usan ECS, Fargate, ALB, RDS, ECR, NAT, CloudFront ni Route 53.

**Blue-green:** `scripts/bluegreen_deploy.sh` levanta el color inactivo,
espera `/health`, escribe el upstream, recarga Nginx, verifica
`X-App-Color: <color>` y detiene el anterior. Si algo falla, restaura el
upstream y detiene el color nuevo.

**CI/CD:** `ci.yml` valida calidad, builds y frontend. `deploy.yml` está
preparado para GHCR → S3 → SSM, pero el job `deploy` está desactivado por
`DEPLOY_ENABLED=false`; la SCP impide crear el proveedor OIDC. El despliegue de
la entrega se hace por SSM con sesión autenticada.

## 8. Decisiones de arquitectura

| Decisión | Alternativa descartada | Motivo |
|---|---|---|
| EC2 + Docker Compose | ECS/Fargate + ALB + RDS | Costo y complejidad para un prototipo de una sola instancia. |
| PostGIS en el host | RDS PostgreSQL | Evita costo y latencia; acepta el riesgo de no tener HA. |
| FastAPI + servicio IA separado | Monolito único | Aísla inferencia, OCR y consumo SQS; permite escalar la IA aparte. |
| Random Forest 0.2.0 | Modelo CRISP-DM experimental | Estable, explicable y con métricas reproducibles; el experimental no está validado. |
| SNS + SQS + DLQ | Llamada síncrona en la ingesta | Desacopla y tolera fallos; la API no se bloquea. |
| Cognito | Auth propia | Grupos, OIDC y JWT sin mantener credenciales. |
| Bedrock Nova Lite | Claude 3 Haiku | Haiku fue retirado; Nova Lite está disponible en `us-east-2`. |
| Nginx + upstream | ALB | Ya se necesita Nginx para la SPA, TLS y rate limit. |
| Prometheus/Grafana en el host | Amazon Managed Grafana | Costo cero y control total para la demo. |
| S3 para modelo y bundles | ECR + imágenes gigantes | El modelo se versiona aparte del código. |

## 9. Seguridad

- **Autenticación:** Cognito, JWT RS256, validación de firma, emisor,
  `client_id`/`aud` y `token_use`; JWKS cacheado.
- **Autorización:** rutas de operación exigen `cognito:groups` con
  `operadores`; sin token 401, con grupo incorrecto 403.
- **Transporte:** TLS 1.2/1.3, HSTS, `X-Content-Type-Options`,
  `X-Frame-Options: DENY`, `Referrer-Policy: no-referrer`.
- **Borde:** rate limit 10 r/s por IP, burst 20; body máximo 6 MB; `/metrics`
  solo desde localhost.
- **Host:** IMDSv2 obligatorio; sin puerto 22; SSM para administración; EBS
  cifrado.
- **Imagen de la aplicación:** usuario no root `uid 10001`.
- **IAM:** rol de instancia acotado a S3, SNS, SQS, CloudWatch, SSM y
  `bedrock:InvokeModel` sobre Nova Lite. Sin claves estáticas.
- **Secretos:** SSM Parameter Store (DB, DMC, DuckDNS, Grafana, GHCR);
  `/opt/sigrif/.env` con permisos 600.
- **Datos:** S3 privado, AES256, versionado y bloqueo de acceso público; OCR
  valida MIME y firma, y no guarda la imagen.
- **Calidad:** bandit y pip-audit en CI.

**Brechas:** no hay WAF, no hay escaneo de secretos en CI, no hay backup
automático de PostGIS y no hay rotación formal de credenciales. Son mejoras
para producción, no claims de la demo.

## 10. Observabilidad

- **Métricas:** Prometheus scrapea `/metrics` de API, IA y node-exporter cada
  15 s. La API expone requests, latencia, frescura, alertas, cola y drift; la
  IA expone predicciones, mensajes y OCR.
- **Dashboard:** **SIGRIF · Operación** en Grafana, 10 paneles, con sesión.
- **Logs:** driver `awslogs` hacia CloudWatch (`/sigrif/prod/api`, `ia`,
  `nginx`, `db`, `ingest`), retención 7 días.
- **Alarmas:** CPU alta y status check; AWS Budgets opcional.
- **Vista de operación:** `/operaciones` y `/api/v1/ops/*` muestran frescura,
  fuente, distribución, cola SQS, PSI, ingestas y alertas.
- **Estado en vivo:** `/api/v1/status` devuelve `zones`, `last_ingest`,
  `freshness_minutes`, `stale`, `last_source`, `p95_ms` y `active_alerts`.

## 11. Calidad, riesgos y límites

**Pruebas:** 195 pruebas backend base (2 omitidas, cobertura ≈79,7 %) y 38
frontend; la verificación final del 29-11-2026, con la matriz ampliada de
robustez y metamórficas, reporta 233 aprobadas + 2 omitidas y 80,06 %. CI
ejecuta ruff, mypy, pytest, bandit y pip-audit.

| Riesgo | Impacto | Mitigación actual | Evolución |
|---|---|---|---|
| Caída de la única EC2 | Servicio fuera de línea | Reinicio de Docker/Compose; EIP estable | Multi-AZ o ECS + ALB |
| Pérdida de PostGIS | Pérdida de evaluaciones y alertas | Volumen en EBS | RDS + backups automáticos |
| Etiquetas académicas | Métricas no equivalen a riesgo real | Model card y avisos en UI | Validación con CONAF/SENAPRED |
| Población incompleta | Prioridad sesgada en 512 zonas | Se muestra "sin dato" | Censo/INE y capas municipales |
| OIDC bloqueado | Deploy manual | SSM documentado | Rol OIDC cuando la SCP lo permita |
| Dependencia Bedrock | OCR no disponible | 503 y edición manual | Fallback OCR local |
| Sin Alembic | Cambios de esquema manuales | `create_all()` controlado | Migraciones versionadas |
| Un solo host para métricas | Si cae, no hay observabilidad externa | CloudWatch | Grafana externa |

**Límites explícitos:** el riesgo es por zona, no por celda; la malla H3 es de
combustible/probabilidad histórica; el modelo CRISP-DM es experimental; la
infraestructura ECS de `infra/` no está desplegada. El sistema no reemplaza las
alertas oficiales.
