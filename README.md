# SIGRIF

**Sistema de riesgo de incendios forestales para la Región de Valparaíso.**
Demo funcional académica que convierte datos meteorológicos, de combustible y
de historial de incendios en una lectura de riesgo por zona, una priorización
territorial y acciones preventivas concretas.

> **Alcance honesto:** SIGRIF es un prototipo académico (ITY1102, Equipo 7).
> No es un sistema oficial y no reemplaza las alertas ni las decisiones de
> CONAF, SENAPRED o los municipios. Las etiquetas del modelo son académicas:
> validan la regla de entrenamiento, no el riesgo real.

- **Producción demostrativa:** <https://sigrif-valparaiso.duckdns.org>
- **API y Swagger:** <https://sigrif-valparaiso.duckdns.org/docs>
- **Repositorio:** <https://github.com/mtgutierrezh/sigrif-demo>
- **Estado en vivo:** `GET /health` y `GET /api/v1/status`

## 1. Problema y propuesta

La Región de Valparaíso combina vegetación combustible, pendiente, historial de
incendios y condiciones meteorológicas que cambian cada 15 minutos. Esa
información existe, pero está dispersa entre la DMC, CONAF, IDE Chile y los
municipios. Un operador necesita responder rápido: **qué zona revisar primero,
con qué evidencia y qué acción tomar**.

SIGRIF integra esas fuentes y entrega:

- un **mapa de riesgo** por zona (Bajo, Medio, Alto) y una capa de combustible;
- una **evaluación explicada** con probabilidades, factores y un escenario
  "qué pasa si";
- una **prescripción operativa** de hasta cinco acciones preventivas;
- **alertas** con responsable, estado e historial, más notificaciones de cambio
  de nivel;
- **reportes PDF/CSV** por zona y consolidados;
- **OCR de fichas de terreno** con Amazon Bedrock Nova Lite;
- un **panel de operaciones** con frescura, cola, drift y salud del modelo.

Cobertura actual: **563 zonas**, **38/38 comunas** de la Región, **24.596
celdas H3 resolución 8** y **1.978 polígonos forestales**. La población solo
está disponible para 51 zonas municipales de Valparaíso; el resto se muestra
como "sin dato".

## 2. Arquitectura real

El despliegue vigente **no usa ECS ni Fargate**. Corre en una instancia **EC2
`t3.small`** con **Amazon Linux 2023**, **20 GB gp3** y **Docker Compose**, en
`us-east-2`. Nginx recibe el tráfico y Certbot gestiona el certificado; la API y el servicio de IA son
contenedores separados; PostGIS vive en el mismo host; SNS, SQS, S3, Cognito,
Bedrock y CloudWatch son servicios administrados.

```text
Usuario / operador
        │ HTTPS
        ▼
DuckDNS ─► Nginx + React (TLS, rate limit, blue/green upstream)
        │ /api, /docs, /health, /grafana/
        ▼
API FastAPI ──────────────► Amazon Cognito (JWKS, grupos)
        │  │
        │  ├──► Servicio IA (Random Forest + OCR Bedrock)
        │  │         ▲
        │  │         └── Amazon SQS ◄── SNS ◄── Ingesta DMC/Open-Meteo
        │  └──► PostGIS 16
        └──► SNS de alertas

Prometheus ─► Grafana        CloudWatch (logs y alarmas)
```

Diagramas y detalle: [`docs/diagramas/`](docs/diagramas/README.md) y
[`docs/arquitectura/ARQUITECTURA.md`](docs/arquitectura/ARQUITECTURA.md).

| Capa | Tecnología |
|---|---|
| Frontend | React 19, Vite 5, TypeScript 5.7, Leaflet 1.9, TanStack Query 5, Tailwind 4 |
| API | FastAPI 0.2.0, Python 3.12, SQLAlchemy 2, Pydantic Settings, Uvicorn |
| IA | scikit-learn Random Forest `random-forest-0.2.0`, joblib |
| Datos | PostgreSQL 16 + PostGIS 3.4 (`postgis/postgis:16-3.4`) |
| Mensajería | Amazon SNS + SQS con DLQ; LocalStack en local |
| Autenticación | Amazon Cognito, JWT RS256, grupos `usuarios` y `operadores` |
| OCR | Amazon Bedrock `amazon.nova-lite-v1:0` (API Converse) |
| Entrada | Nginx 1.27, Certbot/Let's Encrypt, DuckDNS |
| Observabilidad | Prometheus 2.54, Grafana 11.2, node-exporter 1.8, CloudWatch |
| CI/CD | GitHub Actions (`ci.yml`, `deploy.yml`), GHCR y SSM |
| Infraestructura | Terraform en `infra/free-tier/`; EC2 + Elastic IP |

### Blue-green

Nginx tiene un upstream que apunta a `api-blue:8000` o `api-green:8000`.
`scripts/bluegreen_deploy.sh` levanta el color inactivo, espera `/health`,
cambia `active.conf`, recarga Nginx, verifica la cabecera `X-App-Color` y
recién entonces detiene el color anterior. Si la verificación falla, restaura
el upstream y detiene el color nuevo.

Estado verificado el **29-11-2026**: color activo **`blue`**, imagen
**`sigrif-backend:fase2`**, modelo **`random-forest-0.2.0`**.

## 3. Estructura del repositorio

```text
src/sigrif/            API, servicio IA, ingesta y worker de seed
frontend/              React + Vite + Leaflet
nginx/                 Imagen con build del frontend y configuración TLS
infra/free-tier/       Terraform del despliegue EC2 vigente
infra/                 Terraform ECS histórico: arquitectura objetivo, NO activo
scripts/               Entrenamiento, seed, smoke, blue-green, SSM, Cognito
ml/                    Dataset card, model card, métricas y artefactos
observability/         Prometheus y dashboard Grafana
tests/                 Suite backend
docs/                  Arquitectura, diagramas C4 y evidencias
videos/                Guiones de cápsula, pitch, manual y runbook
presentacion_capsula/  PPTX/PDF de apoyo (6 láminas)
```

`docker-compose.prod.yml` es el compose de producción. `dist/` y `build/` son
artefactos locales de despliegue y no forman parte del código fuente.

## 4. Inicio rápido local

Requisitos: Docker + Docker Compose, Python 3.12 con `uv`, Node 20+ con `pnpm`
9 (solo para desarrollo del frontend).

```bash
cp .env.example .env
make install          # uv sync --all-groups
make demo-local       # PostGIS + LocalStack + API + IA + Nginx + Prometheus + Grafana
```

`make demo-local` usa `docker-compose.host.yml`, carga las zonas y celdas y
ejecuta un smoke test. Si tu daemon sí crea redes bridge, usa la variante
estándar:

```bash
make up
make seed
make smoke
```

Servicios locales:

| Servicio | URL |
|---|---|
| Nginx + frontend + API | <http://localhost:8080> |
| Swagger | <http://localhost:8080/docs> |
| API directa | <http://localhost:8000> |
| Servicio IA | <http://localhost:8001> |
| Vite (solo desarrollo) | <http://localhost:5173> |
| Grafana | <http://localhost:3000> |
| Prometheus | <http://localhost:9090> |

En el compose host, PostgreSQL queda en el puerto **55432**. Detener:

```bash
make down-host   # o make down para el compose estándar
```

Frontend en modo desarrollo:

```bash
cp frontend/.env.example frontend/.env.local
pnpm --dir frontend install
pnpm --dir frontend dev
```

Sin variables `VITE_COGNITO_*`, el frontend usa una sesión local y la API debe
tener `AUTH_ENABLED=false`. En el contenedor, las variables `VITE_*` se pasan
como build args desde `.env`; no se leen de `frontend/.env.local`.

## 5. Variables de entorno

Copia `.env.example` y completa solo lo que necesites. **Nunca versiones
`.env` ni credenciales reales.** En producción los secretos se guardan en SSM
Parameter Store y se inyectan al arrancar la instancia.

| Variable | Uso | Local |
|---|---|---|
| `DATABASE_URL` | Conexión SQLAlchemy a PostGIS | `postgresql+psycopg://...` |
| `POSTGRES_DB/USER/PASSWORD` | Inicialización del contenedor PostGIS | `sigrif` / `change-me` |
| `AUTH_ENABLED` | Activa validación Cognito | `false` |
| `COGNITO_REGION` | Región del user pool | vacío |
| `COGNITO_USER_POOL_ID` | User pool | vacío |
| `COGNITO_CLIENT_ID` | App client | vacío |
| `IA_URL` | URL interna del servicio IA | `http://localhost:8001` |
| `SIGRIF_MODEL_PATH` | Ruta del artefacto `.joblib` | `artifacts/risk_model.joblib` |
| `SIGRIF_MODEL_S3_URI` | Descarga opcional del modelo desde S3 | vacío |
| `BEDROCK_ENABLED` | Habilita OCR con Bedrock | `false` |
| `BEDROCK_MODEL_ID` | Modelo de OCR | `amazon.nova-lite-v1:0` |
| `OCR_MAX_BYTES` | Tamaño máximo de imagen | `5242880` |
| `INGEST_ENABLED` | Activa el bucle de ingesta | `false` |
| `INGEST_PROVIDER` | `auto`, `dmc`, `open_meteo` o `synthetic` | `auto` |
| `INGEST_INTERVAL_SECONDS` | Intervalo de ingesta | `900` |
| `DMC_USER` / `DMC_TOKEN` | Credenciales DMC (SSM en prod) | vacío |
| `SNS_TOPIC_ARN` | Tópico `lectura.creada` | vacío / LocalStack |
| `SQS_QUEUE_URL` | Cola de lecturas | vacío / LocalStack |
| `ALERT_TOPIC_ARN` | Tópico de alertas | vacío |
| `MESSAGING_ENABLED` | Activa SNS/SQS | `true` |
| `S3_BUCKET` | Bucket de artefactos y bundles | vacío |
| `GRAFANA_ADMIN_PASSWORD` | Contraseña inicial de Grafana | `change-me` |
| `DOMAIN` / `LETSENCRYPT_EMAIL` | Dominio y correo TLS | vacío |

Las credenciales de la demo y de Grafana están en
`EA3/EP3/ACCESOS_SISTEMA.txt`, **fuera del repositorio**. No se incluyen aquí.

## 6. Endpoints principales

La API expone OpenAPI en `/docs`, ReDoc en `/redoc` y `/openapi.json`.

### Públicos (lectura)

| Método | Ruta | Uso |
|---|---|---|
| GET | `/health` | Estado del proceso |
| GET | `/api/v1/version` | Versión de API, modelo y color activo |
| GET | `/api/v1/status` | Zonas, frescura, fuente, p95 y alertas |
| GET | `/metrics` | Métricas Prometheus (restringido a localhost en Nginx) |
| GET | `/api/v1/zones` | Lista de zonas con riesgo, combustible y población |
| GET | `/api/v1/zones/options` | Lista liviana para selects |
| GET | `/api/v1/zones/{id}` | Detalle de una zona |
| GET | `/api/v1/zones/{id}/history` | Historial de evaluaciones |
| GET | `/api/v1/cells` | Celdas H3 (límite configurable) |
| GET | `/api/v1/cells/bbox` | Celdas H3 dentro del visor |
| GET | `/api/v1/zones/{id}/field-reports` | Fichas confirmadas de la zona |

### Operador (token Cognito, grupo `operadores`)

| Método | Ruta | Uso |
|---|---|---|
| POST | `/api/v1/simulate?zone_id=` | Publica una lectura sintética |
| POST | `/api/v1/zones/{id}/evaluate` | Inferencia, explicación y prescripción |
| POST | `/api/v1/field-reports/ocr` | OCR de ficha (multipart) |
| POST | `/api/v1/zones/{id}/field-reports` | Guarda el texto revisado |
| GET | `/api/v1/model` | Model card en vivo |
| GET | `/api/v1/evaluations` | Evaluaciones recientes |
| GET | `/api/v1/zones/{id}/evaluations` | Evaluaciones de una zona |
| GET | `/api/v1/ops/overview` | Frescura, cola, drift y distribución |
| GET | `/api/v1/ops/executive` | Panel ejecutivo y variación 24 h |
| GET | `/api/v1/ops/priority` | Ranking de prioridad territorial |
| GET | `/api/v1/ops/services` | Salud de API, IA, PostGIS, SQS e ingesta |
| GET | `/api/v1/ops/alerts` | Zonas en nivel Alto |
| GET | `/api/v1/ops/ingestion` | Últimas corridas de ingesta |
| GET | `/api/v1/ops/drift` | PSI por variable |
| POST | `/api/v1/ops/ingest` | Dispara una ingesta manual |
| GET | `/api/v1/alerts` | Lista de alertas operativas |
| GET | `/api/v1/alerts/{id}` | Detalle de una alerta |
| PATCH | `/api/v1/alerts/{id}` | Actualiza estado, responsable o comentario |
| POST | `/api/v1/alerts/{id}/events` | Agrega evento a una alerta |
| GET | `/api/v1/notifications` | Avisos de cambio de nivel |
| PATCH | `/api/v1/notifications/read-all` | Marca todos como leídos |
| PATCH | `/api/v1/notifications/{id}/read` | Marca uno como leído |
| GET/POST/PATCH | `/api/v1/actions` | Acciones preventivas |
| GET | `/api/v1/zones/{id}/report.csv` | Reporte CSV de zona |
| GET | `/api/v1/zones/{id}/report.pdf` | Reporte PDF de zona |
| GET | `/api/v1/reports/zones.csv` | Consolidado CSV |

Ejemplo de evaluación (el `id` debe existir; en la demo suele empezar en 7):

```bash
curl -X POST http://localhost:8080/api/v1/zones/7/evaluate \
  -H 'Content-Type: application/json' \
  -d '{"temperature":32,"humidity":25,"wind_speed":48,"vegetation":0.7,"historical_fires":6,"slope":28}'
```

La API también actúa como **AI Gateway**: propaga `X-Request-ID`, reintenta
hasta tres veces con backoff exponencial y jitter ante 5xx/timeout, y abre un
circuit breaker de 30 segundos tras tres fallos consecutivos. Un 4xx no se
reintenta. Si la IA no está disponible responde `503` con `Retry-After: 5`; no
inventa una predicción.

## 7. Autenticación y roles

Cognito emite JWT RS256. La API valida firma, emisor, `client_id`/`aud` y
`token_use` contra el JWKS del user pool.

| Grupo | Permisos |
|---|---|
| `usuarios` | Mapa, zonas, riesgo, historial y fichas confirmadas. |
| `operadores` | Todo lo anterior más simulación, evaluación, OCR, alertas, notificaciones, acciones, reportes, prioridad y panel de operaciones. |

En local, `AUTH_ENABLED=false` devuelve un usuario con grupo `operadores` para
facilitar la demo. En producción `AUTH_ENABLED=true`.

Crear usuarios de prueba (la contraseña se pasa por variable, nunca por
argumento visible):

```bash
COGNITO_USER_POOL_ID=us-east-2_xxxxxxxxx \
COGNITO_TEST_PASSWORD='<clave>' \
bash scripts/cognito_users.sh
```

## 8. Modelo y datos

El modelo operativo es un **Random Forest** de scikit-learn con seis variables:
temperatura, humedad relativa, velocidad del viento, vegetación combustible,
incendios históricos y pendiente. La versión vigente es
**`random-forest-0.2.0`**, entrenada con 3.000 registros sintéticos etiquetados
con una regla académica (2.400 train / 600 test) y semilla 42.

| Métrica | Valor |
|---|---|
| Accuracy | **0,8750** |
| Macro F1 | **0,8644** |
| Weighted F1 | **0,8761** |
| ROC AUC OvR | 0,9729 |
| Validación cruzada 5 folds (F1 macro) | 0,8760 ± 0,0124 |

Fuente: [`ml/metrics.json`](ml/metrics.json) y [`ml/model_metadata.json`](ml/model_metadata.json).
Importancia: temperatura 0,3705; humedad 0,1647; vegetación 0,1498; viento
0,1493; pendiente 0,0891; incendios históricos 0,0766.

Datos de la demo:

- **DMC Red EMA** como fuente principal, cada 15 minutos; **Open-Meteo** como
  respaldo. La ingesta no reprocesa la misma observación.
- **CONAF 2019** para uso de suelo y vegetación; **CONAF** para incendios
  2010–2025; **SRTM 30 m** para pendiente; límites comunales DPA 2022.
- **563 zonas** (54 sectores municipales de Valparaíso, 506 zonas censales de
  35 comunas continentales, 2 de Isla de Pascua y 1 polígono de Juan Fernández).
- **24.596 celdas H3 res 8** continentales; el visor pide solo el bbox visible y
  activa la malla desde zoom 12.
- El modelo **CRISP-DM** de `ml/real_model.*` es **experimental y no operativo**;
  no reemplaza a `random-forest-0.2.0`.

Reproducir entrenamiento:

```bash
make train        # con validación cruzada
make train-fast   # sin validación cruzada
```

Las etiquetas son académicas. Las métricas validan que el modelo aprendió la
regla de etiquetado, no que prediga el riesgo real. Ver
[`ml/DATASET_CARD.md`](ml/DATASET_CARD.md) y [`ml/MODEL_CARD.md`](ml/MODEL_CARD.md).

## 9. Pruebas y calidad

```bash
make verify                 # ruff, mypy, pytest+cov, bandit, pip-audit, comentarios
pnpm --dir frontend lint
pnpm --dir frontend test
pnpm --dir frontend build
make test-e2e               # requiere el stack levantado
```

Medición base de la entrega: **195 pruebas backend** (2 omitidas, cobertura
**≈79,7 %**) y **38 pruebas frontend**. La verificación final del 29-11-2026,
con la matriz ampliada de pruebas de robustez y metamórficas, reporta
**233 aprobadas + 2 omitidas** y **80,06 %** de cobertura. La cobertura mínima
configurada es 60 %. El detalle de la matriz de diez pasos está en
[`docs/pruebas/INFORME_PRUEBAS.md`](docs/pruebas/INFORME_PRUEBAS.md).

`make test-e2e` usa `SIGRIF_E2E=1`; si `AUTH_ENABLED=true`, define
`SIGRIF_E2E_TOKEN` con un token de Cognito del grupo `operadores`.

## 10. CI/CD

`.github/workflows/ci.yml` corre en cada push y pull request:

- **quality:** `ruff check`, `ruff format --check`, `mypy`, `pytest`, `bandit`,
  `pip-audit`;
- **containers:** build de la imagen backend y de Nginx;
- **frontend:** `pnpm lint`, `pnpm test` (38 pruebas) y `pnpm build`.

`.github/workflows/deploy.yml` está preparado para construir y publicar
imágenes en GHCR, empaquetar el bundle, subirlo a S3 y desplegar por SSM. El job
`deploy` está condicionado a `vars.DEPLOY_ENABLED == 'true'`. En la cuenta
actual la organización bloquea `iam:CreateOpenIDConnectProvider` por SCP, por
lo que **el despliegue automático está desactivado**. El despliegue de la
entrega se ejecuta por **SSM Session Manager** con una sesión autenticada.

Esto es una limitación de la cuenta, no una funcionalidad implementada a
medias: el CI de calidad y build sí funciona; el tramo OIDC queda documentado
como pendiente para producción.

## 11. Despliegue

La infraestructura vigente está en `infra/free-tier/`:

```bash
cd infra/free-tier
cp terraform.tfvars.example terraform.tfvars
terraform init
terraform plan
terraform apply
```

Recursos: EC2 `t3.small`, Amazon Linux 2023, 20 GB gp3 cifrado, Elastic IP,
security group 80/443 (sin SSH), rol IAM + SSM, permisos Bedrock, S3, Cognito,
SNS/SQS, CloudWatch y AWS Budgets opcional. La instancia usa la VPC default y
una subred pública; **no** crea NAT, ALB, RDS, ECR, CloudFront ni Route 53.

Pasos posteriores: crear el subdominio DuckDNS, publicar el modelo en S3,
desplegar el bundle por SSM, emitir el certificado con
`scripts/init_letsencrypt.sh` y verificar `/health` y `/api/v1/version`.

El stack ECS de `infra/` queda como **arquitectura objetivo** para cuando haya
usuarios concurrentes o presupuesto para alta disponibilidad. **No está
desplegado** y no debe presentarse como la arquitectura activa.

## 12. Observabilidad

- **Prometheus** scrapea API, servicio IA y node-exporter cada 15 s.
- **Grafana** publica el dashboard **SIGRIF · Operación** en
  `https://sigrif-valparaiso.duckdns.org/grafana/`, solo con sesión. Tiene 10
  paneles: requests por estado, latencia p95, requests totales, mensajes IA,
  servicios monitoreados, cola SQS, frescura, alertas activas y drift PSI.
- **CloudWatch** recibe logs de API, IA, Nginx, PostGIS e ingesta; incluye
  alarma de CPU y de status check.
- **Panel `/operaciones`** (solo `operadores`) muestra frescura, fuente,
  distribución de riesgo, cola, drift, ingestas y alertas.
- `/api/v1/status` expone `zones`, `last_ingest`, `freshness_minutes`, `stale`,
  `last_source`, `p95_ms` y `active_alerts`.

## 13. Seguridad

- Cognito + JWT RS256 con grupos; 401 sin token y 403 sin `operadores`.
- TLS 1.2/1.3 con Let's Encrypt; HSTS, `X-Content-Type-Options`,
  `X-Frame-Options: DENY` y `Referrer-Policy: no-referrer`.
- Rate limit de 10 r/s por IP con burst 20; `/metrics` solo desde localhost.
- La imagen de la aplicación corre como usuario no root (`uid 10001`).
- EC2 con IMDSv2 obligatorio; sin SSH abierto; administración por SSM.
- IAM de instancia con permisos acotados a S3, SNS, SQS, CloudWatch, SSM y
  `bedrock:InvokeModel` sobre Nova Lite. Sin claves AWS en `.env`.
- Secretos en SSM Parameter Store; `.env` de producción con permisos 600.
- S3 privado, cifrado AES256 y con versionado; EBS cifrado.
- OCR valida tamaño (≤5 MB) y firma real de JPEG/PNG/WebP; no almacena la
  imagen.
- CI ejecuta bandit y pip-audit. No se versionan contraseñas, tokens ni claves.

## 14. Limitaciones conocidas

1. **Una sola instancia:** si EC2 falla, el servicio se cae. El blue-green
   protege el despliegue de la API, no la disponibilidad de la máquina.
2. **PostGIS en el mismo host:** no hay RDS ni réplica. No hay respaldo
   automático de la base; S3 se usa para modelo y bundles.
3. **Etiquetas académicas:** el modelo no predice riesgo oficial. La validación
   con CONAF/SENAPRED sigue pendiente.
4. **Cobertura de población:** solo 51/563 zonas tienen dato municipal; el
   resto aparece "sin dato". La infraestructura crítica (colegios, hospitales,
   rutas, hidrantes) no está integrada.
5. **Modelo CRISP-DM experimental:** no es operativo y no reemplaza al modelo
   `random-forest-0.2.0`.
6. **Riesgo por zona, no por celda:** la malla H3 se usa para combustible y
   probabilidad histórica; no para riesgo operativo por celda.
7. **Despliegue automático bloqueado:** OIDC deshabilitado por SCP; el deploy
   es manual por SSM.
8. **Dependencia de terceros:** DMC, Open-Meteo, Bedrock y Cognito pueden fallar
   o cambiar. La API responde 503 en vez de inventar datos.
9. **Migraciones:** las tablas nuevas se crean con `create_all()`; no hay
   Alembic.
10. **Texto de pie desactualizado:** el frontend conserva "Datos sintéticos
    para demo" aunque la ingesta de producción usa DMC real. Es un ajuste
    editorial pendiente, fuera del alcance de esta entrega.

## 15. Documentación y material de apoyo

- [Arquitectura arc42](docs/arquitectura/ARQUITECTURA.md)
- [Diagramas C4](docs/diagramas/README.md)
- [Evidencias](docs/evidencias/README.md)
- [Informe de pruebas](docs/pruebas/INFORME_PRUEBAS.md)
- [Enlaces del proyecto](LINKS_PROYECTO.md)
- [Guiones de video](videos/README.md)
- [Presentación de 6 láminas](presentacion_capsula/README.md)
- [Model card](ml/MODEL_CARD.md) · [Dataset card](ml/DATASET_CARD.md)
- [Despliegue free-tier](infra/free-tier/README.md)

## 16. Equipo

**Equipo 7** · ITY1102 · Arquitectura de Sistemas de IA

- Matías Gutiérrez
- David Larenas
- Víctor Mena

Profesora: Elizabeth Alina Chicata Castro.

## Problemas frecuentes

- **401 en la API:** `AUTH_ENABLED` y `VITE_COGNITO_*` deben apuntar al mismo
  user pool. Inicia sesión y recarga.
- **No levanta por red bridge:** usa `make demo-local` o `make up-host`.
- **Puerto 5432 ocupado:** el compose host usa 55432; no cambies ese valor.
- **OCR 503:** Bedrock deshabilitado o modelo no disponible en la región. El
  operador puede escribir el texto manualmente.
- **Datos estancados:** revisa `/api/v1/ops/ingestion` y la fuente DMC; la
  ingesta corre cada 15 minutos.
